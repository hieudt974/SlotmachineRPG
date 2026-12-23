import {Img,src,game,out,R,F,C,S,PI,A,N,M,rgba,hex} from './pixel.mjs'
import {createFrame,painterFor,sparkle} from '../../Tools/pixelfx/src/core/index.js'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
const effects=JSON.parse(readFileSync(join(game,'vfx.json'))).items.filter(e=>!e.key.startsWith('mon_'))
const groups={
 gold:[0xffac28,0xfff19a,'hit_spark crit_hit merge_burst sun_zone shield_up coin_burst level_up buff_up stun_stars confetti'],
 flame:[0xff5230,0xffc433,'axe_whirl explosion_small explosion_big burn_status claw_swipe'],
 ice:[0x399bff,0x95fcff,'hit_slash ice_burst ice_lance ice_lance_proj frost_ground slow_status water_wave dash_trail'],
 mint:[0x22e1ac,0xacff94,'heal heal_ring summon_beam'],
 arc:[0xb55bff,0x86f6ff,'magic_circle star_fall beam_arcane lightning_strike portal'],
 dust:[0xb48372,0xffdfad,'ground_slam boulder smoke_poof tornado'],
 acid:[0x7ac339,0xe1ff4b,'poison_cloud'],
 red:[0xff2345,0xff9b54,'warning_circle devour_chomp']
}
const white=hex(0xfff9e7),tau=2*PI
const grid=new Img(1020,7*134)
grid.p.fill(hex(0x28334d))
function draw(item,frame,i){
 const {key,fw:w,fh:h,frames:n,pivotX,pivotY,loop}=item
 const [dark,bright]=Object.values(groups).find(g=>g[2].split(' ').includes(key))
 const color=hex(dark),tip=hex(bright)
 const x=w*pivotX,y=h*(1-pivotY),t=i/n,q=t*tau,fade=loop?1:N(1,(n-i)/4)
 const layer=createFrame(w,h),p=painterFor(layer)
 const star=(u,v,size)=>sparkle(p,u,v,size,tip,color,0)
 const ring=(u,v,xr,yr,start,end,col)=>{
  for(let j=0;j<90;j++){
   let a=start+(end-start)*j/90,b=a+(end-start)/90
   p.line(u+C(a)*xr,v+S(a)*yr,u+C(b)*xr,v+S(b)*yr,col)
  }
 }
 function diamond(u,v,size){
  p.poly([[u,v-size],[u+size*.7,v],[u,v+size],[u-size*.7,v]],color)
  p.line(u,v-size+1,u,v+size-1,tip);p.dot(u,v,white)
 }
 // Re-ink the old motion pass. Separate weak glow from the opaque pixel clusters.
 frame.each((u,v,c)=>{
  let a=c>>>24,r=c&255,g=c>>8&255,b=c>>16&255
  let light=M(r,g,b),tint=light>211?tip:color
  let blend=key==='confetti'?.06:light>245?.12:light<80?.1:.35
  const channel=(v,m)=>N(255,M(0,R(((v-12)*1.09*(1-blend)+blend*(tint>>m&255))/12)*12))
  if(a<10){frame.dot(u,v,0);return}
  frame.dot(u,v,rgba(channel(r,0),channel(g,8),channel(b,16),a>200?255:R(a*.8)))
 })
 if(/^(hit_|crit|axe|claw|devour)/.test(key)){
  const count=key==='crit_hit'?11:key==='hit_spark'?5:8
  const spin=key==='axe_whirl',r=spin?.33:.12+.31*Math.sqrt(t)
  for(let j=0;j<count;j++){
   let a=tau*j/count+(spin?q:1.7)+.1*S(j*5)
   let u=x+C(a)*r*w*.8,v=y+S(a)*r*h*(spin?.43:.78)
   if(spin)ring(x,y,r*w*.8,r*h*.43,a-.32,a,tip)
   else p.line(u,v,u+C(a)*6*(1-t),v+S(a)*6*(1-t),j%2?color:tip)
   if(j%3===0)star(u,v,3*(1-t))
  }
  if(t<.27)star(x,y,(1-3*t)*(key==='crit_hit'?11:6))
 }else if(['explosion_small','explosion_big','smoke_poof','ground_slam','star_fall','ice_burst','lightning_strike'].includes(key)){
  let start={star_fall:.29,lightning_strike:.21,ice_burst:.09}[key]||0
  const e=(t-start)/(1-start)
  if(e>=0){
   const dist=Math.sqrt(e)
   for(let j=0;j<(w>85?13:8);j++){
    let side=j%2?1:-1,u=x+side*dist*w*(.13+.29*A(C(j*3.71)))
    let v=y-h*((.19+.34*A(S(j*13.8)))*4*e*(1-e)+.025)
    if(key==='ice_burst')diamond(u,v,2+2*(1-e))
    else if(key==='smoke_poof'||key==='ground_slam')p.disc(u,v,1.7-e,tip)
    else{
     p.line(u,v,u-side*3,v+5*(1-2*e),color)
     if(j%3===0)star(u,v,3-e*2);else p.dot(u,v,tip)
    }
   }
   if(e<.55)ring(x,y,w*dist*.55,h*dist*.085,0,tau,e<.3?tip:color)
  }
 }else if(['heal_ring','magic_circle','sun_zone','frost_ground','warning_circle','summon_beam','shield_up','portal'].includes(key)){
  const upright=key==='shield_up'||key==='portal',warn=key==='warning_circle'
  const ry=upright?h*.37:N(h*.18,y*.25,h-y-3)
  const rx=(upright?.35:.40)*w,cy=upright?h*.48:y
  for(let j=0;j<6;j++){
   let a=tau*j/6+(warn?0:q)
   let u=x+rx*C(a),v=cy+ry*S(a)
   if(warn){
    const k=.78+.09*C(q)
    p.line(u,v,x+rx*k*C(a),cy+ry*k*S(a),tip)
    p.dot(u,v,white)
   }else{
    ring(x,cy,rx,ry,a-.48,a,color)
    if(j%2)diamond(u,v,2+S(q*2+j));else star(u,v,2+C(q+j))
   }
  }
  if(key==='sun_zone'||key==='summon_beam'){
   for(let j=0;j<4;j++)star(w*(.25+.16*j),h*(.87-.74*((t+.27*j)%1)),1.5+S(q+j))
  }
 }else if(['ice_lance_proj','ice_lance','beam_arcane','dash_trail','water_wave','boulder'].includes(key)){
  for(let j=0;j<7;j++){
   const a=(t+j/7)%1
   const u=w*(.08+.82*(key==='boulder'||key==='ice_lance_proj'?1-a:a)),v=h*(.52+.22*S(a*tau*2+j))
   p.line(u,v,u-4-j%3,v,j%2?color:tip)
   if(j%3)star(u,v,1.5+C(q+j))
  }
 }else if(key==='poison_cloud'||key==='tornado'){
  for(let j=0;j<8;j++){
   const s=(t+j*.125)%1,a=tau*s*2
   if(key==='tornado')ring(x,y-h*s*.87,6+s*w*.32,2+s*5,a-.9,a,tip)
   else p.ring(10+j*11+3*S(q+j),y-25*s,1+2*s,1,tip)
  }
 }else{
  const count=key==='confetti'?13:w<45?3:6
  for(let j=0;j<count;j++){
   let a=(t+j/count)%1,u=w*(.5+.34*C(j*2.4+q)),v=h*(.85-.69*a)
   if(key==='confetti')v=h-v
   let r=1+2*S(PI*a)
   if(key==='heal'){
    p.line(u-r,v,u+r,v,tip);p.line(u,v-r,u,v+r,tip);p.dot(u,v,white)
   }else if(key==='buff_up'||key==='level_up'){
    p.line(u-r,v+r,u,v,tip);p.line(u,v,u+r,v+r,tip)
   }else if(key==='slow_status'||key==='burn_status')diamond(u,v,r)
   else star(u,v,r)
  }
 }
 for(let j=0;j<layer.color.length;j++){
  let c=layer.color[j]
  if(!c)continue
  let u=j%w,v=F(j/w)
  if(!u||!v||u>=w-1||v>=h-1)continue
  const a=M(frame.p[j]>>>24,R(fade*229))
  frame.p[j]=(c&0xffffff)|(a<<24)
 }
 return frame
}
for(let [j,e] of effects.entries()){
 let file=e.file+'.png',sheet=Img.open(join(src,'motion',file))
 const {fw:w,fh:h,cols}=e
 let result=new Img(sheet.w,sheet.h)
 for(let i=0;i<e.frames;i++){
  let x=i%cols*w,y=F(i/cols)*h
  const frame=draw(e,sheet.crop(x,y,w,h),i)
  result.paste(frame,x,y)
  if(i===F(e.frames*.36))frame.each((u,v,c)=>{
   const a=(c>>>24)/255,m=1-a
   grid.dot(j%6*170+85+u-w/2,134*F(j/6)+2+v+(130-h)/2,rgba(40*m+(c&255)*a,51*m+(c>>8&255)*a,77*m+(c>>16&255)*a))
  })
 }
 result.save(join(out,'Vfx',file))
}
grid.save(join(out,'vfx-check.png'))
