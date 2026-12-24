"""Read one task menu or Markdown section from this installed Unity Skill pack."""

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import optimization_link

PACK = Path(__file__).resolve().parents[2]
HUB = "references/global-skill-routing.md"
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


class Heading(NamedTuple):
    line: int
    depth: int
    title: str
    anchor: str


def markdown_headings(lines):
    """Index ATX headings in the shipped guides, skipping fenced examples."""
    headings = []
    used = set()
    fence = ""
    for index, line in enumerate(lines):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if marker:
            fence = marker[1]
            continue
        heading = HEADING.match(line)
        if heading:
            title = re.sub(r"\s+#+\s*$", "", heading[2])
            base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            anchor = base
            number = 0
            while anchor in used:
                number += 1
                anchor = f"{base}-{number}"
            used.add(anchor)
            headings.append(Heading(index, len(heading[1]), title, anchor))
    return headings


def insert_entry_case(entry, guide, anchor, link):
    """Keep the installed routing decision alongside the companion's current procedure."""
    cases = [p for p in entry.read_text(encoding="utf-8").split("\n\n") if f"]({link})" in p]
    if len(cases) != 1:
        raise ValueError(f"Expected one route to {link} in {entry}")
    lines = guide.splitlines(keepends=True)
    for heading in markdown_headings(lines):
        if heading.anchor == anchor:
            lines.insert(heading.line + 1, "\n" + cases[0] + "\n")
            return "".join(lines)
    raise ValueError(f"Missing #{anchor} in the {entry.parent.name} guide")


def read_topic(domain, address):
    """Resolve a menu-relative link and return its text, outline or scoped section."""
    skill = re.fullmatch(r"\$?(?:qin-unity-skills:)?unity-([a-z0-9-]+)-skill", domain)
    if skill:
        domain = skill[1]
    elif not re.fullmatch(r"[a-z0-9-]+", domain):
        raise ValueError("Use a Unity domain or a Skill name from this pack.")
    owner = PACK / f"unity-{domain}-skill"
    if not (owner / "SKILL.md").is_file():
        raise ValueError(f"Unknown Unity domain: {domain}")
    name, separator, anchor = address.partition("#")
    path = (owner / (name or "SKILL.md")).resolve()
    relative = path.relative_to(PACK).parts
    if len(relative) < 2 or not re.fullmatch(r"unity-[a-z0-9-]+-skill", relative[0]):
        raise ValueError("Select a published Skill entry or reference.")
    if not (PACK / relative[0] / "SKILL.md").is_file():
        raise ValueError("Select a domain from the installed pack.")
    entry = relative[1:] == ("SKILL.md",)
    if not entry and not (len(relative) >= 3 and relative[1] == "references" and path.suffix == ".md"):
        raise ValueError("Select a published Skill entry or Markdown reference.")
    # Resolve only after applying the installed reader's domain and Markdown restrictions.
    if relative == ("unity-performance-skill", "references", "local-cases.md"):
        source = path.read_text(encoding="utf-8")
    elif relative[0] in optimization_link.DOMAINS:
        source = optimization_link.topic(relative)
        menu = entry and (not separator or anchor == "choose-an-operation")
        if menu:
            source = insert_entry_case(path, source, "choose-an-operation",
                                       f"../unity-code-skill/{HUB}#scope-and-review-a-change")
            if relative[0] == "unity-performance-skill":
                source = insert_entry_case(path, source, "choose-an-operation",
                                           "../unity-code-skill/references/many-object-physics.md#choose-the-object-model")
        if relative[0] == "unity-game-assets-list-skill" and (menu or anchor == "open-asset-review-mode"):
            source = insert_entry_case(PACK / relative[0] / "SKILL.md", source,
                                       anchor or "choose-an-operation", "#open-asset-review-mode")
    else:
        source = path.read_text(encoding="utf-8")
    if entry and not separator:
        return source
    lines = source.splitlines(keepends=True)
    headings = markdown_headings(lines)
    if not separator:
        return "".join(f"{'#' * h.depth} {h.title}  (#{h.anchor})\n" for h in headings)

    # Keep the introductions of enclosing sections, including any shared prerequisites.
    parents = []
    for position, heading in enumerate(headings):
        while parents and headings[parents[-1]].depth >= heading.depth:
            parents.pop()
        if heading.anchor == anchor:
            end = next((h.line for h in headings[position + 1:] if h.depth <= heading.depth), len(lines))
            parts = ["".join(lines[headings[p].line:headings[p + 1].line]).rstrip() for p in parents]
            parts.append("".join(lines[heading.line:end]).rstrip())
            return "\n\n".join(parts) + "\n"
        parents.append(position)
    raise ValueError(f"Unknown heading #{anchor} in {path.name}. Omit the fragment to list its headings.")


def image_task(brief):
    """Recognize common image edits and packaging requests before inspecting actual inputs."""
    text = brief.casefold().strip()
    package = (r"打包|打(?:一?个|一下)?\s*(?:webgl|安卓|ios|android|windows|资源|游戏|发布|测试)?\s*包"
               r"|构建.{0,18}(?:webgl|玩家|资源包)|\b(?:build|package|export|ship)\b.{0,30}"
               r"\b(?:aab|apk|webgl|player|bundles?|addressables|ios|android|game)\b")
    edits = r"加|增|换|导入|修改|更新|改动|重画|调整|生成|绘制|打入|\b(?:add|import|replace|edit|update|create|resize|draw)\b"
    art = r"图标|图片|贴图|精灵|立绘|界面图|按钮图|背景图|插画|纹理|图像|\.(?:png|jpe?g|webp|psd)\b|\b(?:icons?|sprites?|images?|textures?|artwork)\b"
    if re.search(package, text) and not re.search(r"不(?:要|用|需)?打包|without building|build script|打包脚本|打包逻辑|打包代码|构建脚本|打包工具|不打.{0,8}包", text):
        return True
    if re.search(r"只改代码|纯代码|不改图|code[ -]only|without (?:art|images)|(?:图标|图片|精灵|贴图)(?:的)?(?:点击逻辑|加载代码|加载逻辑|控制器)|(?:image|icon|sprite) (?:controller|handler|loader)\b", text):
        return False
    return bool(re.search(edits, text) and re.search(art, text))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", nargs="?", help="Domain, installed Skill name or #heading in the task menu")
    parser.add_argument("link", nargs="?", help="Link from the domain entry, including its #heading")
    parser.add_argument("--task", help="Select the additional artwork check for an ordinary task brief")
    args = parser.parse_args()
    if args.task is not None:
        if args.domain or args.link:
            parser.error("Use --task by itself.")
        if image_task(args.task):
            args.domain = "assets"
            args.link = "references/texture-intake.md#pack-sprites-that-load-together"
        else:
            # No additional artwork pass. Leave the primary domain decision to the task menu.
            return
    domain = args.domain or "#choose-by-task"
    address = args.link or "#choose-an-operation"
    if domain.startswith("#"):
        if args.link:
            parser.error("Pass a task-menu heading by itself.")
        address = HUB + domain
        domain = "code"
    try:
        result = read_topic(domain, address)
        if args.task is not None:
            result += "\n" + read_topic("performance", "references/draw-calls.md#optimize-sprite-atlases")
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")
    sys.stdout.buffer.write(result.encode("utf-8"))


if __name__ == "__main__":
    main()
