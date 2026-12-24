'use strict';

const $ = id => document.getElementById(id);
const media = 'media/';
function poster(id) {
  const img = new Image();
  img.src = media + id + '.webp';
  img.alt = recordings[id].title;
  return img;
}
const player = $('player');
const split = $('split');
let position = 42;

function view(mode) {
  const pct = mode === 'split' ? position : mode === 'a' ? 100 : 0;
  $('stage').style.setProperty('--cut', pct + '%');
  split.value = pct;
  split.setAttribute('aria-valuetext', 'A ' + pct + '%，B ' + (100 - pct) + '%');
  $('line').hidden = pct === 0 || pct === 100;
  $('line').firstElementChild.hidden = pct < 6 || pct > 94;
  $('nameA').parentElement.hidden = pct === 0;
  $('nameB').parentElement.hidden = pct === 100;
  for (const item of document.querySelectorAll('[data-view]')) {
    item.setAttribute('aria-pressed', String(item.dataset.view === mode));
  }
}

split.oninput = () => {
  const value = split.valueAsNumber;
  if (value > 0 && value < 100) position = value;
  view(value === 0 ? 'b' : value === 100 ? 'a' : 'split');
};
for (const button of document.querySelectorAll('[data-view]')) {
  button.onclick = () => view(button.dataset.view);
}

function showFrames(lesson) {
  const pairIds = [lesson.reference, lesson.candidate];
  $('message').textContent = '';
  const labels = {current:'原车重建 · 2×', showroom:'新版展厅 · 1×', native:'原灯光 · 1×', balanced:'低档 GTAO · 1×'};
  ['A','B'].forEach((side,i) => {
    const id = pairIds[i];
    const name = labels[id] || recordings[id].title;
    $('name' + side).textContent = name;
    const photoLayer = poster(id);
    photoLayer.alt = side + ' · ' + name;
    photoLayer.draggable = false;
    photoLayer.onerror = () => {
      if (!photoLayer.isConnected) return;
      $('message').textContent = '找不到本机图片，请检查 media 目录';
    };
    $('scene' + side).replaceChildren(photoLayer);
  });
  position = 42;
  view('split');
}

function updateExpand() {
  const active = Boolean(document.fullscreenElement) || player.classList.contains('expanded');
  $('expand').title = active ? '退出全屏' : '全屏对比';
  $('expand').setAttribute('aria-label', $('expand').title);
  document.body.classList.toggle('locked', active);
}
document.addEventListener('fullscreenchange', updateExpand);
$('expand').onclick = async () => {
  if (document.fullscreenElement) await document.exitFullscreen();
  else if (player.classList.contains('expanded')) player.classList.remove('expanded');
  else {
    try { await player.requestFullscreen(); }
    catch { player.classList.add('expanded'); }
  }
  updateExpand();
};
window.addEventListener('keydown', event => {
  if (event.key === 'Escape' && player.classList.contains('expanded')) {
    player.classList.remove('expanded');
    updateExpand();
  }
});
