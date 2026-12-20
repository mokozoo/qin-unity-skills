"use strict";

const byId = id => document.getElementById(id);
const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
const level = byId("level");
const toggle = byId("toggle");
const scene = byId("scene");
const action = byId("action");
const notice = byId("notice");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const examples = {
  normal: {
    title: "Point light", intro: "Move the light across the wood grain.",
    map: "Normal", position: "50%", toggle: "Normal map",
    label: "Light position", ticks: ["Left", "Center", "Right"], max: 8,
    value: n => (236 + n * 150) + " pixels from the left",
    action: "Play sweep", icon: "play", staticAction: "Next position",
    steps: Array.from(byId("steps").children, li => [li.firstChild.textContent, li.lastChild.textContent])
  },
  mask: {
    title: "Lightning", intro: "Keep the flash off the tea counter.",
    map: "Mask", position: "18%", toggle: "Mask map",
    label: "Flash intensity", ticks: ["Off", "0.6", "2.4"], max: 4,
    value: n => String(15 * n * n / 100),
    action: "Flash once", icon: "mask", staticAction: "Toggle peak",
    steps: [
      ["Paint the mask", "Use white for the fork, gray for reflected light and black for the shop. Import as linear data."],
      ["Separate the light", "Keep ambient light on Multiply. Give a second Global Light 2D its own Additive with Mask style on red."],
      ["Trigger the storm", "Start at zero. Call StormLight.Trigger() once. Compare the same peak with the mask on and off."]
    ]
  },
  hdr: {
    title: "Night glow", intro: "Separate bright glass from its halo.",
    map: "Emission", position: "19%", toggle: "Bloom",
    label: "HDR emission", ticks: ["Off", "50%", "100%"], max: 4,
    value: n => (25 * n) + "% of full emission",
    action: "Light lamps", icon: "hdr", staticAction: "Toggle emission",
    steps: [
      ["Isolate the glass", "Put color only on the lamps and panes. Keep fur and pottery black. Disable sRGB on the emission map."],
      ["Enable HDR", "Use HDR on the pipeline and camera. Set emission strength to 3.5 on the shop and 5 on the courier."],
      ["Tune the halo", "In a global Volume, set Bloom threshold to 1.05, intensity to 0.56 and scatter to 0.75. Check the edge of the mint bell."]
    ]
  }
};
let mode = "normal";
let playing = false;
let runId = 0;
let requestId = 0;

function frame(n) {
  // At rest the two switches give identical bytes. Both states use the same file.
  const shared = n === 0 && mode !== "normal";
  const on = shared || toggle.getAttribute("aria-checked") === "true";
  return [mode, Number(on), n].join("-") + ".jpg";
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
  const spec = examples[mode];
  const icon = playing ? "pause" : spec.icon;
  action.querySelector("use").setAttribute("href", "#" + icon);
  action.querySelector("span").textContent = playing ? "Stop" : reducedMotion.matches ? spec.staticAction : spec.action;
}

function stop() {
  runId++;
  playing = false;
  progress();
  updateAction();
}

function updateLevel(n) {
  level.value = n;
  level.setAttribute("aria-valuetext", examples[mode].value(n));
  level.style.setProperty("--progress", (100 * n / level.max) + "%");
}

function showImage(n) {
  scene.src = frame(n);
  scene.alt = "Tea house and lantern courier. " + examples[mode].title + ", " +
    examples[mode].value(n) + ", " + examples[mode].toggle + (toggle.getAttribute("aria-checked") === "true" ? " on." : " off.");
  updateLevel(n);
}

async function select(n) {
  stop();
  const id = ++requestId;
  updateLevel(n);
  const url = frame(n);
  if (scene.getAttribute("src") === url) return showImage(n);
  progress("Loading frame…");
  try {
    await readImage(url);
    if (id !== requestId) return;
    showImage(n);
    progress();
  } catch {
    if (id === requestId) progress("Frame unavailable. Select a setting to retry.");
  }
}

