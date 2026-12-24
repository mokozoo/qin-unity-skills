"use strict";

const byId = id => document.getElementById(id);
const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
const switches = Array.from(document.querySelectorAll("[data-bit]"));
const version = new URL(document.currentScript.src).search;
const ambient = byId("ambient");
const level = byId("level");
const toggle = byId("toggle");
const detail = byId("detail");
const previews = [byId("off"), byId("on")];
const base = byId("base");
const scene = byId("scene");
const action = byId("action");
const strike = byId("strike");
const material = byId("material");
const pulse = byId("pulse");
const isSolo = () => Boolean(examples[mode].map);
const notice = byId("notice");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const checked = button => button.getAttribute("aria-checked") === "true";
const lessons = {
  all: "切换点光源、法线和自发光，对照茶屋灯笼和信使的边缘。画面来自同一机位的 Unity 实录。",
  material: "关闭、自动、贴图分别表示跳过通道、按原图估算、读取指定纹理。开启遮罩后点闪光。",
  normal: "法线贴图记录表面朝向。拖动暖光，观察光线方向和表面朝向如何一起改变石路的明暗。",
  mask: "遮罩控制每个像素接收多少闪光。自动模式用透明度和法线朝上的程度估算亮边，贴图模式直接读取遮罩。",
  hdr: "自发光 = 发光贴图 × 顶点色 × 发光色 × 强度。它加在受光结果上，泛光再扩散亮部。"
};
const examples = {
  all: {title: "光照"},
  material: {title: "贴图来源"},
  normal: {
    title: "点光源", map: "Normal",
    // Each pair follows one lit detail as the light moves across the illustration.
    focus: n => [[225, 797], [424, 787], [637, 693], [709, 801], [816, 783],
      [1111, 586], [1040, 546], [1354, 742], [1557, 540]][n],
    label: "暖光位置", ticks: ["左", "中", "右"], max: 8,
    value: n => (236 + n * 150) + " pixels from the left",
    action: "移动光源", icon: "play", staticAction: "下一个位置"
  },
  mask: {
    title: "遮罩闪光", map: "Mask", focus: () => [545, 678],
    label: "闪光强度", ticks: ["0", "0.6", "2.4"], max: 4,
    value: n => "Peak " + (15 * n * n / 100),
    action: "闪光", icon: "mask", staticAction: "闪光"
  },
  hdr: {
    title: "HDR 发光", map: "Emission", focus: () => [950, 846],
    label: "发光强度", ticks: ["0", "50%", "100%"], max: 4,
    value: n => (25 * n) + "% of full emission",
    action: "增强发光", icon: "play", staticAction: "切换发光"
  }
};
let mode = "all";
let playing = false;
let revision = 0;

// Full scene changes only the receiver and the surrounding rig, never the sample.
function comparisonFrame(n, fullScene) {
  return [mode, Number(fullScene), n].join("-") + ".webp" + version;
}

function frame(n, flash = false) {
  if (base.getAttribute("aria-pressed") === "true") return base.dataset.image + version;
  if (mode === "material") {
    const {normal, mask, hdr} = material.elements;
    return "material-" + normal.value + (flash ? mask.value : "0") + hdr.value + ".webp" + version;
  }
  if (mode === "all") {
    // Same bit order as the combined camera captures in CommonShaderLab.cs.
    const state = switches.reduce((id, item) => checked(item) ? id | Number(item.dataset.bit) : id, Number(ambient.value));
    return "all-" + (flash ? state | 4 : state) + ".webp" + version;
  }
  return comparisonFrame(mode === "mask" ? 0 : n, checked(toggle));
}

function readImage(src) {
  const image = new Image();
  image.src = src;
  return image.decode().then(() => image);
}

function progress(message = "") {
  notice.textContent = message;
  notice.hidden = !message;
}

function updateAction() {
  if (mode === "material") {
    pulse.disabled = material.elements.mask.value === "0";
    pulse.querySelector("span").textContent = playing ? "停止" : "闪光";
    pulse.querySelector("use").setAttribute("href", playing ? "#pause" : "#mask");
    return;
  }
  if (mode === "all") {
    strike.querySelector("span").textContent = playing ? "停止" : "遮罩闪光";
    strike.querySelector("svg:last-child use").setAttribute("href", playing ? "#pause" : "#play");
    return;
  }
  const spec = examples[mode];
  action.querySelector("use").setAttribute("href", "#" + (playing ? "pause" : spec.icon));
  action.querySelector("span").textContent = playing ? "停止" : reducedMotion.matches ? spec.staticAction : spec.action;
}

function stop() {
  revision++;
  for (const layer of document.querySelectorAll(".pulse")) {
    for (const animation of layer.getAnimations()) animation.cancel();
    layer.remove();
  }
  playing = false;
  progress();
  updateAction();
}

