import {Img,out,hex,ink,F} from '../pixel.mjs'
import {join} from 'node:path'
import {createFrame,painterFor} from '../../../Tools/pixelfx/src/core/index.js'

const [white,gold,wood,steel,silver,red,rose,ice,blue,purple,lime,leaf]=
 [0xfffaca,0xffb63f,0x963f27,0x495181,0xbad5ee,0xd22946,0xff749f,0x81fcff,0x3479e4,0x983ce5,0xc5fa42,0x408a41].map(c=>hex(c))
const grid=new Img(5*40,3*34)
grid.p.fill(hex(0x34425a))
let index=0
function make(name,w,h,draw){
 const im=new Img(w,h),layer=createFrame(w,h)
 layer.color=im.p
 draw(im,painterFor(layer))
 const sprite=im.outline()
 sprite.save(join(out,'Props','mon_'+name+'.png'))
 grid.paste(sprite,index%5*40+(40-w)/2,F(index/5)*34+(34-h)/2)
 index++
}
// Arrowheads, barbs, quarrels and throwing blades face +X in the projectile renderer.
for(let [name,w,h,base,shine,metal] of [
 ['thorn_archer',28,13,red,gold,silver],['mire_dartfly',22,9,leaf,lime,white],
 ['band_crossbow',34,13,steel,red,gold],['band_raven',22,12,purple,rose,silver]
])make(name,w,h,(i,p)=>{
 const y=F(h/2),r=y-2,x=name==='band_raven'?9:F(w*.58)
 i.line(3,y,x,y,wood,1);i.line(3,y-1,x,y-1,gold)
 for(const s of [-1,1]){
  p.poly([[2,y+s*r],[7,y+s*r],[10,y],[6,y]],base)
  i.line(3,y+s*r,7,y,shine)
  p.poly([[x-1,y+s*r],[w-2,y],[x+2,y]],s===1?steel:metal)
  i.line(x-2,y+s*r,x,y,gold)
 }
 i.line(x,y-r+1,w-3,y,white)
 i.line(x,y,w-5,y,metal)
 i.disk(x+1,y,1,1,shine)
})
for(let [name,a,b,c] of [['mire_hexer',purple,leaf,lime],['sand_tyrant',red,gold,white],['fort_shaman',blue,ice,white]]){
 make(name,28,16,(i,p)=>{
  for(let j of [-1,0,1])i.line(j?6:2,8+j*5,18,8+j*3,a,1)
  i.disk(19,8,6,6,a);i.disk(19,7,5,4,b)
  i.line(4,8,18,8,b,1)
  p.poly([[14,8],[19,3],[25,8],[19,12]],c)
  if(name==='sand_tyrant')i.disk(19,8,2,2,gold)
  if(name==='mire_hexer')i.line(19,6,19,10,ink)
  if(name==='fort_shaman')i.line(19,2,19,13,white)
 })
}
for(let [name,base,tip] of [['howl_owl',wood,gold],['howl_banshee',purple,ice]]){
 make(name,28,12,(i,p)=>{
  p.poly([[2,3],[13,1],[24,5],[15,9],[4,10],[9,6]],base)
  i.line(3,3,13,2,tip);i.line(13,2,22,5,tip)
  for(let x of [6,11,16])i.line(x,9,x+4,6,tip)
  i.line(5,6,25,6,white);i.line(5,7,22,7,silver)
 })
}
make('sand_mummy',20,20,i=>{
 i.disk(10,11,7,7,wood);i.disk(9,10,6,6,gold)
 i.line(6,4,14,4,wood,2);i.line(5,3,15,3,gold)
 i.line(4,11,16,11,blue,1);i.line(4,13,16,13,wood)
 i.disk(10,11,2,2,ice);i.line(5,8,7,6,white)
})
function wick(i,x,y){
 i.line(x,y,x+3,3,wood,1);i.line(x+3,1,x+3,6,gold)
 i.line(x,3,x+6,3,gold);i.disk(x+3,3,1,1,white)
}
make('rock_blaster',28,16,i=>{
 for(const y of [5,10]){
  i.line(4,y+1,17,y+1,wood,2);i.line(4,y,17,y,red,2);i.line(3,y-1,17,y-1,rose)
 }
 for(let x of [6,14])i.line(x,3,x,12,gold,1)
 wick(i,19,7)
})
make('band_powder',30,30,i=>{
 i.disk(14,17,10,10,steel);i.disk(15,19,8,8,ink)
 i.line(7,12,12,9,silver,1);i.line(17,8,19,10,gold,2)
 i.line(12,15,18,21,red,1);i.line(12,21,18,15,red,1)
 i.disk(15,18,2,2,gold);wick(i,20,7)
})
make('fort_thrower',24,24,(i,p)=>{
 p.poly([[2,9],[8,3],[16,2],[21,8],[20,17],[15,21],[6,20],[2,16]],steel)
 p.poly([[3,9],[8,3],[16,2],[20,8],[13,7],[8,13]],silver)
 p.poly([[3,9],[8,13],[7,17],[3,15]],blue)
 i.line(13,8,10,13,ice);i.line(10,13,15,13,ice);i.line(15,13,13,18,ice)
 i.line(6,6,11,4,white)
})
grid.zoom(4).save(join(out,'Monster-Props.png'))
