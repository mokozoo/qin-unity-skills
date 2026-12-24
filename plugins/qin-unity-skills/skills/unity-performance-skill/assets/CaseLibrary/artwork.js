'use strict';

// Small, decorative module icons. The lesson views own the actual Unity evidence.
function drawCover(root, id) {
  const colors = {
    texture: ['#153034','#35695e','#abe886','#53c39a','#17645d'],
    batch:   ['#142342','#384f84','#8df8ff','#38addf','#3850ac'],
    runtime: ['#221d40','#543d82','#dfb7ff','#9c77f4','#5531a7'],
    assets:  ['#392432','#814a37','#ffefa0','#ffb04a','#b64721'],
    effects: ['#301635','#893753','#ffe592','#ff7175','#ad2b74'],
    physics: ['#132b3b','#275468','#80ffdf','#2fb4cb','#186ca3'],
    build:   ['#322335','#784543','#ffe7a6','#fc9962','#b5493d'],
    web:     ['#14253f','#285985','#a0f6ff','#4fbbff','#2858bd'],
    delivery:['#112d35','#237269','#b5ffec','#53e2b4','#167887'],
    frames:  ['#252043','#513f83','#f4c8ff','#c685ff','#7244cb']
  };
  const [base,glow,light,mid,dark] = colors[id];
  root.style.setProperty('--base',base);
  root.style.setProperty('--glow',glow);
  const repeat = (n,f) => Array.from({length:n},(_,i)=>f(i)).join('');
  const linear = (name,a,b,c) => '<linearGradient id="'+id+name+'" x2=".3" y2="1"><stop stop-color="'+a+'"/><stop offset=".55" stop-color="'+b+'"/><stop offset="1" stop-color="'+c+'"/></linearGradient>';
  const paint = name => 'url(#'+id+name+')';
  const face = paint('front'), edge = paint('edge'), pearl = paint('pearl');
  const path = (d,fill,stroke='none',w=1) => '<path d="'+d+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+w+'"/>';
  const line = (d,stroke=light,w=1.5) => path(d,'none',stroke,w);
  const circle = (x,y,r,fill,stroke='none',w=1) => '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+w+'"/>';
  const box = (x,y,w,h,r,fill,stroke='none',sw=1) => '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+sw+'"/>';
  const group = (transform,contents) => '<g transform="'+transform+'">'+contents+'</g>';
  const fade = (opacity,contents) => '<g opacity="'+opacity+'">'+contents+'</g>';
  const sparkle = (x,y,s) => group('translate('+x+' '+y+') scale('+s+')',path('M0 -8Q1 -1 7 0Q1 1 0 8Q-1 1 -7 0Q-1 -1 0 -8',light));
  const cube = (x,y,s,top,side,front) => group('translate('+x+' '+y+') scale('+s+')',
    path('M-23 0 0-12 23 0 0 12Z',top)+path('M-23 0 0 12V38L-23 26Z',front)+path('M0 12 23 0V26L0 38Z',side)+line('M-23 0 0 12 23 0M0 12V38','#fff7',1));
  const grid = fade(.15,repeat(14,i=>line('M'+(i*22-60)+' 145l152 -80M'+(i*22-5)+' 145l-152 -80',mid,.7)));
  const orb = (x,y,r,name) => circle(x,y,r,paint(name))+circle(x-r*.35,y-r*.4,r*.16,'#fff9');
  const art = {
    texture() {
      return grid + group('translate(19 -4) rotate(12 126 70)',box(76,26,97,79,9,edge,mid)+
        repeat(4,i=>repeat(5,j=>box(83+j*17,32+i*17,15,15,2,(i+j)%2?dark:mid))))+
        group('rotate(-9 116 66)',box(61,23,112,90,10,dark)+box(61,18,112,90,10,'#164345',light,2)+
        repeat(5,i=>repeat(6,j=>box(66+j*17,22+i*16,17,16,0,(i+j)%2?'#235359':'#31645f')))+
        '<image href="projects/texture/after.png" x="52" y="11" width="131" height="98" style="image-rendering:pixelated"/>'+
        line('M69 36v-9h10M166 89v10h-10','#e1ffda',2))+sparkle(187,25,.88);
    },
    batch() {
      const pieces = [];
      for(let i=0;i<3;i++) for(let j=0;j<3;j++) {
        const pos = (i===1 && j===1);
        pieces.push(cube(124+(i-j)*25,34+(i+j)*13+(pos?-23:0),.91,
          pos?'#c5ffed':light,pos?'#18a998':edge,pos?'#5debc3':face));
      }
      return grid + fade(.67,line('M43 74l76 42q5 3 10 0l76 -42M44 68l10 -6M204 68l-10 -6',light,1.1))+
        pieces.join('')+cube(124,34,.91,'#dafff4','#1ca99a','#56ebce')+sparkle(171,31,.89);
    },
    runtime() {
      const buses = repeat(5,i=> {
        const y=41+i*12, offset=8*Math.abs(2-i);
        return line('M94 '+y+'H'+(71-offset)+'l-11 '+(i-2)*6+'H'+(30-offset),mid,1.6)+
          circle(30-offset,y+(i-2)*6,2.4,light)+box(71,y-2,16,5,1,pearl);
      });
      return fade(.68,buses+group('translate(248) scale(-1 1)',buses))+
        repeat(2,i=>group(i?'translate(248 132) rotate(180)':'',repeat(7,j=>box(92+10*j,16,4,15,1.5,pearl))))+
        box(81,27,86,84,13,dark)+box(81,23,86,84,13,edge,light,1.4)+box(87,29,74,72,9,'#382665',mid)+
        box(94,35,60,60,6,face)+box(97,38,54,54,5,'#49327a')+
        line('M113 57l-8 8 8 8M135 57l8 8-8 8M128 51l-8 28','#fcf5ff',3.8)+circle(90,32,2,'white')+sparkle(167,24,.85);
    },
    assets() {
      return group('rotate(-7 124 66)',path('M65 40Q65 32 74 32H104L114 42H175Q182 42 182 50V100Q182 107 173 107H74Q65 107 65 100Z',edge,mid)+
        group('rotate(13 128 74)',box(93,22,78,71,6,'#ffcdaa','#fff6c8'))+
        group('rotate(-6 122 63)',box(81,25,80,73,6,pearl,'#fff5d7')+circle(99,40,5,mid)+path('M84 68l22-19 12 9 15-17 25 27Z',dark))+
        path('M72 106Q65 105 67 98L77 59Q78 53 85 53H190Q196 53 194 60L184 100Q182 106 175 106Z',face,light,1.2)+
        line('M85 59h101','#fff7',1.7)+path('M114 78l15-7 14 7-14 7Z',light)+path('M114 83l15 7 14-7v4l-14 7-15-7Z',light))+sparkle(60,30,1);
    },
    effects() {
      return fade(.72,repeat(3,i=>group('translate(124 91) scale(1 .26)',circle(0,0,52+i*14,'none',i===1?light:mid,i+1))))+
        repeat(17,i=>group('translate(124 65) rotate('+(i*21.2)+')',path('M-1 -36l1 -'+(13+i%4*8)+' 1 '+(13+i%4*8)+'Z',i%2?mid:light)))+
        fade(.48,path('M50 44L110 75 77 15 122 59 165 10 149 59 211 26 143 83 178 93 137 97 97 99 110 88Z',mid))+
        path('M124 99C96 100 84 78 101 55Q100 71 111 70C98 42 135 39 121 10Q151 32 141 59L157 43Q166 83 140 96Z',face,'#ffdba0',1.4)+
        path('M122 97C91 82 127 69 123 45Q147 65 133 79L145 72Q146 92 122 97Z',light)+
        path('M124 97Q110 88 127 73Q137 87 124 97Z','white')+sparkle(69,50,.95)+sparkle(174,70,.7)+sparkle(140,20,.64);
    },
    physics() {
      return grid + fade(.72,line('M50 94L122 56 203 94 131 125Z',mid,1.3))+
        '<g stroke-dasharray="3 5">'+line('M32 81Q64 5 106 50T162 69Q182 38 214 57',light,2)+'</g>'+
        fade(.42,circle(78,91,24,'#0b2c4c')+circle(154,98,21,'#0b2c4c'))+
        orb(81,65,27,'ball')+orb(151,80,22,'warm')+orb(167,35,11,'ball')+
        line('M112 58l8 7 3-12M114 85l7 -4M131 48l5-8','#f7ffd0',2.9)+sparkle(57,36,.8);
    },
    build() {
      return grid + cube(124,41,1.94,light,edge,face)+
        path('M94 32l15-8 46 24v26l-15 8V56Z','#fff0bf')+
        path('M140 56l15-8v25l-7 1-8 7Z','#f9c984')+
        path('M86 69l24 12v15L86 84Z','#ffdeb0')+line('M90 75l11 6M90 80l15 8',dark,1.6)+
        line('M70 46l0 41 41 23M178 46v39l-41 24',mid,1.3)+sparkle(177,30,.9);
    },
    web() {
      const mesh = circle(0,0,35,edge,light,1.5)+line('M-35 0H35M0-35V35M-30-17Q0-8 30-17M-30 17Q0 8 30 17',light,1.15)+
        '<ellipse rx="17" ry="35" fill="none" stroke="'+light+'" stroke-width="1.3"/>';
      return box(51,24,137,84,9,edge,mid,1.4)+box(55,39,129,64,6,'#102b50')+
        repeat(3,i=>circle(61+i*9,32,2.3,i===0?'#fff':light))+
        fade(.48,line('M64 56h35M64 64h20M64 72h26M64 80h16',mid,3))+
        group('translate(136 71) rotate(17)',mesh)+
        path('M177 51L150 84H165L156 111 191 71H175L187 51Z','#ffdd7a','#fff1c0',1.4)+sparkle(103,31,1);
    },
    delivery() {
      return fade(.38,repeat(3,i=>line('M27 '+(72+i*11)+'h27l18 18h26M221 '+(66+i*11)+'h-23l-18 18h-23',light,1.25)))+
        path('M84 87C45 88 45 38 83 40C93 1 155 7 158 43C199 32 209 87 170 87Z',edge,mid,2)+
        path('M84 82C50 82 50 39 87 44C98 4 151 13 155 49C195 36 201 82 168 82Z',face,light,1.3)+
        path('M114 55h20v24h17l-27 28-27-28h17Z',pearl,dark,2)+
        line('M85 101v8q0 6 6 6h66q6 0 6-6v-8',light,3.6)+sparkle(66,31,1)+sparkle(178,22,.72);
    },
    frames() {
      return path('M55 100A69 69 0 0 1 193 100Z',edge,mid,1)+path('M60 100A64 64 0 0 1 188 100Z','#201e40')+
        repeat(23,i=>group('translate(124 98) rotate('+(-90+i*180/22)+')',
          line('M0-56V-'+(i%5===0?'39':'44'),i>17?'#ff9977':i>12?light:mid,4.6)))+
        path('M119 94L164 60 129 102Z','#ff977b','#ffe1b4',1.3)+
        circle(124,99,11,face,light,1.6)+circle(124,99,5,'white')+
        line('M73 22l8 9M182 22l-6 8M124 13v9',light,2.6)+sparkle(49,63,.8);
    }
  };
  const gradient = (suffix,a,b,c) => '<radialGradient id="'+id+suffix+'" cx=".3" cy=".23" r=".8"><stop stop-color="'+a+'"/><stop offset=".6" stop-color="'+b+'"/><stop offset="1" stop-color="'+c+'"/></radialGradient>';
  const defs = linear('front',light,mid,dark)+linear('edge',mid,dark,base)+linear('pearl','#fff',light,mid)+
    gradient('ball','#eeffff',mid,dark)+gradient('warm','#fff4cc','#ffaa61','#b04752');
  const stars = repeat(34,i=>circle((7+i*53)%242,8+(13+i*73)%114,i%3===0?1.2:.65,light));
  root.innerHTML = '<svg viewBox="0 0 248 132" fill="none" stroke-linecap="round" stroke-linejoin="round" focusable="false"><defs>'+
    defs+'</defs>'+fade(.52,stars)+art[id]()+'</svg>';
}