function updateLevel(n) {
  if (!isSolo()) return;
  action.disabled = mode === "mask" && n === 0;
  level.value = n;
  level.setAttribute("aria-valuetext", examples[mode].value(n));
  previews.forEach((item, index) => item.setAttribute("aria-pressed", checked(toggle) === Boolean(index)));
}

function compare(n) {
  const [x, y] = examples[mode].focus(n);
  // Both crops are the same size, centered on the same source pixel in each 1672 × 941 capture.
  detail.style.setProperty("--x", (100 * x / 1672) + "%");
  detail.style.setProperty("--y", (100 * y / 941) + "%");
  previews.forEach((item, index) => {
    const image = item.querySelector("img");
    const src = comparisonFrame(n, Boolean(index));
    if (image.getAttribute("src") !== src) image.src = src;
  });
}

function showImage(n) {
  updateLevel(n);
  const spec = examples[mode];
  const original = base.getAttribute("aria-pressed") === "true";
  const effects = mode === "material" ?
    Array.from(material.querySelectorAll(":checked"), item => item.name + " " + item.nextElementSibling.textContent).join(", ") :
    mode === "all" ?
    [ambient.selectedOptions[0].text, ...switches.filter(checked).map(item => item.textContent)].join(", ") :
    spec.title + ", " + spec.value(n);
  const context = !isSolo() || checked(toggle) ? "Full tea house scene" : "Effect alone on black";
  scene.alt = context + ". " + (original ? "Base map" : effects) + ".";
  const src = frame(n);
  if (scene.getAttribute("src") !== src) scene.src = src;
  if (isSolo()) compare(mode === "mask" ? 0 : n);
}

async function select(n = Number(level.value), original = false) {
  stop();
  base.setAttribute("aria-pressed", original);
  updateLevel(n);
  const id = revision;
  const url = frame(n);
  if (scene.getAttribute("src") === url && scene.naturalWidth) return showImage(n);
  progress("载入中…");
  try {
    await readImage(url);
    if (id !== revision) return;
    showImage(n);
    progress();
  } catch {
    if (id === revision) progress("画面未载入，切换设置重试。");
  }
}

function activate(key, reset = false) {
  if (mode !== key) {
    // Never show the previous effect behind a newly selected tab, even on a slow connection.
    scene.removeAttribute("src");
    scene.alt = "";
    for (const item of previews) item.querySelector("img").removeAttribute("src");
    byId("map").removeAttribute("src");
    byId("secondary-map").removeAttribute("src");
  }
  mode = key;
  const spec = examples[key];
  for (const tab of tabs) {
    const active = tab.id === "tab-" + key;
    tab.setAttribute("aria-selected", active);
    tab.tabIndex = active ? 0 : -1;
  }
  byId("panel").setAttribute("aria-labelledby", "tab-" + key);
  byId("title").textContent = spec.title;
  byId("explain").textContent = lessons[key];
  byId("mix").hidden = key !== "all";
  material.hidden = key !== "material";
  byId("solo").hidden = !isSolo();
  byId("preview").hidden = !isSolo();
  byId("secondary-preview").hidden = !isSolo();
  base.hidden = isSolo();
  if (key === "all") {
    if (reset) {
      ambient.value = "32";
      for (const item of switches) item.setAttribute("aria-checked", "true");
    }
  } else if (key === "material") {
    if (reset) material.reset();
  } else {
    byId("map").src = "maps/TeaHouse" + spec.map + ".png" + version;
    const secondary = key === "hdr" ? "Ground" : "Courier";
    const file = key === "hdr" ? "TeaHouseGround" : "Courier" + spec.map;
    byId("secondary-map").src = "maps/" + file + ".png" + version;
    byId("secondary-preview").title = secondary;
    byId("secondary-preview").setAttribute("aria-label", "Inspect the " + secondary.toLowerCase() + " " + spec.map.toLowerCase() + " map");
    byId("preview").setAttribute("aria-label", "Inspect the tea house " + spec.map.toLowerCase() + " map");
    if (reset) toggle.setAttribute("aria-checked", "true");
    byId("label").textContent = spec.label;
    level.max = spec.max;
    spec.ticks.forEach((text, i) => byId("scale").children[i].textContent = text);
  }
  select(key === "normal" ? 6 : 4);
}

