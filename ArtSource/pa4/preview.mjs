import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {join} from 'node:path'
import {game,out,names} from './pixel.mjs'
const read=path=>JSON.parse(readFileSync(join(game,path+'.json'))).items
const image=path=>'data:image/png;base64,'+readFileSync(join(game,path+'.png')).toString('base64')
const all=read('units')
const labels=['Rowan','Fern','Pip','Mira','Otto','Brunn','Nyx','Bo','Morrow','Jinx']
const heroes=names.flatMap((id,n)=>[1,2,3,4].map(f=>({...all.find(i=>i.id==='hero_'+id+'_f'+f),name:labels[n]+' · F'+f})))
const units=[...heroes,...all.filter(u=>u.id.startsWith('sum_'))].map(u=>({...u,name:u.name||u.id.slice(4),img:image('Units/'+u.id),iconImg:image('Units/'+u.id+'_icon'),portrait:u.name?image('Units/'+u.id+'_face'):null}))
const fx=read('vfx').filter(f=>!f.key.startsWith('mon_')).map(f=>({...f,img:image('Vfx/'+f.file),name:f.key}))
mkdirSync(out,{recursive:true})
const html=`<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PA4 · Slot Battler</title><style>
*{box-sizing:border-box}body{margin:0;background:#0d111b;color:#f2efdb;font:15px system-ui}
main,header{max-width:1250px;margin:auto;padding:20px}header{position:sticky;top:0;z-index:3;background:#0d111bf5;border-bottom:1px solid #2b3953}
h1{font-size:21px;margin:0 0 12px;letter-spacing:.05em}b{color:#ffd05d}button,select{font:inherit;color:inherit;background:#1f2940;border:1px solid #34405a;border-radius:6px;cursor:pointer;padding:8px 12px}
button:hover,button.on{background:#fed06e;color:#1b1420}nav{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
main{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}figure{margin:0;background:#1d263b;border:1px solid #313d55;border-radius:9px;overflow:hidden}
figcaption{padding:10px 12px;background:#151d2e;font-size:14px;text-transform:capitalize}
canvas{display:block;width:100%;image-rendering:pixelated}
@media(max-width:800px){main{grid-template-columns:1fr 1fr;gap:5px;padding:8px}header{padding:10px}button,select{font-size:13px;padding:6px}h1{font-size:16px}}
</style>
<header><h1><b>PA4</b> &nbsp; Slot Battler &nbsp; / &nbsp; 40 form · 7 triệu hồi · 38 VFX</h1>
<nav id="nav"></nav></header><main></main>
<script>
const data=${JSON.stringify({units,fx})}
const nav=document.querySelector('nav'),grid=document.querySelector('main')
let mode='idle',running=true,speed=1,time=0,prev=0,cells=[]
function render(){
 grid.replaceChildren();time=0
 cells=(mode==='vfx'?data.fx:data.units).filter(u=>mode!=='portrait'||u.portrait).map(u=>{
 const el=document.createElement('figure'),cv=document.createElement('canvas'),label=document.createElement('figcaption')
 cv.width=168;cv.height=144;const g=cv.getContext('2d');g.imageSmoothingEnabled=false
 label.textContent=u.name.replaceAll('_',' ')
 el.append(cv,label);grid.append(el)
 let img=new Image();img.src=mode==='icon'?u.iconImg:mode==='portrait'?u.portrait:u.img
 return {u,img,g}
 })
}
function click(label,fn){const b=document.createElement('button');b.textContent=label;b.onclick=()=>fn(b);nav.append(b);return b}
for(let [key,title] of Object.entries({idle:'Đứng chờ',walk:'Di chuyển',attack:'Tấn công',icon:'Icon',portrait:'Chân dung',vfx:'VFX'})){
 const b=click(title,b=>{nav.querySelector('.on').classList.remove('on');b.classList.add('on');mode=key;render()})
 if(mode===key)b.classList.add('on')
}
click('Tạm dừng',b=>{running=!running;b.textContent=running?'Tạm dừng':'Tiếp tục'})
const rate=document.createElement('select')
for(let val of [.25,.5,1,1.5])rate.add(new Option(val+'×',val,false,val===1))
rate.onchange=()=>speed=+rate.value;nav.append(rate)
click('Đổi nền',()=>grid.querySelectorAll('canvas').forEach(cv=>cv.style.background=cv.style.background?'':'#819c61'))
function draw(now){
 if(running)time+=Math.min(now-prev,100)*.001*speed
 prev=now
 for(let {u,img,g} of cells){
 if(!img.naturalWidth)continue
 let {fw:w,fh:h,pivotX:px,pivotY:py,cols}=u,i=0,scale=1,y=114
 if(mode==='vfx'){i=Math.floor(time*u.fps)%(u.frames+(u.loop?0:5));px=py=.5;y=72}
 else if(mode==='portrait'){cols=1;w=h=48;scale=2;px=py=.5;y=72}
 else if(mode==='icon'){i=Math.floor(time*7)%6;cols=6;w=h=u.icon;px=py=.5;y=72}
 else if(mode==='attack'){let beat=time%1.1;i=beat<.42?12+Math.floor(beat/.07):Math.floor((beat-.42)*7)}
 else i=u[mode].start+Math.floor(time*u[mode].fps)%6
 g.clearRect(0,0,168,144)
 if(mode==='vfx'&&i>=u.frames)continue
 const x=mode==='vfx'||mode==='portrait'||mode==='icon'?84:72
 g.drawImage(img,(i%cols)*w,Math.floor(i/cols)*h,w,h,Math.round(x-w*px*scale),Math.round(y-h*(1-py)*scale),w*scale,h*scale)
 }
 requestAnimationFrame(draw)
}
render();requestAnimationFrame(draw)
</script></html>`
writeFileSync(join(out,'PA4-Preview.html'),html)
