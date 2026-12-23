import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {join} from 'node:path'
import {game,out} from '../pixel.mjs'
import {roster} from './sample.mjs'

const read=file=>JSON.parse(readFileSync(join(game,file+'.json'))).items
const png=path=>'data:image/png;base64,'+readFileSync(join(game,path+'.png')).toString('base64')
const rows=read('units')
const units=roster.map(({name,id,rank,camp})=>({
 ...rows.find(r=>r.id===id),name,camp,rank,img:png('Units/'+id),face:png('Units/'+id+'_icon'),
 shot:existsSync(join(game,'Props',id+'.png'))?png('Props/'+id):null
}))
const effects=read('vfx').filter(e=>e.key.startsWith('mon_')).map(e=>{
 const match=units.find(u=>u.id===e.key),owner=match||units.find(u=>u.id.split('_')[1]===e.key.split('_')[1])
 return {...e,camp:owner.camp,name:match?.name||'Va chạm',rank:e.frames+' frame',img:png('Vfx/'+e.file)}
})
mkdirSync(out,{recursive:true})
const html=`<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PA4 · Monster</title><style>
*{box-sizing:border-box}body{margin:0;background:#0d111b;color:#f6eedb;font:15px system-ui}
main,header{max-width:1320px;margin:auto;padding:20px}header{position:sticky;top:0;z-index:2;background:#0d111bf7;border-bottom:1px solid #2c3b52}
h1{font-size:21px;letter-spacing:.03em;margin:0 0 14px}b,.Boss{color:#ffd06f}.Elite{color:#9ae9ee}
button,select{font:inherit;color:inherit;background:#1f2940;border:1px solid #34405a;border-radius:6px;cursor:pointer;padding:7px 10px}
button:hover,button.on{background:#fed06e;color:#1b1420}nav{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
section{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
h2{font-size:17px;margin:24px 0 10px;color:#c1cfe3}h2:first-child{margin-top:0}
figure{margin:0;background:#1d263b;border:1px solid #313d55;border-radius:9px;overflow:hidden}
figcaption{display:flex;align-items:center;justify-content:space-between;padding:10px 12px;background:#151d2e;font-size:14px;gap:5px}
small{color:#a7b3cb}canvas{display:block;width:100%;image-rendering:pixelated}.grass canvas{background:#95ae69}
@media(max-width:900px){section{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:650px){section{grid-template-columns:1fr 1fr;gap:5px}header,main{padding:10px}button,select,figcaption{font-size:12px;padding:6px}h1{font-size:16px}}
</style><header><h1><b>PA4</b>　47 quái · 7 camp · 28 VFX · 13 loại đạn</h1>
<nav></nav></header><main></main><script>
const data=${JSON.stringify({units,effects})}
const camps=['Tất cả camp','Redthorn Glade','Glowmire','Sunken Sands','Red Rock Hills','Howling Woods','Bandit Hideout',"Giant's Fortress"]
const nav=document.querySelector('nav'),main=document.querySelector('main')
let mode='idle',running=true,speed=1,time=0,prev=0,cells=[],camp=0
function render(){
 main.replaceChildren();cells=[];time=0
 for(let n=1;n<=7;n++){
  if(camp&&camp!==n)continue
  const rows=(mode==='fx'?data.effects:data.units).filter(u=>u.camp===n&&(mode!=='shot'||u.shot))
  const title=document.createElement('h2'),group=document.createElement('section')
  title.textContent='0'+n+'　'+camps[n];main.append(title,group)
  for(const u of rows){
   const el=document.createElement('figure'),cv=document.createElement('canvas'),label=document.createElement('figcaption'),rank=document.createElement('small')
   cv.width=204;cv.height=160
   const g=cv.getContext('2d');g.imageSmoothingEnabled=false
   label.textContent=u.name;rank.textContent=u.rank;rank.className=u.rank;label.append(rank)
   el.append(cv,label);group.append(el)
   const img=new Image();img.src=mode==='icon'?u.face:mode==='shot'?u.shot:u.img
   cells.push({u,img,g})
  }
 }
}
function button(title,fn){const b=document.createElement('button');b.textContent=title;b.onclick=()=>fn(b);nav.append(b);return b}
function select(values,initial,fn){
 const s=document.createElement('select')
 values.forEach((v,i)=>s.add(new Option(v,i,false,i===initial)))
 s.onchange=()=>fn(+s.value);nav.append(s)
}
select(camps,0,i=>{camp=i;render()})
for(const [key,title] of Object.entries({idle:'Đứng chờ',walk:'Di chuyển',attack:'Tấn công',icon:'Icon',fx:'VFX',shot:'Đạn'})){
 const b=button(title,b=>{nav.querySelector('.on').classList.remove('on');b.classList.add('on');mode=key;render()})
 if(mode===key)b.classList.add('on')
}
const pause=button('Tạm dừng',b=>{running=!running;b.textContent=running?'Tạm dừng':'Tiếp tục'})
button('+1 frame',()=>{if(running)pause.click();for(const c of cells)c.freeze=(c.current+1)%(mode==='fx'?c.u.frames:6)})
pause.addEventListener('click',()=>{if(running)for(const c of cells)c.freeze=null})
const rates=[.25,.5,1,1.5]
select(rates.map(v=>v+'×'),2,i=>speed=rates[i])
button('Đổi nền',()=>main.classList.toggle('grass'))
function draw(now){
 if(running)time+=Math.min(now-prev,100)*.001*speed
 prev=now
 for(const c of cells){
  const {u,img,g}=c
  if(!img.naturalWidth)continue
  let {fw:w,fh:h,cols}=u,i=0,x=102,y=80,s=1,start=0
  if(mode==='fx')i=Math.floor(time*u.fps)%(u.frames+4)
  else if(mode==='shot'){w=img.naturalWidth;h=img.naturalHeight;cols=1;s=4}
  else if(mode==='icon'){i=Math.floor(time*7)%6;cols=6;w=h=u.icon}
  else {
   x=91+w*(.5-u.pivotX);y=134+h*(u.pivotY-.5)
   if(mode==='attack'){
    const beat=time%1.08
    start=12;i=Math.min(5,Math.floor(beat/.05))
    if(beat>=.3&&c.freeze==null){start=0;i=Math.floor((beat-.3)*7)}
   }else {start=u[mode].start;i=Math.floor(time*u[mode].fps)%6}
  }
  c.current=c.freeze??i
  if(mode!=='shot')i=start+c.current
  g.clearRect(0,0,204,160)
  if(mode==='fx'&&i>=u.frames)continue
  g.drawImage(img,i%cols*w,Math.floor(i/cols)*h,w,h,Math.round(x-w*s/2),Math.round(y-h*s/2),w*s,h*s)
 }
 requestAnimationFrame(draw)
}
render();requestAnimationFrame(draw)
</script></html>`
writeFileSync(join(out,'PA4-Monsters.html'),html)