function activate(key) {
  mode = key;
  const spec = examples[key];
  for (const tab of tabs) {
    const active = tab.id === "tab-" + key;
    tab.setAttribute("aria-selected", active);
    tab.tabIndex = active ? 0 : -1;
  }
  byId("panel").setAttribute("aria-labelledby", "tab-" + key);
  byId("title").textContent = spec.title;
  byId("intro").textContent = spec.intro;
  byId("map").src = "maps/TeaHouse" + spec.map + ".png";
  byId("map").style.objectPosition = "50% " + spec.position;
  byId("preview").setAttribute("aria-label", "Inspect the tea house " + spec.map.toLowerCase() + " map");
  byId("switch-label").textContent = spec.toggle;
  toggle.setAttribute("aria-checked", "true");
  byId("label").textContent = spec.label;
  level.max = spec.max;
  spec.ticks.forEach((text, i) => byId("scale").children[i].textContent = text);
  spec.steps.forEach(([title, body], i) => {
    const step = byId("steps").children[i];
    step.firstChild.textContent = title;
    step.lastChild.textContent = body;
  });
  select(4);
}

async function play() {
  if (playing) return stop();
  if (reducedMotion.matches) {
    const n = Number(level.value);
    return select(mode === "normal" ? (n + 1) % 9 : n ? 0 : 4);
  }
  const id = ++runId;
  requestId++;
  playing = true;
  updateAction();
  const n = Number(level.value);
  const sequence = mode === "mask" ? [0, 4, 3, 2, 1, 0] :
    mode === "hdr" ? [0, 1, 2, 3, 4] : Array.from({length: 9}, (_, i) => n > 4 ? 8 - i : i);
  const delays = mode === "mask" ? [350, 180, 180, 180, 180, 0] : [];
  progress("Loading Unity frames…");
  try {
    const images = await Promise.all(sequence.map(i => readImage(frame(i))));
    if (id !== runId) return;
    progress();
    for (let i = 0; i < images.length; ++i) {
      if (id !== runId) return;
      showImage(sequence[i]);
      await new Promise(resolve => setTimeout(resolve, delays[i] ?? 310));
    }
    if (id === runId) stop();
  } catch {
    if (id !== runId) return;
    stop();
    progress("Couldn’t load all frames. Try again.");
  }
}

tabs.forEach((tab, index) => {
  tab.addEventListener("click", () => {
    activate(tab.id.slice(4));
    if (location.protocol !== "file:") history.replaceState(null, "", "?case=" + mode);
  });
  tab.addEventListener("keydown", e => {
    const next = {ArrowLeft: index + 2, ArrowRight: index + 1, Home: 0, End: 2}[e.key];
    if (next === undefined) return;
    e.preventDefault();
    tabs[next % 3].focus();
    tabs[next % 3].click();
  });
});

toggle.addEventListener("click", () => {
  toggle.setAttribute("aria-checked", toggle.getAttribute("aria-checked") !== "true");
  select(Number(level.value));
});
level.addEventListener("input", () => select(Number(level.value)));
byId("reset").addEventListener("click", () => activate(mode));
action.addEventListener("click", play);
reducedMotion.addEventListener("change", () => select(Number(level.value)));
document.addEventListener("visibilitychange", () => { if (document.hidden && playing) stop(); });

function inspect(image, label) {
  if (playing) stop();
  byId("large").src = image.src;
  byId("large").alt = label;
  byId("save").href = image.src;
  byId("save").textContent = "Download " + image.src.split("/").pop();
  byId("viewer").showModal();
}
byId("enlarge").addEventListener("click", () => inspect(scene, scene.alt));
byId("preview").addEventListener("click", () => inspect(byId("map"), "Tea house " + examples[mode].map + " map"));
byId("maps").addEventListener("click", () => {
  if (playing) stop();
  byId("sources").showModal();
});
for (const dialog of document.querySelectorAll("dialog")) {
  dialog.querySelector("button").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close(); });
}
for (const link of document.querySelectorAll('nav a[href^="#"]')) {
  link.addEventListener("click", () => { byId(link.hash.slice(1)).open = true; });
}
const key = new URLSearchParams(location.search).get("case");
activate(Object.hasOwn(examples, key) ? key : "normal");
if (["#guide", "#tests"].includes(location.hash)) byId(location.hash.slice(1)).open = true;
