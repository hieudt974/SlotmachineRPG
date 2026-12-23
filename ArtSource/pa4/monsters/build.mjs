import {Img,game,out,bounds,hex,M,N,F} from '../pixel.mjs'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {join} from 'node:path'
import {roster} from './sample.mjs'
import {animate,X0,Y0} from './animate.mjs'

const staged=join(out,'units.json')
const manifest=JSON.parse(readFileSync(process.argv.includes('--merge')&&existsSync(staged)?staged:join(game,'units.json')))
const path=id=>join(out,'Units',id+'.png')
const prints=[0,1,2].map(()=>{const grid=new Img(8*162,6*142);grid.p.fill(hex(0x47546a));return grid})
for(const [j,row] of roster.entries()){
 const u=manifest.items.find(u=>u.id===row.id),frames=animate(row)
 if(!u||frames.length!==18)throw Error(row.id)
 const [x,y,w,h]=bounds(frames.map(f=>f.world))
 if(x<2||y<2||x+w>=368||y+h>=268)throw Error('Overflow '+row.id)
 u.fw=w+4;u.fh=h+4;u.cols=u.fw*9<=2048?9:6
 u.pivotX=(X0-x+2)/u.fw;u.pivotY=1-(Y0-y+2)/u.fh
 let sheet=new Img(u.cols*u.fw,18/u.cols*u.fh)
 frames.forEach(({world},n)=>{
  sheet.paste(world.crop(x,y,w,h),n%u.cols*u.fw+2,F(n/u.cols)*u.fh+2)
  const p=[0,8,14].indexOf(n)
  if(p>=0)prints[p].paste(world,162*(j%8)+71-X0,F(j/8)*142+126-Y0)
 })
 sheet.save(path(row.id))
 const idle=frames.slice(0,6).map(f=>f.icon)
 const [l,t,iw,ih]=bounds(idle)
 u.topPx=Y0-t;u.halfWidthPx=N(X0-l,l+iw-X0)
 u.icon=M(iw,ih)+4
 const dx=F((u.icon-iw)/2),dy=F((u.icon-ih)/2)
 u.iconBox=[dx,dy,dx+iw,dy+ih]
 const icons=new Img(u.icon*6,u.icon)
 idle.forEach((f,i)=>icons.paste(f.crop(l,t,iw,ih),dx+i*u.icon,dy))
 icons.save(path(u.id+'_icon'))
}
writeFileSync(staged,JSON.stringify(manifest,null,1).replaceAll('"scale": 1,','"scale": 1.0,')+'\n')
prints.forEach((img,i)=>img.save(join(out,'Monsters-'+['Idle','Move','Attack'][i]+'.png')))
