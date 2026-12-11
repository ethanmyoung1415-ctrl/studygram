"""Worked-example panels for the CBC, inheritance, and blood typing reels."""

from compose import INK, MINT, WHITE, typeface

PANEL = "#192c40"
LINE = "#526e89"
LOW = "#ffaaa2"
MUTED = "#adc4db"
BIG = typeface(37, True)
LABEL = typeface(24, True)
SMALL = typeface(21)

BETTY = [
    ("Red cells", "3.0 million/µL", "3.5–5.5", "Low"),
    ("Hemoglobin", "11.2 g/dL", "13–18", "Low"),
    ("Hematocrit", "45%", "45–52%", "At lower limit"),
]
TEDDY = [
    ("Total WBC", "9.5 K/µL", "4.5–11", "In range"),
    ("Lymphocytes", "73%", "20–40%", "High"),
]
FREDDY = [
    ("Hemoglobin", "5.6 g/dL", "13–18", "Low"),
    ("Hematocrit", "34%", "45–52%", "Low"),
]
GRIDS = [
    (("A", "a"), ("A", "a"), ("AA", "Aa", "Aa", "aa"), (3,), "1 affected out of 4 · 25%"),
    (("Xᴺ", "Xʰ"), ("Xᴺ", "Y"), ("XᴺXᴺ", "XᴺXʰ", "XᴺY", "XʰY"), (3,), "1 affected son out of 2 · 50%"),
    (("A", "A"), ("A", "O"), ("AA", "AA", "AO", "AO"), (0,1,2,3), "4 out of 4 have type A · 100%"),
]


def center(draw, x, y, text, face=LABEL, color=WHITE):
    draw.text((x,y),text,font=face,fill=color,anchor="mm")


def card(draw, x1, y1, x2, y2, color=PANEL):
    draw.rounded_rectangle((x1,y1,x2,y2),radius=14,fill=color,outline=LINE,width=2)


def cbc(draw, rows, tick, footer):
    headers = ("Test", "Sample", "Example range", "Reading")
    positions = (122,295,463,621)
    for x,text in zip(positions,headers):
        center(draw,x,361,text,SMALL,MUTED)
    for i,(title,value,interval,status) in enumerate(rows):
        y=410+i*92
        card(draw,35,y-31,685,y+31)
        for x,text in zip(positions,(title,value,interval)):
            center(draw,x,y,text,SMALL)
        if tick >= .6+i*1.05:
            center(draw,621,y,status,SMALL,LOW if status in ("Low","High") else MINT)
    if footer and tick >= 2:
        center(draw,360,733,footer,LABEL,MINT)


