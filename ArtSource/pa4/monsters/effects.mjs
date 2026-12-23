import {Img,game,out,R,F,C,S,PI,N,M,hex,rgba} from '../pixel.mjs'
import {createFrame,painterFor,sparkle} from '../../../Tools/pixelfx/src/core/index.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {join} from 'node:path'
import {roster} from './sample.mjs'

// Basic impacts share a camp palette. The 18 special attacks are keyed by
// enemy ID; telegraphs remain in the original, independent simulation layer.
const palette={
 thorn:[0x80202c,0xef4237,0xffbc43],mire:[0x224798,0x18cdb7,0xa1ff84],
 sand:[0x964029,0xffae36,0xffee93],rock:[0x902433,0xfa5927,0xffcf39],
 howl:[0x3c3488,0x9974f9,0x94fcff],band:[0x711649,0xea3b66,0xffda70],
 fort:[0x273785,0x498af9,0x8cfbff],toxic:[0x1b6331,0x98eb23,0xf7ff95],
 gem:[0x65188d,0xcd48f9,0xffacfe],moon:[0x291b82,0x9993ff,0xf2eeff]
}
const effects=[]
function add(id,type,shade,w,h,n,fps,y=.5){
 const key='mon_'+id
 effects.push({key,type,shade,fw:w,fh:h,frames:n,fps,pivotY:y})
}
for(let camp of Object.keys(palette).slice(0,7))add(camp+'_hit','impact',camp,44,40,9,24)
add('thorn_shroom','spores','toxic',116,76,17,20,.25)
add('thorn_boar','charge','thorn',58,48,11,22,.3)
add('mire_hexer','venom','toxic',68,64,13,22)
add('mire_gnash','tide','mire',76,56,12,22)
add('sand_golem','slab','sand',114,66,16,18,.28)
add('sand_scorpion','sting','band',70,60,12,22)
add('sand_tyrant','solar','sand',116,82,18,20,.26)
add('rock_geode','crystal','gem',114,80,16,18,.26)
add('rock_foreman','drill','sand',70,60,12,24)
add('rock_cinderjaw','fire','rock',84,84,15,22,.26)
add('howl_banshee','echo','howl',86,72,16,21)
add('howl_werewolf','claw','moon',72,72,12,24)
add('howl_moonfang','luna','moon',90,76,18,20)
add('band_powder','burst','rock',90,82,17,20,.35)
add('band_duelist','cross','band',72,60,12,24)
add('band_raven','feather','gem',70,70,14,22)
add('fort_shaman','rune','fort',60,78,16,18,.31)
add('fort_king','quake','fort',122,84,17,20,.27)
add('rock_blaster','burst','rock',66,56,12,22,.4)
add('fort_thrower','crag','sand',68,60,13,22,.42)
add('fort_sapper','burst','band',90,80,17,22,.35)
const tau=PI*2,white=hex(0xffffe2)
const entries=[],contact=new Img(7*126,4*92)
contact.p.fill(hex(0x24283c))
function frame(e,i){
 const {type,shade,fw:w,fh:h,frames:n}=e
 const layer=createFrame(w,h),p=painterFor(layer)
 const x=w/2,y=R(h*(1-e.pivotY)),t=(i+.35)/n,q=t*tau
 const [low,mid,hi]=palette[shade].map(c=>hex(c))
 const spark=(u,v,r)=>sparkle(p,u,v,r,white,hi,0)
 const poly=(verts,col)=>p.poly(verts,col)
 const disk=(u,v,r,col)=>p.disc(u,v,r,col)
 const arc=(u,v,rx,ry,a,b,col,thick=1)=>{
  let last
  const steps=M(15,R((b-a)*rx*1.4))
  for(let j=0;j<=steps;j++){
   let z=a+(b-a)*j/steps,X=u+C(z)*rx,Y=v+S(z)*ry
   if(last)p.line(...last,X,Y,col)
   if(thick>1)disk(X,Y,thick*.55,col)
   last=[X,Y]
  }
 }
 const shard=(u,v,a,r,k,col)=>{
  const point=(s,z)=>[u+C(a)*s-S(a)*z,v+S(a)*s+C(a)*z]
  poly([point(-r*.45,0),point(0,-k),point(r,0),point(0,k)],col)
  p.line(u,v,...point(r*.85,0),white)
 }
 const streaks=(count,r,scale=1)=>{
  for(let j=0;j<count;j++){
   const a=j*2.39996+.22,z=r*Math.sqrt(t)*(.6+.37*C(5*j))
   const u=x+z*C(a),v=y+z*S(a)*scale
   shard(u,v,a,(1-t)*r*.26+1,(1-t)*1.8,j%2?mid:hi)
  }
 }
 const slash=(a,b,c,d,thickness)=>{
  const v=N(1,t*2.7),u=M(0,(t-.25)*1.3)
  const xx=z=>a+(c-a)*z,yy=z=>b+(d-b)*z
  for(let j=0;j<=45;j++){
   let z=u+(v-u)*j/45,r=thickness*S(j*PI/45)*(1-t)
   disk(xx(z),yy(z),r+1,mid);disk(xx(z),yy(z),r,hi)
  }
  p.line(xx(u),yy(u),xx(v),yy(v),white)
 }
 if(type==='impact'||type==='venom'||type==='drill'){
  const r=w*.42
  streaks(type==='impact'?7:13,r,.85)
  if(type!=='impact'||shade==='fort')arc(x,y,r*Math.sqrt(t),r*.74*Math.sqrt(t),q,q+tau,mid)
  if(type==='venom')for(let j=0;j<7;j++)p.ring(x+C(j*2.4)*22*t,y+S(j*2.4)*20*t-9*t,1+3*t,1,hi)
  if(type==='drill')for(let j=0;j<3;j++)arc(x,y,6+18*t,5+14*t,j*tau/3+q,j*tau/3+q+1.3,hi,2)
  if(shade==='thorn')slash(x-9,y+8,x+11,y-10,2)
  if(shade==='sand')shard(x,y,-PI/2,8*(1-t),4*(1-t),mid)
  if(shade==='band')slash(x-11,y-8,x+10,y+11,2)
  if(shade==='howl'||shade==='mire')arc(x,y,13*t,13*t,0,tau,hi)
  if(shade==='rock')for(let j=0;j<4;j++)disk(x+S(j*4)*11*t,y-14*t,2*(1-t),hi)
  if(t<.6)spark(x,y,(.6-t)*r*.72)
 }else if(['claw','cross','sting','tide'].includes(type)){
  if(type==='tide'){
   for(let j=0;j<3;j++){
    let a=PI*(.2+j*.18+t*.9)
    arc(x,y,28+j*2,17+j*2,a,a+2.8,[mid,hi,white][j],3-j)
    spark(x+C(a+2.8)*32,y+S(a+2.8)*21,3*(1-t))
   }
  }else if(type==='claw')for(let j=-1;j<=1;j++)slash(47+10*j,9,21+10*j,61,3)
  else if(type==='cross'){slash(8,52,64,8,4);if(i>1)slash(10,9,63,50,4)}
  else{
   slash(14,46,55,11,4)
   for(let j=0;j<3;j++)shard(x+j*6-7,y+10-j*2,2.2,13*(1-t),3,mid)
  }
  streaks(8,23)
 }else if(['slab','crystal','quake','spores','solar','crag'].includes(type)){
  const radius=w*.45,spread=radius*Math.sqrt(t)
  arc(x,y,spread,spread*.27,0,tau,mid,3*(1-t))
  for(let j=0;j<8;j++)arc(x,y,spread*.94,spread*.24,j*PI/4+q,j*PI/4+q+.5,hi)
  for(let j=0;j<9;j++){
   const sign=j%2?-1:1,z=(j-4)/4,rise=S(t*PI)
   let u=x+radius*z*.9,v=y+4*C(7*j)
   let tall=rise*(h*.28+h*.18*C(j*10))
   if(type==='spores'){
    v=y-t*45*(.72+.19*S(j*2));u+=S(q+j)*4
    disk(u,v,4*rise,mid);disk(u-1,v-1,2*rise,hi)
    if(j%3===0){p.line(u-3,v,u+3,v,white);p.line(u,v-3,u,v+3,white)}
   }else if(type==='solar'){
    let a=PI*(1.05+.9*j/8)
    shard(x+C(a)*40*Math.sqrt(t),y+S(a)*40*Math.sqrt(t),a,14*rise,4*rise,hi)
    if(!j){arc(x,y,23*rise,23*rise,PI,tau,hi,3);spark(x,y-10,10*rise)}
   }else{
    if(type==='quake')p.line(x,y,x+z*spread,y+S(j*3)*spread*.23,mid)
    const lift=type==='crystal'||type==='quake'?tall*1.28:tall*.74
    const tip=[u+z*lift*.29,v-lift],k=2+4*rise
    poly([[u-k,v],[u-k,v-lift*.52],tip,[u+k,v-lift*.61],[u+k,v]],low)
    poly([[u-k,v-lift*.52],tip,[u+k,v-lift*.61],[u,v-3]],mid)
    p.line(...tip,u-k,v-lift*.52,hi)
    spark(u+sign*4,v-lift-5*rise,2*rise)
   }
  }
 }else if(['luna','echo','rune'].includes(type)){
  for(let m=0;m<3;m++){
   let z=(t+.26*m)%1,r=(w*.45)*z
   if(type==='rune')arc(x,y-z*36,18,5,q+m,q+4.6+m,hi)
   else arc(x,y,r,r*.8,q+m,q+m+5.5,[mid,hi,white][m])
  }
  if(type==='luna'){
   for(let j=0;j<70;j++){
    const a=j/69*PI
    disk(x+16*C(a),y-10+14*S(a),S(a)*4,hi)
   }
   spark(x+14,y-12,3)
  }else if(type==='rune'){
   const v=y-30*t
   for(let side of [-1,1]){
    p.line(x,v-10,x+side*7,v,white);p.line(x,v+10,x+side*7,v,hi)
   }
   spark(x,v,4)
  }else for(let j=0;j<5;j++)arc(x,y,10+j*5,6+j*4,-.8,.8,hi)
 }else if(type==='feather'){
  for(let j=0;j<10;j++){
   const a=j*tau/10+t,r=21*Math.sqrt(t)
   shard(x+r*C(a),y+r*S(a)+t*6,a+.5,10-5*t,3,j%2?low:mid)
  }
  if(i<5)spark(x,y,9-2*i)
 }else{
  const charge=type==='charge',fire=type==='fire'
  for(let j=0;j<10;j++){
   const a=j*2.4,dist=Math.sqrt(t)*w*.34
   let u=x+dist*C(a),v=y+S(a)*dist*.61-t*(charge?8:fire?42:18)
   const r=(.14+.035*C(5*j))*w*S(t*PI)**.65
   disk(u,v,r,charge?hex(0x8d4d39):low)
   disk(u,v-r*.17,r*.76,charge?hex(0xd78444):mid)
   disk(u-r*.16,v-r*.36,r*.38,hi)
   if(fire)shard(u,v,-1.4,r*1.7,r*.54,hi)
  }
  if(!fire)streaks(11,w*.39,.61)
  if(t<.4)spark(x,y,(.4-t)*w*.52)
 }
 const result=new Img(w,h)
 for(let j=0;j<w*h;j++)if(layer.color[j]){
  const u=j%w,v=F(j/w)
  if(!u||!v||u===w-1||v===h-1)continue
  const fade=N(1,(n-i)/(n*.28),u/3,v/3,(w-u)/3,(h-v)/3)
  result.p[j]=(layer.color[j]&0xffffff)|(R(255*fade)<<24)
 }
 return result
}
for(let [j,e] of effects.entries()){
 const {fw:w,fh:h,frames:n,key}=e,cols=N(n,F(2048/w)),rows=Math.ceil(n/cols)
 const sheet=new Img(w*cols,h*rows)
 for(let i=0;i<n;i++){
  const f=frame(e,i)
  if(!f.p.some(c=>c>>>24))throw Error(key+' empty frame '+i)
  sheet.paste(f,i%cols*w,F(i/cols)*h)
  if(i===F(n*.4))contact.paste(f,j%7*126+(126-w)/2,F(j/7)*92+(92-h)/2)
 }
 entries.push({key,file:key,cols,rows,frames:n,fw:w,fh:h,fps:e.fps,loop:false,pivotX:.5,pivotY:e.pivotY})
 sheet.save(join(out,'Vfx',key+'.png'))
}
for(const row of roster)if(row.rank!=='Normal'&&!entries.some(e=>e.key===row.id))throw Error(row.id)
const manifest=JSON.parse(readFileSync(join(game,'vfx.json')))
manifest.items=manifest.items.filter(e=>!entries.some(f=>e.key===f.key)).concat(entries)
writeFileSync(join(out,'vfx.json'),JSON.stringify(manifest,null,1)+'\n')
contact.zoom(2).save(join(out,'Monster-FX.png'))
