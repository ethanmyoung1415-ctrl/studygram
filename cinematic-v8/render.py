import bpy, math, json, os, re
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
p=Path('cinematic-output').resolve()
timing=json.loads((p/'timing.json').read_text())
shot=int(os.environ.get('SHOT','0'))
def clear():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
clear()
scene=bpy.context.scene
for engine in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','CYCLES'):
    try:scene.render.engine=engine;break
    except (TypeError,ValueError):pass
if scene.render.engine=='CYCLES':
    scene.cycles.samples=24;scene.cycles.use_denoising=True
elif hasattr(scene,'eevee'):
    for prop in ('taa_render_samples','taa_samples'):
        if hasattr(scene.eevee,prop):setattr(scene.eevee,prop,32)
scene.render.threads_mode='FIXED';scene.render.threads=4
scene.render.resolution_x=720;scene.render.resolution_y=1280;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.fps=24
if scene.world is None:scene.world=bpy.data.worlds.new('World')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.045,.055,.075,1);bg.inputs[1].default_value=.32
try:scene.view_settings.view_transform='AgX'
except TypeError:scene.view_settings.view_transform='Standard'
scene.view_settings.exposure=0.0
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def bounds(objects):
    pts=[o.matrix_world @ Vector(v) for o in objects for v in o.bound_box]
    lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
    return (lo+hi)/2,max(hi-lo)
def mat(name,c,rough=.6):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough
    return m
def tissue_detail(m,scale=45,strength=.13):
    if not m.use_nodes:return
    tree=m.node_tree;bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if bs is None or bs.inputs['Normal'].is_linked:return
    noise=tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=2.5
    bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=.003
    tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
def sphere(name,loc,scale,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    return o
def tube(name,points,r,m):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=12;cu.bevel_depth=r;cu.bevel_resolution=4
    sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
    for v,pt in zip(sp.points,points):v.co=(*pt,1)
    ob=bpy.data.objects.new(name,cu);scene.collection.objects.link(ob);ob.data.materials.append(m);return ob
def box(name,loc,scale,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m);return o
def organic_cell(name,loc,height,width,material,inner):
    # Revolved, smooth biological silhouette: flask-shaped inner cells, cylindrical outer cells.
    profile=[(0,.10),(.08,.62),(.22,1),(.43,.88),(.65,.63),(.84,.56),(1,.65)] if inner else [(0,.50),(.08,.87),(.25,.95),(.55,1),(.82,.94),(1,.80)]
    verts=[];faces=[];N=32
    for z,r in profile:
        for k in range(N):
            a=2*math.pi*k/N;verts.append((width*r*math.cos(a),width*.76*r*math.sin(a),height*(z-.5)))
    for j in range(len(profile)-1):
        for k in range(N):
            a=j*N+k;b=j*N+(k+1)%N;faces.append((a,b,b+N,a+N))
    faces.append(tuple(reversed(range(N))));faces.append(tuple((len(profile)-1)*N+k for k in range(N)))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob);ob.location=loc;ob.data.materials.append(material)
    for face in mesh.polygons:face.use_smooth=True
    mod=ob.modifiers.new('Soft biological contour','SUBSURF');mod.levels=1;mod.render_levels=1
    return ob
