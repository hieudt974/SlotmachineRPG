import {Img,names,game,out,bounds,M,N,R,F,hex} from './pixel.mjs'
import {forms} from './forms.mjs'
import {animate} from './animate.mjs'
import {rigs} from './rig.mjs'
import {join} from 'node:path'
import {readFileSync,writeFileSync} from 'node:fs'
const manifest=JSON.parse(readFileSync(join(game,'units.json')))
// Baseline world heights, indexed by names and evolution. Do not accumulate
// the float, idle and plume offsets across successive builds.
const heights=[
 [48,59,68,67],[55,53,59,73],[61,65,74,91],[44,61,67,75],[53,56,64,77],
 [57,59,72,77],[47,52,56,70],[45,50,65,72],[55,63,62,83],[48,53,67,72]
]
const path=id=>join(out,'Units',id+'.png')
const grid=new Img(144*8,116*10)
const faces=new Img(480,192)
faces.p.fill(hex(0x334259))
grid.p.fill(hex(0x495265))
for(let [n,name] of names.entries()){
 const data=forms(n)
 for(let t=0;t<4;t++){
  const id='hero_'+name+'_f'+(t+1)
  const u=manifest.items.find(i=>i.id===id)
  const frames=animate(name,t,data[t],heights[n][t]-2)
  const [x,y,w,h]=bounds(frames.map(i=>i.world))
  if(!x||!y||x+w>=320||y+h>=272)throw Error('clipped '+id)
  u.fw=w+4;u.fh=h+4;u.cols=9
  u.pivotX=(138-x)/u.fw;u.pivotY=1-(194-y)/u.fh
  const sheet=new Img(u.fw*9,u.fh*2)
  frames.forEach(({world},i)=>sheet.paste(world.crop(x,y,w,h),2+i%9*u.fw,2+F(i/9)*u.fh))
  sheet.save(path(id))
  const idle=frames.slice(0,6).map(i=>i.icon)
  const [ix,iy,iw,ih]=bounds(idle)
  u.topPx=192-iy
  u.halfWidthPx=N(136-ix,ix+iw-136)
  const side=M(iw,ih)+4,l=F((side-iw)/2),b=F((side-ih)/2)
  const icons=new Img(side*6,side)
  idle.forEach((f,i)=>icons.paste(f.crop(ix,iy,iw,ih),l+i*side,b))
  u.icon=side;u.iconBox=[l,b,l+iw,b+ih]
  icons.save(path(id+'_icon'))
  const [axis,jaw]=rigs[name][t]
  const face=data[t](74).outline().crop(R((axis+1)*74/64)-24,M(0,R((jaw-31)*74/64)),48,48)
  faces.paste(face,48*n,48*t)
  face.save(path(id+'_face'))
  for(let j=0;j<2;j++){
   let sprite=frames[j*14].world
   grid.paste(sprite,(t*2+j)*144+58-136,116*n+101-192)
  }
 }
}
writeFileSync(join(out,'units.json'),JSON.stringify(manifest,null,1).replaceAll('"scale": 1,','"scale": 1.0,')+'\n')
grid.save(join(out,'hero-check.png'))
faces.zoom(3).save(join(out,'face-check.png'))
