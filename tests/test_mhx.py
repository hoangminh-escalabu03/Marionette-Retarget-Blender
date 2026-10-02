import sys
from pathlib import Path
import json
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import marionette
marionette.register()
from marionette import mapping
from marionette.core import preset_storage
preset_storage.write_to_file = lambda: None

# Check every MHX entry against the supplied BVH tables, including fingers.
canonical = {'hips': 'Hips', 'spine': 'Spine', 'spine-1': 'Chest',
             'chest': 'UpperChest', 'neck': 'Neck', 'head': 'Head'}
for side, suffix in [('Left', '.L'), ('Right', '.R')]:
    for name, human in [('shoulder', 'Shoulder'), ('upper_arm', 'UpperArm'),
                        ('forearm', 'LowerArm'), ('hand', 'Hand'), ('thigh', 'UpperLeg'),
                        ('shin', 'LowerLeg'), ('foot', 'Foot'), ('toe', 'Toes')]:
        canonical[name + suffix] = side + human
    for finger, human in [('thumb', 'Thumb'), ('index', 'Index'), ('middle', 'Middle'),
                         ('ring', 'Ring'), ('pinky', 'Little')]:
        for n, joint in enumerate(['Proximal', 'Intermediate', 'Distal'], 1):
            canonical[f'f_{finger}.{n:02d}{suffix}'] = side + human + joint
for filename in ['mhx.json', 'mhx2.json']:
    ref = json.loads((Path(sys.argv[sys.argv.index('--bvh-dir') + 1]) / 'known_rigs' / filename).read_text())['bones']
    resolved = {h: b for h, b, _, _ in mapping.get_mhx_map(ref)}
    assert all(resolved[canonical[c]] == b for b, c in ref.items())
    assert all(pos == (h == 'Hips') for h, b, rot, pos in mapping.get_mhx_map(ref))

def rig(name, bone_names):
    data = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for i, name in enumerate(bone_names):
        bone = data.edit_bones.new(name)
        bone.head = (i * .1, 0, 1)
        bone.tail = (i * .1, 0, 1.1)
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj

source_names = [b for h, b, _, _ in mapping.get_mixamo_map(
    ['Hips', 'Spine', 'Head', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg',
     'LeftFoot', 'RightFoot', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm',
     'LeftHand', 'RightHand']) if b]
source = rig('Source', source_names)
target = rig('MHX', ref.keys())
from marionette.operators.mhx import FK_SETTINGS
for prop in FK_SETTINGS:
    target[prop] = 1.0
scene = bpy.context.scene
scene.mb_control_rig = target
assert bpy.ops.mb.preset_add_mhx() == {'FINISHED'}
assert scene.mb_editing_preset.name == 'MHX FK'
assert bpy.ops.mb.set_mhx_fk() == {'FINISHED'}
assert bpy.ops.mb.edit_preset_save() == {'FINISHED'}
scene.mb_source_rig = source
for frame in [1, 3]:
    source.pose.bones['Hips'].location.x = frame * .2
    source.pose.bones['Hips'].keyframe_insert('location', frame=frame)
source_action = source.animation_data.action
assert bpy.ops.mb.local_retarget() == {'FINISHED'}
assert source.animation_data.action == source_action
scene.frame_set(3)
assert abs(target.pose.bones['hip'].location.x - .4) < 1e-5
assert all(target.get(p) == v for p, v in FK_SETTINGS.items())
assert bpy.ops.mb.preset_add_mhx() == {'FINISHED'}
assert scene.mb_editing_preset.name == 'MHX FK.001'
assert bpy.ops.mb.edit_preset_cancel() == {'FINISHED'}
print('MHX TESTS PASSED: BVH modern/legacy tables, registration, FK, Add/Save/Cancel, offline root transfer, source preservation')
