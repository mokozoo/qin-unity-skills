"""Check the Gold Panner single-line contract against original Unity replay captures."""

import argparse
import json
import math
import struct
import sys
from collections import Counter
from pathlib import Path

DISPLAYS = {1: "Outer", 2: "Inner"}
LOCALES = ("zh-Hans", "en", "es")


def verify_policy(policy):
    """Check the shipping defaults independently of the game's current replay expectations."""
    edges = policy["edgeActions"]
    for name, expected in (("duoOuterHeader", "single-row-at-camera"),
                           ("duoInnerHeader", "single-row-in-safe-area")):
        if edges.get(name) != expected:
            raise ValueError(f"{name} must be {expected}")
    profiles = policy["profiles"]
    if not profiles:
        raise ValueError("missing window profiles")
    for profile in profiles:
        if profile.get("header") not in ("single-row", "fit-row"):
            raise ValueError(f"{profile['id']} must start with a single header row")
    return len(profiles)


def check_frame(root, row, item, scene, group):
    if group != "iPad" and row["display"] != group:
        raise ValueError("wrong active display")
    width, height = item["width"], item["height"]
    frame = (root / row["file"]).resolve(strict=True)
    if root not in frame.parents or frame.suffix.lower() != ".png":
        raise ValueError("expected an original PNG under the capture directory")
    with frame.open("rb") as stream:
        header = stream.read(24)
    if (header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
            or header[16:] != struct.pack(">II", width, height)
            or (row["width"], row["height"]) != (width, height)):
        raise ValueError("wrong frame or viewport size")
    targets = ("AvatarButton", "StaminaCounter", "GameplayCoinCounter", "CoinsBalanceButton",
               "SettingsButton" if scene == "Main" else "BackToRiver")
    centers = []
    spans = []
    for name in targets:
        control, = (value for value in row["controls"] if value["name"] == name)
        box = control["box"]
        x, y, w, h = (box[key] for key in ("x", "y", "width", "height"))
        if (not control["visible"] or not control["ok"] or control["hit"] is False
                or not all(map(math.isfinite, (x, y, w, h))) or min(w, h) <= 0
                or min(x, y) < 0 or x + w > width + 1 or y + h > height + 1):
            raise ValueError(f"{name} hidden, offscreen or unresponsive")
        spans.append((x, x + w))
        centers.append(y + h / 2)
    if max(centers) - min(centers) > 2:
        raise ValueError(f"split header, center heights {[round(v, 1) for v in centers]}")
    if any(a[1] >= b[0] for a, b in zip(spans, spans[1:])):
        raise ValueError("overlapping or reordered header controls")
    review = row["headerReview"]
    if (not all(row[key] for key in ("passed", "topRow", "actionHits", "coinArtCentered"))
            or not all(review[key] for key in ("inline", "cornersAligned", "inkFits", "readable", "coinActionHit"))
            or review["expectedRow"] != "inline"):
        raise ValueError("native alignment, text or hit check failed")
    return frame


def verify(root):
    root = root.resolve(strict=True)
    fixture = json.loads((root / "screen-fixture.json").read_text(encoding="utf-8"))
    rows = json.loads((root / "responsive-profiles.json").read_text(encoding="utf-8"))
    observed = {row["stage"]: row for row in rows}
    if not fixture["headerRowReview"] or len(observed) != len(rows):
        raise ValueError("expected a header replay with unique stages")
    counts = Counter()
    errors = []
    frames = set()
    for item in fixture["cases"]:
        case = item["id"]
        group = "iPad" if case.startswith("ipad-") else DISPLAYS.get(item.get("display"))
        if not group:
            continue
        for scene in ("Main", "Game"):
            for locale in LOCALES:
                stage = f"{scene}-{locale}-{case}"
                try:
                    row = observed[stage]
                    if row["id"] != case or row["locale"] != locale:
                        raise ValueError("mislabeled stage")
                    frame = check_frame(root, row, item, scene, group)
                    if frame in frames:
                        raise ValueError("duplicate capture")
                    frames.add(frame)
                    counts[group] += 1
                except (KeyError, OSError, ValueError, TypeError) as error:
                    errors.append(f"{stage} {error}")
    if errors:
        raise ValueError(f"{len(errors)} failed stages\n" + "\n".join(errors[:10]))
    if set(counts) != {"Inner", "Outer", "iPad"}:
        raise ValueError("both Duo panels and clear iPads are required")
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, nargs="?", help="Unity shared-header capture directory")
    parser.add_argument("--policy", type=Path, help="Gold Panner ScreenLayouts.json or - for a Git blob on stdin")
    args = parser.parse_args()
    if not (args.policy or args.capture):
        parser.error("supply a capture, --policy, or both")
    try:
        counts = {}
        if args.policy:
            raw = sys.stdin.buffer.read() if str(args.policy) == "-" else args.policy.read_bytes()
            counts["profiles"] = verify_policy(json.loads(raw))
        if args.capture:
            counts.update(verify(args.capture))
        print(json.dumps(counts, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        parser.exit(1, f"{exc}\n")
