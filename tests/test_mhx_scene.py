import sys
from pathlib import Path
import bpy
from mathutils import Vector
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import marionette
marionette.register()
from marionette.core import preset_storage
from marionette import mapping
preset_storage.write_to_file = lambda: None
scene = bpy.context.scene
# This background-only fixture checks skeleton motion, without evaluating meshes.
# Never save this test scene back to the input .blend.
for obj in list(bpy.data.objects):
    if obj.type == 'MESH':
        bpy.data.objects.remove(obj, do_unlink=True)
source = bpy.data.objects['Skeleton']
target = bpy.data.objects['Genesis 9_MHX']
scene.mb_control_rig = target
scene.mb_source_rig = source
assert bpy.ops.mb.set_mhx_fk() == {'FINISHED'}
assert bpy.ops.mb.preset_add_mhx() == {'FINISHED'}
assert bpy.ops.mb.edit_preset_save() == {'FINISHED'}
old = source.animation_data.action
if '--quick' in sys.argv:
    old.use_frame_range = True
    old.frame_start = 1
    old.frame_end = 3
assert bpy.ops.mb.local_retarget() == {'FINISHED'}
assert old == source.animation_data.action
src = {h: b for h, b, _, _ in mapping.get_mixamo_map(source.pose.bones.keys())}
dst = {h: b for h, b, _, _ in mapping.get_mhx_map(target.pose.bones.keys())}
maximum = 0
for frame in ([1, 2, 3] if '--quick' in sys.argv else [1, 100, 300, 586]):
    scene.frame_set(frame)
    if frame == 1:
        assert (target.pose.bones['hip'].head - target.data.bones['hip'].head_local).length < 1e-4
    for h in [side + part for side in ('Left','Right') for part in ('UpperArm','LowerArm','Hand')]:
        sb, tb = source.pose.bones[src[h]], target.pose.bones[dst[h]]
        source_direction = (source.matrix_world.to_3x3() @ (sb.tail-sb.head)).normalized()
        target_direction = (target.matrix_world.to_3x3() @ (tb.tail-tb.head)).normalized()
        maximum = max(maximum, source_direction.angle(target_direction))
print('REAL MHX RESULT', target.animation_data.action.name, 'max arm direction error radians', maximum)
assert maximum < .002
