'use strict';

const el=id=>document.getElementById(id);
const search=document.querySelector('input');
const groups={all:'全部',render:'渲染',art:'美术',runtime:'运行时',deploy:'部署'};
const storageKey='qin.unity.offline.views.v1';
let stored={};
try { stored=JSON.parse(localStorage.getItem(storageKey))||{}; } catch {}
const seen=new Set(Array.isArray(stored.seen)?stored.seen:[]);
let last=catalog.find(c=>c.id===stored.last);
let active='all', current=-1, offset=0;

function make(tag,text,cls){
  const node=document.createElement(tag);
  if(text!=null)node.textContent=text;
  if(cls)node.className=cls;
  return node;
}
function jump(item,mode=''){
  return '#case='+item.number+(mode?'&mode='+encodeURIComponent(mode):'');
}
function tracking(){
  el('resume').href=last?jump(last):jump(catalog[0]);
  el('resume').textContent=last?'继续上次 · '+last.number:'开始查看';
}
function link(url,title,style){
  const a=make('a',title,style);a.href=url;return a;
}
function cover(item){
  const a=link(jump(item),'',item.shortcuts?'cover':'tile');
  a.append(make('span',item.number,'num'));
  if(seen.has(item.id))a.classList.add('seen');
  if(item.cover){
    const img=make('img');img.src=item.cover;img.alt='';a.append(img);
  }else{
    const plot=make('div',null,'plot');
    const total=Math.max(...item.preview,1);
    for(const value of item.preview){
      const bar=make('i');bar.style.height=value/total*100+'%';plot.append(bar);
    }
    plot.setAttribute('aria-hidden','true');
    plot.append(make('small',item.unit));
    a.append(plot);a.classList.add('rule',item.group);
  }
  a.append(make('strong',item.title));
  if(!item.shortcuts)return a;
  const box=make('article'),row=make('div',null,'shortcuts');
  for(const [label,mode] of item.shortcuts)row.append(link(jump(item,mode),label));
  row.append(make('small',item.mark));
  box.append(a,row);return box;
}
function cards(){
  const terms=search.value.trim().toLowerCase().split(/\s+/);
  const visible=catalog.filter(c=> (active==='all'||c.group===active) &&
    terms.every(term=>[c.number,c.id,c.title,c.repo,c.mark,c.source,c.shortcuts?.flat(),groups[c.group]].join(' ').toLowerCase().includes(term)));
  el('nothing').hidden=visible.length>0;
  el('cards').replaceChildren();
  for(const [key,title,filter] of [
    ['hero','',c=>c.shortcuts],['art','优化对比',c=>c.cover&&!c.shortcuts],
    ['runtime','运行时',c=>c.group==='runtime'],['deploy','部署',c=>c.group==='deploy']]){
    const selection=visible.filter(filter);
    if(!selection.length)continue;
    if(title){
      const h=make('h2',title);h.append(make('small',selection.length));el('cards').append(h);
    }
    const grid=make('div',null,'grid '+key);grid.append(...selection.map(cover));el('cards').append(grid);
  }
}
function menu(){
  el('filters').replaceChildren();
  for(const [id,name] of Object.entries(groups)){
    const a=link('#'+id,name);
    a.setAttribute('aria-current',id===active?'page':'false');
    a.onclick=()=>{search.value='';if(id===active)cards()};
    el('filters').append(a);
  }
}
function external(url,title){
  const a=link(url,title+' ↗');a.target='_blank';a.rel='noopener noreferrer';return a;
}
function repoLink(id,file){
  if(!id)return external(file,file);
  const {repo,ref}=directory.owners[id];
  const kind=file.endsWith('/')?'tree':'blob';
  return external('https://github.com/'+repo+'/'+kind+'/'+ref+'/'+file,repo.split('/')[1]+'/'+file);
}
const sourceModes=['cases','web','paths'];
function listSources(mode='cases'){
  const dialog=el('projects'), find=el('findSource'), target=el('listing');
  if(!dialog.open)dialog.showModal();
  dialog.scrollTop=0;
  for(const id of sourceModes)el(id).setAttribute('aria-pressed',String(id===mode));
  find.value='';
  find.oninput=()=>{
    const terms=find.value.trim().toLowerCase().split(/\s+/);
    const matches=(...values)=>terms.every(t=>values.join(' ').toLowerCase().includes(t));
    target.replaceChildren();
    const group=(title,items,build,open=true)=>{
      if(!items.length)return;
      const list=make('details');list.open=open||!!find.value;
      list.append(make('summary',title+' · '+items.length));
      for(const item of items){
        const row=make('div',null,'item');
        build(row,item);list.append(row);
      }
      target.append(list);
    };
    if(mode==='cases'){
      for(const [key,label] of [['projects','独立项目'],['runtime','运行时'],['deploy','部署']]){
        const entries=catalog.filter(c=>(key==='projects'?c.repo:c.group===key) &&
          matches(c.number,c.title,c.repo||'qin-optimization-skill',c.id,c.source,c.path,c.revision));
        group(label,entries,(row,item)=>{
          const button=make('button',item.number+'  '+item.title);
          button.onclick=()=>{dialog.close();location.hash=jump(item)};
          const source=make('div');
          const owner=item.repo?Object.keys(directory.owners).find(id=>directory.owners[id].repo==='qinbatista/'+item.repo&&directory.owners[id].ref===item.revision):'optimization';
          source.append(repoLink(owner,item.source),make('small',item.path));
          if(item.repo)source.append(make('small',item.revision.slice(0,12)));
          row.append(button,source);
        },key==='projects');
      }
    }else if(mode==='web'){
      const groups=new Map();
      for(const ref of directory.references){
        if(!matches(ref.url,ref.title,...ref.used))continue;
        const host=new URL(ref.url).host;
        if(!groups.has(host))groups.set(host,[]);
        groups.get(host).push(ref);
      }
      for(const [host,refs] of groups)group(host,refs,(row,ref)=>{
        const files=make('div');
        for(const path of ref.used)files.append(make('small',path));
        row.append(external(ref.url,ref.title||ref.url),files);
      },groups.size===1);
    }else{
      const groups=new Map();
      for(const [a,path,b,used] of directory.paths){
        const name=directory.owners[a].repo;
        if(!matches(name,path,directory.owners[b]?.repo,used))continue;
        if(!groups.has(name))groups.set(name,[]);
        groups.get(name).push([a,path,b,used]);
      }
      for(const [name,paths] of groups)group(name,paths,(row,[a,path,b,used])=>{
        row.append(repoLink(a,path),make('span','→','arrow'),repoLink(b,used));
      },groups.size===1);
    }
    if(!target.childElementCount)target.append(make('p','没有匹配的资料'));
  };
  find.oninput();
}
for(const id of sourceModes)el(id).onclick=()=>listSources(id);
function move(step){
  if(catalog[current+step])location.hash=jump(catalog[current+step]);
}
function render(){
  const hash=location.hash.slice(1),url=new URLSearchParams(hash);
  const index=catalog.findIndex(item=>item.number===url.get('case')||item.id===url.get('case'));
  if(index<0){
    const returning=current>=0;
    active=Object.hasOwn(groups,hash)?hash:'all';
    el('reader').hidden=true;el('viewer').removeAttribute('src');el('library').hidden=false;
    current=-1;document.title='Qin Unity · 本地案例库';
    tracking();menu();cards();
    if(returning)window.scrollTo(0,offset);
    else window.scrollTo(0,0);
    if(hash==='sources'&&!el('projects').open)listSources();
    return;
  }
  if(current===-1)offset=scrollY;
  current=index;
  const item=catalog[current];
  const mode=item.shortcuts?.find(([label,suffix])=>suffix===url.get('mode'))?.[1]||'';
  last=item;seen.add(item.id);
  try { localStorage.setItem(storageKey,JSON.stringify({seen:[...seen],last:last.id})); } catch {}
  el('library').hidden=true;el('reader').hidden=false;
  el('prev').disabled=current===0;el('next').disabled=current===catalog.length-1;
  el('jump').value=item.number;
  document.title=item.number+' · '+item.title+' | Qin Unity';
  el('viewer').title=item.title;
  const path=new URL(item.path+mode,location.href);
  path.searchParams.set('library','1');
  el('viewer').src=path.href;
}
for(const item of catalog){
  const opt=make('option',item.number+' / '+catalog.length+'   '+item.title);opt.value=item.number;el('jump').append(opt);
}
el('jump').onchange=()=>{location.hash='case='+el('jump').value};
el('back').onclick=()=>{location.hash=active};
el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);
el('sources').onclick=()=>listSources();
el('clear').onclick=()=>{search.value='';cards();search.focus()};
search.oninput=cards;
window.addEventListener('hashchange',render);
window.addEventListener('keydown',e=>{
  if(current<0||e.target===el('jump')||e.metaKey||e.ctrlKey||e.altKey)return;
  if(e.key==='Escape')location.hash=active;
  if(e.key==='ArrowRight')move(1);
  if(e.key==='ArrowLeft')move(-1);
});
render();
