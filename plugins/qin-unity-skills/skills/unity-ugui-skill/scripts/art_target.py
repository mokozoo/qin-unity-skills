"""Build a neutral guide and a transparent inspection layer from mounted Canvas rectangles."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

COLORS = {"surface": "#30353f", "art": "#525b67", "reserve": "#202630",
          "control": "#b8bec8", "value": "#77818e"}
LINES = {"surface": "#b1afff", "art": "#60e4ca", "reserve": "#ffab7c",
         "control": "#ffda73", "value": "#7ecfff"}


def validate(layout):
    """Coordinates are integer design pixels from the top left of the active root."""
    canvas = layout.get("canvas")
    if not isinstance(canvas, list) or len(canvas) != 2 or any(type(n) is not int or not 0 < n <= 16384 for n in canvas):
        raise ValueError("Invalid canvas size")
    regions = layout.get("regions")
    if not isinstance(regions, list) or not regions:
        raise ValueError("Missing regions")
    controls = []
    ids = set()
    for region in regions:
        key = region.get("id")
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]{0,95}", key) or key in ids:
            raise ValueError(f"Invalid or duplicate id {key}")
        ids.add(key)
        if region.get("role") not in COLORS or region.get("shape", "rect") not in ("rect", "ellipse"):
            raise ValueError(f"Unknown role or shape for {key}")
        box = region.get("box")
        if not isinstance(box, list) or len(box) != 4 or any(type(n) is not int for n in box):
            raise ValueError(f"Invalid rectangle for {key}")
        x, y, w, h = box
        if min(x, y) < 0 or min(w, h) <= 0 or x+w > canvas[0] or y+h > canvas[1]:
            raise ValueError(f"Outside canvas or empty: {key}")
        # Supply only independent hit owners of this active layer. Decorations may overlap.
        if region["role"] == "control":
            for other in controls:
                a, b, c, d = other["box"]
                if x < a+c and a < x+w and y < b+d and b < y+h:
                    raise ValueError(f'Overlapping controls: {other["id"]}, {key}')
            controls.append(region)


def fingerprint(layout):
    validate(layout)
    return sha256(json.dumps(layout, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def svg(layout, *, overlay=False):
    """Preserve paint order and omit text from the generation image."""
    validate(layout)
    width, height = layout["canvas"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">']
    if not overlay:
        parts.append('<rect width="100%" height="100%" fill="#171c23"/>')
    for region in layout["regions"]:
        x, y, w, h = region["box"]
        role = region["role"]
        color = LINES[role] if overlay else COLORS[role]
        if region.get("shape") == "ellipse":
            shape = f'ellipse cx="{x+w/2:g}" cy="{y+h/2:g}" rx="{w/2:g}" ry="{h/2:g}"'
        else:
            shape = f'rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(12, w//6, h//6)}"'
        line = color if overlay else "#12161d"
        opacity = "0.12" if overlay else "1"
        parts.append(f'<{shape} id="{region["id"]}" fill="{color}" fill-opacity="{opacity}" stroke="{line}" stroke-width="3"/>')
    return "".join(parts) + "</svg>\n"


def compare(expected, measured, *, tolerance=0):
    """Report missing, extra, reassigned or moved regions in design pixels."""
    validate(expected)
    validate(measured)
    if type(tolerance) is not int or tolerance < 0:
        raise ValueError("Expected a nonnegative pixel tolerance")
    if expected["canvas"] != measured["canvas"]:
        raise ValueError("Canvas mismatch")
    a, b = ({r["id"]: r for r in layout["regions"]} for layout in (expected, measured))
    changes = {}
    for key in sorted(a.keys() | b.keys()):
        if key not in a or key not in b or any(a[key].get(k) != b[key].get(k) for k in ("role", "shape")):
            changes[key] = "added" if key not in a else "missing" if key not in b else "changed"
        else:
            delta = [v-u for u, v in zip(a[key]["box"], b[key]["box"])]
            if max(map(abs, delta)) > tolerance:
                changes[key] = delta
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    spec = json.loads(args.input.read_text(encoding="utf-8"))
    identity = fingerprint(spec)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, inspection in (("guide", False), ("overlay", True)):
        (args.output / (name + ".svg")).write_text(svg(spec, overlay=inspection), encoding="utf-8")
    print(identity)
