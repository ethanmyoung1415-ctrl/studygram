import bpy, math, json, os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path('production-output')/os.environ['LESSON']; lesson=os.environ['LESSON']; timing=json.loads((p/'timing.json').read_text())
segment=int(os.environ['SEGMENT']); seg=timing['segments'][segment]
start=round(seg['start']*24);end=timing['frames'] if segment==len(timing['segments'])-1 else round(seg['end']*24)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
for engine in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','CYCLES'):
    try:scene.render.engine=engine;break
    except (TypeError,ValueError):pass
if scene.render.engine=='CYCLES':
    scene.cycles.samples=24;scene.cycles.use_denoising=True
elif hasattr(scene,'eevee'):
    for prop in ('taa_render_samples','taa_samples'):
        if hasattr(scene.eevee,prop):setattr(scene.eevee,prop,32)
scene.render.resolution_x=720;scene.render.resolution_y=1280;scene.render.resolution_percentage=100;scene.render.fps=24
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.045,.065,.085,1);bg.inputs[1].default_value=.35
scene.view_settings.view_transform='AgX'
def mat(name,c,emission=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.58
    if emission:
        bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=emission
    return m
cell=mat('Cell membrane',(.48,.24,.18));myelin=mat('Myelin',(.65,.53,.29));nucleus=mat('Nucleus',(.28,.18,.45));signal=mat('Electrical signal',(.05,.65,.86),.7);sodium=mat('Sodium',(.17,.55,.75),.2);potassium=mat('Potassium',(.70,.33,.10),.2);receptor=mat('Receptor',(.24,.53,.36));vesicle=mat('Vesicles',(.68,.47,.22));transmitter=mat('Neurotransmitter',(.60,.20,.48),.25)
anchors={}; motions=[]
def sphere(name,loc,scale,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    return o
def tube(name,points,r,m):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4
    sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
    for v,pt in zip(sp.points,points):v.co=(*pt,1)
    ob=bpy.data.objects.new(name,cu);scene.collection.objects.link(ob);ob.data.materials.append(m);return ob
def slab(name,loc,scale,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m);return o
def neuron():
    soma=sphere('Soma',(0,0,2.5),(.64,.40,.68),cell);nu=sphere('Nucleus',(0,-.32,2.55),(.28,.13,.30),nucleus);anchors.update({'Cell body':soma,'Nucleus':nu})
    for k in range(6):
        a=math.pi*k/5;end=(1.6*math.cos(a),.12*math.sin(k),3.0+1.2*math.sin(a))
        branch=tube('Dendrite',[(0,0,2.75),(end[0]*.5,0,2.95+(end[2]-2.95)*.4),end],.085,cell)
        for sign in (-1,1):tube('Dendrite branch',[end,(end[0]+sign*.26,.04,end[2]+.35)],.045,cell)
        if k==2:anchors['Dendrites']=end
    ax=tube('Axon',[(0,0,1.95),(0,0,-2.5)],.09,cell);anchors['Axon']=(0,0,.35)
    for j in range(5):
        z=1.4-j*.78;o=sphere('Myelin sheath',(0,0,z),(.24,.23,.34),myelin)
        if j==1:anchors['Myelin']=o;anchors['Nodes of Ranvier']=(0,0,z-.39)
    for k in (-1,0,1):
        e=(k*.75,0,-3.0);tube('Axon terminal',[(0,0,-2.35),e],.065,cell);o=sphere('Terminal bouton',e,(.15,.13,.17),cell)
        if k==1:anchors['Axon terminals']=o
    dot=sphere('Impulse',(0,-.15,1.8),(.11,.11,.11),signal);motions.append(lambda t,q: setattr(dot,'location',(0,-.15,1.8-4.2*((t*.65)%1))))
def membrane():
    for i in range(-10,11):
        x=i*.18
        if min(abs(x+.8),abs(x-.8))<.23:continue
        for y in (-.18,.08,.34):
            for sign in (-1,1):
                sphere('Phospholipid head',(x,y,sign*.22),(.085,.085,.085),cell)
                for dx in (-.035,.035):
                    tube('Lipid tail',[(x,y,sign*.15),(x+dx,y,sign*.025)],.018,myelin)
    anchors['Cell membrane']=(1.5,0,0)
    for x,m,name in [(-.8,sodium,'Voltage-gated sodium channel'),(.8,potassium,'Voltage-gated potassium channel')]:
        for sign in (-1,1):
            sphere(name,(x+sign*.14,0,0),(.11,.20,.43),m)
        gate=sphere('Channel gate',(x,-.04,0),(.14,.16,.055),m)
        def gating(t,q,gate=gate,x=x):
            opened=segment==1 and ((x<0 and q<.56) or (x>0 and q>=.56))
            gate.scale.x=.025 if opened else .14
            gate.location.x=x+(.15 if opened else 0)
        motions.append(gating)
        anchors[name]=(x,0,.34 if x<0 else -.34)
    for k in range(7):
        a=sphere('Sodium ion',(-.8,0,1.8),(.085,.085,.085),sodium);b=sphere('Potassium ion',(.8,0,-1.8),(.085,.085,.085),potassium)
        def update(t,q,a=a,b=b,k=k):
            u=(t*.8+k/7)%1
            a.location=(-.8,-.12,1.6-3.2*u if segment==1 and q<.56 else 1.1+.25*math.sin(k))
            b.location=(.8,-.12,-1.6+3.2*u if segment==1 and q>=.56 else -1.1+.25*math.cos(k))
        motions.append(update)
    anchors['Sodium ions']=(-.8,0,1.3);anchors['Potassium ions']=(.8,0,-1.3)
def synapse():
    pre=sphere('Presynaptic terminal',(0,0,1.35),(1.25,.55,1.05),cell);post=sphere('Postsynaptic cell',(0,0,-1.55),(1.4,.55,.75),cell)
    anchors['Presynaptic terminal']=pre;anchors['Postsynaptic cell']=post;anchors['Synaptic cleft']=(0,0,-.05)
    for k in range(5):
        x=(k-2)*.40;z=.70+.13*(k%2);v=sphere('Synaptic vesicle',(x,-.39,z),(.15,.11,.15),vesicle)
        if k==2:anchors['Vesicles']=v
        def dock(t,q,v=v,z=z,k=k):
            if segment!=0:return
            u=max(0,min(1,(q-.18-k*.035)/.32))
            v.location.z=z+(.32-z)*u
            v.scale.z=.15*(1-.85*max(0,min(1,(q-.55)/.2)))
        motions.append(dock)
        r=tube('Receptor',[(x-.12,-.2,-.77),(x-.12,-.2,-.55),(x+.12,-.2,-.55),(x+.12,-.2,-.77)],.055,receptor)
        if k==3:anchors['Receptors']=r
    for k in range(12):
        x=(k%5-2)*.40;o=sphere('Neurotransmitter',(x,-.45,.35),(.067,.067,.067),transmitter)
        def release(t,q,o=o,x=x,k=k):
            u=max(0,min(1,(q-.48-k*.012)/.36)) if segment==0 else min(1,q*1.8)
            o.location=(x+.07*math.sin(k+t)*(1-u),-.46,.48-.99*u)
            o.hide_render=segment==0 and q<.48+k*.012
        motions.append(release)
    anchors['Neurotransmitters']=(0,-.45,-.12)
    for k in range(4):
        o=sphere('Calcium ion',(-1.42,-.15,.5+k*.12),(.075,.075,.075),sodium)
        motions.append(lambda t,q,o=o,k=k:setattr(o,'location',(-1.55+.8*((t*.65+k*.25)%1),-.15,.6+k*.13)))
    anchors['Calcium entry']=(-1.1,-.15,.75)
def nervous_system():
    # Schematic posterior view: central axis and paired peripheral branches.
    brain=sphere('Cerebrum left',(-.32,0,3.0),(.43,.35,.58),cell)
    sphere('Cerebrum right',(.32,0,3.0),(.43,.35,.58),cell)
    sphere('Cerebellum',(0,.16,2.56),(.48,.32,.24),cell)
    tube('Spinal cord',[(0,0,2.65),(0,0,1.5),(0,0,.2),(0,0,-1.65)],.12,myelin)
    anchors['Brain']=brain;anchors['Spinal cord']=(0,0,.7)
    for side in (-1,1):
        for j in range(7):
            z=1.9-j*.49
            reach=1.35 if j<4 else .95
            pts=[(0,0,z),(side*.45,0,z-.12),(side*reach,0,z-.42)]
            tube('Peripheral nerve',pts,.047,receptor)
            if side==1 and j==2:anchors['Peripheral nerves']=pts[-1]
            if j==2:
                dot=sphere('Signal',(0,-.08,z),(.095,.095,.095),signal)
                def travel(t,q,dot=dot,side=side,z=z,reach=reach):
                    u=(t*.75)%1
                    if segment==1 and side<0:u=1-u
                    dot.location=(side*reach*u,-.08,z-.42*u)
                    dot.hide_render=segment!=1
                motions.append(travel)
    if segment>=2:
        # Distinct schematic targets, not a claim about exact nerve routes.
        muscle=sphere('Skeletal muscle',(1.45,0,-1.95),(.28,.22,.55),cell)
        heart=sphere('Cardiac target',(-1.25,0,1.0),(.28,.23,.32),transmitter)
        gland=sphere('Gland target',(-1.15,0,-1.5),(.24,.22,.24),vesicle)
        anchors.update({'Skeletal muscle':muscle,'Cardiac muscle':heart,'Gland':gland})
        for target_obj in (muscle,heart,gland):
            x,y,z=target_obj.location
            tube('Motor pathway',[(0,0,z+.4),(x*.55,0,z+.2),(x,0,z)],.05,receptor)
            dot=sphere('Motor signal',(0,-.1,z+.4),(.08,.08,.08),signal)
            def motor(t,q,dot=dot,x=x,z=z):
                u=(t*.65)%1
                dot.location=(x*u,-.1,z+.4*(1-u))
            motions.append(motor)
        if segment>=3:
            def autonomic(t,q):
                # Heart-rate contrast is illustrative, not a measured rate.
                rate=2.1 if q<.5 else .9
                s=1+.10*math.sin(2*math.pi*rate*t)
                heart.scale=(.28*s,.23*s,.32*s)
            motions.append(autonomic)
def glia():
    # Comparative schematic; each narration segment isolates its relevant structures.
    if segment==0:
        for x in (-1.05,1.05):
            tube('Axon',[(x,0,-2.4),(x,0,2.4)],.10,cell)
        ol=sphere('Oligodendrocyte',(-.25,-.1,.2),(.30,.25,.35),nucleus)
        anchors['Oligodendrocyte']=ol
        for z in (-1.4,0,1.4):
            tube('Oligodendrocyte process',[(-.25,-.1,.2),(-.6,0,z),(-1.05,0,z)],.045,nucleus)
            sphere('CNS myelin',(-1.05,0,z),(.24,.24,.56),myelin)
            sw=sphere('Schwann cell sheath',(1.05,0,z),(.25,.25,.56),myelin)
            sphere('Schwann nucleus',(1.26,-.12,z),(.10,.09,.20),nucleus)
        anchors['Schwann cell']=sw
        for x in (-1.05,1.05):
            dot=sphere('Signal',(x,-.28,-2.3),(.09,.09,.09),signal)
            motions.append(lambda t,q,dot=dot,x=x:setattr(dot,'location',(x,-.28,-2.3+4.6*((t*.6)%1))))
    elif segment==1:
        vessel=tube('Capillary',[(-1.45,0,-2.2),(-1.45,0,2.2)],.24,cell)
        anchors['Capillary']=(-1.45,0,1.3)
        astro=sphere('Astrocyte',(-.35,0,.8),(.28,.24,.30),receptor)
        anchors['Astrocyte']=astro
        for z in (-.3,.5,1.3,2.0):
            tube('Astrocyte process',[(-.35,0,.8),(-.85,0,z),(-1.19,0,z)],.065,receptor)
            sphere('Endfoot',(-1.19,0,z),(.10,.25,.19),receptor)
        micro=sphere('Microglia',(.75,0,-.7),(.22,.18,.34),nucleus)
        anchors['Microglia']=micro
        for k in range(7):
            a=k*2*math.pi/7
            tube('Microglial process',[(.75,0,-.7),(.75+.45*math.cos(a),0,-.7+.45*math.sin(a)),(.75+.72*math.cos(a+.15),0,-.7+.72*math.sin(a+.15))],.035,nucleus)
        for k in range(4):
            debris=sphere('Debris',(1.5,-.1,-1.6+k*.22),(.07,.07,.07),vesicle)
            def engulf(t,q,debris=debris,k=k):
                u=min(1,max(0,(q-k*.12)*2))
                debris.location=(1.5-.75*u,-.1,-1.6+k*.22+(.9-k*.22)*u)
                debris.hide_render=u>=1
            motions.append(engulf)
    elif segment==2:
        for k in range(9):
            x=(k-4)*.36
            ep=sphere('Ependymal cell',(x,0,-.65),(.19,.30,.43),cell)
            sphere('Nucleus',(x,-.23,-.75),(.10,.08,.14),nucleus)
            for j in (-1,0,1):
                c=tube('Cilium',[(0,0,0),(0,0,.25),(.06,0,.45)],.018,receptor)
                c.location=(x+j*.09,0,-.25)
                motions.append(lambda t,q,c=c,k=k:setattr(c.rotation_euler,'y',.35*math.sin(t*7+k*.4)))
        anchors['Ependymal cells']=ep;anchors['Cerebrospinal fluid']=(0,0,1)
        for k in range(8):
            dot=sphere('CSF flow tracer',(0,-.12,.7),(.055,.055,.055),signal)
            motions.append(lambda t,q,dot=dot,k=k:setattr(dot,'location',(-1.5+3*((t*.35+k/8)%1),-.12,.65+.25*(k%2))))
    else:
        for k in range(7):
            x=-1.5+k*.22
            tube('Myelinated fiber',[(x,0,-1.9),(x,0,1.9)],.085,myelin)
        anchors['White matter']=(-.9,0,1.5)
        for k in range(5):
            x=.55+.65*(k%2);z=1.5-k*.75
            s=sphere('Gray matter soma',(x,0,z),(.24,.18,.26),cell)
            for j in range(3):
                a=j*2*math.pi/3
                tube('Dendrite',[(x,0,z),(x+.32*math.cos(a),0,z+.32*math.sin(a))],.035,cell)
        anchors['Gray matter']=s
def drugs_disorders():
    # Schematic comparisons, not molecular-scale models.
    if segment==0:
        for z in (1.2,-1.2):
            slab('Membrane',(0,0,z),(3,.45,.18),cell)
        for x in (-1,0,1):
            tube('Transporter',[(x-.13,0,1.05),(x-.13,0,.78),(x+.13,0,.78),(x+.13,0,1.05)],.06,receptor)
        anchors['Reuptake transporters']=(0,0,.8)
        for k in range(12):
            x=(k%6-2.5)*.48
            dot=sphere('Monoamine',(x,-.22,0),(.075,.075,.075),transmitter)
            def move(t,q,dot=dot,x=x,k=k):
                u=(t*.45+k/12)%1
                # Reuptake comparison: particles remain in cleft when blocked.
                z=-.65+1.5*u if q<.2 else -.65+1.25*(.5+.5*math.sin(t*2+k))
                dot.location=(x,-.22,z)
            motions.append(move)
        blocker=sphere('Reuptake inhibitor',(0,-.22,.78),(.18,.12,.13),vesicle)
        anchors['Reuptake inhibitor']=blocker
        motions.append(lambda t,q:setattr(blocker,'hide_render',q<.2 or q>.45))
        anchors['Monoamine signaling']=(.9,-.22,0)
        # Opioid receptor is distinct from the transporter.
        op=tube('Opioid receptor',[(.8,0,-1.2),(.8,0,-.85),(1.1,0,-.85),(1.1,0,-1.2)],.07,receptor)
        ligand=sphere('Opioid agonist',(.95,-.12,-.3),(.11,.11,.11),sodium)
        def bind(t,q):
            ligand.hide_render=q<.75
            ligand.location.z=-.3-.52*min(1,max(0,(q-.75)*8))
        motions.append(bind);anchors['Opioid receptor']=op
    else:
        # Three separate disease mechanisms, stacked for portrait framing.
        soma=sphere('Motor neuron',(-1,0,2.1),(.28,.22,.32),cell)
        tube('Motor axon',[(-1,0,1.9),(-.5,0,1.6),(.8,0,1.6)],.07,myelin)
        anchors['Motor neuron']=soma
        for k in range(5):
            frag=sphere('Degenerating axon fragment',(.1+k*.22,0,1.6),(.09,.09,.09),cell)
            motions.append(lambda t,q,frag=frag,k=k:setattr(frag,'hide_render',q> .12+k*.05))
        slab('Muscle membrane',(0,0,-.15),(2.8,.45,.18),cell)
        for k in range(5):
            x=(k-2)*.5
            tube('Acetylcholine receptor',[(x-.1,0,-.1),(x-.1,0,.17),(x+.1,0,.17),(x+.1,0,-.1)],.045,receptor)
            if k%2==0:
                antibody=tube('Antibody',[(x-.12,-.12,.52),(x,-.12,.37),(x+.12,-.12,.52)],.045,nucleus)
                antibody.location.z=.2
                motions.append(lambda t,q,antibody=antibody:setattr(antibody.location,'z',.2-.2*min(1,q*3)))
        anchors['Acetylcholine receptors']=(0,0,.15)
        anchors['Antibodies']=(1,-.12,.45)
        for k in range(5):
            x=(k-2)*.52
            n=sphere('Neuronal network',(x,0,-1.85),(.16,.13,.18),cell)
            if k<4:tube('Network connection',[(x,0,-1.85),(x+.52,0,-1.85)],.04,myelin)
            pulse=sphere('Synchronous activity',(x,-.17,-1.85),(.09,.09,.09),signal)
            motions.append(lambda t,q,pulse=pulse:setattr(pulse,'hide_render',q<.55 or math.sin(t*12)<0))
        anchors['Abnormal synchronous activity']=(0,0,-1.85)
def spinal_meninges():
    if segment<2:
        pts=[(0,0,3),(0,0,2),(0,0,1),(0,0,0),(0,0,-1),(0,0,-2.3)]
        tube('Spinal cord',pts,.23,myelin)
        for z in (1.8,-1.25):
            o=sphere('Cord enlargement',(0,0,z),(.34,.29,.58),myelin)
            anchors['Cervical enlargement' if z>0 else 'Lumbar enlargement']=o
        for j in range(9):
            z=2.4-j*.53
            for side in (-1,1):
                tube('Spinal nerve',[(0,0,z),(side*.45,0,z-.1),(side*1.35,0,z-.38)],.055,receptor)
        if segment==1:
            for x,sign,m in [(-.13,1,signal),(.13,-1,potassium)]:
                dot=sphere('Tract signal',(x,-.25,0),(.085,.085,.085),m)
                motions.append(lambda t,q,dot=dot,x=x,sign=sign:setattr(dot,'location',(x,-.25,sign*(-2.1+4.8*((t*.55)%1)))))
            anchors['Ascending sensory tract']=(-.13,-.25,1.1)
            anchors['Descending motor tract']=(.13,-.25,-.8)
    else:
        # Open sector cross-section exposes nested layers; CSF occupies the subarachnoid space.
        dura=mat('Dura mater',(.63,.46,.32))
        arach=mat('Arachnoid mater',(.45,.58,.64))
        pia=mat('Pia mater',(.64,.24,.28))
        def ring(name,r,z,m,thickness):
            pts=[(r*math.cos(a),r*math.sin(a),z) for a in [math.radians(35+i*290/64) for i in range(65)]]
            return tube(name,pts,thickness,m)
        for z in (-.9,-.6,-.3,0,.3,.6,.9):
            ring('Dura mater',1.45,z,dura,.12)
            ring('Arachnoid mater',1.17,z,arach,.045)
            ring('Pia mater',.68,z,pia,.045)
        sphere('Spinal cord',(0,0,0),(.63,.63,1.03),myelin)
        for k in range(12):
            a=math.radians(45+k*24)
            dot=sphere('CSF tracer',(.91*math.cos(a),.91*math.sin(a),0),(.045,.045,.045),signal)
            motions.append(lambda t,q,dot=dot,a=a,k=k:setattr(dot,'location',(.91*math.cos(a),.91*math.sin(a),-.9+1.8*((t*.35+k/12)%1))))
        anchors.update({'Dura mater':(-1.45,0,.6),'Arachnoid mater':(-1.17,0,0),'Pia mater':(-.68,0,-.6),'Subarachnoid space':(.91,0,.3),'Spinal cord':(0,0,1.03)})
def brain_lobes():
    # Lateral schematic, anterior left, posterior right; medial cutaway in final segment.
    frontal=mat('Frontal lobe',(.58,.31,.22))
    parietal=mat('Parietal lobe',(.27,.48,.62))
    temporal=mat('Temporal lobe',(.58,.43,.19))
    occipital=mat('Occipital lobe',(.37,.27,.56))
    cerebellar=mat('Cerebellum',(.47,.29,.23))
    if segment<2:
        regions=[('Frontal lobe',(-.82,0,.55),(.95,.67,1.02),frontal),
                 ('Parietal lobe',(.45,0,.83),(.83,.68,.78),parietal),
                 ('Temporal lobe',(-.15,0,-.48),(1.12,.65,.57),temporal),
                 ('Occipital lobe',(1.22,0,.24),(.52,.59,.76),occipital)]
        for name,loc,sz,m in regions:
            o=sphere(name,loc,sz,m);anchors[name]=o
            for j in range(4):
                x,y,z=loc
                dz=(j-1.5)*sz[2]*.34
                pts=[(x+sz[0]*u,y-.79*sz[1]*math.sqrt(max(.08,1-u*u-(dz/sz[2])**2)),z+dz+.055*math.sin(u*9+j)) for u in [-.75+i*1.5/24 for i in range(25)]]
                tube('Gyrus ridge',pts,.055,m)
            if segment==0:
                dot=sphere('Functional highlight',(loc[0],-.8,loc[2]),(.09,.09,.09),signal)
                idx=len(anchors)-1
                motions.append(lambda t,q,dot=dot,idx=idx:setattr(dot,'hide_render',min(3,int(q*4))!=idx))
        cb=sphere('Cerebellum',(1.05,.05,-1.02),(.62,.48,.42),cerebellar)
        anchors['Cerebellum']=cb
        if segment==1:
            anchors['Gyri']=(-.9,-.55,.8);anchors['Sulci']=(-.9,-.55,.63)
            anchors['Lateral fissure']=(0,-.65,-.02)
            anchors['Transverse fissure']=(1.05,-.2,-.55)
            # Separate superior-view inset makes the midline explicit.
            for side in (-1,1):
                sphere('Hemisphere superior inset',(side*.46,0,2.55),(.42,.35,.63),cell)
            anchors['Longitudinal fissure']=(0,0,2.55)
    else:
        for side in (-1,1):
            sphere('Cerebral hemisphere',(side*.85,.12,.65),(.78,.55,1.15),cell)
        pts=[(-.83+1.66*i/40,-.48,.15+.62*math.sin(math.pi*i/40)) for i in range(41)]
        tube('Corpus callosum schematic bridge',pts,.14,myelin)
        anchors['Corpus callosum']=(0,-.48,.77)
        for k in range(3):
            dot=sphere('Interhemispheric signal',(0,-.65,0),(.075,.075,.075),signal)
            def cross(t,q,dot=dot,k=k):
                u=(t*.45+k/3)%1
                dot.location=(-.83+1.66*u,-.65,.15+.62*math.sin(math.pi*u))
            motions.append(cross)
        cb=sphere('Cerebellum',(0,.02,-1.15),(.65,.5,.46),cerebellar)
        anchors['Cerebellum']=cb
        for j in range(5):
            z=-1.42+j*.13
            tube('Cerebellar folium',[(-.48+i*.96/20,-.39,z+.035*math.cos(i*.5)) for i in range(21)],.035,cerebellar)
        for k in range(2):
            dot=sphere('Coordination signal',(0,-.55,-.7),(.075,.075,.075),signal)
            motions.append(lambda t,q,dot=dot,k=k:setattr(dot,'location',((2*k-1)*.55*(1-(t*.5%1)),-.55,.05-1.15*(t*.5%1))))
def brainstem_diencephalon():
    # Medial schematic: anterior left, posterior right, superior up.
    mid=mat('Midbrain',(.45,.35,.58))
    pon=mat('Pons',(.58,.37,.22))
    med=mat('Medulla',(.35,.48,.58))
    th=mat('Thalamus',(.56,.43,.24))
    hy=mat('Hypothalamus',(.48,.24,.35))
    stem=[('Midbrain',(.28,0,.55),(.43,.38,.55),mid),
          ('Pons',(.05,0,-.25),(.64,.46,.53),pon),
          ('Medulla',(.31,0,-1.05),(.34,.32,.62),med)]
    for name,loc,sz,m in stem:
        o=sphere(name,loc,sz,m);anchors[name]=o
    tube('Spinal cord',[(.31,0,-1.45),(.31,0,-2.4)],.21,myelin)
    if segment==0:
        for k in range(4):
            dot=sphere('Brainstem relay signal',(.28,-.48,-2),(.075,.075,.075),signal)
            motions.append(lambda t,q,dot=dot,k=k:setattr(dot,'location',(.28,-.48,-2+3.0*((t*.45+k/4)%1))))
        for k in range(3):
            z=-1.05+k*.35
            tube('Autonomic output schematic',[(.3,0,z),(.8,0,z),(1.35,0,z-.25)],.045,receptor)
            dot=sphere('Autonomic signal',(.3,-.12,z),(.065,.065,.065),signal)
            motions.append(lambda t,q,dot=dot,z=z,k=k:setattr(dot,'location',(.3+1.05*((t*.55+k/3)%1),-.12,z-.25*((t*.55+k/3)%1))))
    else:
        a=sphere('Thalamus',(.02,0,1.42),(.75,.48,.49),th)
        b=sphere('Hypothalamus',(-.48,0,.81),(.38,.35,.31),hy)
        anchors.update({'Thalamus':a,'Hypothalamus':b})
        pit=sphere('Pituitary gland',(-.85,0,.02),(.27,.25,.22),transmitter)
        tube('Pituitary stalk',[(-.48,0,.62),(-.73,0,.27),(-.85,0,.18)],.075,hy)
        anchors['Pituitary gland']=pit
        if segment==1:
            for k in range(3):
                pts=[(1.35,0,-.4+k*.25),(.95,0,.8),(.02,0,1.42),(-.9,0,2.35)]
                tube('Sensory relay schematic',pts,.035,receptor)
                dot=sphere('Relay signal',pts[0],(.07,.07,.07),signal)
                def relay(t,q,dot=dot,pts=pts,k=k):
                    u=((t*.4+k/3)%1)*3;i=min(2,int(u));v=u-i
                    dot.location=tuple(pts[i][j]*(1-v)+pts[i+1][j]*v-(.52 if j==1 else 0) for j in range(3))
                motions.append(relay)
            dot=sphere('Endocrine control signal',(-.48,-.4,.62),(.07,.07,.07),signal)
            motions.append(lambda t,q:setattr(dot,'location',(-.48-.37*((t*.6)%1),-.4,.62-.6*((t*.6)%1))))
        else:
            # Separate anterior-view inset: nasal retinal fibers cross, temporal fibers stay ipsilateral.
            for side in (-1,1):
                x=side*1.05
                sphere('Eye inset',(x,0,2.85),(.24,.22,.24),cell)
                for cross in (False,True):
                    end=-side*.9 if cross else side*.9
                    pts=[(x,0,2.6),(side*.28 if cross else side*.65,0,2.15),(0 if cross else side*.65,0,1.95),(end,0,1.55)]
                    tube('Crossing nasal fibers' if cross else 'Uncrossed temporal fibers',pts,.045,signal if cross else myelin)
                    dot=sphere('Visual signal',pts[0],(.065,.065,.065),signal)
                    def optic(t,q,dot=dot,pts=pts):
                        u=(t*.45%1)*3;i=min(2,int(u));v=u-i
                        dot.location=tuple(pts[i][j]*(1-v)+pts[i+1][j]*v-(.1 if j==1 else 0) for j in range(3))
                    motions.append(optic)
            anchors['Optic chiasm']=(0,0,1.95)
def sensory_receptors():
    # Schematic receptor cutaways, with stimulus-dependent motion.
    def pulse(x,z,offset=0):
        d=sphere('Afferent signal',(x,-.28,z),(.065,.065,.065),signal)
        motions.append(lambda t,q,d=d,x=x,z=z,offset=offset:setattr(d,'location',(x,-.28,z-.75*((t*.8+offset)%1))))
    if segment==0:
        slab('Skin',(0,0,1.5),(3,.45,.24),cell)
        for x in (-1,0,1):
            tube('Sensory ending',[(x,0,1.35),(x,0,.7),(x,0,.1)],.055,receptor)
            pulse(x,.7)
        anchors['Somatic receptors']=(0,0,1.35)
        sphere('Eye schematic',(-.85,0,-1.1),(.48,.4,.48),myelin)
        sphere('Pupil',(-.85,-.39,-1.1),(.16,.07,.16),nucleus)
        for j in range(3):
            tube('Cochlear spiral',[(.8+(.12+.005*i)*math.cos(i*.22),0,-1.1+(.12+.005*i)*math.sin(i*.22)) for i in range(60)],.045,receptor)
            break
        anchors['Special senses']=(-.85,0,-1.1)
    elif segment==1:
        slab('Skin surface',(0,0,2),(2.8,.4,.2),cell)
        tube('External receptor',[(0,0,1.9),(0,0,1.1)],.07,receptor)
        anchors['Exteroceptor']=(0,0,1.8);pulse(0,1.7)
        sphere('Internal organ schematic',(0,0,.15),(1,.35,.5),cell)
        sphere('Internal receptor',(.65,-.32,.15),(.13,.1,.13),receptor)
        anchors['Interoceptor']=(.65,-.32,.15);pulse(.65,.15)
        muscle=sphere('Muscle spindle',(0,0,-1.65),(1.1,.32,.28),myelin)
        tube('Spindle sensory fiber',[(-.7,-.32,-1.65),(0,-.32,-1.5),(.7,-.32,-1.65)],.06,receptor)
        anchors['Proprioceptor']=(0,-.32,-1.5)
        motions.append(lambda t,q:setattr(muscle.scale,'x',1.1+.18*math.sin(t*3)))
    else:
        names=['Mechanoreceptor','Chemoreceptor','Thermoreceptor','Nociceptor','Osmoreceptor']
        for i,name in enumerate(names):
            z=2.1-i*1.05
            tube('Afferent fiber',[(.3,0,z),(1.25,0,z)],.045,receptor)
            if i==0:
                for j in range(4):
                    o=sphere('Capsule lamella',(.05,-.03*j,z),(.34-j*.065,.18,.30-j*.055),myelin)
                press=sphere('Mechanical stimulus',(-.65,0,z),(.16,.16,.16),cell)
                motions.append(lambda t,q,press=press:setattr(press.location,'x',-.65+.2*math.sin(t*4)))
            elif i==3:
                for j in (-1,0,1):
                    tube('Free nerve ending',[(.3,0,z),(-.05,0,z+j*.18),(-.3,0,z+j*.23)],.035,receptor)
            else:
                o=sphere(name,(0,0,z),(.25,.19,.24),cell)
                if i==4:
                    motions.append(lambda t,q,o=o:setattr(o,'scale',(.25+.05*math.sin(t*3),.19,.24+.05*math.sin(t*3))))
                for j in range(3):
                    d=sphere('Stimulus tracer',(-.7,-.1,z+(j-1)*.12),(.055,.055,.055),sodium if i==2 else transmitter)
                    motions.append(lambda t,q,d=d,j=j:setattr(d.location,'x',-.7+.45*((t*.5+j/3)%1)))
            anchors[name]=(0,0,z)
            d=sphere('Sensory signal',(.3,-.12,z),(.065,.065,.065),signal)
            motions.append(lambda t,q,d=d,z=z,i=i:setattr(d,'location',(.3+.95*((t*.7+i*.2)%1),-.12,z)))
def pain_assessment():
    # Schematic teaching model: shared spinal input can produce referred pain.
    if segment==0:
        for i in range(2):
            z=2.1-i*1.05
            anchors['Acute pain' if i==0 else 'Chronic pain']=(-1.2,0,z)
            tube('Time axis',[(-1.3,0,z),(1.3,0,z)],.025,myelin)
            pts=[(-1.3+j*2.6/80,0,z+.32*(math.exp(-((j-15)/8)**2) if i==0 else (.45+.35*math.sin(j*.23)**2))) for j in range(81)]
            tube('Illustrative pain course',pts,.045,transmitter)
            d=sphere('Time marker',pts[0],(.075,.075,.075),signal)
            motions.append(lambda t,q,d=d,pts=pts:setattr(d,'location',pts[min(80,int(q*81))]))
        organ=sphere('Internal organ',(-1.05,0,-.65),(.45,.32,.55),cell)
        anchors['Visceral pain']=organ
        slab('Skin region',(-1.05,0,-1.85),(.85,.3,.18),myelin)
        anchors['Referred pain']=(-1.05,0,-1.85)
        cord=sphere('Spinal cord',(.95,0,-1.2),(.3,.28,.85),myelin)
        anchors['Spinal cord']=cord
        for z in (-.65,-1.85):
            pts=[(-.65,0,z),(.1,0,z),(.7,0,-1.2)]
            tube('Converging sensory input',pts,.055,receptor)
            d=sphere('Sensory impulse',pts[0],(.07,.07,.07),signal)
            def travel(t,q,d=d,pts=pts,z=z):
                u=(t*.7%1)*2;i=min(1,int(u));v=u-i
                d.location=tuple(pts[i][j]*(1-v)+pts[i+1][j]*v for j in range(3))
                d.hide_render=z< -1 and q<.65
            motions.append(travel)
        tube('Ascending pathway',[(.95,0,-1.2),(.95,0,-.25)],.05,receptor)
    else:
        # Five independent observational categories, each with three possible scores.
        names=['Face','Legs','Activity','Cry','Consolability']
        for i,name in enumerate(names):
            z=2.15-i*.83
            anchors[name]=(-1.2,0,z)
            for j in range(3):
                x=-.25+j*.65
                sphere('Possible score '+str(j),(x,0,z),(.17,.13,.17),myelin)
            d=sphere('Example selected score',(-.25,-.17,z),(.11,.08,.11),signal)
            motions.append(lambda t,q,d=d,i=i:setattr(d,'location',(-.25+.65*(i%3),-.17,2.15-i*.83)))
            motions.append(lambda t,q,d=d,i=i:setattr(d,'hide_render',q<(i+1)/7))
        anchors['Total score 0–10']=(0,0,-2.35)
        for j in range(11):
            sphere('Total scale tick',(-1.4+j*.28,0,-2.35),(.065,.065,.065),myelin)
        d=sphere('Example total 4',(-.28,-.12,-2.35),(.09,.09,.09),signal)
        motions.append(lambda t,q:setattr(d,'hide_render',q<.85))
def smell_taste():
    # Schematic sagittal nasal cutaway and magnified taste bud; not to scale.
    if segment==0:
        tube('Nasal cavity roof',[(-1.5,0,.3),(-1.15,0,1.2),(-.45,0,1.55),(.65,0,1.55),(1.35,0,.75)],.13,cell)
        tube('Nasal floor',[(-1.5,0,.3),(-.8,0,-.65),(.7,0,-.65),(1.35,0,.75)],.12,cell)
        slab('Olfactory epithelium',(0,0,1.35),(1.35,.42,.17),receptor)
        bulb=sphere('Olfactory bulb',(0,0,2.05),(.72,.34,.25),myelin)
        anchors['Olfactory bulb']=bulb
        anchors['Olfactory receptors']=(0,0,1.2)
        for k in range(7):
            x=(k-3)*.18
            sphere('Olfactory receptor neuron',(x,0,1.35),(.065,.09,.15),receptor)
            for j in (-1,1):
                tube('Olfactory cilium',[(x,0,1.22),(x+j*.09,0,1.08)],.018,receptor)
            tube('Olfactory axon',[(x,0,1.5),(x*.7,0,1.8),(x*.6,0,2)],.025,myelin)
            d=sphere('Odor molecule',(-1.5,-.18,.1),(.055,.055,.055),transmitter)
            def odor(t,q,d=d,k=k,x=x):
                u=(t*.4+k/7)%1
                d.location=(-1.5+(x+1.5)*u,-.18,.1+1.0*u*u)
            motions.append(odor)
        pts=[(.45,0,2.05),(1.1,0,2.25),(1.35,0,2.65)]
        tube('Olfactory tract',pts,.085,myelin)
        anchors['Olfactory tract']=(.95,0,2.2)
        brain=sphere('Brain target',(1.2,0,2.9),(.45,.34,.32),cell)
        anchors['Limbic connections']=brain
        d=sphere('Neural signal',pts[0],(.075,.075,.075),signal)
        motions.append(lambda t,q:setattr(d,'location',(.45+.9*((t*.65)%1),-.12,2.05+.6*((t*.65)%1))))
    else:
        tongue=sphere('Tongue surface',(0,0,1.55),(1.45,.45,.48),cell)
        for k in range(7):
            x=(k-3)*.36
            sphere('Papilla',(x,-.22,1.88),(.15,.19,.18),cell)
        anchors['Papillae']=(0,-.22,1.88)
        # Magnified bud with apical pore, elongated receptor cells and basal afferent.
        for k in range(7):
            a=2*math.pi*k/7
            o=sphere('Taste receptor cell',(.32*math.cos(a),.23*math.sin(a),-.35),(.15,.13,.75),receptor if k%2 else myelin)
            o.rotation_euler.y=-.25*math.cos(a)
        anchors['Taste bud']=(0,0,-.35)
        anchors['Taste pore']=(0,0,.48)
        for k in range(5):
            x=(k-2)*.5
            d=sphere('Dissolved tastant',(x,-.2,.95),(.075,.075,.075),[transmitter,sodium,potassium,vesicle,signal][k])
            def tastant(t,q,d=d,k=k,x=x):
                u=(t*.45+k/5)%1
                d.location=(x*(1-u),-.2,.95-.47*u)
            motions.append(tastant)
        for k in range(5):
            x=(k-2)*.14
            tube('Gustatory afferent',[(x,0,-1.0),(x*.5,0,-1.35),(0,0,-2.1)],.035,myelin)
        anchors['Sensory nerve']=(0,0,-1.75)
        d=sphere('Gustatory signal',(0,-.12,-1.1),(.075,.075,.075),signal)
        motions.append(lambda t,q:setattr(d.location,'z',-1.1-1.0*((t*.7)%1)))
def ear_equilibrium():
    # Original schematic: lateral ear and enlarged vestibular sensory organs.
    if segment==0:
        tube('Pinna',[(-1.45,0,-.25),(-1.75,0,.45),(-1.55,0,1.2),(-1.1,0,1.35),(-.85,0,.65),(-1.2,0,.2)],.14,cell)
        tube('Auditory canal',[(-1.2,0,.2),(-.75,0,.15),(-.3,0,.15)],.17,myelin)
        anchors['Pinna']=(-1.55,0,.9);anchors['Auditory canal']=(-.8,0,.15)
        drum=sphere('Tympanic membrane',(-.28,0,.15),(.07,.32,.35),cell)
        anchors['Eardrum']=drum
        for i,name in enumerate(['Malleus','Incus','Stapes']):
            x=-.15+i*.27
            o=sphere(name,(x,0,.42),(.15,.12,.12),myelin)
            anchors[name]=o
            motions.append(lambda t,q,o=o,x=x:setattr(o.location,'x',x+.025*math.sin(t*14)))
        tube('Auditory tube',[(.05,0,.05),(.35,0,-.55),(.65,0,-1.05)],.1,cell)
        anchors['Auditory tube']=(.35,0,-.55)
        sphere('Vestibule',(.78,0,.4),(.28,.23,.3),receptor)
        anchors['Vestibule']=(.78,0,.4)
        tube('Cochlea',[(1.1+(.08+.004*i)*math.cos(i*.23),0,-.3+(.08+.004*i)*math.sin(i*.23)) for i in range(75)],.07,myelin)
        anchors['Cochlea']=(1.1,0,-.3)
        for j in range(3):
            pts=[(.78+.45*math.cos(a)*math.cos(j*1.05),.45*math.cos(a)*math.sin(j*1.05),.95+.55*math.sin(a)) for a in [2*math.pi*i/64 for i in range(65)]]
            tube('Semicircular canal',pts,.065,receptor)
        anchors['Semicircular canals']=(.78,0,1.5)
    elif segment==1:
        # Canal loop and ampulla: relative endolymph displacement during acceleration.
        pts=[(.9*math.cos(a),0,1.1+.85*math.sin(a)) for a in [2*math.pi*i/80 for i in range(81)]]
        tube('Semicircular duct',pts,.12,receptor)
        sphere('Ampulla',(.9,0,1.1),(.27,.22,.32),myelin)
        anchors['Ampulla']=(.9,0,1.1);anchors['Semicircular canal']=(0,0,1.95)
        for k in range(6):
            d=sphere('Endolymph tracer',pts[k*10],(.055,.055,.055),signal)
            motions.append(lambda t,q,d=d,k=k:setattr(d,'location',(.9*math.cos(k+ .35*math.sin(t*2)),-.12,1.1+.85*math.sin(k+.35*math.sin(t*2)))))
        slab('Macula',(0,0,-1.65),(2,.45,.18),receptor)
        anchors['Vestibular macula']=(0,0,-1.65)
        for k in range(7):
            x=(k-3)*.25
            o=sphere('Hair bundle',(x,0,-1.4),(.045,.045,.19),myelin)
            motions.append(lambda t,q,o=o:setattr(o.rotation_euler,'y',.35*math.sin(t*2)))
            d=sphere('Otoconium',(x,0,-1.08),(.075,.075,.06),cell)
            motions.append(lambda t,q,d=d,x=x:setattr(d.location,'x',x+.15*math.sin(t*2)))
        anchors['Otoconia']=(0,0,-1.08)
    else:
        for i,name in enumerate(['Conductive loss','Sensorineural loss','Age-related loss']):
            z=1.8-i*1.65
            tube('Sound transmission',[(-1.3,0,z),(-.4,0,z),(.25,0,z)],.08,myelin)
            sphere('Cochlear receptor',(.45,0,z),(.22,.18,.25),receptor)
            tube('Auditory nerve',[(.65,0,z),(1.35,0,z)],.07,receptor)
            x=-.4 if i==0 else .45
            sphere('Impaired site',(x,-.16,z),(.13,.1,.13),transmitter)
            anchors[name]=(x,-.16,z)
            d=sphere('Reduced signal',(-1.3,-.15,z),(.07,.07,.07),signal)
            motions.append(lambda t,q,d=d,z=z,x=x:setattr(d,'location',(-1.3+(x+1.3)*((t*.6)%1),-.15,z)))
def eye_vision():
    # Sagittal schematic, anterior left; exposed cutaway surfaces.
    scl=mat('Sclera',(.78,.76,.69));cho=mat('Choroid',(.32,.16,.19));ret=mat('Retina',(.78,.43,.23))
    if segment<2:
        for name,radius,m in [('Sclera',1.48,scl),('Choroid',1.37,cho),('Retina',1.27,ret)]:
            pts=[(.15+radius*math.cos(a),0,radius*math.sin(a)) for a in [-2.35+i*4.7/100 for i in range(101)]]
            tube(name,pts,.055,m);anchors[name]=(.15+radius*.7,0,radius*.7)
        tube('Cornea',[(-.89-.65*math.cos(a),0,.98*math.sin(a)) for a in [-1.57+i*3.14/48 for i in range(49)]],.075,sodium)
        anchors['Cornea']=(-1.54,0,0)
        anchors['Aqueous humor']=(-1.15,0,.3);anchors['Vitreous humor']=(.35,0,.55)
        for side in (-1,1):
            tube('Iris',[(-.85,0,side*.82),(-.85,0,side*.22)],.075,receptor)
            sphere('Ciliary body',(-.65,0,side*.91),(.23,.15,.16),cell)
        anchors['Iris']=(-.85,0,.55);anchors['Pupil']=(-.85,0,0);anchors['Ciliary body']=(-.65,0,-.91)
        lens=sphere('Lens',(-.48,0,0),(.26,.15,.68),myelin);anchors['Lens']=lens
        if segment==1:
            motions.append(lambda t,q:setattr(lens.scale,'x',.26+.09*math.sin(math.pi*q)))
        tube('Optic nerve',[(1.47,0,-.36),(1.8,0,-.65),(1.8,0,-1.65)],.13,myelin)
        anchors['Optic nerve']=(1.8,0,-.9)
        if segment==0:
            for h in (-.45,0,.45):
                pts=[(-1.9,-.13,h),(-1.52,-.13,h),(-.48,-.13,h*.45),(1.4,-.13,0)]
                tube('Light ray',pts,.018,signal)
                d=sphere('Light pulse',pts[0],(.055,.055,.055),signal)
                def ray(t,q,d=d,pts=pts):
                    u=(t*.6%1)*3;i=min(2,int(u));v=u-i
                    d.location=tuple(pts[i][j]*(1-v)+pts[i+1][j]*v for j in range(3))
                motions.append(ray)
            brain=sphere('Occipital cortex schematic',(0,0,-2.45),(.65,.28,.35),cell)
            anchors['Occipital cortex']=brain
            pts=[(1.47,-.15,-.36),(1.8,-.15,-1.65),(0,-.15,-2.45)]
            tube('Visual pathway simplified',pts,.055,receptor)
            d=sphere('Neural impulse',pts[0],(.07,.07,.07),signal)
            def nerve(t,q):
                u=(t*.5%1)*2;i=min(1,int(u));v=u-i
                d.location=tuple(pts[i][j]*(1-v)+pts[i+1][j]*v for j in range(3))
            motions.append(nerve)
    else:
        # Magnified photoreceptors and separate retinal surface inset.
        for i in range(7):
            x=(i-3)*.42
            iscone=i%3==1
            sphere('Cone' if iscone else 'Rod',(x,0,1.2),(.13 if iscone else .085,.11,.38),receptor if iscone else myelin)
            sphere('Photoreceptor soma',(x,0,.65),(.12,.12,.16),cell)
            tube('Retinal connection',[(x,0,.85),(x,0,.15)],.035,cell)
            d=sphere('Light stimulus',(x,-.16,2),(.055,.055,.055),signal)
            motions.append(lambda t,q,d=d:setattr(d.location,'z',2-.5*(t*.7%1)))
        anchors['Rods']=(-1.26,0,1.2);anchors['Cones']=(-.84,0,1.2)
        sphere('Retinal surface',(0,0,-1.5),(1.35,.2,.8),ret)
        for i in range(12):
            a=i*math.pi/6
            sphere('Foveal cone mosaic',(-.45+.17*math.cos(a),-.21,-1.5+.17*math.sin(a)),(.055,.05,.055),receptor)
        anchors['Fovea centralis']=(-.45,-.22,-1.5)
        disc=sphere('Optic disc',(.65,-.2,-1.5),(.23,.08,.25),myelin)
        anchors['Optic disc (blind spot)']=disc
def refraction_disorders():
    # Sagittal optical diagrams, anterior left; focus positions are illustrative.
    retina=mat('Retinal tissue',(.72,.32,.19))
    if segment<2:
        rows=[('Distance focus',1.0),('Near focus',1.0)] if segment==0 else [('Myopia',.35),('Hyperopia',1.65),('Astigmatism',.65),('Presbyopia',1.55)]
        for i,(name,focus) in enumerate(rows):
            z=(len(rows)-1-2*i)*(.85 if segment==0 else .64)
            tube('Retina',[(1.0,0,z-.42),(1.08,0,z),(1.0,0,z+.42)],.045,retina)
            tube('Cornea',[(-1.15,0,z-.4),(-1.35,0,z),(-1.15,0,z+.4)],.045,sodium)
            lens=sphere('Crystalline lens',(-.65,0,z),(.12,.12,.38),myelin)
            if segment==0 and i==1:
                motions.append(lambda t,q,lens=lens:setattr(lens.scale,'x',.12+.10*min(1,q*2)))
            anchors[name]=(-.65,0,z)
            for j,h in enumerate((-.28,.28)):
                fx=focus if name!='Astigmatism' or j==0 else 1.4
                # Extend rays only to the retinal plane, except dashed-style virtual focus markers.
                slope=-h/(fx+.65)
                pts=[(-1.65,-.12,z+h),(-.65,-.12,z+h),(1.08,-.12,z+h+slope*1.73)]
                if fx<1.08:
                    pts.insert(2,(fx,-.12,z))
                tube('Refracted ray',pts,.018,signal)
                d=sphere('Light pulse',pts[0],(.045,.045,.045),signal)
                def travel(t,q,d=d,pts=pts,j=j):
                    u=((t*.7+j*.25)%1)*(len(pts)-1);k=min(len(pts)-2,int(u));v=u-k
                    d.location=tuple(pts[k][a]*(1-v)+pts[k+1][a]*v for a in range(3))
                motions.append(travel)
                if fx>1.08:
                    for k in range(3):
                        x=1.12+(fx-1.12)*k/3
                        sphere('Projected focus guide',(x,-.12,z+h+slope*(x+.65)),(.022,.022,.022),myelin)
    else:
        for i,name in enumerate(('Cataract','Glaucoma','Retinal detachment')):
            z=2.0-i*1.35
            tube('Eye wall',[(.1+.72*math.cos(a),0,z+.48*math.sin(a)) for a in [-2.2+j*4.4/40 for j in range(41)]],.045,myelin)
            lens=sphere('Cloudy lens' if i==0 else 'Lens',(-.42,0,z),(.15,.13,.31),cell if i==0 else myelin)
            tube('Optic nerve',[(.75,0,z), (1.35,0,z-.15)],.085,receptor)
            if i==1:
                sphere('Optic nerve injury',(.78,-.1,z),(.12,.09,.12),transmitter)
            pts=[(.1+(.48 if i==2 else .65)*math.cos(a),-.08,z+.42*math.sin(a)) for a in [-.9+j*1.8/30 for j in range(31)]]
            tube('Separated retina' if i==2 else 'Retina',pts,.045,retina)
            anchors[name]=(-.42,0,z) if i==0 else (.78,0,z)
        eye=sphere('Eye globe',(0,0,-2.0),(.42,.35,.42),myelin)
        for j,name in enumerate(('Superior rectus','Inferior rectus','Medial rectus','Lateral rectus','Superior oblique','Inferior oblique')):
            a=j*math.pi/3
            pts=[(.42*math.cos(a),-.1,-2+.42*math.sin(a)),(.8*math.cos(a),.35,-2+.65*math.sin(a))]
            tube(name,pts,.055,cell)
        anchors['Extrinsic eye muscles']=(0,0,-2)
        motions.append(lambda t,q:setattr(eye.rotation_euler,'y',.2*math.sin(t*2)))
def endocrine_basics():
    # Original schematic, anterior body map and magnified secretion pathways.
    blood=mat('Blood vessel',(.48,.12,.16))
    gland=mat('Endocrine tissue',(.64,.36,.22))
    if segment==0:
        for i,name in enumerate(('Endocrine secretion','Exocrine secretion')):
            z=1.35-i*2.7
            for j in range(7):
                a=j*2*math.pi/7
                sphere('Secretory cell',(-.8+.3*math.cos(a),0,z+.3*math.sin(a)),(.18,.17,.18),gland)
            tube('Capillary' if i==0 else 'Exocrine duct',[(0,0,z-.65),(0,0,z), (1.35,0,z)],.12,blood if i==0 else myelin)
            anchors[name]=(-.8,0,z)
            anchors['Bloodstream' if i==0 else 'Duct to surface']=(.85,0,z)
            for k in range(5):
                d=sphere('Secreted molecule',(-.5,-.16,z),(.06,.06,.06),signal)
                motions.append(lambda t,q,d=d,z=z,k=k:setattr(d,'location',(-.5+1.8*((t*.5+k/5)%1),-.16,z)))
    elif segment==1:
        sphere('Head',(0,0,2.35),(.48,.27,.55),cell)
        sphere('Torso',(0,0,.35),(.85,.3,1.48),cell)
        for side in (-1,1):
            tube('Arm',[(side*.65,0,1.3),(side*1.05,0,.1),(side*1.15,0,-.8)],.15,cell)
            tube('Leg',[(side*.35,0,-.8),(side*.4,0,-1.8),(side*.45,0,-2.7)],.23,cell)
        sites=[('Hypothalamus',0,2.48),('Pituitary',0,2.25),('Pineal',.23,2.52),('Thyroid',0,1.65),('Thymus',0,1.05),('Pancreas',0,.15)]
        for name,x,z in sites:
            o=sphere(name,(x,-.34,z),(.16 if name!='Pancreas' else .4,.12,.09),gland)
            anchors[name]=o
        for side in (-1,1):
            sphere('Kidney',(side*.48,-.32,.02),(.19,.13,.31),blood)
            sphere('Adrenal gland',(side*.48,-.34,.37),(.17,.13,.11),gland)
            sphere('Gonad schematic',(side*.27,-.34,-.72),(.13,.12,.12),gland)
        anchors['Adrenals']=(.48,-.34,.37)
        anchors['Gonads (pelvic schematic)']=(.27,-.34,-.72)
        for x in (-.12,.12):
            for z in (1.58,1.72):
                sphere('Parathyroid (posterior projection)',(x,-.46,z),(.045,.045,.045),receptor)
        anchors['Parathyroids (posterior)']=(.12,-.46,1.72)
        for k in range(5):
            d=sphere('Circulating hormone',(0,-.48,1.5),(.045,.045,.045),signal)
            motions.append(lambda t,q,d=d,k=k:setattr(d,'location',(.15,-.48,1.5-2.2*((t*.4+k/5)%1))))
    else:
        tube('Blood vessel',[(-1.4,0,1.5),(1.4,0,1.5)],.18,blood)
        anchors['Circulating hormones']=(0,0,1.5)
        for i in range(2):
            x=-.85+i*1.7
            sphere('Target cell' if i==0 else 'Non-target cell',(x,0,-.65),(.65,.38,.7),cell)
            sphere('Nucleus',(x,-.32,-.65),(.22,.12,.22),nucleus)
            tube('Matching receptor' if i==0 else 'Different receptor',[(x-.14,0,.13),(x-.14,0,.33),(x+.14,0,.33),(x+.14,0,.13)] if i==0 else [(x-.16,0,.13),(x,0,.38),(x+.16,0,.13)],.045,receptor)
        anchors['Matching receptor']=(-.85,0,.33)
        anchors['Non-target cell']=(.85,0,-.65)
        for k in range(4):
            d=sphere('Hormone',(-1.4,-.15,1.5),(.075,.075,.075),signal)
            def bind(t,q,d=d,k=k):
                u=(t*.35+k/4)%1
                d.location=(-1.4+1.9*u,-.15,1.5) if u<.5 else (-.85,-.15,1.5-1.17*(u-.5)*2)
            motions.append(bind)
def pituitary_hormones():
    # Original schematic: portal circulation versus hypothalamic axons.
    blood=mat('Portal vessels',(.52,.12,.16))
    anterior=mat('Anterior pituitary',(.72,.38,.24))
    posterior=mat('Posterior pituitary',(.35,.58,.66))
    def flow(pts,phase=0):
        d=sphere('Moving signal',pts[0],(.055,.055,.055),signal)
        def travel(t,q):
            u=((t*.55+phase)%1)*(len(pts)-1)
            i=min(len(pts)-2,int(u));v=u-i
            d.location=tuple(pts[i][j]*(1-v)+pts[i+1][j]*v for j in range(3))
        motions.append(travel)
    if segment==0:
        h=sphere('Hypothalamus',(0,0,1.65),(.95,.35,.48),cell)
        a=sphere('Anterior pituitary',(-.48,0,-.65),(.65,.38,.62),anterior)
        b=sphere('Posterior pituitary',(.55,0,-.65),(.38,.32,.55),posterior)
        anchors['Hypothalamus']=h;anchors['Anterior pituitary']=a;anchors['Posterior pituitary']=b
        for x in (-.65,-.42,-.19):
            pts=[(x,-.2,1.35),(x,-.2,.85),(x-.12,-.2,.15),(x,-.2,-.65)]
            tube('Portal circulation',pts,.045,blood);flow(pts,x+1)
        anchors['Portal vessels']=(-.54,-.2,.55)
        for x in (.3,.5,.7):
            pts=[(x,0,1.65),(x,0,.65),(.55,0,-.7)]
            sphere('Hypothalamic neuron',(x,0,1.65),(.11,.11,.11),receptor)
            tube('Hypothalamic axon',pts,.035,receptor);flow(pts,x)
        anchors['Hypothalamic axons']=(.55,0,.65)
    elif segment==1:
        sphere('Anterior pituitary',(0,0,2.1),(.7,.3,.35),anterior)
        anchors['Anterior pituitary']=(0,0,2.1)
        rows=[('GH: growth',-1.05,1.1),('TSH: thyroid',1.05,1.1),('ACTH: adrenal cortex',-1.05,-.1),('FSH/LH: gonads',1.05,-.1),('Prolactin: milk production',0,-1.65)]
        for i,(name,x,z) in enumerate(rows):
            pts=[(0,-.15,1.8),(x,-.15,1.55),(x,-.15,z)]
            tube('Hormone route',pts,.035,blood);flow(pts,i*.19)
            if i==0:
                for dz in (-.16,.16):
                    sphere('Bone end',(x,0,z+dz),(.17,.14,.14),myelin)
                tube('Bone shaft',[(x,0,z-.16),(x,0,z+.16)],.08,myelin)
            elif i==1:
                for side in (-1,1):
                    sphere('Thyroid lobe',(x+side*.15,0,z),(.14,.13,.23),anterior)
            elif i==2:
                sphere('Kidney',(x,0,z-.1),(.22,.15,.29),cell)
                sphere('Adrenal cortex',(x,0,z+.2),(.23,.15,.1),anterior)
            elif i==3:
                for side in (-1,1):
                    sphere('Gonad',(x+side*.18,0,z),(.14,.13,.18),cell)
            else:
                for k in range(5):
                    ang=k*2*math.pi/5
                    sphere('Mammary alveolus',(x+.2*math.cos(ang),0,z+.2*math.sin(ang)),(.13,.13,.13),cell)
            anchors[name]=(x,0,z)
    else:
        sphere('Hypothalamus',(0,0,2.3),(.7,.3,.28),cell)
        sphere('Posterior pituitary',(0,0,1.45),(.4,.3,.3),posterior)
        pts=[(0,0,2.3),(0,0,1.45)]
        tube('Hypothalamic axon',pts,.07,receptor);flow(pts)
        anchors['Posterior release']=(0,0,1.45)
        for x,name in [(-.85,'ADH: water retention'),(.85,'Oxytocin: contraction')]:
            pts=[(0,-.12,1.2),(x,-.12,.8),(x,-.12,.2)]
            tube('Bloodborne hormone',pts,.055,blood);flow(pts)
            anchors[name]=(x,0,.1)
        tube('Collecting duct',[(-.85,0,.1),(-.85,0,-1.65)],.16,posterior)
        for k in range(5):
            pts=[(-.85,-.18,-.2-k*.25),(-1.35,-.18,-.2-k*.25)]
            flow(pts,k*.2)
        anchors['Water reabsorption']=(-1.2,0,-.9)
        uterus=sphere('Uterus schematic',(.85,0,-.55),(.42,.22,.42),anterior)
        for side in (-1,1):
            tube('Uterine tube',[(.85,0,-.4),(.85+side*.42,0,-.15)],.06,anterior)
        motions.append(lambda t,q:setattr(uterus.scale,'x',.42-.07*(.5+.5*math.sin(t*4))))
        anchors['Uterine contraction']=uterus
        for k in range(5):
            a=k*2*math.pi/5
            sphere('Mammary alveolus',(.85+.22*math.cos(a),0,-1.65+.22*math.sin(a)),(.13,.13,.13),cell)
        tube('Milk duct',[(.85,0,-1.65),(1.4,0,-1.65)],.06,myelin)
        flow([(.85,-.1,-1.65),(1.4,-.1,-1.65)])
        anchors['Milk ejection']=(1.1,0,-1.65)
def thyroid_parathyroid():
    # Anterior thyroid and posterior parathyroid projection; original schematic.
    thyroid=mat('Thyroid tissue',(.68,.28,.19))
    calcium=mat('Calcium tracer',(.35,.72,.92))
    blood=mat('Blood vessel',(.48,.12,.16))
    if segment==0:
        for x in (-.48,.48):
            sphere('Thyroid lobe',(x,0,1.45),(.43,.3,.72),thyroid)
        sphere('Isthmus',(0,0,1.25),(.48,.23,.18),thyroid)
        anchors['Thyroid']=(.48,0,1.45)
        tube('Hormone transport',[(0,-.2,1.1),(0,-.2,.35),(0,-.2,-.5)],.09,blood)
        anchors['T3 / T4']=(0,-.2,.35)
        for k in range(5):
            d=sphere('Thyroid hormone',(0,-.3,1.1),(.06,.06,.06),signal)
            motions.append(lambda t,q,d=d,k=k:setattr(d.location,'z',1.1-1.6*((t*.6+k/5)%1)))
        for i in range(3):
            x=(i-1)*.8
            sphere('Target cell',(x,0,-1.2),(.34,.25,.4),cell)
            o=sphere('Metabolic activity marker',(x,-.28,-1.2),(.11,.08,.11),signal)
            motions.append(lambda t,q,o=o,i=i:setattr(o.scale,'x',.11+.035*math.sin(t*(2+4*q)+i)))
        anchors['Metabolic activity']=(0,0,-1.2)
    elif segment==1:
        for x in (-.48,.48):
            sphere('Posterior thyroid lobe',(x,0,1.75),(.4,.24,.58),thyroid)
            for z in (1.5,2.0):
                sphere('Parathyroid gland',(x,-.25,z),(.11,.09,.14),myelin)
        anchors['Parathyroids (posterior)']=(.48,-.25,2)
        for i,name in enumerate(('Calcitonin: lower blood calcium','PTH: raise blood calcium')):
            z=.5-i*1.8
            tube('Blood compartment',[(-1.3,0,z),(.15,0,z)],.18,blood)
            sphere('Bone compartment',(.95,0,z),(.42,.28,.38),myelin)
            anchors[name]=(-.6,0,z)
            for k in range(5):
                d=sphere('Calcium tracer',(0,-.22,z),(.055,.055,.055),calcium)
                def exchange(t,q,d=d,k=k,z=z,i=i):
                    u=(t*.45+k/5)%1
                    if i==1:u=1-u
                    d.location=(-.8+1.75*u,-.22,z+.06*math.sin(k))
                motions.append(exchange)
        anchors['Bone calcium store']=(.95,0,-1.3)
    else:
        for i,name in enumerate(('Normal thyroid','Goiter: enlarged thyroid')):
            z=1.25-i*2.5
            tube('Trachea',[(0,.3,z-.85),(0,.3,z+.85)],.23,myelin)
            for k in range(7):
                zz=z-.65+k*.21
                tube('Tracheal cartilage',[(.24*math.cos(a),.3+.24*math.sin(a),zz) for a in [j*math.pi/16 for j in range(33)]],.025,cell)
            for side in (-1,1):
                o=sphere('Thyroid lobe',(side*.42,0,z),(.35,.28,.58),thyroid)
                if i==1:
                    def enlarge(t,q,o=o,side=side):
                        u=min(1,q*2)
                        o.scale=(.35+.19*u,.28+.12*u,.58+.22*u)
                        o.location.x=side*(.42+.12*u)
                    motions.append(enlarge)
            sphere('Isthmus',(0,0,z-.12),(.44,.22,.16),thyroid)
            anchors[name]=(0,0,z)
def adrenal_hormones():
    # Original anterior kidney map and exposed adrenal cross-section.
    cortex=mat('Adrenal cortex',(.78,.48,.18))
    medulla=mat('Adrenal medulla',(.53,.22,.38))
    blood=mat('Blood vessel',(.48,.12,.16))
    def flow(name,pts,m,phase):
        d=sphere(name,pts[0],(.06,.06,.06),m)
        def move(t,q):
            u=((t*.48+phase)%1)*(len(pts)-1)
            i=min(len(pts)-2,int(u));v=u-i
            d.location=tuple(pts[i][j]*(1-v)+pts[i+1][j]*v for j in range(3))
        motions.append(move)
    for x in (-.85,.85):
        sphere('Kidney',(x,0,1.25),(.43,.30,.66),cell)
        sphere('Adrenal cortex',(x,0,2.02),(.43,.29,.26),cortex)
        sphere('Exposed medulla',(x,-.27,2.02),(.22,.07,.13),medulla)
    anchors['Adrenal cortex']=(.85,0,2.22)
    anchors['Medulla (cutaway)']=(-.85,-.34,2.02)
    if segment==0:
        for x,name in [(-.85,'Cortisol'),(.85,'Aldosterone')]:
            pts=[(x,-.1,1.98),(x,-.1,.5),(x,-.1,-.25)]
            tube('Hormone circulation',pts,.045,blood)
            for k in range(4):flow(name,pts,signal,k/4)
            anchors[name]=(x,0,.65)
        sphere('Liver glucose regulation',(-.85,0,-.55),(.55,.28,.32),cell)
        anchors['Glucose regulation']=(-.85,0,-.55)
        tube('Renal tubule',[(.85,0,.1),(.85,0,-1.65)],.14,myelin)
        tube('Adjacent blood vessel',[(1.35,0,.1),(1.35,0,-1.65)],.10,blood)
        for k in range(4):
            z=-.35-k*.28
            flow('Sodium reabsorption',[(.85,-.15,z),(1.35,-.15,z)],sodium,k/4)
            flow('Potassium secretion',[(1.35,-.15,z-.12),(.85,-.15,z-.12)],potassium,k/4)
        anchors['Na+ retention']=(1.2,0,-.4)
        anchors['K+ excretion']=(.85,0,-1.4)
    else:
        for x,name in [(-.85,'Epinephrine'),(.85,'Norepinephrine')]:
            pts=[(x,-.34,2.02),(x,-.34,.8),(0,-.34,.2)]
            tube('Hormone circulation',pts,.045,blood)
            for k in range(4):flow(name,pts,signal,k/4)
            anchors[name]=(x,0,.85)
        heart=sphere('Heart schematic',(0,0,-.65),(.46,.35,.55),cell)
        motions.append(lambda t,q:setattr(heart,'scale',tuple(v*(1+.07*math.sin(t*12)) for v in (.46,.35,.55))))
        anchors['Increased heart rate']=heart
        for side in (-1,1):
            tube('Airway',[(0,0,-1.35),(side*.5,0,-1.65),(side*.85,0,-2.05)],.10,receptor)
            sphere('Lung schematic',(side*.85,.15,-1.85),(.43,.22,.52),myelin)
        anchors['Fight or flight']=(0,0,-1.4)
def pancreas_glands():
    blood=mat('Capillary',(.48,.12,.16))
    alpha=mat('Alpha cell',(.75,.32,.19))
    beta=mat('Beta cell',(.24,.58,.66))
    def flow(name,a,b,m,k):
        d=sphere(name,a,(.055,.055,.055),m)
        motions.append(lambda t,q,d=d,a=a,b=b,k=k:setattr(d,'location',tuple(a[j]+(b[j]-a[j])*((t*.45+k)%1) for j in range(3))))
    if segment==0:
        for i in range(12):
            x=-1.2+i*.21
            sphere('Pancreatic lobule',(x,0,1.8+.12*math.sin(i)),(.25,.24,.24),cell)
        anchors['Pancreas']=(0,0,1.8)
        for i in range(13):
            a=i*2.39996;r=.12*math.sqrt(i)
            x=r*math.cos(a);z=.65+r*math.sin(a)
            sphere('Alpha cell' if i%3==0 else 'Beta cell',(x,0,z),(.14,.14,.14),alpha if i%3==0 else beta)
        anchors['Islet of Langerhans']=(0,0,.65)
        anchors['Alpha cells']=(-.3,0,.65);anchors['Beta cells']=(.15,0,.65)
        tube('Capillary',[(-1.3,0,-.15),(1.3,0,-.15)],.12,blood)
        for i in range(4):
            flow('Insulin',(.15,-.16,.55),(.8,-.16,-.15),beta,i/4)
            flow('Glucagon',(-.3,-.16,.55),(-.8,-.16,-.15),alpha,i/4)
        anchors['Insulin: lowers glucose']=(.8,0,-.15)
        anchors['Glucagon: raises glucose']=(-.8,0,-.15)
    elif segment==1:
        for i,name in enumerate(('High glucose: insulin','Low glucose: glucagon')):
            z=1.65-i*1.65
            tube('Blood',[(-1.3,0,z),(1.3,0,z)],.12,blood)
            sphere('Liver',(0,0,z-.55),(.65,.25,.28),cell)
            anchors[name]=(-.8,0,z)
            for k in range(6):
                x=(k-2.5)*.16
                a=(x,-.18,z);b=(x,-.18,z-.55)
                if i:a,b=b,a
                flow('Glucose',a,b,signal,k/6)
        anchors['Negative feedback: normal glucose']=(0,0,0)
        for i in range(5):
            sphere('Exocrine acinus',(-.9+i*.18,0,-1.85),(.14,.14,.14),cell)
        tube('Pancreatic duct',[(-.9,0,-2.1),(1.1,0,-2.1)],.09,myelin)
        for k in range(4):flow('Digestive enzymes',(-.9,-.12,-2.1),(1.1,-.12,-2.1),signal,k/4)
        anchors['Digestive enzyme duct']=(.6,0,-2.1)
    else:
        sphere('Brain schematic',(0,0,1.85),(.75,.3,.42),cell)
        sphere('Pineal gland',(.15,-.31,1.8),(.12,.1,.1),beta)
        anchors['Pineal: melatonin']=(.15,-.31,1.8)
        for x in (-.18,.18):sphere('Thymus lobe',(x,0,.35),(.23,.2,.4),alpha)
        anchors['Thymus: T-cell development']=(0,0,.35)
        for k in range(4):flow('Developing T cell',(0,-.2,.35),(1.2,-.2,.35),beta,k/4)
        for x in (-.9,.9):
            sphere('Ovary' if x<0 else 'Testis',(x,0,-1.35),(.32,.23,.4),cell)
            for k in range(3):flow('Sex hormone',(x,-.25,-1.35),(0,-.25,-2),signal,k/3)
        anchors['Ovaries']=(-.9,0,-1.35);anchors['Testes']=(.9,0,-1.35)
        anchors['Sex hormones']=(0,0,-2)
def blood_layers():
    # Open-front schematic of centrifuged anticoagulated blood, not a serum sample.
    plasma=mat('Plasma',(.82,.65,.24))
    red=mat('Packed erythrocytes',(.48,.035,.045))
    buffy=mat('Buffy coat',(.83,.79,.66))
    glass=mat('Tube outline',(.35,.53,.63))
    def sample(x,hct,animated):
        bottom=-2.0; height=4.0; radius=.48
        def layer(name,z,h,m):
            bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=radius,depth=1,location=(x,0,z+h/2))
            o=bpy.context.object;o.name=name;o.scale.z=h;o.data.materials.append(m)
            return o
        layers=[layer('Packed red cells',bottom,height*hct,red),
                layer('Buffy coat',bottom+height*hct,.04,buffy),
                layer('Plasma',bottom+height*hct+.04,height*(1-hct)-.04,plasma)]
        for side in (-1,1):
            tube('Tube wall',[(x+side*.53,0,2.25),(x+side*.53,0,-2.0),(x+side*.38,0,-2.22),(x,0,-2.28)],.035,glass)
        if animated:
            for i in range(24):
                dx=.32*math.sin(i*2.4); z=bottom+.15+(i+.5)*3.65/24
                o=sphere('Settling red cell',(x+dx,-.52,z),(.075,.035,.075),red)
                def settle(t,q,o=o,z=z,i=i):
                    u=min(1,q*1.8);u=u*u*(3-2*u)
                    o.location.z=z*(1-u)+(bottom+.12+(i+.5)*height*hct/24)*u
                    o.hide_render=q>.62
                motions.append(settle)
            for i,o in enumerate(layers):
                def reveal(t,q,o=o,i=i):
                    o.hide_render=q<.55
                motions.append(reveal)
        return layers
    if segment==0:
        sample(0,.45,True)
        anchors['Plasma (about 55%)']=(0,0,1)
        anchors['Buffy coat (less than 1%)']=(0,0,-.18)
        anchors['Red cells (about 45%)']=(0,0,-1.1)
    elif segment==1:
        sample(0,.45,False)
        anchors['Plasma: water, proteins, solutes']=(0,0,1)
        anchors['White cells and platelets']=(0,0,-.18)
        anchors['Erythrocytes']=(0,0,-1.1)
    else:
        for x,h,name in [(-1.2,.30,'Low: 30%'),(0,.45,'Example: 45%'),(1.2,.60,'High: 60%')]:
            sample(x,h,False)
            anchors[name]=(x,0,-2+2*h)
        anchors['Hematocrit = red cell volume / total blood volume']=(0,0,2.2)
if lesson=='101':
    blood_layers();target=Vector((0,0,0));scale=8.2
elif lesson=='21':
    pancreas_glands();target=Vector((0,0,0));scale=7.8
elif lesson=='20':
    adrenal_hormones();target=Vector((0,0,0));scale=8.0
elif lesson=='19':
    thyroid_parathyroid();target=Vector((0,0,0));scale=7.8
elif lesson=='18':
    pituitary_hormones();target=Vector((0,0,.15));scale=8.0
elif lesson=='17':
    endocrine_basics();target=Vector((0,0,0));scale=8.0
elif lesson=='16':
    refraction_disorders();target=Vector((0,0,0));scale=7.8
elif lesson=='15':
    eye_vision();target=Vector((0,0,-.25));scale=8.4
elif lesson=='14':
    ear_equilibrium();target=Vector((0,0,0));scale=7.8
elif lesson=='12':
    smell_taste();target=Vector((0,0,.45 if segment==0 else 0));scale=7.8
elif lesson=='11':
    pain_assessment();target=Vector((0,0,0));scale=7.8
elif lesson=='10':
    sensory_receptors();target=Vector((0,0,0));scale=7.8
elif lesson=='9':
    brainstem_diencephalon();target=Vector((0,0,.3));scale=7.8
elif lesson=='8':
    brain_lobes();target=Vector((0,0,.6 if segment==1 else 0));scale=8.0
elif lesson=='7':
    spinal_meninges();target=Vector((0,0,.3));scale=7.8
elif lesson=='6':
    drugs_disorders();target=Vector((0,0,0));scale=7.2
elif lesson=='3':
    glia();target=Vector((0,0,0));scale=6.8
elif lesson=='1':
    nervous_system();target=Vector((0,0,.65));scale=8.4
elif lesson=='2' or (lesson=='4' and segment==2):
    neuron();target=Vector((0,0,.5));scale=8.9
elif lesson=='4':
    membrane();target=Vector((0,0,0));scale=7.2
elif lesson=='5':
    synapse();target=Vector((0,0,0));scale=6.7
else:
    raise ValueError(f'No renderer route for lesson {lesson}')
def aim(o,target):o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
for pos,power,size in [((4,-6,6),1700,6),((-5,-3,2),600,5),((1,5,4),1200,5)]:
    bpy.ops.object.light_add(type='AREA',location=pos);l=bpy.context.object;l.data.energy=power;l.data.size=size;aim(l,target)
folder=p/f'segment{segment}';folder.mkdir(exist_ok=True)
meta=[]
for f in range(start,end):
    t=(f-start)/24;q=(f-start)/max(1,end-start-1);e=q*q*(3-2*q)
    cam.location=target+Vector((.5+.35*e,-12,2.0));cam.data.ortho_scale=scale*(1-.035*e);aim(cam,target)
    for fn in motions:fn(t,q)
    bpy.context.view_layer.update();coords={}
    for name,obj in anchors.items():
        pos=obj.matrix_world.translation if hasattr(obj,'matrix_world') else Vector(obj);v=world_to_camera_view(scene,cam,pos)
        if .06<v.x<.94 and .12<v.y<.85:coords[name]=[v.x,1-v.y]
    scene.render.filepath=str((folder/f'{f:05d}.png').resolve());bpy.ops.render.render(write_still=True);meta.append(coords)
    if f%24==0:print(lesson,segment,f,end,flush=True)
(folder/'anchors.json').write_text(json.dumps(meta));(folder/'range.json').write_text(json.dumps({'start':start,'end':end}))
