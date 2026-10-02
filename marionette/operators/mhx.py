"""MHX FK settings corresponding to BVH t_pose.py and retarget.py."""
import bpy

FK_SETTINGS = {
    'MhaSpineControl': False, 'MhaNeckControl': False,
    'MhaSpineIk': 0.0, 'MhaLimitsOn': False,
    'MhaFingerControl_L': False, 'MhaFingerControl_R': False,
    'MhaArmIk_L': 0.0, 'MhaArmIk_R': 0.0,
    'MhaLegIk_L': 0.0, 'MhaLegIk_R': 0.0,
    'MhaFingerIk_L': False, 'MhaFingerIk_R': False,
    'MhaForearmFollow_L': False, 'MhaForearmFollow_R': False,
}


def is_mhx(rig):
    return 'upper_arm.fk.L' in rig.pose.bones and 'thigh.fk.L' in rig.pose.bones


def require_fk(rig):
    if is_mhx(rig):
        mismatches = [f'{prop}={rig[prop]}' for prop, value in FK_SETTINGS.items()
                      if prop in rig and rig[prop] != value]
        if mismatches:
            raise ValueError('Set MHX to FK first. Settings still overridden: ' + ', '.join(mismatches))


class SetMhxFK(bpy.types.Operator):
    bl_idname = 'mb.set_mhx_fk'
    bl_label = 'Set MHX to FK'
    bl_description = 'Switch MHX to FK; disable combined controls and mapped rotation limits. Pose may change. Undo restores settings'
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        rig = context.scene.mb_control_rig
        return rig is not None and is_mhx(rig)

    def execute(self, context):
        rig = context.scene.mb_control_rig
        for prop, value in FK_SETTINGS.items():
            if prop in rig:
                rig[prop] = type(rig[prop])(value)
        from ..mapping import get_mhx_map
        for _, name, _, _ in get_mhx_map(rig.pose.bones.keys()):
            if name:
                for constraint in rig.pose.bones[name].constraints:
                    if constraint.type == 'LIMIT_ROTATION':
                        constraint.mute = True
        for collection in getattr(rig.data, 'collections_all', ()):
            if collection.name in ('FK Arm Left', 'FK Arm Right', 'FK Leg Left', 'FK Leg Right'):
                collection.is_visible = True
        rig.update_tag()
        context.view_layer.update()
        self.report({'INFO'}, 'MHX FK enabled. Animated switch properties must also remain in FK')
        return {'FINISHED'}
