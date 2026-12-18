"""Read Qin Game Enhancement from the Unity pack's independent checkout."""
import argparse
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "unity-code-skill/scripts"))
from companion_checkout import Companion, checked_file

GUIDES = {"read": "SKILL.md", "lit": "references/lit.md", "unlit": "references/unlit.md",
          "image": "references/one-image.md", "vfx": "references/portable-vfx.md"}
REPOSITORY = Companion("qin-game-enhancement-skill", tuple(GUIDES[k] for k in ("read", "lit", "unlit")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=(*GUIDES, "path", "setup", "update"), help="Read a guide, check the path, clone or update clean main.")
    action = parser.parse_args().action
    try:
        root = REPOSITORY.update() if action == "update" else REPOSITORY.resolve(install=action != "path")
        if action in GUIDES:
            sys.stdout.buffer.write(checked_file(root, GUIDES[action]).read_bytes())
        else:
            print(root)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
