"""Generate small timing references from event geometry, independent of the native renderer."""
import argparse
import hashlib
import math
from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageSequence

WIDTH, HEIGHT = 384, 216
SCALE = HEIGHT / 2
FPS = 25


def point(x, y):
    return round(WIDTH / 2 + x * SCALE), round(HEIGHT / 2 - y * SCALE)


def ball(draw, x, y, radius, color):
    a, b = point(x, y)
    draw.ellipse((a - radius, b - radius, a + radius, b + radius), fill=color)


def ease(u):
    u = max(0, min(u, 1))
    return u * u * (3 - 2 * u)


def water(draw, t):
    contact = 0.56
    age = t - contact
    cx, cy = point(0, -.24)
    if age < 0:
        ball(draw, 0, -.24 + 2.6 * (contact ** 2 - t ** 2), 8 * ease(t / .12), "#deffff")
        return
    for lag in (0, .18, .31):
        if age > lag:
            r = 107 * (age - lag) + 2
            strength = math.exp(-1.14 * (age - lag))
            draw.ellipse((cx - r, cy - .44 * r, cx + r, cy + .44 * r),
                         outline=(12, int(28 + 160 * strength), int(46 + 175 * strength)), width=2)
    for i in range(14):
        peak = 1.36 + .35 * math.sin(i * 3.3)
        height = peak * age - 2.6 * age * age
        if height > 0:
            angle = 2.4 * i
            r = .08 + .92 * age
            ball(draw, r * math.cos(angle), -.24 + height + .44 * r * math.sin(angle), 2, "#9affff")


def feather(draw, t):
    # Positions from a reduced drag and angular response study at half-second intervals.
    anchors = [(-.25, 2.14, 0), (-.42, 1.92, -.04), (-.2, 1.53, -.59), (.85, .86, 0),
               (1.25, .54, .55), (.39, .04, .31), (-.42, -.26, -.48), (0, -.73, -.3),
               (.52, -1.13, .54), (-.25, -1.59, .33), (-1.18, -1.84, -.37)]
    i = int(2 * t)
    u = t * 2 - i
    controls = (anchors[max(0, i-1)], anchors[i], anchors[i+1], anchors[min(10, i+2)])
    x, y, angle = [a + (b-a) * ease(u) + .5*u*(1-u)*((b-before)*(1-u) - (after-a)*u)
                   for before, a, b, after in zip(*controls)]
    axis = complex(math.cos(angle), math.sin(angle))
    center = complex(x, y) / 3.1
    for side in (-1, 1):
        for j in range(48):
            s = j / 47
            base = center + axis * complex(1.15 * (s - .53), .08 * math.sin(s * 3 - t * 3))
            root = point(base.real, base.imag)
            width = side * .17 * math.sin(s * math.pi) ** .7 * (.72 + .25 * math.sin(3*t - s))
            tip = base + axis * complex(.18 * (1-s), width)
            draw.line((root, point(tip.real, tip.imag)), fill="#b3efff" if side == 1 else "#d4a573")


def stream(draw, t):
    for k in range(100):
        birth = 2.35 * (k / 100) ** 1.1
        age = t - birth
        if not 0 < age < 2.85:
            continue
        points = []
        for i in range(25):
            a = age - i * .027
            if a < 0:
                break
            x = -1.68 + a * 1.22 + .12 * math.sin(2.7 * a)
            y = .29 * math.sin(2.4 * x - 1.6 * (birth + a))
            r = .38 + .064 * math.sin(k * 8)
            y += r * math.cos(3.35 * a + k * math.pi + .3 * math.sin(5 * birth))
            points.append(point(x, y))
        ink = "#ff9957" if k % 2 else "#4acdda"
        if len(points) > 1:
            draw.line(points, ink)
        px, py = points[0]
        draw.ellipse((px-1, py-1, px+1, py+1), "#fff4dd")


def lightning(draw, t):
    for i in range(12):
        x = int((i*38 + t*27 + 7*math.sin(i+t*2)) % 420)
        draw.ellipse((x-31, -13, x+33, 19+round(6*math.cos(t+i))), "#263357")
    draw.rectangle((0, 171, WIDTH, HEIGHT), "#081429")
    for event, strike in enumerate((.88, 2.63)):
        dt = t - strike
        if not -.25 < dt < .69:
            continue
        rng = random.Random(37 + event)
        x = -.5 + event
        path = [point(x, 1)]
        for i in range(60):
            x += rng.gauss(0, .041)
            path.append(point(x, 1 - .026 * (i + 1)))
        n = min(60, int(60 * ((dt + .25) / .25) ** 1.3))
        if n < 1:
            continue
        glow = max(math.exp(-max(dt, 0)*7), .65*math.exp(-abs(dt-.18)*26)) if dt >= 0 else .16
        for index in range(7, n, 9):
            rng = random.Random(100*event + index)
            branch = [path[index]]
            side = rng.choice((-1, 1))
            for j in range(min(n-index, 21)):
                x, y = branch[-1]
                branch.append((x+rng.randrange(-3, 9)*side, y+rng.randrange(-2, 6)))
            draw.line(branch, (32, 52, int(68+125*glow)))
        draw.line(path[:n+1], (43, 66, 103), 1)
        if dt >= 0:
            first = max(0, int(60 * (1 - dt/.045)))
            draw.line(path[first:], (int(29+226*glow), int(45+210*glow), int(65+190*glow)), 3)


def fountain(draw, t):
    # A sustained jet and a separate short pulse, with a little over 1 m of lateral travel.
    y0 = -.48
    draw.line((point(-1.8, y0), point(1.8, y0)), "#467b95", width=2)
    rng = random.Random(37)
    for onset in (.02, .32, .62, 2.27):
        for i in range(21):
            age = t - onset - i / 70
            vy = rng.uniform(6.12, 7.47)
            vx = rng.uniform(-1.7, 1.7)
            if age <= 0:
                continue
            y = y0 + .42 * age * (vy - 4.905 * age)
            if y > y0:
                x = .42 * age * vx
                ball(draw, x, y, 2 * ease(age/.08) * ease((1.34-age)/.55), "#77d6ff")


STUDIES = {"Water": (4, water), "Feather": (5, feather),
           "Stream": (5, stream), "Lightning": (4, lightning), "Fountain": (5, fountain)}


def generate(name, output):
    duration, render = STUDIES[name]
    frames = []
    for index in range(duration * FPS):
        frame = Image.new("RGB", (WIDTH, HEIGHT), "#0c1c2e")
        render(ImageDraw.Draw(frame), index / FPS)
        frames.append(frame)
    frames[0].save(output, save_all=True, append_images=frames[1:], optimize=False,
                   disposal=2, duration=1000 // FPS, loop=0)


def timeline(path):
    digest = hashlib.sha256()
    milliseconds = 0
    with Image.open(path) as movie:
        for frame in ImageSequence.Iterator(movie):
            ms = frame.info["duration"]
            digest.update(ms.to_bytes(4, "big"))
            digest.update(frame.convert("RGB").tobytes())
            milliseconds += ms
    return milliseconds, digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=STUDIES)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    target = args.output
    target.mkdir(parents=True, exist_ok=False)
    results = []
    for label in ("first", "second"):
        path = target / f"{label}.gif"
        generate(args.name, path)
        results.append(timeline(path))
    if results[0] != results[1] or results[0][0] != 1000 * STUDIES[args.name][0]:
        raise ValueError(f"Motion study mismatch {results}")
    print(args.name, *results[0])


if __name__ == "__main__":
    main()
