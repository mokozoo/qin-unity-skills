
const split=document.querySelector('input'), frame=document.querySelector('figure');
const choices=document.querySelectorAll('[data-cut]');
function display(v) {
  split.value=v;
  frame.style.setProperty('--cut',v+'%');
  frame.querySelector('i').hidden=v===0||v===100;
  frame.querySelector('b').hidden=v<18;
  frame.querySelector('b+b').hidden=v>82;
  choices.forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.cut)===(v===100||v===0?v:50))));
}
choices.forEach(b=>b.onclick=()=>display(Number(b.dataset.cut)));
split.oninput=()=>display(split.valueAsNumber);
let zoom=1;
function scale(delta){
  zoom=Math.max(1,Math.min(4,zoom+delta));
  frame.style.setProperty('--zoom',zoom);
  document.querySelector('output').value=zoom+'×';
  document.getElementById('minus').disabled=zoom===1;
  document.getElementById('plus').disabled=zoom===4;
}
document.getElementById('minus').onclick=()=>scale(-1);
document.getElementById('plus').onclick=()=>scale(1);
const home=document.getElementById('home');
if(!new URLSearchParams(location.search).has('library')){home.href='#code';home.textContent='查看源码';home.onclick=()=>document.getElementById('code').open=true;}
display(50);scale(0);
