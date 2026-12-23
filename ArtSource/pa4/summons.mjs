import {Img,game,out,src,hex,F,R,C,S,PI,N,M} from './pixel.mjs'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
// Keep summon silhouettes, collision footprints and attack timing from the simulation.
// Add bevels to the different materials, travelling speculars and pulsing spell cores.
const ramps={
 '141728':[0x1a0e23], '22273f':[0x281534], '343c58':[0x372249,0x674180,0x231736],
 '5fe08a':[0x1cffaf,0xeaffcb,0x05b193], '2f9a6a':[0x009e94], 'd4ffc8':[0xb2ffd3],
 'ddd0b4':[0xffe5bb,0xfffcee,0xcc9578], 'a99a86':[0xad7669,0xfab47e,0x754857],
 '5e6d8a':[0x55638b,0xa6cee5,0x3c3858], '3b4560':[0x35304e,0x65517a,0x27203f],
 '93a6bd':[0x9facca,0xf1faff,0x60658a], '5a6b86':[0x554970,0xa69aaa,0x3c354f],
 'c98a3c':[0xe98f2d,0xffe57a,0x984329], '8f5a2a':[0x81332c,0xff8b32,0x462139],
 'f3c66a':[0xffd448,0xfffba6,0xf3761b], 'f0b541':[0xffc732,0xfffca8,0xbe5114],
 'ba4848':[0xcc3630,0xff8541,0x891442], '8c2f3d':[0x701335], '63c5e8':[0x52f7ff,0xffffff,0x159fff],
 '523a70':[0x61278b,0xbb5bbb,0x3a165e], '37264f':[0x301448,0x863a9f,0x2c0d47],
 'ffb0d2':[0xff6bac,0xffdfb7,0xff467e], '71c9bc':[0x39faca],
 'a87658':[0xc56e34,0xffb954,0x75332b], '7a4f3f':[0x6c2d28,0xd25e24,0x462033],
 'ff8a3c':[0xff5a1a,0xffe24b,0xea1f31], 'e07f38':[0xf97326,0xffbc33,0xb33f28]
}
const palette=new Map(Object.entries(ramps).map(([key,r])=>[hex(parseInt(key,16)),r.map(c=>hex(c))]))
const grid=new Img(7*144,112)
grid.p.fill(hex(0x455372))
for(let [j,u] of JSON.parse(readFileSync(join(game,'units.json'))).items.filter(u=>u.id.startsWith('sum_')).entries()){
 for(let icon of [true,false]){
  let file=u.id+(icon?'_icon.png':'.png')
  let im=Img.open(join(src,'summons',file)),dest=new Img(im.w,im.h)
  let w=icon?u.icon:u.fw,h=icon?u.icon:u.fh
  const cols=im.w/w
  for(let f=0;f<(icon?6:18);f++){
   const sx=(f%cols)*w,sy=F(f/cols)*h
   const frame=im.crop(sx,sy,w,h),paint=new Img(w,h)
   let phase=f%6/6,glint=phase*w*1.5
   frame.each((x,y,c)=>{
    let r=palette.get(c)
    if(!r||r.length===1){paint.dot(x,y,r?r[0]:c);return}
    let top=frame.get(x,y-1)!==c,left=frame.get(x-1,y)!==c,base=frame.get(x,y+1)!==c
    let shine=Math.abs(x+.42*y-glint)<1.3
    let light=top||left&&frame.get(x-2,y)!==c
    if(u.id==='sum_tentacle'&&c===hex(0x523a70))shine=Math.abs(y-h*(1-phase))<2
    if(c===hex(0x5fe08a))shine=(f%6===2||f===14)
    paint.dot(x,y,shine||light?r[1]:base||frame.get(x+1,y)!==c?r[2]:r[0])
   })
   if(!icon&&f===14)grid.paste(paint,j*144,2)
   dest.paste(paint,sx,sy)
  }
  dest.save(join(out,'Units',file))
 }
}
grid.zoom(2).save(join(out,'summon-check.png'))
