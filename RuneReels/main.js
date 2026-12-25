import {newRun,profile,price,spin,adjust,absorb,absorbGain,promote,offer,kind,finish,threshold,paths,catalog,types,pics,tiers,has,costs,names,worlds,gates,lines,settle,summon,sample} from './engine.js'
import {army,step,factions} from './combat.js'
import {paint,screenY} from './scene.js'
import {burst,drawFx,clear} from './effects.js'
const el=id=>document.getElementById(id),hud=el('hud'),overlay=el('overlay'),canvas=document.querySelector('canvas')
const resize=()=>document.body.style.setProperty('--scale',Math.min(document.documentElement.clientWidth/420,document.documentElement.clientHeight/830))
onresize=resize;resize()
const key='rune-summon-v1'
let ending=null
let data
try{data=JSON.parse(localStorage.getItem(key))}catch{}
const p=data?.p||profile()
let r=data?.r||null,a=[],home=true,battle=false,busy=false,donor=null,drag,clock=0,last=0,timer,audio,tick=0,lag=0
function save(){
 try{localStorage.setItem(key,JSON.stringify({p,r}))}catch{toast('Không lưu được tiến độ')}
}
function beep(hz=520,len=.07,finish=hz){
 if(!p.sound||!window.AudioContext)return
 audio??=new AudioContext()
 const osc=audio.createOscillator(),g=audio.createGain()
 osc.frequency.value=hz;osc.frequency.exponentialRampToValueAtTime(finish,audio.currentTime+len)
 osc.type='triangle';osc.connect(g);g.connect(audio.destination)
 g.gain.value=.105;g.gain.exponentialRampToValueAtTime(.001,audio.currentTime+len)
 osc.start();osc.stop(audio.currentTime+len)
}
function toast(t){el('toast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>el('toast').textContent='',1800)}
const icon=(id,cls='')=>'<img alt="" class="'+cls+'" src="'+art[id]+'">'
const btn=(act,html,cls='',disabled=false)=>'<button data-act="'+act+'" class="'+cls+'" '+(disabled?'disabled':'')+'>'+html+'</button>'
const card=(act,img,title,desc,more='')=>btn(act,icon(img)+'<span>'+title+'<br><small>'+desc+'</small></span>'+more,'card')
const symbol=h=>icon(h===6?'star_gold':'p'+pics[h])
const action=(act,label,disabled=false)=>btn(act,label,'action orange',disabled)
const unit=uid=>r.units.find(x=>x.uid===uid)
const core=id=>catalog[id-1]
const colors=[['#73caff','#2678cd'],['#81eda7','#209776'],['#6eeaff','#147a90'],['#da98ff','#9343ce'],['#ffad69','#d75e32'],['#ff827c','#bc2352'],['#fff384','#ef822d']]
function modal(title,body,back=true){
 overlay.innerHTML='<section class="panel"><h2>'+title+'</h2>'+body+(back?btn('close','Quay lại','action'):'')+'</section>'
}
function close(){overlay.innerHTML=''}
function lobby(){
 const run=r&&!r.end
 return `<section class="lobby" style="--scene:url(${art.home})">
 <header>${btn('maps',icon('scroll'),'mapbtn')}<div class="counter">${icon('diamond')} ${p.origin} Originite</div>${btn('settings',icon('gear'),'mapbtn')}</header>
 <div class="chapter"><div class="eyebrow">✦　CHIẾN DỊCH 01　✦</div><h1>Open Forest</h1>
 <div>Easy　·　${run?'Đợt '+r.w+' / 10':'10 đợt'}　·　Nudge</div></div>
 <div class="portal">${btn('guide',icon('refresh')+'<strong>'+(run?r.units.length+' quân đã triệu hồi':'Quay để triệu hồi')+'</strong>')}</div>
 <div class="shortcuts">${[['maps','scroll','Bản đồ'],['book','helmet','Bộ sưu tập'],['research','gem','Nghiên cứu'],['rewards','chest_closed','Mốc thưởng']].map(([id,img,label])=>btn(id,icon(img)+label)).join('')}</div>
 ${btn('play',icon('swords')+(run?'TIẾP TỤC':'BẮT ĐẦU'),'action orange play')}
 ${btn('guide','Luật chơi và phạm vi thử nghiệm','choose')}</section>`
}
function render(){
 document.body.style.setProperty('--bg','url('+art.map0+')')
 canvas.hidden=home
 if(home){hud.innerHTML=lobby();return}
 const top='<header>'+btn(battle?'pause':'home',battle?'Ⅱ Dừng':'‹ Menu','box',busy)+'<div class="place">Open Forest</div><div class="row">'+btn('speed',p.speed+'×','box')+btn('settings',icon('gear'),'box',busy)+'</div></header>'
 const gate=6-r.w%5
 const status='<div class="status">'+icon('heart')+' '+r.lives+'　'+icon('helmet')+' '+r.units.length+'/5　'+icon('gem')+' '+r.ess+'　'+btn('info','Đợt '+r.w+'/10 • '+kind(r.w),'',busy)+'</div>'
 if(battle){
  hud.innerHTML=top+status+(r.w===10?'<div class="bossbar"><b>Grimwolf Orc</b><progress max="1900" value="1900"></progress><small id="bossinfo"></small></div>':'')+'<div class="live"><div id="time"></div>'+btn('dps','Sát thương','box')+btn('pause','Tạm dừng','box')+'</div>'
  return
 }
 const over=r.units.length>5
 const next=gates.find(g=>g>r.spins)
 const message=over?'Quá 5 quân • Hấp thụ hoặc vào trận':busy?'Đang quay…':donor?'Chọn quân nhận • Chạm lại để hủy':r.msg
 const coords=r.units.map(u=>btn('unit'+u.uid,'<small>'+(u.locked?'◆ ':'')+'Lv.'+u.lv+'</small>','token '+(donor===u.uid?'chosen':''),busy).replace('<button','<button style="left:'+(u.x-34)+'px;top:'+(screenY(u.y,false)-65)+'px"')).join('')
 const cells=Array.from({length:9},(_,i)=>{
  const h=r.board[i],col=colors[h]||['#644d73','#312b51']
  return btn('col'+i%3,(h==null?'<i>✦</i>':symbol(h))+(i===r.flags.clover?'<sup>☘</sup>':''),'tile '+(r.hit.includes(i)?'hit ':'')+(busy?'spin':''),busy||h==null).replace('<button','<button style="--edge:'+col[0]+';--tint:'+col[1]+'"')
 }).join('')
 const tools='<div class="between">'+btn('nudge','Nudge ×'+r.uses,'box',busy||!r.board.length)+btn('absorb','Absorb','box',busy||r.units.length<2)+btn('cores','Core '+(next?r.spins+'/'+next:r.cores.length),'box',busy)+btn('guide','?','box',busy)+'</div>'
 hud.innerHTML=top+status+coords+
 '<div class="vs">'+(r.w%5?'VS':kind(r.w))+'</div>'+
 (r.units.length?'':'<div class="empty">'+icon('refresh')+'<b>Sân trống</b><br>Quay để gọi quân đầu tiên</div>')+
 '<div class="forecast">'+(r.w%5?(r.w<5?'Judgment':'Boss')+' • Còn '+gate+' đợt tính cả đợt này':'Thua đợt này sẽ kết thúc lượt chơi')+'</div>'+
 '<section class="machine"><div class="tools">'+message+'</div><div class="layout"><div class="reels">'+cells+'</div>'+
 '<div class="stack"><div class="wallet gold">'+icon('gold')+' '+r.gold+'</div>'+
 btn('roll',icon('refresh')+' QUAY<small>'+icon('gold')+' '+(price(r)+(r.double?200:0))+'</small>','action orange',busy||over||price(r)+(r.double?200:0)>r.gold)+
 btn('fight',icon('swords')+'VÀO TRẬN','action',busy||!r.units.length)+'</div></div>'+tools+'</section>'
}
function pending(){
 if(!r||home)return
 if(r.end){
  modal(r.end,'<p>Đợt '+r.w+' • '+kind(r.w)+'</p>'+r.ledger.map(m=>'<p>'+m.key.split('-')[2]+'　+'+m.base+(m.first?' × 2 lần đầu':'')+'</p>').join('')+'<p>'+icon('diamond')+' +'+r.award+' Originite　•　Tổng '+p.origin+'</p>'+action('return','Về menu'),false)
 }else if(r.evolve){
  const u=unit(r.evolve)
  modal('Tiến hóa • '+u.name,[0,1].filter(b=>u.branch==null||u.branch===b).map(b=>{
   const path=paths[u.base+b];return card('evolve'+b,'p'+u.id,path[u.stars+2],path[5]+' • '+path[6])
  }).join(''),false)
 }else if(r.offer){
  modal('Chọn Core • Lượt '+r.spins,r.offer.map(i=>card('pick'+i,'gem',core(i)[1],core(i)[3]+' • '+core(i)[6])).join('')+btn('reroll','Đổi • '+r.fee+' Essence / Có '+r.ess,'action',r.fee>2||r.ess<r.fee),false)
 }else if(r.contractOffer){
  modal('Merc Contract',r.contractOffer.map(h=>card('hire'+h,'p'+pics[h],types[h],'Normal')).join(''),false)
 }
}
function showCore(){
 let extra=''
 if(has(r,3)&&r.board.length)extra+=action('ban','Ban Stamp')
 if(has(r,6))extra+=action('double','X2 • 200 Gold '+(r.double?'✓':''))
 if(has(r,9))extra+=action('merc','Merc Contract • 200 Gold',r.gold<200||r.contract>=2)
 if(has(r,35)&&!r.twist&&!matchesBoard())extra+=action('swap','Crooked Fang',!r.board.length)
 if(has(r,37)&&!r.twist)extra+=action('turn','Trickster’s Cube',!r.board.length)
 modal('Core • '+r.cores.length+'/8','<small>Mốc quay 5 · 15 · 25 · 40 · 55 · 70</small>'+r.cores.map(i=>'<p><b>'+core(i)[1]+'</b><br>'+core(i)[3]+'</p>').join('')+extra)
}
const matchesBoard=()=>r.paid.length>0
function nudge(){
 modal('Nudge • '+r.uses+' lượt','<p>Đẩy cột xuống, bỏ ô cuối và sinh ô trên.</p>'+[0,1,2].map(i=>'<div class="row">'+btn('push'+i,'↓ Cột '+(i+1)+(r.preview[i]!=null?' '+symbol(r.preview[i]):''),'action',!r.uses&&r.extra!==i)+(has(r,28)?btn('up'+i,'↑ Đẩy lên','action',!r.uses&&r.extra!==i):'')+'</div>').join(''))
}
function roster(){
 modal('Chọn quân hiến','<small>Kéo quân hiến lên quân nhận hoặc chọn lần lượt. Quân khóa không thể hiến.</small>'+r.units.map(u=>card('donor'+u.uid,'p'+u.id,u.name+' • Lv.'+u.lv,paths[u.base][6],u.locked?'Khóa':'+'+absorbGain(u)+' LV')).join(''))
}
function detail(u){
 if(donor){
  if(donor===u.uid){donor=null;render();return}
  const f=unit(donor)
  const imprint=paths[f.base][6],old=u.marks.find(m=>m.name===imprint)
  const full=!old&&u.marks.length>=5,bonus=full||old?.lv===5?[1,2,3,5,8,1][f.t]:0
  modal('Xác nhận Absorb',icon('p'+f.id,'big')+' → '+icon('p'+u.id,'big')+'<p>Hiến '+f.name+' cho '+u.name+'</p><b>LV '+u.lv+' → '+(u.lv+absorbGain(f)+bonus)+'</b><p>'+imprint+' '+(bonus?'quy đổi +'+bonus+' LV':(old?.lv||0)+' → '+((old?.lv||0)+1))+'</p><p>Quân '+r.units.length+' → '+(r.units.length-1)+' • Mốc '+(threshold(u)===Infinity?'tối đa':threshold(u))+'</p>'+action('abs'+u.uid,'Xác nhận')+(full?u.marks.map((m,i)=>btn('replace'+(u.uid*10+i),'Thay '+m.name+' • +'+absorbGain(f)+' LV','action')).join(''):''))
  return
 }
 const actor=a.find(v=>v.uid===u.uid)
 modal(u.name+' • LV '+u.lv,icon('p'+u.id,'big')+'<p>'+tiers[u.t]+'　'+'★'.repeat(u.stars)+'　'+(u.faction||'')+'</p><p>'+icon('heart')+Math.round(actor.max)+'　'+icon('swords')+Math.round(actor.dmg)+'　'+u.trait.join(' +')+'%</p><p>Imprint gốc • '+paths[u.base][6]+'</p>'+u.marks.map(m=>m.name+' '+m.lv).join(' · ')+(u.stars<3?'<p>'+[0,1].filter(i=>u.branch==null||i===u.branch).map(i=>paths[u.base+i][u.stars+2]).join(' / ')+'</p>':'')+btn('lock'+u.uid,u.locked?'Mở khóa':'Khóa quân','action')+action('donor'+u.uid,'Dùng làm quân hiến',u.locked||r.units.length<2))
}
function guide(){
 modal('Luật Open Forest','<div class="rules"><p>Sân bắt đầu trống. Mỗi đường ba hình giống nhau triệu hồi một quân. Tám đường gồm hàng, cột và chéo. Joker thay mọi hình, ba Joker tạo Jester.</p><p>Chạm cột để đẩy xuống một lần mỗi đợt. Hai lượt đầu đều trượt thì lượt ba được cứu. Kéo quân để xếp đội, chạm quân để xem thông tin. Trên 5 quân vẫn đánh được nhưng phải Absorb trước khi quay tiếp.</p><p>Thua ở đợt 5 hoặc 10 sẽ kết thúc lượt chơi. Mốc thắng trả Originite khi kết thúc, lần đầu gấp đôi.</p><p><b>Giới hạn bản thử</b><br>GDD chưa chốt chỉ số nền đồng minh, hệ số kỹ năng, mức trừ mạng và trọng số Core. Mô phỏng dùng chỉ số cũ, trừ 1 mạng khi thua thường và rút đều trong nhóm hợp lệ. Chưa mở shop, Blast hay vùng thiếu lịch quái.</p></div>')
}
function research(){
 modal('Nghiên cứu • '+p.origin+' Originite',names.map((name,i)=>card('buy'+i,'gem',name,['5% Advanced','10% Advanced','15% Advanced','15% Advanced · 2% Rare'][i],p.research>i?'✓':costs[i])).join('')+card('crest','role_tanker','Crest of Alliance','Hiệp lực phe',p.crest?'✓':'15'))
}
function book(){
 modal('Bộ sưu tập',types.map((t,i)=>card('bookitem'+i,i===6?'star_gold':'p'+pics[i],t,i===6?'Ba Joker':[20,20,20,15,15,10][i]+'% mỗi ô',p.collection.includes(t)?'✓':'')).join(''))
}
function effectsForNew(before){
 for(const u of a)if(u.uid>before){
  u.arrived=clock+.12
  if(p.fx)burst('spawn',u.x,screenY(u.y,false))
 }
 if(r.total>before){
  beep(460,.35,1280)
  if(!p.fx)return
  const board=hud.querySelector('.reels')
  for(const l of lines.filter(l=>l.every(i=>r.hit.includes(i))&&r.paid.includes(lines.indexOf(l)))){
   const from=board.children[l[0]],to=board.children[l[2]]
   const dx=to.offsetLeft-from.offsetLeft,dy=to.offsetTop-from.offsetTop
   const ray=document.createElement('div');ray.className='payline'
   ray.style.cssText='top:'+(from.offsetTop+from.offsetHeight/2)+'px;left:'+(from.offsetLeft+from.offsetWidth/2)+'px;transform:rotate('+Math.atan2(dy,dx)+'rad);width:'+Math.hypot(dx,dy)+'px'
   board.append(ray);setTimeout(()=>ray.remove(),900)
  }
 }
}
function refresh(before=Infinity){
 save();close();clear();donor=null
 a=army(p,r);render();effectsForNew(before);pending()
}
function play(){
 if(!r||r.end)r=newRun()
 home=false;refresh()
}
function toHome(){
 home=true;battle=false;donor=null;clear();close();save();render()
}
function roll(){
 const old=r.total
 if(!spin(p,r))return toast('Không thể quay lúc này')
 donor=null;save();busy=true;render()
 const tiles=[...hud.querySelectorAll('.tile')]
 const anim=setInterval(()=>tiles.forEach(t=>{if(t.classList.contains('spin'))t.innerHTML=symbol(Math.floor(Math.random()*6))}),85)
 for(let col=0;col<3;col++)setTimeout(()=>{
  tiles.forEach((t,i)=>{if(i%3===col){t.classList.remove('spin');t.innerHTML=symbol(r.board[i])}})
  beep(350+col*120)
  if(col===2){clearInterval(anim);busy=false;refresh(old);if(old===r.total)beep(260,.24,110)}
 },350+col*170)
}
function handle(act){
 if(busy||drag)return
 const n=Number(act.match(/\d+/)?.[0]),cmd=act.replace(/\d+/,'')
 const old=r?.total
 beep(350)
 switch(cmd){
 case 'close':close();if(home)render();break
 case 'play':play();break
 case 'home':toHome();break
 case 'return':r=null;toHome();break
 case 'settings':case 'pause':
 modal(battle?'Tạm dừng':'Cài đặt',btn('sound','Âm thanh • '+(p.sound?'Bật':'Tắt'),'action')+btn('fx','Hiệu ứng • '+(p.fx?'Đầy đủ':'Giảm'),'action')+btn('guide','Luật chơi','action')+(r&&!r.end?action('quit','Bỏ cuộc'):''))
 break
 case 'quit':modal('Bỏ cuộc?','Bạn vẫn nhận Originite từ các mốc đã thắng.'+action('confirm','Kết thúc lượt chơi'));break
 case 'confirm':battle=false;home=false;finish(p,r,false,true);refresh();break
 case 'sound':case 'fx':p[cmd]=!p[cmd];save();if(!p.fx)clear();handle('settings');break
 case 'guide':guide();break
 case 'maps':modal('Chiến dịch',worlds.map((w,i)=>card(i?'locked':'play','p'+[17,25,24,26,27,23][i],w,i?'Chưa có lịch quái':'Easy • 10 đợt',i?'Khóa':'Chơi')).join('')+'<small>Normal, Hard và Endless chưa mở trong bản thử.</small>');break
 case 'locked':toast('Chưa có dữ liệu trong GDD');break
 case 'book':book();break
 case 'bookitem':modal(types[n],paths.filter(path=>path[1]===types[n]).map(path=>'<p><b>'+path[0]+' • '+path[2]+'</b><br>'+path[3]+' → '+path[4]+'</p>').join('')+btn('book','Danh sách','action'));break
 case 'rewards':modal('Originite • '+p.origin,[5,10].map(w=>card('guide',w===5?'skull_boss':'chest_closed','Đợt '+w+' • '+kind(w),'Cơ sở '+(w/5*2),p.claims['0-0-'+w]?'Đã nhận lần đầu':'× 2 lần đầu')).join('')+'<p>Thưởng cộng khi kết thúc lượt chơi.</p>');break
 case 'research':research();break
 case 'crest':case 'buy':{
  const crest=cmd==='crest',cost=crest?15:costs[n]
  if(crest?p.crest:n!==p.research)return toast('Đã mua hoặc chưa mở bậc trước')
  if(p.origin<cost)return toast('Chưa đủ Originite')
  p.origin-=cost;if(crest)p.crest=true;else p.research++
  save();research();break}
 case 'speed':p.speed=p.speed===1?2:p.speed===2?4:1;save();render();break
 case 'roll':roll();break
 case 'info':modal('Đợt '+r.w+' • '+kind(r.w),'<p>'+[...r.group].map(v=>({G:'Goblin',O:'Orc',T:'Goblin Thief',A:'Orc Axe Raider',B:'Grimwolf Orc'})[v]).join(' · ')+'</p><p>'+(r.w%5?'Thua sẽ mất một mạng.':'Thua kết thúc ngay.')+'</p><p>Hiệp lực • '+(p.crest?Object.entries(factions(r)).map(([f,n])=>f+' '+n).join(', ')||'Chưa có phe':'Cần Crest of Alliance')+'</p>');break
 case 'nudge':nudge();break
 case 'up':case 'push':case 'col':
 if(adjust(p,r,n,cmd==='up'))refresh(old)
 else toast('Đã dùng hết Nudge đợt này')
 break
 case 'cores':showCore();break
 case 'pick':if(r.offer?.includes(n)){r.cores.push(n);r.offer=null;refresh()}break
 case 'reroll':offer(r,true);save();pending();break
 case 'ban':modal('Cấm một loại',[...new Set(r.board)].filter(x=>x!==6).map(h=>card('deny'+h,'p'+pics[h],types[h],'Lượt kế')).join(''));break
 case 'deny':r.ban=n;refresh();break
 case 'double':r.double=!r.double;refresh();break
 case 'merc':if(r.gold>=200&&r.contract<2){r.contractOffer=sample(r,[0,1,2,3,4,5],3);save();pending()}break
 case 'hire':if(r.contractOffer?.includes(n)){r.gold-=200;r.contract++;r.contractOffer=null;summon(p,r,n,0);refresh(old)}break
 case 'swap':case 'turn':modal('Chọn ô','<div class="grid">'+r.board.map((h,i)=>btn((cmd==='turn'?'rotate':'center')+i,symbol(h),'',cmd==='turn'?![0,1,3,4].includes(i):i===4)).join('')+'</div>');break
 case 'rotate':case 'center':{
  const b=r.board
  if(cmd==='rotate')[b[n],b[n+1],b[n+4],b[n+3]]=[b[n+3],b[n],b[n+1],b[n+4]]
  else [b[n],b[4]]=[b[4],b[n]]
  r.twist=true;settle(p,r);refresh(old);break}
 case 'absorb':roster();break
 case 'donor':if(unit(n).locked)return toast('Quân này đang khóa');donor=n;close();render();break
 case 'unit':detail(unit(n));break
 case 'lock':unit(n).locked=!unit(n).locked;save();detail(unit(n));break
 case 'replace':case 'abs':{
  const id=cmd==='abs'?n:Math.floor(n/10)
  if(absorb(r,donor,id,cmd==='abs'?-1:n%10)){
   refresh();if(p.fx)burst('heal',unit(id).x,screenY(unit(id).y,false))
  }break}
 case 'evolve':promote(p,r,n);refresh();break
 case 'fight':
 if(!r.units.length)return toast('Hãy quay để triệu hồi quân')
 donor=null;clear();a=army(p,r);tick=lag=0;battle=true;render();beep(160,.35,620);break
 case 'dps':modal('Sát thương • '+(tick/30).toFixed(1)+'s',a.filter(u=>!u.foe).map(u=>card('close','p'+u.id,u.name,Math.round(u.dealt)+' sát thương',Math.round(u.dealt*30/Math.max(1,tick))+' DPS')).join(''));break
 case 'continue':refresh();break
 }
}
document.addEventListener('click',e=>{
 const act=e.target.closest('[data-act]')?.dataset.act
 if(act&&!act.startsWith('unit'))handle(act)
})
hud.addEventListener('pointerdown',e=>{
 const t=e.target.closest('.token')
 if(!t||busy||battle||drag)return
 const uid=+t.dataset.act.slice(4)
 drag={uid,x:e.clientX,y:e.clientY,t};t.setPointerCapture(e.pointerId)
})
hud.addEventListener('pointermove',e=>{
 if(!drag)return
 const scale=hud.getBoundingClientRect().width/420
 const dx=(e.clientX-drag.x)/scale,dy=(e.clientY-drag.y)/scale
 if(Math.hypot(dx,dy)>6)drag.moved=true
 if(!drag.moved)return
 const u=unit(drag.uid),v=a.find(x=>x.uid===u.uid)
 v.x=Math.max(35,Math.min(385,u.x+dx));v.y=Math.max(245,Math.min(339,u.y+dy*.76))
 drag.t.style.transform='translate('+(v.x-u.x)+'px,'+(screenY(v.y,false)-screenY(u.y,false))+'px)'
})
hud.addEventListener('pointercancel',()=>{if(drag){drag=null;refresh()}})
hud.addEventListener('pointerup',()=>{
 if(!drag)return
 const {uid,moved}=drag;drag=null
 if(!moved)return detail(unit(uid))
 const u=unit(uid),v=a.find(x=>x.uid===uid)
 const target=r.units.find(t=>t.uid!==uid&&Math.hypot(t.x-v.x,t.y-v.y)<32)
 if(target){
  refresh()
  if(u.locked)return toast('Quân hiến đang khóa')
  donor=uid;detail(target)
 }else{u.x=v.x;u.y=v.y;refresh()}
})
document.addEventListener('keydown',e=>{
 if(home||overlay.firstChild||busy||e.repeat||drag)return
 const act={Space:'roll',KeyS:'roll',Enter:'fight',KeyA:'absorb',KeyE:'info',KeyD:'dps',KeyF:'speed'}[e.code]
 if(act&&(act==='speed'||battle===(act==='dps'))){e.preventDefault();handle(act)}
})
function impact(u,v,h,skill){
 const y=screenY(v.y,true),x=v.x
 if(skill==='spawn'){if(p.fx)burst('spawn',x,y);return}
 const far=skill==='arrow'||skill==='spell'
 if(p.fx){
  if(far){
   const bolt=document.createElement('div')
   bolt.className=skill;el('fx').append(bolt)
   const angle=Math.atan2(y-screenY(u.y,true),x-u.x)
   bolt.animate([u,v].map(o=>({transform:'translate('+o.x+'px,'+(screenY(o.y,true)-28)+'px) rotate('+angle+'rad)'})),180).onfinish=()=>bolt.remove()
   if(skill==='spell')burst('spell',x,y)
  }else if(skill==='heal'||skill==='blast')burst(skill==='heal'?'heal':'spawn',x,y)
  else if(skill!=='hit')burst(skill,u.x,screenY(u.y,true),u.dir<0)
  if(h>0)burst(v.shield?'shield':'hit',x,y,u.dir<0,far?.18:.05)
  if(v.hp<=0)burst('death',x,y,false,far?.21:.12)
  if(u.big||v.hp<=0)canvas.animate([{translate:'0 0'},{translate:'-3px 2px'},{translate:'3px -2px'},{translate:'0 0'}],150)
 }
 v.flash=clock+.14
 const f=document.createElement('span')
 f.className='damage';f.style.cssText='left:'+(x-13)+'px;top:'+(y-62)+'px;color:'+(h<0?'#72ffc2':v.foe?'#fff38b':'#ff9895')
 f.textContent=(h<0?'+':'')+Math.round(Math.abs(h));el('fx').append(f);setTimeout(()=>f.remove(),740)
 if(v.hp<=0||u.big)beep(190,.14,48)
 else if(!u.foe)beep(far?750:270,.065,90)
}
function result(win){
 battle=false;const w=r.w
 finish(p,r,win);save()
 beep(win?510:320,.5,win?1040:74)
 if(r.end){pending();return}
 modal(win?'Vượt đợt '+w:'Mất một mạng','<p>'+icon('heart')+' '+r.lives+'　'+icon('gold')+' '+r.gold+'　'+icon('gem')+' '+r.ess+'</p>'+a.filter(u=>!u.foe).map(u=>'<p>'+icon('p'+u.id)+' '+u.name+' • '+Math.round(u.dealt)+' sát thương</p>').join('')+action('continue','Đợt '+r.w+' • '+kind(r.w)),false)
}
function loop(ms){
 const dt=Math.min((ms-last)/1000,.1);last=ms
 if(!home&&!overlay.firstChild){
  clock+=dt
  if(ending&&clock>=ending.at){
   const won=ending.win;ending=null;busy=false;result(won)
  }
  if(battle&&!ending){
   lag+=dt*p.speed
   while(lag>=1/30){
    lag-=1/30
    const outcome=step(a,r,++tick,impact)
    if(outcome){ending={at:clock+.67,win:outcome==='win'};busy=true;break}
   }
   if(el('bossinfo')){
    const boss=a.find(u=>u.big)
    document.querySelector('progress').value=Math.max(0,boss.hp)
    el('bossinfo').textContent=boss.hp>0?Math.ceil(boss.hp)+' / 1900  •  Gọi sói sau '+Math.ceil((150-tick%150)/30)+'s':'Đã hạ boss'
   }
   if(battle)el('time').textContent=(tick/30).toFixed(1)+'s'
  }
  if(!overlay.firstChild){paint(a,r,clock,battle);drawFx(dt)}
 }
 requestAnimationFrame(loop)
}
if(r?.end||r?.offer||r?.evolve||r?.contractOffer){home=false;refresh()}else render()
requestAnimationFrame(loop)
