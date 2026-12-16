"""Build the editable motion targets. This module has no Unity input."""
from random import Random
from math import sin, cos, pi, exp
import hashlib
from PIL import Image, ImageDraw, ImageSequence

NAMES = ("Tide", "Ward", "Gate")
TAU = 2*pi


def ease(t, start, end):
    x = max(0, min(1, (t-start)/(end-start)))
    return x*x*(3-2*x)


def tide(draw, t, w, point, ring):
    # Planar healing seal. Convergence, impulse, delayed bloom and residual waves.
    for j in range(3):
        pts = []
        for k in range(80):
            u = k/79
            r = 2.24-1.97*ease(t-.64*u, 0, 1.04)
            phase = j*TAU/3+4.6*(t-.6*u)+.36*sin(3*t)-1
            pts.append(point(r*cos(phase), r*sin(phase)))
        draw.line(pts, w((63,225,219),1-ease(t,1.25,1.86)), 3)
        draw.ellipse((*[x-3 for x in pts[0]], *[x+3 for x in pts[0]]), w((255,239,160),1-ease(t,1.3,1.7)))
    for j in range(3):
        age = t-.92-.25*j
        if age>0:
            ring(.1+2.2*age,1,w((34,157,223),ease(age,0,.12)*(1-ease(age,.65,1.08))))
    for j in range(12):
        f = ease(t,.92+.06*(j%2),1.60+.16*(j%2))*(1-.85*ease(t,2.7,3.4))
        r = (1.8 if j%2 else 1.3)*f*(1+.05*sin(t*6+j))
        a = TAU*j/12+.18*sin(t*2)
        pts=[point(r*u*cos(a)-k*r*sin(pi*u)*.21*sin(a), r*u*sin(a)+k*r*sin(pi*u)*.21*cos(a))
             for k in (-1,1) for u in ([i/24 for i in range(25)] if k<0 else [1-i/24 for i in range(25)])]
        draw.line(pts,w((85,255,194),f),2)
    e = ease(t,1.08,1.46)*(1-ease(t,2.48,3.12))
    for x,y in ((.33,0),(0,.33)):
        draw.line((point(-x*e,-y*e),point(x*e,y*e)),w((255,234,130),e),5)


def create(folder, name):
    file = folder/(name+".gif")
    frames=[]
    for k in range(90):
        t = k/25
        image = Image.new("RGB",(384,240),(5,10,24))
        draw = ImageDraw.Draw(image)
        def point(x,y):
            return (192+40*x,120-40*y)
        def ring(r,s,c):
            draw.ellipse((point(-r,r*s),point(r,-r*s)),outline=c,width=2)
        def weight(col,strength=1):
            v = ease(t,0,.42)*(1-ease(t,2.78,3.49))*strength
            return tuple(round(b+(a-b)*v) for a,b in zip(col,(5,10,24)))
        globals()[name.lower()](draw,t,weight,point,ring)
        frames.append(image)
    frames[0].save(file, save_all=True, append_images=frames[1:], duration=40, loop=0, optimize=False)
    digest = hashlib.sha256()
    with Image.open(file) as gif:
        duration=0
        for im in ImageSequence.Iterator(gif):
            digest.update(im.convert("RGB").tobytes())
            duration+=im.info["duration"]
            digest.update(str(im.info["duration"]).encode())
        if duration!=3600:
            raise ValueError("Wrong duration")
    return digest.hexdigest()

def ward(draw,t,w,point,ring):
    # The camera is elevated. Twelve bases orbit in XZ and grow at different speeds.
    strength = ease(t,.34,1.05)*(1-ease(t,2.72,3.44))
    ring(2.14*strength,.31,w((99,180,245),strength))
    for j in range(12):
        a=j*TAU/12+.43*sin(t*1.5)
        f=ease(t,.28+.04*j,1.03+.04*j)*(1-ease(t,2.61+j*.022,3.38))
        x=1.84*cos(a)
        y=-1.32+.58*sin(a)
        h=(1.68+.38*cos(j*2.45)+.08*sin(t*4+j))*f
        poly=[point(x-.16*f,y),point(x-.27*f,y+.72*h),point(x+.25*cos(a)*f,y+h),point(x+.26*f,y+.62*h),point(x+.14*f,y)]
        draw.polygon(poly,w((66,112,226),f),w((193,234,255),f))
    f=ease(t,.78,1.45)*(1-ease(t,2.57,3.2))
    draw.ellipse((point(-1.55*f,1.76*f),point(1.55*f,-1.34*f)),outline=w((120,225,255),f),width=2)
    for j in range(6):
        a=j*TAU/6+.42*sin(3*t)
        draw.line((point(0,.21),point(.8*cos(a)*f,.21+.8*sin(a)*f)),w((203,251,255),f),3)

def gate(draw,t,w,point,ring):
    f = ease(t,.12,1.06)*(1-ease(t,2.73,3.42))
    r=1.94*f*(1+.036*sin(7*t))
    for j in range(7):
        u=(t*.78+.15*j)%1
        s=r*(.14+.86*(1-u)**2)
        draw.ellipse((point(-.76*s,s),point(.76*s,-s)),outline=w((164,91,255),f*sin(pi*u)))
    for j in range(3):
        a=2.2*t+.52*sin(3*t)+j*TAU/3
        pts=[point(.76*r*cos(a-u/40),r*sin(a-u/40)) for u in range(66)]
        draw.line(pts,w((255,163,51),f),4)
    for event in range(13):
        u=(t-.65-event*.172)/.25
        if 0<u<1:
            a=2.2*t+.52*sin(3*t)+event*TAU/3
            p0=(.76*r*cos(a),r*sin(a))
            p1=(.76*r*cos(a+TAU/3),r*sin(a+TAU/3))
            pts=[]
            rng=Random(919+event)
            noise=[rng.uniform(-1,1) for _ in range(50)]
            for j in range(1+int(48*ease(u,0,.38))):
                b=j/48
                q=.22*sin(pi*b)*(noise[j//8]+.7*noise[13+j//3]+.4*noise[j])
                pts.append(point(p0[0]*(1-b)+p1[0]*b+q,p0[1]*(1-b)+p1[1]*b-q*.58))
            if len(pts)>1:
                c=w((255,235,157),ease(u,0,.28)*(1-ease(u,.4,1)))
                draw.line(pts,c,2)
                if len(pts)>27:
                    x,y=pts[22]
                    draw.line([(x+(192-x)*k/21+noise[k]*2,y+(120-y)*k/23+noise[k+3]*3) for k in range(13)],c)
