import bpy, os, math, json
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('cinematic-output/ear.glb'))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert meshes,'No anatomical geometry'
pts=[o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
center=(lo+hi)/2; size=max(hi-lo);assert size>0
scene=bpy.context.scene
# Blender renamed Eevee in 4.2; support both versions.
for engine in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','CYCLES'):
    try:
        scene.render.engine=engine
        break
    except (TypeError, ValueError):
        continue
print('Blender',bpy.app.version_string,'engine',scene.render.engine,flush=True)
if scene.render.engine=='CYCLES':
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
elif hasattr(scene,'eevee'):
    for prop in ('taa_render_samples','taa_samples'):
        if hasattr(scene.eevee,prop):
            setattr(scene.eevee,prop,16)
scene.render.threads_mode='FIXED'
scene.render.threads=4
if scene.world is None: scene.world=bpy.data.worlds.new('Studio world')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.06,.09,.14,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
def aim(o,target):o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.clip_start=size*.001;cam.data.clip_end=size*100;scene.camera=cam
for direction,power in [((3,-4,5),170),((-4,-1,2),100),((1,4,3),130)]:
    bpy.ops.object.light_add(type='AREA',location=center+Vector(direction)*size);l=bpy.context.object;l.data.energy=power*(size/.1)**2;l.data.size=size*3;aim(l,center)
scene.render.resolution_x=720;scene.render.resolution_y=1280;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
# Three distinct views of the same asset. No fabricated structure labels.
for i,(direction,scale) in enumerate([((2,-5,2),1.8),((4,-3,1),1.55),((5,1,2),1.5)]):
    cam.location=center+Vector(direction).normalized()*size*5;cam.data.ortho_scale=size*scale;aim(cam,center)
    scene.render.filepath=os.path.abspath(f'cinematic-output/view{i}.png');bpy.ops.render.render(write_still=True)
    assert os.path.isfile(scene.render.filepath), f'Missing render {scene.render.filepath}'
    print('Saved',scene.render.filepath,flush=True)
open('cinematic-output/mesh-inventory.json','w').write(json.dumps([{'name':o.name,'vertices':len(o.data.vertices)} for o in meshes],indent=2))
