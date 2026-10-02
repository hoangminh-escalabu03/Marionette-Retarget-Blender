import bpy
import sys
from pathlib import Path
from mathutils import Vector
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import marionette
marionette.register()
from marionette.core import preset_storage
from marionette import mapping
preset_storage.write_to_file = lambda: None
scene = bpy.context.scene
source, target = bpy.data.objects['Skeleton'], bpy.data.objects['Genesis 9_MHX']
scene.frame_set(1)
scene.mb_control_rig = target
scene.mb_source_rig = source
assert bpy.ops.mb.set_mhx_fk() == {'FINISHED'}
assert bpy.ops.mb.preset_add_mhx() == {'FINISHED'}
assert bpy.ops.mb.edit_preset_save() == {'FINISHED'}
source_action = source.animation_data.action
source_origin = (source.matrix_world @ source.pose.bones['Hips'].matrix).translation.copy()
armature_count = len(bpy.data.armatures)
assert bpy.ops.mb.local_retarget() == {'FINISHED'}
assert len(bpy.data.armatures) == armature_count
assert source.animation_data.action == source_action
scene.frame_set(1)
hip = target.pose.bones['hip']
assert (hip.head - hip.bone.head_local).length < 1e-4, ('root shifted', hip.head)
src = {h:b for h,b,_,_ in mapping.get_mixamo_map(source.pose.bones.keys())}
dst = {h:b for h,b,_,_ in mapping.get_mhx_map(target.pose.bones.keys())}
for frame in [1, 42, 181, 586]:
    scene.frame_set(frame)
    for side in ['Left','Right']:
        for part in ['UpperArm','LowerArm','Hand']:
            s,t = source.pose.bones[src[side+part]], target.pose.bones[dst[side+part]]
            a = (source.matrix_world.to_3x3() @ (s.tail-s.head)).normalized()
            b = (target.matrix_world.to_3x3() @ (t.tail-t.head)).normalized()
            assert a.angle(b) < .002, (frame,side+part,a.angle(b))
    print('CHECK FRAME', frame, 'hip', tuple(hip.head), flush=True)
scene.frame_set(1)
(root / 'test-output').mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'test-output' / 'Animation Nefer-MHX-fixed.blend'), copy=True)
# Render the actual skinned mesh, rather than only comparing a retarget formula.
for obj in bpy.data.objects:
    if obj.type in {'MESH','ARMATURE'}:
        obj.hide_render = obj.name in {'Skeleton','Armature'} or obj.name in {
            'BodyMesh','HeadMesh','LeftEyeMesh','RightEyeMesh','SkeletonMesh','TeethMesh'}
        if obj.type == 'MESH' and obj.name.startswith('mix'):
            obj.hide_render = True
camera_data = bpy.data.cameras.new('MHX Verification Camera')
camera = bpy.data.objects.new('MHX Verification Camera',camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera.location = (3,-6,2.3)
camera.rotation_euler = (Vector((0,0,.9))-camera.location).to_track_quat('-Z','Y').to_euler()
camera_data.type = 'ORTHO'
camera_data.ortho_scale = 2.5
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 700
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.background_type = 'WORLD'
scene.world.color = (.12,.12,.12)
output = root / 'test-output' / 'mhx-verification'
output.mkdir(exist_ok=True)
for frame in [1,42,181]:
    scene.frame_set(frame)
    scene.render.filepath = str(output / f'frame-{frame}.png')
    bpy.ops.render.render(write_still=True)
print('MHX FIX VERIFIED',flush=True)
