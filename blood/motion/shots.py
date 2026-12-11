"""Topic-specific 3D teaching shots for the Blood chapter."""

import math
import random

from renderer import BLUE, CREAM, GOLD, PINK, RED, TEAL, VIOLET

WALL = (.46,.12,.26)
LENS = (.15,.31,.43)
DOTS = [(random.Random(i).uniform(-1,1), random.Random(i+40).uniform(-1,1)) for i in range(40)]


def tube(s, t, step):
    s.begin(t,span=6.6,swing=.49)
    progress=min(t/2.4,1) if step==0 else 1
    plasma=.01+2.1*progress
    packed=4.55-plasma-.065
    bottom=-2.28
    s.object("tube",(0,bottom+packed/2,0),(.71,packed/2,.71),RED,label="Packed red cells" if step else "Blood sample")
    if progress>.01:
        s.object("tube",(0,bottom+packed+.027,0),(.713,.033,.713),CREAM,label="Buffy coat")
        s.object("tube",(0,bottom+packed+.064+plasma/2,0),(.71,plasma/2,.71),GOLD,label="Plasma")
    for side in (-1,1):
        s.rod((side*.74,-2.31,0),(side*.74,2.44,0),.025,LENS)
    if step==2:
        s.anchors["40 mm total"]=(.74,2.28,0)
        s.anchors["18 mm red cells"]=(-.74,bottom+packed,0)


def flow(s,t,step,slug):
    s.begin(t,span=5.9,swing=.36)
    if step==0 and slug=="red-cells":
        s.cell((0,.12,0),1.56,t,label="Biconcave red cell")
        s.anchors["Thin center"]=(0,.15,.12)
        return
    if step==1 and slug=="red-cells":
        s.object("cell",(0,0,-.72),(1.69,1.69,1.69),RED,t*.24,1.37,label="Red cell cutaway")
        s.anchors["Hemoglobin"]=(0,0,.48)
        for i,(x,y) in enumerate(((-.42,.39),(.42,.39),(-.42,-.39),(.42,-.39))):
            s.ball((x,y,.50),.37,VIOLET if i%2 else BLUE)
            travel=max(.13,1.1-(t-i*.37)*.49)
            start_x,start_y=x*(1+travel),y*(1+travel)
            s.ball((start_x-.065,start_y,.86),.091,TEAL)
            s.ball((start_x+.065,start_y,.86),.091,TEAL,
                   label="Oxygen (O₂)" if i==1 else None)
        return
    row=[(-1.44,.38),(-.33,-.57),(.72,.61),(1.39,-.38)]
    for i,(x,y) in enumerate(row):
        shift=.30*math.sin(t*1.6+i)
        color = PINK if slug=="beta-thalassemia" and i in (1,3) else RED
        s.cell((x+shift,y+.24*math.sin(t+i),-.53+.35*i),.64,t+i,
               label="Red blood cell" if i==1 else None,color=color)
    if slug=="red-cells":
        for i in range(4):
            x=(-.6 + i*.38) + (.35*t if step==2 else 0)
            x=(x+1.65)%3.3-1.65
            y=.14+.34*math.cos(i*1.9+t*.8)
            for k in (-1,1):
                s.ball((x+k*.069,y,.87),.092,TEAL,label="Oxygen (O₂)" if i==1 and k==1 else None)
        if step==2:
            s.rod((-1.9,1.15,-.6),(1.9,1.15,-.6),.12,WALL)
            s.rod((-1.9,-1.14,-.6),(1.9,-1.14,-.6),.12,WALL)
    elif slug=="sickle-cell":
        center=(.05,-.1,.9)
        for i in range(16):
            a=math.pi*(.08+i*.84/15)
            radius=.071+.11*math.sin(a)
            s.ball((center[0]+.92*math.cos(a),center[1]+.48*math.sin(a),center[2]),radius,GOLD)
        s.anchors["Sickle-shaped cell"]=center


def immune(s,t,step,slug):
    s.begin(t,span=6.4,swing=.55)
    if slug=="white-cells":
        positions=[(-1.53,.88,0), (0,.88,0), (1.53,.88,0),(-.80,-.88,0),(.80,-.88,0)]
        names=["Neutrophil","Eosinophil","Basophil","Monocyte","Lymphocyte"]
        for i in (range(3) if step==0 else ([3] if step==1 else [4])):
            x,y,z=positions[i] if step==0 else (0,0,0)
            scale=.52 if step==0 else 1.1
            s.ball((x,y,z),scale,BLUE,label=names[i])
            lobes=(3,2,2,1,1)[i]
            for j in range(lobes):
                xx=x+(j-(lobes-1)/2)*scale*.43
                s.ball((xx,y+.11*math.sin(j+t),z+scale*.75),scale*(.34 if lobes>1 else .64),VIOLET)
            if i in (1,2):
                for j,(dx,dy) in enumerate(DOTS[:10]):
                    s.ball((x+dx*.40,y+dy*.40,z+.42),.059,PINK if i==1 else VIOLET)
    else:
        radius=1.17
        s.ball((0,-.1,-.38),radius,BLUE,label="White blood cell")
        s.ball((.13,-.12,.48),.73,VIOLET,label="Nucleus")
        if slug=="cbc-and-all":
            for i in range(7):
                x,y=DOTS[i]
                s.cell((x*1.7,y*1.75,-.7),.38,t+i)
        else:
            # Separate schematic particles from the host cell.
            for i in range(3):
                x=(i-1)*1.3+.12*math.sin(t+i)
                s.ball((x,1.38+.17*math.sin(t+i),.44),.19,PINK,
                       label=("Virus (schematic)" if i==1 else None))