def grid(draw, data, tick):
    cols,rows,cells,focus,result=data
    for i,col in enumerate(cols):
        center(draw,307+i*156,356,col,BIG,MINT)
    for i,row in enumerate(rows):
        center(draw,199,434+i*117,row,LABEL,MINT)
    for i,value in enumerate(cells):
        x=234+(i%2)*156
        y=383+(i//2)*117
        revealed=tick>=.7+i*.46
        card(draw,x,y,x+144,y+102,"#25554e" if revealed and i in focus else PANEL)
        if revealed:
            center(draw,x+72,y+51,value,BIG)
    if tick>=2.45:
        center(draw,360,686,result,LABEL,MINT)


def typing(draw, step, tick):
    if step==0:
        for i,(reagent,clumps) in enumerate((("Anti-A",False),("Anti-B",True),("Anti-D",True))):
            x=140+220*i
            center(draw,x,364,reagent)
            draw.ellipse((x-70,418,x+70,558),fill="#492637",outline=LOW,width=4)
            progress=max(0,min(1,(tick-.65-i*.40)/1.25))
            spread=1-.78*progress if clumps else 1
            for index in range(16):
                row,col=divmod(index,4)
                px=x+(col-1.5)*23*spread
                py=488+(row-1.5)*24*spread
                draw.ellipse((px-7,py-5,px+7,py+5),fill=LOW)
            if tick>=1.85+i*.40:
                center(draw,x,599,"Clumps" if clumps else "Smooth",SMALL,MINT)
        if tick>=3:
            center(draw,360,704,"Type B positive",BIG,MINT)
    elif step==1:
        center(draw,360,360,"Recipient · B+",BIG)
        for i,blood_type in enumerate(("B+","B−","O+","O−","A+")):
            x=66+(i%3)*206
            y=412+(i//3)*108
            revealed=tick>=.65+i*.46
            allowed=i<4
            card(draw,x,y,x+181,y+89,"#25554e" if revealed and allowed else "#542b3b" if revealed else PANEL)
            center(draw,x+90,y+31,blood_type,BIG)
            if revealed:
                center(draw,x+90,y+67,"Compatible" if allowed else "A antigen",SMALL,MINT if allowed else LOW)
    else:
        for i,name in enumerate(("Draw blood","Screen the donation","Separate components")):
            y=365+i*117
            card(draw,102,y,618,y+84)
            if tick>=i*.8:
                center(draw,360,y+42,name,LABEL,MINT)


def draw_example(draw, slug, step, tick):
    if slug=="blood-typing":
        read_typing_wells(draw,step,tick)
    elif slug=="reading-a-cbc":
        cbc(draw,BETTY,tick,"Low red cells + low hemoglobin → anemia pattern" if step==2 else "")
    elif slug=="cbc-differential":
        if step<2:
            cbc(draw,TEDDY if step==0 else FREDDY,tick,
                "Sore throat + swollen lymph nodes" if step==0 else "Intermittent fever + shaking chills")
        else:
            for i,(name,details) in enumerate([
                ("Teddy","Normal total WBC · high lymphocyte percentage"),
                ("Freddy","Low hemoglobin · low hematocrit"),
            ]):
                y=367+i*147
                card(draw,48,y,672,y+114)
                center(draw,360,y+30,name,BIG)
                center(draw,360,y+77,details,SMALL,MINT)
    elif slug=="inheritance-practice":
        grid(draw,GRIDS[step],tick)
    elif slug=="extra-inheritance":
        examples=[
            (("D","d"),("d","d"),("Dd","dd","Dd","dd"),(0,2),"2 affected out of 4 · 50%"),
            (("D","d"),("D","d"),("DD","Dd","Dd","dd"),(3,),"1 unaffected out of 4 · 25%"),
            (("a","a"),("A","a"),("Aa","Aa","aa","aa"),(2,3),"2 affected out of 4 · 50%"),
            (("b","b"),("B","b"),("Bb","Bb","bb","bb"),(2,3),"2 severe · 2 mild"),
            (("Xᴺ","Xᴺ"),("Xʰ","Y"),("XᴺXʰ","XᴺXʰ","XᴺY","XᴺY"),(0,1),"All daughters are carriers"),
        ]
        grid(draw,examples[step],tick)
    elif slug=="abo-antibodies":
        if step<2:
            rows=[("A","A","Anti-B"),("B","B","Anti-A")] if step==0 else [
                ("AB","A and B","Neither"),("O","Neither","Anti-A and anti-B")]
            for x,text in zip((111,340,564),("Type","Red-cell antigens","Plasma antibodies")):
                center(draw,x,375,text,SMALL,MUTED)
            for i,row in enumerate(rows):
                y=430+i*108
                if tick>=i*.85:
                    card(draw,46,y-36,674,y+36)
                    for x,text in zip((111,340,564),row):
                        center(draw,x,y,text,LABEL,MINT if x==111 else WHITE)
        elif step==2:
            cbc(draw,[("Anti-A","Clumps","A antigen","Positive"),
                      ("Anti-B","Clumps","B antigen","Positive"),
                      ("Anti-D","Smooth","D antigen","Negative")],
                tick,"AB negative · choose Rh-negative red cells")
        else:
            grid(draw,(("A","B"),("O","O"),("AO","BO","AO","BO"),(0,1,2,3),
                       "Possible blood types · A or B"),tick)
    elif slug=="typing-practice":
        typing(draw,step,tick)
    else:
        return False
    return True


def read_typing_wells(draw, step, tick):
    """Show how the ABO wells and Rh well combine into a blood type."""
    reagents = ("Anti-A", "Anti-B", "Anti-D")
    antigens = ("A antigen", "B antigen", "Rh D antigen")
    positives = ((True, False, True), (True, False, True), (False, True, False), (False, False, False))
    result = ("", "A positive", "B negative", "O negative")[step]
    for i,(reagent,antigen,clumps) in enumerate(zip(reagents,antigens,positives[step])):
        y=360+i*124
        card(draw,46,y,674,y+104)
        center(draw,127,y+36,reagent,LABEL)
        center(draw,127,y+72,antigen,SMALL,MUTED)
        x=349
        cy=y+52
        draw.ellipse((x-44,cy-44,x+44,cy+44),fill="#492637",outline=LOW,width=3)
        time=max(0,tick-i*.37)
        spread=1-.81*min(1,max(0,(time-.2)/1.12)) if clumps else 1
        for n in range(16):
            row,col=divmod(n,4)
            dx=(col-1.5)*14*spread
            dy=(row-1.5)*14*spread
            if clumps:
                dx+=(2*(col//2)-1)*7*(1-spread)
                dy+=(2*(row//2)-1)*7*(1-spread)
            draw.ellipse((x+dx-4,cy+dy-4,x+dx+4,cy+dy+4),fill=LOW)
        if time>=1.35:
            center(draw,546,y+33,"Clumps" if clumps else "Smooth",LABEL,MINT)
            center(draw,546,y+71,"Antigen present" if clumps else "Antigen absent",SMALL,MUTED)
    if result and tick>=3.2:
        card(draw,135,765,585,853,"#25554e")
        center(draw,360,809,result,BIG,MINT)
    elif not result:
        center(draw,360,787,"Anti-D checks the Rh factor",LABEL,MINT)
