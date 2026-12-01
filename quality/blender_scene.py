import bpy, math, os
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=540
scene.render.resolution_y=960
scene.render.resolution_percentage=100
scene.render.fps=30
scene.frame_start=1
scene.frame_end=120
scene.world.color=(0.025,0.035,0.06)
def mat(name,color,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.28
    return m
blue=mat('Cochlear duct',(0.06,.48,.57),.18)
gold=mat('Traveling vibration',(1,.62,.12),.1)
def curve(name,points,r,material):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=5
    sp=c.splines.new('POLY');sp.points.add(len(points)-1)
    for p,xyz in zip(sp.points,points):p.co=(*xyz,1)
    ob=bpy.data.objects.new(name,c);scene.collection.objects.link(ob);ob.data.materials.append(material);return ob
points=[]
for i in range(300):
    q=i/299;a=q*math.pi*4.6;r=2.2*(1-q)+.17
    points.append((r*math.cos(a),r*math.sin(a),q*.8))
curve('Simplified cochlear spiral',points,.20,blue)
for j in range(3):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.12)
    ob=bpy.context.object;ob.data.materials.append(gold)
    for f in range(1,121,3):
        q=((f-1)/120+j*.25)%1;ob.location=points[int(q*299)];ob.keyframe_insert(data_path='location',frame=f)
    ob.animation_data.action
def aim(ob,at):ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-5,10));cam=bpy.context.object;aim(cam,(0,0,0));cam.data.type='ORTHO';cam.data.ortho_scale=7.8;scene.camera=cam
for loc,power,size in [((3,-4,7),1100,5),((-4,1,5),900,4),((0,4,4),700,3)]:
    bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=power;ob.data.shape='DISK';ob.data.size=size;aim(ob,(0,0,0))
scene.render.image_settings.file_format='PNG'
scene.render.filepath=os.path.abspath('quality-output/blender/frame-')
bpy.ops.render.render(animation=True)
