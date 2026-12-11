"""Real-time 3D teaching renderer with a software EGL fallback."""

import math

import moderngl
import numpy as np
from PIL import Image

WIDTH, HEIGHT = 480, 600
ORIGIN = (120, 256)
RED = (.83, .078, .12)
PINK = (.99, .34, .30)
GOLD = (.95, .60, .17)
TEAL = (.12, .86, .78)
BLUE = (.19, .62, .98)
VIOLET = (.61, .32, .91)
CREAM = (.95, .90, .69)


def unit(vector):
    vector = np.asarray(vector)
    return vector / np.linalg.norm(vector)


def revolve(profile, steps=40):
    vertices = []
    for j, (radius, height) in enumerate(profile):
        dr, dy = np.subtract(profile[min(j + 1, len(profile)-1)], profile[max(j-1, 0)])
        normal = unit((dy, -dr))
        for i in range(steps):
            angle = i * math.tau / steps
            x, z = math.cos(angle), math.sin(angle)
            vertices.append((radius*x,height,radius*z,normal[0]*x,normal[1],normal[0]*z))
    indices = []
    for j in range(len(profile)-1):
        for i in range(steps):
            a,b=j*steps+i,j*steps+(i+1)%steps
            indices.extend((a,a+steps,b,b,a+steps,b+steps))
    return np.asarray(vertices,dtype="f4"),np.asarray(indices,dtype="i4")


class Scene:
    def __init__(self):
        self.ctx = moderngl.create_standalone_context(backend="egl")
        self.buffer = self.ctx.simple_framebuffer((WIDTH,HEIGHT),components=3)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.program = self.ctx.program(
            vertex_shader="""
                #version 330
                in vec3 pos; in vec3 norm;
                uniform mat4 transform, model;
                out vec3 n, p;
                void main() {
                    vec4 world=model*vec4(pos,1.0);
                    p=world.xyz;
                    n=transpose(inverse(mat3(model)))*norm;
                    gl_Position=transform*world;
                }
            """,
            fragment_shader="""
                #version 330
                in vec3 n,p; uniform vec3 tint, eye; out vec4 pixel;
                void main() {
                    vec3 normal=normalize(n), view=normalize(eye-p);
                    vec3 key=normalize(vec3(-0.45,0.8,0.62));
                    vec3 fill=normalize(vec3(0.75,0.2,-0.55));
                    float diffuse=max(dot(normal,key),0.0);
                    float edge=pow(1.0-max(dot(normal,view),0.0),2.8);
                    float shine=pow(max(dot(normal,normalize(key+view)),0.0),26.0);
                    vec3 color=tint*(0.32+0.72*diffuse+0.30*max(dot(normal,fill),0.0))
                        + vec3(0.32,0.43,0.56)*edge*0.38 + 0.42*shine;
                    pixel=vec4(clamp(color,0.0,1.0),1.0);
                }
            """)
        sphere=[(max(.0001,math.sin(i*math.pi/22)),-math.cos(i*math.pi/22)) for i in range(23)]
        red_cell=[(.001,-.11),(.30,-.115),(.55,-.155),(.75,-.225),(.90,-.225),(1,-.14),
                  (1.03,0),(1,.14),(.90,.225),(.75,.225),(.55,.155),(.30,.115),(.001,.11)]
        tube=[(.001,-1),(.93,-1),(1,-.92),(1,.92),(.93,1),(.001,1)]
        self.meshes={}
        for name,profile in [("sphere",sphere),("cell",red_cell),("tube",tube)]:
            vertices,indices=revolve(profile)
            self.meshes[name]=self.ctx.vertex_array(
                self.program,[(self.ctx.buffer(vertices.tobytes()),"3f 3f","pos","norm")],
                self.ctx.buffer(indices.tobytes()))
        self.anchors={}

    def begin(self, time, span=6.0, target=(0,0,0), swing=.33, elevation=2.2):
        angle=swing*math.sin(time*.45)
        eye=np.array((7*math.sin(angle),elevation+0.32*math.sin(time*.7),7*math.cos(angle)))+target
        forward=unit(np.asarray(target)-eye)
        right=unit(np.cross(forward,(0,1,0)))
        up=np.cross(right,forward)
        rotation=np.asarray([right,up,-forward])
        view=np.eye(4)
        view[:3,:3]=rotation
        view[:3,3]=-rotation@eye
        aspect=WIDTH/HEIGHT
        projection=np.diag((2/(span*aspect),2/span,-2/19.9,1.0))
        projection[2,3]=-20.1/19.9
        self.transform=projection@view
        self.program["transform"].write(self.transform.astype("f4").T.tobytes())
        self.program["eye"].value=tuple(eye)
        self.buffer.use()
        self.buffer.clear(11/255,21/255,36/255,1)
        self.anchors.clear()

    def object(self, mesh, position, scale, color, angle=0, tilt=0, label=None):
        c,s=math.cos(angle),math.sin(angle)
        u,v=math.cos(tilt),math.sin(tilt)
        rotation=np.asarray(((c,0,s),(0,1,0),(-s,0,c)))@np.asarray(((1,0,0),(0,u,-v),(0,v,u)))
        model=np.eye(4)
        model[:3,:3]=rotation@np.diag(scale)
        model[:3,3]=position
        self.program["model"].write(model.astype("f4").T.tobytes())
        self.program["tint"].value=color
        self.meshes[mesh].render()
        if label:
            self.anchors[label]=position

    def ball(self, position, radius, color, label=None):
        self.object("sphere",position,(radius,)*3,color,label=label)

    def cell(self, position, size, time, label=None, color=RED):
        self.object("cell",position,(size,)*3,color,time*.8,.9+math.sin(time*.85)*.65,label)

    def rod(self, a, b, radius, color):
        a,b=np.array(a),np.array(b)
        delta=b-a
        direction=unit(delta)
        tilt=math.acos(max(-1,min(1,direction[1])))
        angle=math.atan2(direction[0],direction[2])
        self.object("tube",(a+b)/2,(radius,np.linalg.norm(delta)/2,radius),color,angle,tilt)

    def image(self):
        return Image.frombytes("RGB",(WIDTH,HEIGHT),self.buffer.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    def screen(self, anchor):
        x,y,_,_=self.transform@(*anchor,1)
        return ORIGIN[0]+(x+1)*WIDTH/2,ORIGIN[1]+(1-y)*HEIGHT/2
