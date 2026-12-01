from manim import *
config.pixel_width=540
config.pixel_height=960
config.frame_width=9
config.frame_height=16
config.frame_rate=30
config.background_color='#101827'
class HairCell(Scene):
    def construct(self):
        title=Text('From motion to signal',font_size=44).move_to(UP*5)
        base=Line(LEFT*3.4,RIGHT*3.4,color=BLUE).shift(DOWN*.7)
        cells=VGroup(*[RoundedRectangle(width=.7,height=1.9,corner_radius=.23,fill_color='#d99b72',fill_opacity=1,stroke_color='#ffd9ad').move_to([x,.3,0]) for x in [-2.6,-1.3,0,1.3,2.6]])
        hairs=VGroup(*[Line([x+j*.13,1.25,0],[x+j*.13,1.8+abs(j)*.10,0],color=YELLOW,stroke_width=4) for x in [-2.6,-1.3,0,1.3,2.6] for j in [-2,-1,0,1,2]])
        fibers=VGroup(*[Line([x,-.7,0],[0,-3,0],color=TEAL,stroke_width=4) for x in [-2.6,-1.3,0,1.3,2.6]])
        caption=Text('Hair cells activate nerve fibers',font_size=31).move_to(DOWN*5)
        self.add(title,base,cells,hairs,fibers,caption)
        self.play(Rotate(hairs,angle=.16,about_point=UP*1.25),run_time=.6)
        self.play(Rotate(hairs,angle=-.32,about_point=UP*1.25),run_time=.6)
        self.play(Rotate(hairs,angle=.16,about_point=UP*1.25),run_time=.6)
        dots=VGroup(*[Dot(f.get_start(),color=GREEN,radius=.12) for f in fibers]);self.add(dots)
        self.play(*[MoveAlongPath(d,f) for d,f in zip(dots,fibers)],run_time=1.5)
        self.wait(.7)
