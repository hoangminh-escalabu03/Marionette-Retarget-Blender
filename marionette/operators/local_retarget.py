"""Offline FK retarget for Marionette/Mixamo sources and Mixamo/MHX targets."""
import math
import bpy
from mathutils import Matrix, Vector
from .. import mapping
from . import client_operators
from .mhx import require_fk, is_mhx, FK_SETTINGS


class LocalRetarget(bpy.types.Operator):
    bl_idname = 'mb.local_retarget'
    bl_label = 'Retarget to New Action'
    bl_description = 'Retarget the source active Action to Mixamo or MHX FK using rest-pose offsets'
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        s = context.scene
        return s.mb_source_rig is not None and s.mb_control_rig is not None and not s.mb_editing_preset_old_name

    def execute(self, context):
        scene = context.scene
        source, target = scene.mb_source_rig, scene.mb_control_rig
        action = None
        sampling_state = None
        old_frame = scene.frame_current
        try:
            if bpy.app.version < (4, 4, 0):
                raise ValueError('Offline retarget requires Blender 4.4 or newer')
            if source == target:
                raise ValueError('Source and target must be different armatures')
            if client_operators.client is not None:
                raise ValueError('Disconnect Marionette before offline retargeting')
            if not source.animation_data or not source.animation_data.action:
                raise ValueError('Source needs an active Action')
            if any(not t.mute for t in source.animation_data.nla_tracks):
                raise ValueError('Mute source NLA tracks to retarget its active Action only')
            if target.animation_data and any(not t.mute for t in target.animation_data.nla_tracks):
                raise ValueError('Mute target NLA tracks first')
            if any(b.name.startswith('Ctrl_') for b in target.pose.bones):
                raise ValueError('Use the standard Mixamo skeleton before creating its Control Rig')
            index = scene.mb_selected_preset_index
            if not 0 <= index < len(scene.mb_presets):
                raise ValueError('Select a saved FK preset')
            preset = scene.mb_presets[index]
            if any((preset.left_leg_ik, preset.right_leg_ik, preset.left_arm_ik, preset.right_arm_ik)):
                raise ValueError('Offline retarget currently supports FK presets only')
            require_fk(target)
            source_map = {h: n for h, n, _, _ in mapping.get_mixamo_map(source.data.bones.keys())}
            pairs = {m.human_name: (source_map.get(m.human_name), m.bone_name)
                     for m in preset.bone_map if m.bone_name}
            missing = [h for h in mapping.required_bones
                       if h not in pairs or not pairs[h][0] or pairs[h][1] not in target.pose.bones]
            if missing:
                raise ValueError('Missing source/target bones: ' + ', '.join(missing))
            pairs = {h: (a, b) for h, (a, b) in pairs.items() if a and b in target.pose.bones}
            if len({b for a, b in pairs.values()}) != len(pairs):
                raise ValueError('Target mapping contains duplicate bones')
            for a, b in pairs.values():
                if any(c.influence > 0 and not c.mute for c in target.pose.bones[b].constraints):
                    raise ValueError('Active target constraint on ' + b + '; use Set MHX to FK or disable the constraint')
            if any(abs(v) < 1e-8 for v in (*source.scale, *target.scale)):
                raise ValueError('Armature scale must be nonzero')
            for obj in (source, target):
                scale = obj.matrix_world.to_scale()
                if min(scale) <= 0 or max(scale) - min(scale) > 1e-4:
                    raise ValueError('Apply nonuniform armature scale before retargeting')
            input_action = source.animation_data.action
            first, last = (math.ceil(input_action.frame_range[0]), math.floor(input_action.frame_range[1]))
            if last < first:
                raise ValueError('Source Action has no integer frames')
            # Skeleton-only sampling. No target mutations or mesh extraction.
            records = {b: [] for a, b in pairs.values()}
            sh, th = pairs['Hips']
            def leg_length(obj, pair_index):
                length = sum(obj.data.bones[pairs[h][pair_index]].length
                             for h in ('LeftUpperLeg', 'LeftLowerLeg')) * obj.matrix_world.to_scale().x
                if length <= 1e-8:
                    raise ValueError('Mapped leg length must be nonzero')
                return length
            ratio = leg_length(target, 1) / leg_length(source, 0)
            alignment = target.matrix_world.to_quaternion() @ source.matrix_world.to_quaternion().inverted()
            ordered = sorted(target.data.bones, key=lambda b: len(b.parent_recursive))
            target_to_source = {b: a for a, b in pairs.values()}
            previous = {}
            scene.frame_set(first)
            source_origin = (source.matrix_world @ source.pose.bones[sh].matrix).translation.copy()
            # MHX DAZ rest pose is an A-pose; Marionette/Mixamo is a T-pose.
            # Match limb directions while retaining each target bone's roll.
            target_reference = {}
            for human, (source_name, target_name) in pairs.items():
                rest = target.matrix_world @ target.data.bones[target_name].matrix_local
                reference = rest.to_quaternion()
                if is_mhx(target) and any(human == side + part for side in ('Left', 'Right')
                                         for part in ('UpperArm', 'LowerArm', 'Hand')):
                    source_rest = source.matrix_world @ source.data.bones[source_name].matrix_local
                    direction = alignment @ source_rest.to_quaternion() @ Vector((0, 1, 0))
                    reference = (reference @ Vector((0, 1, 0))).rotation_difference(direction) @ reference
                target_reference[target_name] = reference
            if is_mhx(target):
                for side in ('Left', 'Right'):
                    hand_name = pairs[side + 'Hand'][1]
                    hand_rest = (target.matrix_world @ target.data.bones[hand_name].matrix_local).to_quaternion()
                    hand_swing = target_reference[hand_name] @ hand_rest.inverted()
                    for human, (_, name) in pairs.items():
                        if any(human.startswith(side + finger) for finger in ('Thumb', 'Index', 'Middle', 'Ring', 'Little')):
                            target_reference[name] = hand_swing @ target_reference[name]
            if is_mhx(target):
                original = target
                target = original.copy()
                target.data = original.data.copy()
                sampling_state = (original, target, {pb.name: pb.matrix_basis.copy() for pb in original.pose.bones})
                context.scene.collection.objects.link(target)
                if target.animation_data:
                    target.animation_data.action = None
                    for driver in target.animation_data.drivers:
                        for variable in driver.driver.variables:
                            for driver_target in variable.targets:
                                if driver_target.id == original:
                                    driver_target.id = target
                                elif driver_target.id == original.data:
                                    driver_target.id = target.data
                for pb in target.pose.bones:
                    if pb.name in target_to_source:
                        pb.matrix_basis = Matrix.Identity(4)
                    for constraint in pb.constraints:
                        if hasattr(constraint, 'target') and constraint.target == original:
                            constraint.target = target
                # MHX helper constraints can depend on a deeper spine control.
                # Solve torso before limbs, regardless of helper parent depth.
                ordered = [target.data.bones[pairs[h][1]]
                           for h, _, _, _ in mapping.get_default_map() if h in pairs]
                context.view_layer.update()
            for frame in range(first, last + 1):
                scene.frame_set(frame)
                poses = {}
                for bone in ordered:
                    parent_pose = poses.get(bone.parent.name, Matrix.Identity(4)) if bone.parent else Matrix.Identity(4)
                    if sampling_state and bone.parent and bone.parent.name not in poses:
                        context.view_layer.update()
                        parent_pose = target.pose.bones[bone.parent.name].matrix.copy()
                    parent_rest = bone.parent.matrix_local if bone.parent else Matrix.Identity(4)
                    base = bone.convert_local_to_pose(Matrix.Identity(4), bone.matrix_local,
                                                     parent_matrix=parent_pose, parent_matrix_local=parent_rest)
                    if bone.name in target_to_source:
                        sb = source.pose.bones[target_to_source[bone.name]]
                        src_rest = source.matrix_world @ sb.bone.matrix_local
                        src_pose = source.matrix_world @ sb.matrix
                        dst_rest = target.matrix_world @ bone.matrix_local
                        delta = src_pose.to_quaternion() @ src_rest.to_quaternion().inverted()
                        rotation_world = alignment @ delta @ alignment.inverted() @ target_reference[bone.name]
                        rotation = target.matrix_world.to_quaternion().inverted() @ rotation_world
                        location = base.translation.copy()
                        if bone.name == th:
                            displacement = alignment @ (src_pose.translation - source_origin) * ratio
                            location = target.matrix_world.inverted() @ (dst_rest.translation + displacement)
                        desired = Matrix.LocRotScale(location, rotation, Vector((1, 1, 1)))
                        basis = bone.convert_local_to_pose(desired, bone.matrix_local,
                                                         parent_matrix=parent_pose, parent_matrix_local=parent_rest, invert=True)
                        q = basis.to_quaternion()
                        if bone.name in previous and previous[bone.name].dot(q) < 0:
                            q.negate()
                        previous[bone.name] = q.copy()
                        records[bone.name].append((frame, basis.translation.copy(), q.copy()))
                        poses[bone.name] = desired
                        if sampling_state:
                            target.pose.bones[bone.name].matrix_basis = basis
                    else:
                        poses[bone.name] = base
            if sampling_state:
                target, proxy, original_bases = sampling_state
                for name, basis in original_bases.items():
                    target.pose.bones[name].matrix_basis = basis
                proxy_data = proxy.data
                bpy.data.objects.remove(proxy, do_unlink=True)
                bpy.data.armatures.remove(proxy_data)
                sampling_state = None
            action = bpy.data.actions.new(scene.mb_retarget_name.strip() or input_action.name + ('_MHX' if is_mhx(target) else '_Mixamo'))
            slot = action.slots.new(id_type='OBJECT', name=target.name)
            bag = action.layers.new('Retarget').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
            if is_mhx(target):
                for prop, value in FK_SETTINGS.items():
                    if prop in target:
                        curve = bag.fcurves.new(f'["{prop}"]', index=0)
                        curve.keyframe_points.insert(first, float(value)).interpolation = 'CONSTANT'
            for bone_name, samples in records.items():
                pb = target.pose.bones[bone_name]
                channels = [('rotation_quaternion', 4, 2)]
                if bone_name == th:
                    channels.append(('location', 3, 1))
                for prop, count, value_index in channels:
                    for axis in range(count):
                        curve = bag.fcurves.new(pb.path_from_id(prop), index=axis)
                        curve.keyframe_points.add(len(samples))
                        curve.keyframe_points.foreach_set('co', [v for sample in samples for v in (sample[0], sample[value_index][axis])])
                        for key in curve.keyframe_points:
                            key.interpolation = 'LINEAR'
                        curve.update()
            target.animation_data_create()
            if target.animation_data.action:
                target.animation_data.action.use_fake_user = True
            for bone_name in records:
                target.pose.bones[bone_name].rotation_mode = 'QUATERNION'
                target.pose.bones[bone_name].location = (0, 0, 0)
                target.pose.bones[bone_name].scale = (1, 1, 1)
            target.animation_data.action = action
            target.animation_data.action_slot = slot
            self.report({'INFO'}, f'Created {action.name}: {last-first+1} frames, {len(records)} bones')
            return {'FINISHED'}
        except Exception as error:
            if action is not None and (not target.animation_data or target.animation_data.action != action):
                bpy.data.actions.remove(action)
            self.report({'ERROR'}, str(error))
            return {'CANCELLED'}
        finally:
            if sampling_state:
                original, proxy, original_bases = sampling_state
                proxy_data = proxy.data
                bpy.data.objects.remove(proxy, do_unlink=True)
                bpy.data.armatures.remove(proxy_data)
            scene.frame_set(old_frame)