anchors={};animated=[];waves=[];bundles=[];cells=[];nerves=[]
if shot in (0,2):
    bpy.ops.import_scene.gltf(filepath=str(p/'ear.glb'))
    meshes=[o for o in scene.objects if o.type=='MESH' and len(o.data.vertices)]
    assert meshes
    center,size=bounds(meshes)
    terms={'Auricle':['auricle','pinna'],'Auditory canal':['auditory canal','ear canal','external acoustic meatus'],'Tympanic membrane':['tympanic membrane','eardrum'],'Malleus':['malleus'],'Incus':['incus'],'Stapes':['stapes'],'Cochlea':['cochlea'],'Oval window':['oval window']}
    def norm(s):return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
    for term,aliases in terms.items():
        found=[o for o in meshes if any(re.search(r'\b'+re.escape(a)+r'\b',norm(n)) for a in aliases for n in (o.name,o.data.name))]
        if found:anchors[term]=found
    selected={0:['Auricle'],2:['Tympanic membrane','Malleus','Incus','Stapes','Oval window'],3:['Cochlea','Oval window']}[shot]
    objects=[o for term in selected for o in anchors.get(term,[])]
    target,extent=bounds(objects) if objects else (center,size)
    extent=max(extent,size*.30)
    # Choose a viewing azimuth with most named structures visible before rendering.
    if shot==2:
        seen=set()
        for k,term in enumerate(selected[:-1]):
            for o in anchors.get(term,[]):
                if o not in seen:
                    seen.add(o);animated.append((o,o.matrix_world.copy(),k))
    # Distinguish named structures with restrained teaching tints, retaining texture detail.
    palette={'Auricle':(.58,.32,.26),'Auditory canal':(.48,.28,.23),'Tympanic membrane':(.34,.50,.58),'Malleus':(.79,.70,.52),'Incus':(.69,.60,.45),'Stapes':(.85,.77,.61),'Cochlea':(.48,.35,.49),'Oval window':(.31,.48,.55)}
    for term,objects in anchors.items():
        if term not in palette:continue
        tint=palette[term]
        for obj in objects:
            for slot in obj.material_slots:
                if slot.material is None:continue
                material=slot.material.copy();slot.material=material
                if not material.use_nodes:continue
                shader=next((n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
                if shader is None:continue
                inp=shader.inputs['Base Color']
                if inp.is_linked:
                    tree=material.node_tree;source=inp.links[0].from_socket
                    mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.28;mix.inputs[2].default_value=(*tint,1)
                    tree.links.new(source,mix.inputs[1]);tree.links.new(mix.outputs[0],inp)
                else:
                    old=inp.default_value[:]
                    inp.default_value=tuple(.45*old[i]+.55*tint[i] for i in range(3))+(1,)

elif shot==3:
    # Uncoiled cochlea teaching cutaway: upper and lower perilymph channels, separated by cochlear duct.
    # The apex connects the scala vestibuli and scala tympani; pressure is not a flow of fluid particles.
    bone=mat('Cochlear bony wall',(.62,.48,.34),.72);fluid=mat('Perilymph boundary',(.24,.46,.55),.55);duct=mat('Cochlear duct',(.46,.28,.35),.65);basilar=mat('Basilar membrane',(.64,.39,.23),.55);signal=mat('Pressure wavefront',(.08,.57,.73),.35)
    def channel(u):
        if u<.45:return Vector((-2.5+5*u/.45,0,.66))
        if u<.55:
            a=math.pi*(u-.45)/.10;return Vector((2.5+.66*math.sin(a),0,.66*math.cos(a)))
        return Vector((2.5-5*(u-.55)/.45,0,-.66))
    # Open longitudinal cutaway, with upper and lower boundaries and central duct.
    tube('Bony upper wall',[(-2.65+5.15*j/80,.28,1.18) for j in range(81)],.19,bone)
    tube('Bony lower wall',[(-2.65+5.15*j/80,.28,-1.18) for j in range(81)],.19,bone)
    tube('Bony apex',[(2.5+1.18*math.sin(math.pi*j/60),.28,1.18*math.cos(math.pi*j/60)) for j in range(61)],.19,bone)
    upper=box('Scala vestibuli cut surface',(-.15,.48,.69),(4.7,.12,.84),fluid)
    lower=box('Scala tympani cut surface',(-.15,.48,-.69),(4.7,.12,.84),fluid)
    middle=box('Cochlear duct',(-.15,.13,.04),(4.7,.54,.35),duct)
    floor=box('Basilar membrane',(-.15,-.02,-.18),(4.7,.68,.085),basilar)
    oval=sphere('Oval window',(-2.63,0,.66),(.075,.34,.36),basilar)
    roundw=sphere('Round window',(-2.63,0,-.66),(.075,.32,.34),basilar)
    anchors.update({'Cochlear duct':[middle],'Scala vestibuli':[upper],'Scala tympani':[lower],'Basilar membrane':[floor],'Oval window':[oval],'Round window':[roundw]})
    for k in range(7):
        ob=tube('Pressure front',[(0,.28*math.sin(a),.28*math.cos(a)) for a in [math.pi*j/24 for j in range(25)]],.027,signal);waves.append(ob)
    center=target=Vector((.1,0,0));size=6.5;extent=6.5
elif shot==1:
    # Schematic cutaway of curved external canal. Open front reveals the lumen.
    tissue=mat('Canal wall',(.43,.23,.19));skin=mat('Rim',(.52,.29,.22));mem=mat('Tympanic membrane',(.37,.53,.60))
    cyan=mat('Acoustic wave',(.06,.65,.85),.3)
    def path(u):return Vector((-2.5+5*u,0,.35*math.sin(u*math.pi*2)-.28*u))
    # Half-tube surface following a curved centerline, facing the viewer.
    verts=[];faces=[];N=64;M=24
    for j in range(N+1):
        u=j/N;c=path(u);t=(path(min(1,u+.001))-path(max(0,u-.001))).normalized()
        normal=Vector((-t.z,0,t.x));radius=.56-.12*u
        for k in range(M+1):
            a=math.pi*k/M
            v=c+normal*(radius*math.cos(a))+Vector((0,radius*math.sin(a),0));verts.append(tuple(v))
    for j in range(N):
        for k in range(M):
            a=j*(M+1)+k;faces.append((a,a+1,a+M+2,a+M+1))
    mesh=bpy.data.meshes.new('Curved canal wall');mesh.from_pydata(verts,[],faces);mesh.update()
    wall=bpy.data.objects.new('Auditory canal',mesh);scene.collection.objects.link(wall);wall.data.materials.append(tissue)
    sol=wall.modifiers.new('Wall thickness','SOLIDIFY');sol.thickness=.12
    # Layered schematic tissue surrounding the open canal, not a patient-derived scan.
    bone=mat('Surrounding temporal bone',(.57,.46,.34),.77)
    cartilage=mat('Outer cartilage',(.40,.29,.25),.69)
    for name,material,offset,thickness,lo,hi in [('Cartilage surround',cartilage,.20,.13,0,24),('Temporal bone surround',bone,.28,.21,24,64)]:
        vv=[];ff=[]
        for j in range(lo,hi+1):
            u=j/64;c=path(u);t=(path(min(1,u+.001))-path(max(0,u-.001))).normalized();normal=Vector((-t.z,0,t.x))
            for k in range(25):
                a=math.pi*k/24;radius=.56-.12*u+offset
                vv.append(tuple(c+normal*(radius*math.cos(a))+Vector((0,radius*math.sin(a),0))))
        for j in range(hi-lo):
            for k in range(24):
                a=j*25+k;ff.append((a,a+1,a+26,a+25))
        mm=bpy.data.meshes.new(name);mm.from_pydata(vv,[],ff);mm.update();oo=bpy.data.objects.new(name,mm);scene.collection.objects.link(oo);oo.data.materials.append(material)
        for face in mm.polygons:face.use_smooth=True
        mod=oo.modifiers.new('Tissue thickness','SOLIDIFY');mod.thickness=thickness
    for f in mesh.polygons:f.use_smooth=True
    end=path(1);drum=sphere('Tympanic membrane',end,(.075,.47,.47),mem)
    anchors['Auditory canal']=[wall];anchors['Tympanic membrane']=[drum]
    for k in range(5):
        ob=tube('Acoustic front '+str(k),[(0,.27*math.sin(a),.27*math.cos(a)) for a in [math.pi*j/24 for j in range(25)]],.028,cyan);waves.append(ob)
    center=target=Vector((0,0,0));size=5;extent=5
else:
    # Separate 3D teaching reconstruction, one inner and three outer hair cell rows.
    base=mat('Basilar membrane',(.25,.40,.49));support=mat('Supporting cells',(.40,.25,.22))
    hair=mat('Inner hair cells',(.49,.22,.13));outerhair=mat('Outer hair cells',(.55,.38,.19));cilia=mat('Stereocilia',(.70,.58,.31))
    tectorial=mat('Tectorial membrane',(.38,.58,.61));neural=mat('Nerve fibers',(.65,.51,.21));pulse=mat('Neural activity',(.75,.65,.17))
    floor=box('Basilar membrane',(0,0,-.28),(5.4,2.3,.22),base);anchors['Basilar membrane']=[floor]
    # Cross section of one repeated longitudinal segment, tunnel between rows.
    for row,y in enumerate([-.76,.12,.55,.98]):
        for j,x in enumerate([-1.8,-.6,.6,1.8]):
            ht=.62 if row==0 else .76
            o=organic_cell('Inner hair cell' if row==0 else 'Outer hair cell',(x,y,.34),ht,.22 if row==0 else .15,hair if row==0 else outerhair,row==0);cells.append((o,o.location.copy()))
            s=sphere('Supporting cell',(x,y,-.015),(.22,.15,.24),support);cells.append((s,s.location.copy()))
            for tier in range(3):
                for k in range(5):
                    bx=x+(k-2)*.045;by=y+(tier-1)*.052;z=.34+ht/2;length=.10+.055*tier
                    ob=tube('Stereocilium',[(0,0,0),(.008,0,length*.6),(.018,0,length)],.013,cilia);ob.location=(bx,by,z);bundles.append((ob,ob.location.copy(),x))
            if row==0:
                n=tube('Afferent fiber',[(x,y,.03),(x,y-.27,-.34),(x,y-.65,-.61),(x+.35,y-.85,-.76)],.033,neural);nerves.append(n)
    # Tectorial membrane over the outer bundles, inner bundles are not embedded.
    tec=sphere('Tectorial membrane',(0,.56,1.04),(2.45,.575,.10),tectorial)
    bevel=tec.modifiers.new('Soft edges','BEVEL');bevel.width=.08;bevel.segments=3
    anchors['Stereocilia']=[bundles[10][0]];anchors['Auditory nerve']=nerves
    for j,x in enumerate([-1.8,-.6,.6,1.8]):
        ob=sphere('Signal',(x,-.76,.03),(.065,.065,.065),pulse);waves.append(ob)
    center=target=Vector((0,0,.15));size=5.4;extent=5.4
# Surface variation only on actual tissue materials, never on waves.
for material in bpy.data.materials:
    name=material.name.lower()
    if any(x in name for x in ('wave','signal','neural activity','stereocilia')):continue
    tissue_detail(material,55 if shot in (0,2,3) else 32,.10)
if shot==4:
    anchors['Inner hair cells']=[o for o,_ in cells if o.name.startswith('Inner hair cell')]
    anchors['Outer hair cells']=[o for o,_ in cells if o.name.startswith('Outer hair cell')]
    anchors['Tectorial membrane']=[tec]
    anchors['Organ of Corti']=[floor]
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.clip_start=size*.001;cam.data.clip_end=size*100;scene.camera=cam
for direction,power in [((3,-4,5),105),((-4,-1,2),32),((1,4,3),75)]:
    bpy.ops.object.light_add(type='AREA',location=center+Vector(direction)*size);l=bpy.context.object;l.data.energy=power*size**2*9;l.data.size=size*1.8;aim(l,center)
count=timing[shot]['frames'];meta=[];folder=p/f'shot{shot}';folder.mkdir(exist_ok=True)
preflight=os.environ.get('PREFLIGHT')=='1'
calibrated=False
report={}
part=int(os.environ.get('PART','0'));parts=int(os.environ.get('PARTS','1'))
start=count*part//parts;end=count*(part+1)//parts
assert 0<=part<parts and end>start
# Every worker meters the same initial frame, ensuring consistent exposure.
indices=[count//2] if preflight else ([0] if start>0 else [])+list(range(start,end))
for f in indices:
    q=f/max(1,count-1);e=q*q*(3-2*q);t=f/24
    if shot in (0,2):
        angle={0:-.65,2:-.25,3:.15}[shot]+.18*e
        direction=Vector((math.sin(angle)*.85,-math.cos(angle),.42))
        cam.data.ortho_scale=max(extent*1.95,size*.55)*(1-.075*e)
        for o,m,k in animated:
            amount=size*.002*math.sin(2*math.pi*(t*1.2-k*.10))
            o.matrix_world=Matrix.Translation(Vector((amount,0,0)))@m
    elif shot==3:
        direction=Vector((.04+.07*e,-1,.12));cam.data.ortho_scale=11.9*(1-.04*e)
        for k,o in enumerate(waves):
            u=(t*.25+k/7)%1;o.location=channel(u)
            tangent=channel(min(1,u+.001))-channel(max(0,u-.001))
            o.rotation_euler.y=-math.atan2(tangent.z,tangent.x)
        floor.location.z=-.18+.035*math.sin(t*2*math.pi)
        oval.scale.x=.075*(1+.15*math.sin(t*2*math.pi))
        roundw.scale.x=.075*(1-.15*math.sin(t*2*math.pi))
    elif shot==1:
        direction=Vector((.05+.09*e,-1,.12));cam.data.ortho_scale=8.9*(1-.05*e)
        for k,o in enumerate(waves):
            u=(t*.36+k/5)%1;o.location=path(u);o.rotation_euler.y=-math.atan2((path(min(1,u+.002))-path(max(0,u-.002))).z, .02)
    else:
        direction=Vector((.30-.20*e,-1,.48));cam.data.ortho_scale=8.8*(1-.09*e)
        phase=2*math.pi*t*1.1
        delta=.075*math.sin(phase)
        floor.location.z=-.28+delta
        for o,loc in cells:o.location=loc+Vector((0,0,delta))
        for o,loc,x in bundles:
            o.location=loc+Vector((0,0,delta));o.rotation_euler.y=.24*math.sin(phase-.35)
        for j,o in enumerate(waves):
            u=(t*.75+j*.23)%1;x=[-1.8,-.6,.6,1.8][j]
            o.location=(x+.35*u,-.76-.85*u,.03-.79*u)
    cam.location=target+direction.normalized()*size*5;aim(cam,target);bpy.context.view_layer.update()
    if not calibrated:
        # Meter foreground only using transparent background, at a reduced resolution.
        scene.render.film_transparent=True
        scene.render.resolution_percentage=40
        scene.render.image_settings.color_mode='RGBA'
        meter=folder/'meter.png'
        import numpy as np
        for attempt in range(4):
            scene.render.filepath=str(meter);bpy.ops.render.render(write_still=True)
            image=bpy.data.images.load(str(meter),check_existing=False)
            pixels=np.array(image.pixels[:],dtype=np.float32).reshape(-1,4)
            fg=pixels[pixels[:,3]>.95,:3]
            bpy.data.images.remove(image)
            if len(fg)<100:raise RuntimeError('Camera foreground missing')
            lum=fg@np.array([.2126,.7152,.0722])
            median=float(np.median(lum));high=float(np.percentile(lum,98))
            report={'median_linear':median,'p98_linear':high,'exposure':scene.view_settings.exposure,'attempt':attempt+1}
            print('Exposure calibration',report,flush=True)
            if .20<=median<=.42 and high<.85:break
            if attempt==3:break
            adjust=math.log2(.30/max(median,.015))
            if high>.85:adjust=min(adjust,-.35)
            scene.view_settings.exposure+=max(-1.5,min(1.5,adjust))
        scene.render.film_transparent=False
        scene.render.resolution_percentage=100
        scene.render.image_settings.color_mode='RGB'
        (folder/'lighting.json').write_text(json.dumps(report,indent=2))
        calibrated=True
    if not preflight and f<start:continue
    coords={}
    for term,objects in anchors.items():
        pos,_=bounds(objects)
        v=world_to_camera_view(scene,cam,pos)
        # Reject anchors hidden behind other geometry; a missing arrow is better than a false one.
        ray=pos-cam.location
        origin=pos-cam.rotation_euler.to_matrix()@Vector((0,0,-1))*size*5
        direction=(pos-origin).normalized()
        hit,location,normal,index,obj,matrix=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,direction,distance=size*6)
        if hit and obj.original not in objects:continue
        if v.z>0 and .035<v.x<.965 and .12<v.y<.8:coords[term]=[float(v.x),float(1-v.y)]
    file=folder/('preflight.png' if preflight else f'{f:05d}.png');scene.render.filepath=str(file);bpy.ops.render.render(write_still=True)
    assert file.is_file();meta.append(coords)
    if f%24==0:print(f'Shot {shot}: {f}/{count}',flush=True)
if not preflight:
    assert len(meta)==end-start
    (folder/'anchors.json').write_text(json.dumps(meta))
    (folder/'range.json').write_text(json.dumps({'start':start,'end':end,'count':count}))