// The underlying camera images always stay at rest. Each successive exposure
// fades into the next dimmer Unity capture, ending on the unchanged scene.
async function flashOnce(peak) {
  if (!peak) return;
  base.setAttribute("aria-pressed", "false");
  const id = ++revision;
  playing = true;
  updateAction();
  showImage(peak);
  progress("载入中…");
  const targets = !isSolo() ? [scene] : [scene, ...previews.map(button => button.querySelector("img"))];
  const count = !isSolo() ? 1 : peak;
  try {
    const layers = await Promise.all(targets.map(async (target, index) => {
      const full = index === 0 ? checked(toggle) : index === 2;
      return Promise.all(Array.from({length: count}, (_, i) =>
        readImage(!isSolo() ? frame(0, true) : comparisonFrame(i + 1, full))));
    }));
    if (id !== revision) return;
    progress();
    const fades = [];
    targets.forEach((target, index) => {
      const stack = layers[index];
      target.after(...stack);
      stack.forEach((image, i) => {
        image.alt = "";
        image.className = "pulse";
        const start = (count - i - 1) / count;
        const duration = 1200 / count;
        const fade = image.animate([{opacity: 1}, {opacity: 0}], {
          delay: start * 1200, duration, fill: "both",
          easing: count === 1 ? "cubic-bezier(.33,.67,.67,1)" : "linear"
        });
        fades.push(fade.finished);
      });
    });
    await Promise.all(fades);
    if (id === revision) stop();
  } catch {
    if (id !== revision) return;
    stop();
    progress("Frames unavailable. Try again.");
  }
}

async function play() {
  if (playing) return stop();
  const n = Number(level.value);
  if (!isSolo() || mode === "mask") return flashOnce(isSolo() ? n : 4);
  if (reducedMotion.matches) return select(mode === "normal" ? (n + 1) % 9 : n ? 0 : 4);
  base.setAttribute("aria-pressed", "false");
  const id = ++revision;
  playing = true;
  updateAction();
  const sequence = mode === "hdr" ? [0, 1, 2, 3, 4] : Array.from({length: 9}, (_, i) => n > 4 ? 8 - i : i);
  progress("载入中…");
  try {
    const frames = await Promise.all(sequence.map(i => readImage(frame(i))));
    if (id !== revision) return;
    progress();
    for (let i = 0; i < frames.length; ++i) {
      if (id !== revision) return;
      showImage(sequence[i]);
      await new Promise(resolve => setTimeout(resolve, 310));
    }
    if (id === revision) stop();
  } catch {
    if (id !== revision) return;
    stop();
    progress("Frames unavailable. Try again.");
  }
}

tabs.forEach((tab, index) => {
  tab.addEventListener("click", () => {
    if (tab.getAttribute("aria-selected") === "true") return;
    activate(tab.id.slice(4));
    if (location.protocol !== "file:") history.replaceState(null, "", "?case=" + mode);
  });
  tab.addEventListener("keydown", e => {
    const next = {ArrowLeft: index - 1, ArrowRight: index + 1, Home: 0, End: tabs.length - 1}[e.key];
    if (next === undefined) return;
    e.preventDefault();
    const target = tabs[(next + tabs.length) % tabs.length];
    target.focus();
    target.click();
  });
});

for (const item of switches) {
  item.addEventListener("click", () => {
    item.setAttribute("aria-checked", !checked(item));
    select();
  });
}
ambient.addEventListener("change", () => select());
function setFullScene(enabled) {
  if (enabled !== checked(toggle)) {
    scene.removeAttribute("src");
    scene.alt = "";
  }
  toggle.setAttribute("aria-checked", enabled);
  select();
}
toggle.addEventListener("click", () => setFullScene(!checked(toggle)));
previews.forEach((item, index) => item.addEventListener("click", () => setFullScene(Boolean(index))));
level.addEventListener("input", () => select());
base.addEventListener("click", () => select(Number(level.value), base.getAttribute("aria-pressed") !== "true"));
byId("reset").addEventListener("click", () => activate(mode, true));
action.addEventListener("click", play);
strike.addEventListener("click", play);
pulse.addEventListener("click", play);
material.addEventListener("change", () => select());
reducedMotion.addEventListener("change", () => { if (playing) stop(); });
document.addEventListener("visibilitychange", () => { if (document.hidden && playing) stop(); });

function inspect(image, label) {
  if (playing) stop();
  byId("large").src = image.src;
  byId("large").alt = label;
  byId("save").href = image.src;
  byId("save").textContent = "下载 " + new URL(image.src).pathname.split("/").pop();
  byId("viewer").showModal();
}
byId("enlarge").addEventListener("click", () => { if (scene.naturalWidth) inspect(scene, scene.alt); });
for (const prefix of ["", "secondary-"]) {
  byId(prefix + "preview").addEventListener("click", () => {
    const map = byId(prefix + "map");
    if (map.naturalWidth) inspect(map, byId(prefix + "preview").title + " " + examples[mode].map + " map");
  });
}
byId("maps").addEventListener("click", () => {
  if (playing) stop();
  byId("sources").showModal();
});
for (const dialog of document.querySelectorAll("dialog")) {
  dialog.querySelector("button").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close(); });
}
const key = new URLSearchParams(location.search).get("case");
activate(Object.hasOwn(examples, key) ? key : "all", true);
