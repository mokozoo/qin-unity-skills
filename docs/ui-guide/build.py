"""Render the public UI guide from the Markdown installed with the Unity Skill."""

import argparse
import os
import re
import shutil
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import quote, urlsplit, urlunsplit
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

from videos import build_videos
from markdown import Markdown
from markdown.treeprocessors import Treeprocessor


THEME = Path(__file__).resolve().parent
ROOT = THEME.parents[1]
SKILL = ROOT / "unity-ui-skill"
RECORD = SKILL / "references/screen-adaptation-record.md"
CASEBOOK = SKILL / "references/gold-panner.md"
PAGES = {
    SKILL / "references/adaptation-guide.md": ("index.html", "Guide"),
    CASEBOOK: ("gold-panner.html", "Cases"),
    RECORD: ("template.html", "Template"),
}


class GuideMarkup(Treeprocessor):
    def __init__(self, renderer, source, revision):
        super().__init__(renderer)
        self.source = source
        self.repo_url = f"https://github.com/qinbatista/qin-unity-skills/blob/{quote(revision, safe='')}/"

    def run(self, root):
        for link in root.iter("a"):
            url = urlsplit(link.get("href", ""))
            if url.scheme or url.netloc or not url.path:
                continue
            target = (self.source.parent / url.path).resolve()
            relative = target.relative_to(ROOT).as_posix()
            if not target.is_file():
                raise ValueError(f"Missing guide link in {self.source.name}: {url.path}")
            href = PAGES[target][0] if target in PAGES else self.repo_url + quote(relative)
            link.set("href", urlunsplit(("", "", href, url.query, url.fragment)))

        for table in root.iter("table"):
            labels = ["".join(cell.itertext()) for cell in table.findall("./thead/tr/th")]
            for row in table.findall("./tbody/tr"):
                for cell, label in zip(row.findall("td"), labels):
                    cell.set("data-label", label)

        if self.source == CASEBOOK:
            introduction = root.find("p")
            if introduction is None:
                raise ValueError("The casebook needs an introduction before its pose diagram")
            root.insert(list(root).index(introduction) + 1, ElementTree.parse(THEME / "duo-poses.html").getroot())


def build_lighting(destination, revision):
    example = ROOT / "examples/common-shader-2d"
    shader = ROOT / "unity-shader-skill"
    lab = example / "lab"
    destination.mkdir(parents=True, exist_ok=True)
    # Each position or intensity has both an effect-only and a full-scene capture.
    for state in range(64):
        shutil.copyfile(lab / f"all-{state}.jpg", destination / f"all-{state}.jpg")
    for key, last in (("normal", 8), ("mask", 4), ("hdr", 4)):
        for full_scene in (0, 1):
            for step in range(last + 1):
                shutil.copyfile(lab / f"{key}-{full_scene}-{step}.jpg", destination / f"{key}-{full_scene}-{step}.jpg")
    for name in ("lab.js", "lab.css", "storm-compare.gif"):
        shutil.copyfile(lab / name, destination / name)
    html = (lab / "index.html").read_text(encoding="utf-8")
    shutil.copyfile(example / "BaseMap.jpg", destination / "BaseMap.jpg")
    html = html.replace("../BaseMap.jpg", "BaseMap.jpg")
    html = html.replace("https://qinbatista.github.io/qin-unity-skills/lighting/LanternLab.zip", "LanternLab.zip")
    # An existing tab can otherwise run the previous script against the new controls.
    version = quote(revision, safe="")
    for name in ("lab.js", "lab.css", "storm-compare.gif", "LanternLab.zip"):
        if html.count(f'"{name}"') != 1:
            raise ValueError(f"Expected one lab reference to {name}")
        html = html.replace(f'"{name}"', f'"{name}?v={version}"')
    html = html.replace("/blob/master/", f"/blob/{version}/")
    html = re.sub(r'href="(maps/[A-Za-z]+\.png)"', rf'href="\1?v={version}"', html)
    html = html.replace("<head>", f'<head>\n  <meta name="source-revision" content="{escape(revision)}">')
    (destination / "index.html").write_text(html, encoding="utf-8")
    (destination / "maps").mkdir(exist_ok=True)
    with ZipFile(destination / "LanternLab.zip", "w", compression=ZIP_DEFLATED) as kit:
        kit.write(shader / "references/lighting-lab.md", "README.md")
        kit.write(shader / "assets/LightingLab/Editor/SurfaceMaps.cs", "LanternLab/Editor/SurfaceMaps.cs")
        kit.write(example / "StormLight.cs", "LanternLab/StormLight.cs")
        for path in sorted((shader / "assets/CommonShader").rglob("*")):
            if path.suffix in (".shader", ".cs"):
                kit.write(path, "LanternLab/" + path.relative_to(shader / "assets").as_posix())
        for sprite in ("TeaHouse", "Courier"):
            kit.write(example / (sprite + ".png"), f"LanternLab/Art/{sprite}.png")
            channels = ["Normal", "Mask"]
            if sprite == "TeaHouse":
                channels.extend(("Emission", "Ground", "Bolt"))
            for channel in channels:
                name = sprite + channel + ".png"
                shutil.copyfile(lab / "maps" / name, destination / "maps" / name)
                kit.write(lab / "maps" / name, "LanternLab/Art/" + name)


def build(output, revision):
    output.mkdir(parents=True, exist_ok=True)
    theme = Template((THEME / "page.html").read_text(encoding="utf-8"))
    for source in PAGES:
        filename = PAGES[source][0]
        renderer = Markdown(extensions=["tables", "toc"], extension_configs={"toc": {"toc_depth": "2-2"}})
        renderer.treeprocessors.register(GuideMarkup(renderer, source, revision), "guide", 4)
        markdown = source.read_text(encoding="utf-8")
        title = escape(markdown.splitlines()[0].removeprefix("# "))
        body = renderer.convert(markdown)
        nav = []
        for destination, label in PAGES.values():
            current = ' aria-current="page"' if destination == filename else ""
            nav.append(f'<a href="{destination}"{current}>{label}</a>')
        nav.append('<a href="videos/">Videos</a>')
        nav.append('<a href="lighting/">2D Lighting</a>')
        download = '<a class="download" href="screen-adaptation-record.md" download>Download Markdown</a>' if source == RECORD else ""
        page = theme.substitute(title=title, nav="".join(nav), toc=renderer.toc, body=body, download=download, revision=escape(revision))
        (output / filename).write_text(page, encoding="utf-8")
    build_lighting(output / "lighting", revision)
    build_videos(output / "videos", revision)
    shutil.copyfile(RECORD, output / "screen-adaptation-record.md")
    shutil.copyfile(THEME / "guide.css", output / "guide.css")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Destination for the static Pages artifact")
    parser.add_argument("--revision", default=os.environ.get("GITHUB_SHA", "master"))
    args = parser.parse_args()
    build(args.output, args.revision)