def wound(s,t,step,slug):
    s.begin(t,span=6.3,swing=.32)
    s.object("sphere",(0,0,-.83),(2.2,1.28,.25),WALL)
    for y in (-1.06,1.06):
        for left,right in ((-2.0,-.52),(.52,2.0)) if y>0 else ((-2,2),):
            s.rod((left,y,-.42),(right,y,-.42),.22,WALL)
    s.anchors["Vessel injury"]=(0,1.06,-.4)
    for i in range(6):
        x=((i*.74+t*.69)%4)-2
        s.cell((x,-.36+.18*math.sin(t+i),-.28),.39,t+i)
    if step>0:
        for i,(x,y) in enumerate(DOTS[:12]):
            s.object("sphere",(x*.54,1.05+y*.28,min(t*.17,.4)),(.15,.075,.10),GOLD,
                     t+i,.42,label="Platelet plug" if i==3 else None)
    if step==2 and slug=="hemostasis":
        for i in range(9):
            height=.80+i*.054
            s.rod((-.55,height,-.20),(.58,1.28-i*.042,.34),.022,CREAM)
            s.rod((-.48,1.30-i*.046,.28),(.52,height,-.12),.021,CREAM)
        s.anchors["Fibrin mesh"]=(.25,1.14,.30)


TYPING_PATTERNS = ((True, False, True), (True, False, True),
                   (False, True, False), (False, False, False))
TYPING_LABELS = ("Anti-A", "Anti-B", "Anti-D")


def sample_wells(s, t, step):
    s.begin(t, span=7.2, swing=.15, elevation=8.3)
    for i,(label,clumps) in enumerate(zip(TYPING_LABELS,TYPING_PATTERNS[step])):
        x=(i-1)*1.64
        s.object("tube",(x,0,0),(.69,.13,.69),LENS,label=label)
        s.object("tube",(x,.14,0),(.56,.036,.56),(.34,.046,.085))
        progress=min(1,max(0,(t-i*.3-.6)/1.5)) if clumps else 0
        progress=progress*progress*(3-2*progress)
        for n,(dx,dz) in enumerate(DOTS[:20]):
            # Four separate aggregates keep clumping recognizable in the well.
            gx=.23 if dx>0 else -.23
            gz=.23 if dz>0 else -.23
            px=x+.43*dx*(1-.72*progress)+gx*progress
            pz=.43*dz*(1-.72*progress)+gz*progress
            s.object("cell",(px,.23+n*.001,pz),(.059,.059,.059),PINK, t*.55+n,.3)


def typing(s,t,step,slug):
    s.begin(t,span=6.5,swing=.30)
    for i,label in enumerate(("Anti-A","Anti-B","Anti-D")):
        x=(i-1)*1.61
        s.object("tube",(x,0,0),(.64,.13,.64),LENS,label=label)
        s.object("tube",(x,.13,0),(.53,.031,.53),(.33,.052,.12))
        gathered=(i!=1 and step==2) or (i==0 and step==1)
        contraction=max(.28,1-t*.36) if gathered else 1
        for dx,dz in DOTS[:16]:
            s.ball((x+dx*.35*contraction,.20,dz*.35*contraction),.048,PINK)
    if slug=="transfusions":
        s.cell((0,1.33,0),.72,t,label="Donor red cell")


def epo(s,t,step):
    s.begin(t,span=6.1,swing=.32)
    if step==0:
        for x in (-.84,.84):
            s.object("sphere",(x,0,0),(.58,1.04,.43),RED,0,.28*x,label="Kidney" if x<0 else None)
            s.ball((x*.64,.16,.30),.28,WALL)
    elif step==1:
        s.object("tube",(0,0,-.2),(.64,1.56,.58),CREAM,0,.55,label="Red bone marrow")
        s.object("tube",(0,0,.24),(.43,1.28,.31),RED,0,.55)
    else:
        for i,(dx,dy) in enumerate(DOTS[:8]):
            s.cell((dx*1.8,dy*1.55,.2*math.sin(i)),.38,t+i,label="More red cells" if i==0 else None)
    for i in range(4):
        y=1.18-((t*.67+i*.44)%2.4)
        s.ball((1.47+.14*math.sin(y*2),y,.50),.11,TEAL,label="EPO signal" if i==1 else None)


def render_shot(s,slug,step,t):
    if slug=="hematocrit":
        tube(s,t,step)
    elif slug in ("red-cells","beta-thalassemia","sickle-cell"):
        flow(s,t,step,slug)
    elif slug in ("white-cells","cbc-and-all","mono-and-hiv"):
        immune(s,t,step,slug)
    elif slug in ("hemostasis","hemophilia"):
        wound(s,t,step,slug)
    elif slug=="abo-and-rh":
        s.begin(t,span=5.8,swing=.35)
        s.cell((0,0,0),1.18,t*.4,label="Red blood cell")
        for i in range(8):
            angle=i*math.tau/8+t*.3
            x,y=.94*math.cos(angle),.92*math.sin(angle)
            color=GOLD if i%2==0 else TEAL
            if step==2:
                color=TEAL
            s.ball((x,y,.49),.13,color,label=("A antigen" if i==0 else "B antigen" if i==1 else None)
                   if step==0 else ("D antigen" if i==0 else None))
    elif slug=="blood-typing":
        sample_wells(s,t,step)
    elif slug=="transfusions":
        typing(s,t,step,slug)
    else:
        epo(s,t,step)
