import {Img,out,hex,ink,R,F,M,A,S} from './pixel.mjs'
import {join} from 'node:path'
import {createFrame,painterFor} from '../../Tools/pixelfx/src/core/index.js'
const gold=hex(0xffb22d),cream=hex(0xffed9c),white=hex(0xfffbef),blue=hex(0x7083aa),steel=hex(0xd6edff),wood=hex(0x844333),red=hex(0xf93844),wine=hex(0x8e1b42)
const grid=new Img(320,168)
grid.p.fill(hex(0x27384c))
let index=0
function make(name,w,h,paint,edge=true){
 const im=new Img(w,h),layer=createFrame(w,h)
 layer.color=im.p
 const p=painterFor(layer)
 paint(im,p)
 const sprite=edge?im.outline():im
 sprite.save(join(out,'Props',name+'.png'))
 grid.paste(sprite,52*(index%6)+F((52-w)/2),33*F(index/6)+F((33-h)/2))
 index++
}
const arrowTypes={
 arrow:[red,steel],arrow_leaf:[hex(0x74e854),hex(0x9dfcb8)],arrow_thorn:[hex(0xcbdd38),cream],
 arrow_frost:[hex(0x5486ff),hex(0x78faff)],arrow_power:[red,gold],bolt:[wood,red],
 harpoon:[gold,steel],stinger:[hex(0x70c02c),hex(0xe5ff74)],knife:[gold,steel],knife_venom:[hex(0x62c844),hex(0xd7ff44)]
}
for(let [name,[tail,tip]] of Object.entries(arrowTypes)){
 const heavy=name==='harpoon',knife=name.startsWith('knife')
 const [w,h]=({harpoon:[46,18],bolt:[34,13],arrow_power:[44,21],stinger:[22,9],knife:[22,12],knife_venom:[22,12]})[name]||[28,13]
 make(name,w,h,(i,p)=>{
  const y=F(h/2),x=knife?9:F(w*.65),r=F(h*.36)
  i.line(3,y,x,y,wood,heavy?2:1);i.line(3,y-1,x,y-1,cream)
  if(!knife){
   for(let d=0;d<2;d++)for(let s of [-1,1]){
    let l=2+d*4
    p.poly([[l,y+s*r],[l+5,y+s*r],[l+9,y],[l+5,y]],tail)
    i.line(l+2,y+s*(r-1),l+4,y+s,cream)
   }
  }else i.disk(3,y,2,2,gold)
  p.poly([[x,y-r],[w-2,y],[x,y+r],[x+2,y]],tip)
  p.poly([[x,y+r],[x+2,y],[w-2,y]],heavy||knife?blue:wood)
  i.line(x+1,y-r+1,w-3,y,white)
  i.line(x-2,y-(knife?r+1:2),x-2,y+(knife?r+1:2),gold)
  if(heavy||name==='arrow_thorn'){
   i.line(x+4,y-3,x-2,y-r,steel,1)
   i.line(x+4,y+3,x-2,y+r,blue,1)
  }
  if(name==='arrow_power')for(let s of [-1,1])i.line(9,y+s*6,x-4,y+s*4,cream)
 })
}
for(let [name,[deep,mid,lit]] of Object.entries({
 orb_fire:[0xbc1743,0xff5c26,0xffca36],fireball:[0xf32b25,0xff8436,0xffe438],
 orb_sun:[0x078899,0x31e9bb,0xfaff91],orb_arcane:[0x5c30ce,0xb85dff,0xb8faff],
 orb_holy:[0xff6f24,0xffbe2a,0xfff588],orb_poison:[0x4b9040,0x8bec26,0xeafa63],
 orb_ice:[0x2a61d1,0x33bcff,0x94ffff],skull_bolt:[0x048d87,0x2cf0ae,0xeaffba]
})){
 let [w,h]=name==='fireball'?[42,22]:name==='skull_bolt'?[32,20]:[28,16]
 make(name,w,h,(i,p)=>{
  let r=h/2-3,x=w-r-3,y=h/2
  for(let j=0;j<5;j++){
   let v=y+(j-2)*r*.38
   p.poly([[2+3*A(j-2),v+(j-2)],[x,v-2],[x,v+2]],hex(j%2?mid:deep,160))
  }
  i.disk(x,y,r+1,r+1,hex(deep))
  i.disk(x,y,r,r,hex(mid));i.disk(x+1,y-1,r-2,r-2,hex(lit))
  if(name==='skull_bolt'){
   i.disk(x,y-1,6,5,cream);i.disk(x,y+2,4,4,cream)
   for(let s of [-1,1]){i.disk(x+2.5*s,y-1,2,2,ink);i.dot(x+s,y+5,ink)}
   i.line(x,y+1,x,y+2,ink)
  }else{
   i.line(x-r+2,y,x+r-2,y,white);i.line(x,y-r+1,x,y+r-1,white)
   i.dot(x-3,y-3,white);i.dot(6,y-2,white)
  }
 },false)
}
make('bomb',30,30,i=>{
 i.disk(13,17,11,11,ink);i.disk(13,16,10,10,hex(0x343056));i.disk(11,13,7,6,hex(0x5c5a87))
 i.disk(9,12,3,2,steel);i.line(15,6,19,8,blue,2);i.line(18,6,23,4,wood,1)
 i.line(21,4,27,4,gold);i.line(24,1,24,7,gold);i.disk(24,4,1,1,white)
})
make('boulder',24,24,(i,p)=>{
 i.disk(12,12,10,10,hex(0x484060));i.disk(11,11,9,9,hex(0x796d89))
 p.poly([[4,12],[8,5],[14,3],[18,7],[12,12]],hex(0xbbb0b9))
 i.line(5,12,10,7,steel);i.line(10,7,13,7,steel)
 i.line(15,21,13,15,ink);i.line(13,15,18,13,ink)
})
for(let j=0;j<2;j++)make(j?'card_royal':'card',20+j*8,16+j*4,(i,p)=>{
 const x=i.w/2,y=i.h/2
 for(let u=x-7;u<=x+6;u++)i.line(u,y-6,u,y+5,j?gold:white)
 for(let u=x-6;u<=x+5;u++)i.line(u,y-5,u,y+4,j?wine:cream)
 p.poly([[x-4,y],[x,y-4],[x+4,y],[x,y+4]],j?gold:red)
 i.dot(x-5,y-4,red);i.dot(x+4,y+3,red)
 if(j)for(let s of [-1,1]){i.line(x+s*8,y-3,x+s*11,y-5,cream,1);i.line(x+s*8,y,x+s*10,y-1,gold)}
})
make('die',24,24,(i,p)=>{
 p.poly([[3,6],[16,3],[21,7],[20,19],[6,21],[3,17]],wine)
 p.poly([[3,6],[16,3],[19,16],[6,19]],red);i.line(4,6,15,4,cream)
 for(let [x,y] of [[7,9],[14,7],[11,11],[8,15],[15,14]])i.disk(x,y,1.45,1.45,white)
})
make('dynamite',28,16,i=>{
 i.line(6,9,17,9,wine,4);i.line(5,7,17,7,red,3);i.line(5,5,17,5,cream)
 i.line(11,4,11,12,gold,1);i.line(20,7,24,4,wood);i.disk(24,4,2,2,gold);i.dot(24,4,white)
})
make('pot',20,20,i=>{
 i.disk(10,11,8,7,wood);i.disk(9,10,7,5,hex(0xdc743c))
 i.line(6,4,14,4,gold,1);i.line(4,9,16,9,hex(0x2df6d8),1);i.line(5,8,8,8,white)
})
make('feather',28,12,(i,p)=>{
 p.poly([[4,6],[12,2],[24,6],[13,10]],steel)
 i.line(2,7,24,6,blue);i.line(8,5,15,3,white);i.dot(12,8,blue)
})
make('shell',20,12,i=>{
 i.line(5,6,14,6,wood,4);i.line(6,5,15,5,gold,3)
 i.line(4,2,4,9,red,1);i.line(7,3,15,3,cream);i.line(6,6,1,6,cream)
})
make('spark',12,12,i=>{
 i.line(1,6,10,6,gold);i.line(6,1,6,10,gold);i.disk(6,6,2,2,white)
},false)
grid.zoom(3).save(join(out,'projectile-check.png'))
