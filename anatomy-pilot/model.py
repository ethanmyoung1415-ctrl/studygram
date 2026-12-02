import bpy, os
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
if hasattr(bpy.ops.wm,'stl_import'): bpy.ops.wm.stl_import(filepath=os.path.abspath('quality-output/cochlea.stl'))
else: bpy.ops.import_mesh.stl(filepath=os.path.abspath('quality-output/cochlea.stl'))
ob=bpy.context.object
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
ob.location=(0,0,0)
factor=4.8/max(ob.dimensions)
ob.scale=(factor,)*3
for p in ob.data.polygons:p.use_smooth=True
m=bpy.data.materials.new('Anatomical surface');m.use_nodes=True
bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.76,.38,.23,1);bs.inputs['Roughness'].default_value=.32
ob.data.materials.clear();ob.data.materials.append(m)
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='MATERIAL'
m.diffuse_color=(.83,.46,.31,1)
scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='BOTH'
scene.display.shading.show_shadows=True
scene.display.shading.background_type='WORLD'
scene.world.color=(.035,.055,.09)
def aim(o):o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(5,-8,7));cam=bpy.context.object;aim(cam);cam.data.type='ORTHO';cam.data.ortho_scale=7.3;scene.camera=cam
scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.abspath('quality-output/cochlea.png')
bpy.ops.render.render(write_still=True)
