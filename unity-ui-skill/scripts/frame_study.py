"""Draw two small timing studies for the six UI frame responses before native replay."""
import hashlib
import math
from pathlib import Path
import random
import sys
from PIL import Image, ImageDraw, ImageSequence


def smooth(t):
    u = min(1, max(0, t))
    return u*u*(3-2*u)


def study(path):
    frames = []
    for k in range(80):
        t = k/20
        img = Image.new("RGB", (426, 254), "#0b1223")
        draw = ImageDraw.Draw(img)
        for index, tint in enumerate(("#ff8534", "#5ae4ff", "#c9acff", "#ffca58", "#55f1ce", "#fe4264")):
            x, y = 71 + index%3*142, 65 + index//3*126
            draw.rounded_rectangle((x-42,y-42,x+42,y+42), 9, fill="#1a263b", outline="#565f78")
            rng = random.Random(37+int(t*2) if index == 2 else 37)
            gate = smooth(t/.42)*smooth((4-t)/.57)
            for i in range(188):
                a = i*math.tau/188
                start = (x + 42*math.sin(a)/max(.76,abs(math.sin(a)),abs(math.cos(a))),
                         y - 42*math.cos(a)/max(.76,abs(math.sin(a)),abs(math.cos(a))))
                r = 1.9
                if index == 0:
                    h = (6+10*math.cos(a)+4*math.sin(a*17-t*6)) * gate
                    draw.line((start, (start[0]+4*math.sin(2*a+t*4),start[1]-max(0,h))), tint)
                if index == 1:
                    r = (3+i%6)*smooth((t-.2-(i%47)/34)/.55)*smooth((4-t)/.73)
                    if i%4 == 0:
                        draw.line((start,(start[0]+r*math.sin(a)*2,start[1]-r*math.cos(a)*2)), tint)
                if index == 2:
                    offset = rng.uniform(-4,4)
                    q = (start[0]+offset*math.sin(a), start[1]-offset*math.cos(a))
                    if i and i%47 < 47*smooth((t*2%1)/.29):
                        draw.line((last,q),tint)
                    last = q
                    continue
                if index == 3:
                    r = 6*max(0,math.cos(a-math.tau*smooth(t/4)))**18
                if index == 4 and i/188 > 1-smooth(t/4):
                    continue
                if index == 5:
                    r = 4*(.5+.5*math.cos(3*math.tau*t/4))**2
                if r*gate > .15:
                    px,py=start
                    draw.ellipse((px-r*gate,py-r*gate,px+r*gate,py+r*gate),tint)
        frames.append(img)
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=50,loop=0)
    digest=hashlib.sha256()
    with Image.open(path) as seq:
        for frame in ImageSequence.Iterator(seq):
            digest.update(frame.info["duration"].to_bytes(4,"big"))
            digest.update(frame.convert("RGB").tobytes())
    return digest.hexdigest()


if __name__ == "__main__":
    out=Path(sys.argv[1])
    out.mkdir()
    first,second=(study(out/f"{key}.gif") for key in ("a","b"))
    if first != second:
        raise RuntimeError("Timing studies changed")
    print(first)
