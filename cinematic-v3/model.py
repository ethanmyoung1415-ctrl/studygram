import bpy, os, math, json, re
from mathutils import Matrix
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
out=Path('cinematic-output').resolve()
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(out/'ear.glb'))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.vertices)]
assert meshes,'No anatomical geometry'
def bounds(objects):
    pts=[o.matrix_world @ Vector(v) for o in objects for v in o.bound_box]
    lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)))
    hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
    return (lo+hi)/2,max(hi-lo)
center,size=bounds(meshes);assert size>0
scene=bpy.context.scene
for engine in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','CYCLES'):
    try:
        scene.render.engine=engine;break
    except (TypeError,ValueError):continue
if scene.render.engine=='CYCLES':
    scene.cycles.samples=8;scene.cycles.use_denoising=True
elif hasattr(scene,'eevee'):
    for prop in ('taa_render_samples','taa_samples'):
        if hasattr(scene.eevee,prop):setattr(scene.eevee,prop,8)
scene.render.threads_mode='FIXED';scene.render.threads=4
if scene.world is None:scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.055,.075,.11,1);bg.inputs[1].default_value=.55
def aim(o,target):o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.clip_start=size*.001;cam.data.clip_end=size*100;scene.camera=cam
for direction,power in [((3,-4,5),170),((-4,-1,2),100),((1,4,3),130)]:
    bpy.ops.object.light_add(type='AREA',location=center+Vector(direction)*size);l=bpy.context.object;l.data.energy=power*(size/.1)**2;l.data.size=size*3;aim(l,center)
scene.render.resolution_x=540;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
terms=[('Auricle',['auricle','pinna']),('Auditory canal',['auditory canal','ear canal','external acoustic meatus']),('Tympanic membrane',['tympanic membrane','eardrum']),('Malleus',['malleus']),('Incus',['incus']),('Stapes',['stapes']),('Oval window',['oval window','fenestra vestibuli']),('Cochlea',['cochlea']),('Auditory nerve',['auditory nerve','cochlear nerve','vestibulocochlear nerve'])]
def norm(s):return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
def names(o):
    # Only object or mesh names, never infer anatomy from coordinates or generic materials.
    return [norm(o.name),norm(o.data.name)]
matches={}
for term,aliases in terms:
    candidates=[o for o in meshes if any(re.search(r'\b'+re.escape(a)+r'\b',n) for n in names(o) for a in aliases)]
    if candidates:matches[term]=candidates
inventory=[{'name':o.name,'mesh':o.data.name,'vertices':len(o.data.vertices)} for o in meshes]
(out/'mesh-inventory.json').write_text(json.dumps(inventory,indent=2))
print('Matched anatomical labels:',list(matches),flush=True)
# Preserve original textures; add modest saturation and contrast through color management.
scene.view_settings.view_transform='Standard'
scene.view_settings.exposure=0.15
# Use only separately named meshes for exaggerated, illustrative vibration.
moving={}
for term in ('Tympanic membrane','Malleus','Incus','Stapes'):
    for o in matches.get(term,[]):
        if o not in moving and not any(parent in moving for parent in [o.parent]):
            moving[o]=(o.matrix_world.copy(),term)
def vibrate(q,shot):
    for o,(matrix,term) in moving.items():
        o.matrix_world=matrix.copy()
        if shot==1:
            phase={'Tympanic membrane':0,'Malleus':.25,'Incus':.5,'Stapes':.75}[term]
            # Small rigid displacement, not a biomechanical simulation.
            amount=size*.003*math.sin(2*math.pi*(q*2-phase))
            o.matrix_world=Matrix.Translation(Vector((amount,0,0))) @ matrix
    bpy.context.view_layer.update()

# Use a short sequence of genuinely different camera views; low sample count limits CPU cost.
# Projection coordinates are saved per frame so overlays follow the named geometry.
shots=[('Auricle','Auditory canal'),('Tympanic membrane','Malleus','Incus','Stapes','Oval window'),('Cochlea','Auditory nerve')]
meta=[]
for i,labels in enumerate(shots):
    objects=[o for term in labels for o in matches.get(term,[])]
    target,extent=bounds(objects) if objects else (center,size)
    extent=max(extent,size*.25)
    frames=[]
    for j in range(12):
        q=j/11
        eased=q*q*(3-2*q)
        angle=(-.65+i*.40)+.14*eased
        direction=Vector((math.sin(angle)*.85,-math.cos(angle),.42))
        cam.location=target+direction.normalized()*size*5
        cam.data.ortho_scale=max(extent*1.85,size*.48)*(1-.055*eased)
        aim(cam,target);vibrate(q,i);bpy.context.view_layer.update()
        coords={}
        for term,_ in terms:
            if term in matches:
                pos,_=bounds(matches[term]);v=world_to_camera_view(scene,cam,pos)
                if v.z>0 and .04<v.x<.96 and .12<v.y<.86:coords[term]=[float(v.x),float(1-v.y)]
        path=out/f'shot{i}-{j:02d}.png'
        scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
        assert path.is_file(),str(path)
        frames.append({'file':path.name,'labels':coords})
    meta.append({'frames':frames,'matched':[x for x in labels if x in matches],'moving_meshes':[term for _,term in moving.values()]})
(out/'shots.json').write_text(json.dumps(meta,indent=2))
