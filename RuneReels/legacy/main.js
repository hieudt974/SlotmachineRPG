import {lobby} from './lobby.js'
import {heroes,worlds,cores,fresh,wave,roll,resolve,army,step,pick} from './engine.js'
import {paint,screenY} from './scene.js'
const el=id=>document.getElementById(id),hud=el('hud'),overlay=el('overlay')
const resize=()=>document.body.style.setProperty('--scale',Math.min(document.documentElement.clientWidth/420,document.documentElement.clientHeight/830))
onresize=resize;resize()
let data
try{data=JSON.parse(localStorage.getItem('runeReels1'))}catch{}
const p=data?.p||fresh()
let r=data?.r||wave(),a=army(p,r),state=data?.state||'ready',selected=-1,slot=0,hero=0,clock=0,last=0,timer,audio
function save(){
 try{localStorage.setItem('runeReels1',JSON.stringify({p,r,state}))}catch{toast('Trình duyệt không cho lưu tiến độ')}
}
function beep(hz=520,len=.07){
 if(!p.sound||!window.AudioContext)return
 audio??=new AudioContext()
 const osc=audio.createOscillator(),g=audio.createGain()
 osc.frequency.value=hz;osc.type='triangle';osc.connect(g);g.connect(audio.destination)
 g.gain.value=.11;g.gain.exponentialRampToValueAtTime(.001,audio.currentTime+len)
 osc.start();osc.stop(audio.currentTime+len)
}
function toast(t){el('toast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>el('toast').textContent='',1800)}
const icon=(id,cls='')=>'<img alt="" class="'+cls+'" src="'+art[id]+'">'
const btn=(act,html,cls='',disabled=false)=>'<button data-act="'+act+'" class="'+cls+'" '+(disabled?'disabled':'')+'>'+html+'</button>'
const money=()=>'<div class="row">'+icon('gold')+p.gold+'　'+icon('diamond')+p.gems+'</div>'
const card=(act,img,title,desc,more='')=>btn(act,icon(img)+'<span>'+title+'<br><small>'+desc+'</small></span>'+more,'card')
const colors=[['#73caff','#2678cd'],['#ffad69','#d75e32'],['#81eda7','#209776'],['#da98ff','#9343ce'],['#ffdd73','#d99827'],['#fff384','#ef822d']]
let home=state==='ready'||state==='battle'||state==='spin'
function render(){
 document.body.style.setProperty('--bg','url('+art['map'+r.c]+')')
 document.querySelector('canvas').hidden=home
 if(home){hud.innerHTML=lobby(p,r,btn,icon);return}
 const battle=state==='battle',busy=state==='spin'||battle
 const top='<header>'+btn(battle?'menu':'home',battle?'Ⅱ Dừng':'‹ Menu','box',state==='spin')+'<div class="place">'+worlds[r.c]+'</div>'+
 '<div class="row">'+btn('speed',p.speed+'×','box',state==='spin')+btn(battle?'buffs':'menu',icon(battle?'gem':'gear'),'box',state==='spin')+'</div></header>'+

 '<div class="bar">Đợt '+r.w+' / 5　'+[1,2,3,4].map(i=>'<span class="'+(i<=r.w?'on':'')+'"></span>').join('')+icon('skull_boss')+'</div>'+
 ''
 if(battle){
  hud.innerHTML=top+'<div class="live">'+p.team.map((id,i)=>'<div>'+icon('p'+id)+'<meter min="0" max="1" value="1"></meter></div>').join('')+'</div>'
  return
 }
 hud.innerHTML=top+'<div class="vs">VS</div>'+
 '<section class="machine"><div class="tools">'+btn('help',icon('info'),'',state==='spin')+(battle?'Đang giao chiến…':selected>=0?'Chọn ô thứ hai để đổi chỗ':state==='spin'?'Đang quay…':r.msg)+'</div>'+
 '<div class="layout"><div class="reels">'+r.board.map((s,i)=>{
 const [edge,tint]=colors[s]
 return btn('cell'+i,icon(s===5?'star_gold':'p'+p.team[s])+(r.rank[s]?'<sup>+'+r.rank[s]+'</sup>':''),'tile '+(selected===i?'selected ':r.hit.includes(i)?'hit ':'')+(state==='spin'?'spin':''),battle).replace('<button','<button style="--edge:'+edge+';--tint:'+tint+'"')
 }).join('')+[0,1,2,3].map(i=>'<i class="stud" style="'+(i%2?'left':'right')+':0;'+(i<2?'top':'bottom')+':0"></i>').join('')+'</div>'+
 '<div class="stack"><div class="wallet gold">'+icon('gold')+' '+r.coins+'</div>'+
 btn('roll',icon('refresh')+' QUAY<small>'+icon('gold')+' '+r.price+'</small>','action orange',busy||r.price>r.coins)+
 btn('fight',icon('swords')+(battle?'ĐANG ĐẤU':'VÀO TRẬN'),'action',busy)+'</div></div>'+
 '<div class="between">'+btn('swap',icon('refresh')+' Đổi ô ×'+r.swap,'box',busy||!r.swap)+btn('buffs',icon('gem')+' Cổ ngữ ×'+r.buff.length,'box',busy)+btn('help','Luật chơi','box',busy)+'</div></section>'
}
function modal(title,body,close=true){
 overlay.innerHTML='<section class="panel"><h2>'+title+'</h2>'+body+(close?btn('close','Quay lại','action'):'')+'</section>'
}
function close(){overlay.innerHTML=''}
function start(c){
 r=wave(c);state='ready';selected=-1;a=army(p,r);close();save();render()
}
function showTeam(){
 modal('Đội hình','<small>'+(r.w>1||r.price>100||r.swap<1?'Đội hình đã khóa trong chiến dịch này.':'Hai vị trí đầu ở tiền tuyến. Chọn vị trí rồi chọn tướng.')+'</small><div class="row" style="margin:12px 0">'+p.team.map((h,i)=>btn('slot'+i,icon('p'+h)+'<br>'+(i+1),'box '+(i===slot?'selected':''))).join('')+'</div><b>Vị trí '+(slot+1)+' • '+heroes[p.team[slot]][0]+'</b><div class="grid">'+heroes.map(([name],i)=>btn('put'+i,icon('p'+i)+name+'<br>'+(p.lv[i]?'Cấp '+p.lv[i]:'Chưa có'),p.team.includes(i)?'gold':'',!p.lv[i])).join('')+'</div><small>Chọn tướng đang ra trận để hoán đổi vị trí.</small>')
}
function collection(){
 const [name,role,hp,dmg,,skill]=heroes[hero],lv=p.lv[hero],f=1+.105*(lv-1)
 modal('Sảnh tướng',money()+'<div class="grid">'+heroes.map(([n],i)=>btn('view'+i,icon('p'+i)+n+'<br>'+(p.lv[i]?'Cấp '+p.lv[i]:'Chưa có'),hero===i?'gold selected':'')).join('')+'</div><b>'+name+' • '+role+'</b><p>'+skill+'</p>'+(lv?icon('heart')+Math.round(hp*f)+'　'+icon('role_attacker')+Math.round(dmg*f)+btn('upgrade',lv===10?'Đã đạt cấp tối đa':'Nâng cấp • '+icon('gold')+lv*60,'action orange',lv===10||p.gold<lv*60):btn('summon','Đến triệu hồi','action orange')))
}
function summon(result=''){
 modal('Cổng triệu hồi',money()+(result||icon('key_summon','big'))+'<p>12 tướng có cơ hội ngang nhau.<br>Trùng tướng nhận 120 vàng.</p>'+btn('pull','Triệu hồi • '+icon('diamond')+'100','action orange',p.gems<100))
}
function reward(c){return icon('gold')+(600+250*c)+'　'+icon('diamond')+'150'}
function maps(loot=false){
 modal(loot?'Rương chiến dịch':'Chọn chiến dịch',money()+worlds.map((n,i)=>card(loot?'claim'+i:'go'+i,loot?(p.wins[i]===2?'chest_open':'chest_closed'):'p'+[18,25,24,26,27][i],(i+1)+'. '+n,loot?reward(i):'5 đợt • '+['Quân đoàn Goblin','Kỵ binh hoang dã','Lính giáo băng','Hội sát thủ','Vệ binh hắc ám'][i],loot?['','Nhận','Đã nhận'][p.wins[i]]||icon('lock'):p.wins[i]?'✓':i===r.c?'◀':'›')).join('')+'<small>'+(loot?'Hạ boss để mở rương lần đầu.':'Có thể thử cả 5 vùng ngay từ đầu.')+'</small>')
}
function outcome(){
 if(state==='core')modal('Vượt đợt '+r.w+'!','<p>Chọn một cổ ngữ cho các đợt tiếp theo.</p>'+r.options.map(i=>card('core'+i,cores[i][2],cores[i][0],cores[i][1])).join(''),false)
 if(state==='win'||state==='loss'){
 const win=state==='win'
 modal(win?'Chiến thắng!':'Thất bại',icon(win?'chest_closed':'skull_boss','big')+'<h3>'+worlds[r.c]+' • Đợt '+r.w+'/5</h3><p>Thưởng trận đã cộng　'+icon('gold')+r.prize+(win?'　'+icon('diamond')+50:'')+'</p>'+(p.wins[r.c]===1?btn('finish','Nhận rương '+reward(r.c),'action orange'):'')+btn('next',win&&r.c<4?'Đến '+worlds[r.c+1]:'Chơi lại','action')+btn('restart','Về menu','action'),false)
 }
}
function claim(c){
 if(p.wins[c]!==1)return toast(p.wins[c]?'Bạn đã nhận rương này':'Cần thắng chiến dịch trước')
 p.wins[c]=2;p.gold+=600+250*c;p.gems+=150;save();beep(950,.4);toast('Đã nhận '+(600+250*c)+' vàng và 150 kim cương')
}
function settle(result){
 beep(result==='win'?840:170,.4)
 if(result==='win'&&r.w<5){
 state='core';r.options=[]
 while(r.options.length<3){
 const i=pick(cores.map((_,i)=>i))
 if(!r.buff.includes(i)&&!r.options.includes(i))r.options.push(i)
 }
 }else{
 state=result;r.prize=r.w*35+(result==='win'?175:0);p.gold+=r.prize
 if(state==='win')p.gems+=50
 if(state==='win'&&!p.wins[r.c])p.wins[r.c]=1
 }
 save();render();outcome()
}
document.addEventListener('click',e=>{
 const act=e.target.closest('button')?.dataset.act
 if(!act)return
 const n=Number(act.match(/\d+/)?.[0]),cmd=act.replace(/\d+/,'')
 beep(380)
 switch(cmd){
 case 'play':home=false;render();break
 case 'home':home=true;selected=-1;render();break
 case 'close':close();if(home)render();break
 case 'speed':p.speed=p.speed===1?2:p.speed===2?4:1;save();render();break
 case 'menu':modal(state==='battle'?'Tạm dừng':'Rune Reels','<p>Vệ binh cổ ngữ</p>'+btn('sound','Âm thanh • '+(p.sound?'Bật':'Tắt'),'action')+btn('go'+r.c,'Chơi lại chiến dịch','action orange')+'<p><small>Rune Reels • Three.js</small></p>');break
 case 'sound':p.sound=!p.sound;save();close();break
 case 'help':modal('Cách chơi','<div style="text-align:left"><p>1. Quay để ghép 3 hình giống nhau theo hàng, cột hoặc đường chéo. Sao vàng thay được mọi tướng. Ba sao tăng bậc vị trí đầu.</p><p>2. Mỗi đường trúng tăng 22% máu và công cơ bản của tướng trong chiến dịch. Chạm hai ô để đổi chỗ. Mỗi đường chỉ trả một lần mỗi lượt quay.</p><p>3. Lượt đầu mỗi đợt luôn trúng. Xu quay làm mới mỗi đợt. Vàng nâng cấp tướng được giữ riêng.</p><p>4. Bấm Vào trận để tự chiến đấu. Chọn cổ ngữ sau khi thắng. Hạ boss đợt 5 để nhận rương.</p></div>');break
 case 'roll':
 if(state!=='ready'||r.coins<r.price)return
 selected=-1;state='spin';render();beep(270,.35)
 roll(r)
 for(let col=0;col<3;col++){
  setTimeout(()=>{
   beep(430+col*100)
   document.querySelectorAll('.tile').forEach((tile,i)=>{
    if(i%3!==col)return
    const s=r.board[i]
    tile.classList.remove('spin')
    tile.innerHTML=icon(s===5?'star_gold':'p'+p.team[s])
    tile.style.setProperty('--edge',colors[s][0])
    tile.style.setProperty('--tint',colors[s][1])
   })
   if(col===2){
    a=army(p,r);state='ready';beep(r.hit.length?960:245,.25);render();save();celebrate()
   }
  },300+col*155)
 };break
 case 'swap':selected=-1;render();toast('Chạm lần lượt hai ô muốn đổi');break
 case 'cell':
 if(state!=='ready')return
 if(!r.swap)return toast('Đã dùng hết lượt đổi ô')
 if(selected<0)selected=n
 else{
 if(selected!==n){
 const b=r.board;[b[n],b[selected]]=[b[selected],b[n]];r.swap--;resolve(r);a=army(p,r);save();celebrate()
 }
 selected=-1
 }
 render();break
 case 'fight':selected=-1;a=army(p,r);state='battle';render();break
 case 'buffs':modal('Sức mạnh trong trận',p.team.map((h,i)=>'<p>'+icon('p'+h)+' '+heroes[h][0]+'　+'+(r.rank[i]*22)+'% máu và công</p>').join('')+(r.buff.map(i=>'<p>'+icon(cores[i][2])+' '+cores[i][1]+'</p>').join('')||'Thắng đợt đầu để chọn cổ ngữ.'));break
 case 'maps':maps();break
 case 'loot':maps(true);break
 case 'claim':claim(n);maps(true);break
 case 'go':
 if(r.w>1||r.price>100||r.swap<1||state==='battle')modal('Bắt đầu lại?','Tiến độ chiến dịch hiện tại sẽ mất. Tướng và tài nguyên đã nhận vẫn còn.'+btn('start'+n,'Bắt đầu '+worlds[n],'action orange'))
 else start(n)
 break
 case 'start':start(n);break
 case 'team':showTeam();break
 case 'slot':slot=n;showTeam();break
 case 'put':{
 if(r.w>1||r.price>100||r.swap<1)return toast('Chỉ thay đội trước khi quay hoặc đổi ô')
 const old=p.team.indexOf(n)
 if(old>=0)p.team[old]=p.team[slot]
 p.team[slot]=n;a=army(p,r);save();render();showTeam();break}
 case 'heroes':collection();break
 case 'view':hero=n;collection();break
 case 'upgrade':p.gold-=60*p.lv[hero];p.lv[hero]++;a=army(p,r);save();collection();beep(800,.2);break
 case 'summon':summon();break
 case 'pull':{
 if(p.gems<100)return
 p.gems-=100;const h=pick(heroes.map((_,i)=>i)),dup=p.lv[h]
 if(dup)p.gold+=120;else p.lv[h]=1
 save();summon('<div>'+icon('p'+h,'big')+'</div><b>'+heroes[h][0]+(dup?' • Trùng tướng +120 vàng':' • Tướng mới!')+'</b>');beep(910,.35);break}
 case 'core':r=wave(r.c,r.w+1,r.rank,[...r.buff,n]);a=army(p,r);state='ready';save();close();render();break
 case 'finish':claim(r.c);outcome();break
 case 'next':start(state==='win'&&r.c<4?r.c+1:r.c);break
 case 'restart':home=true;start(r.c);break
 }
})
function celebrate(){
 for(let i=0;i<5;i++){
  if(!r.hit.some(index=>r.board[index]===i))continue
  const u=a[i],label=document.createElement('span')
  label.className='gain';label.textContent='✦ +22%'
  label.style.left=(u.x-37)+'px';label.style.top=(screenY(u.y,false)-58)+'px'
  el('fx').append(label);setTimeout(()=>label.remove(),1100)
 }
}
function damage(u,v,h){
 v.flash=clock+.12
 const f=document.createElement('span')
 f.className='damage';f.style.cssText='left:'+(v.x-12)+'px;top:'+(screenY(v.y,true)-62)+'px;color:'+(v.foe?'#fff38b':'#ff9895')
 f.textContent=Math.round(h);el('fx').append(f);setTimeout(()=>f.remove(),700)
 if(u.range>80){
 const bolt=document.createElement('div')
 bolt.style.cssText='position:absolute;width:10px;height:10px;border-radius:100%;background:white;box-shadow:0 0 8px 4px '+(u.foe?'#ff6644':'#72edff')
 el('fx').append(bolt)
 bolt.animate([u,v].map(o=>({transform:'translate('+o.x+'px,'+(screenY(o.y,true)-30)+'px)'})),160).onfinish=()=>bolt.remove()
 }
}
function loop(ms){
 const dt=Math.min((ms-last)/1000,.09);last=ms
 if(!home&&!overlay.firstChild){
 clock+=dt
 if(state==='battle')for(let j=0;j<p.speed;j++){
 const result=step(a,r,dt,damage)
 if(result){settle(result);break}
 }
 if(state==='battle')hud.querySelectorAll('meter').forEach((bar,i)=>bar.value=Math.max(0,a[i].hp/a[i].max))
 paint(a,r,clock,state==='battle')
 }
 requestAnimationFrame(loop)
}
if(['battle','spin'].includes(state))state='ready'
render();outcome();requestAnimationFrame(loop)
