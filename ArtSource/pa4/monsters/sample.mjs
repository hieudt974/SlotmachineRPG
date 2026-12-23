import {Img,R,F,N,M,rgba,hex,src,out} from '../pixel.mjs'
import {join} from 'node:path'
import {readFileSync} from 'node:fs'
const dir=join(src,'monsters')
export const roster=JSON.parse(readFileSync(join(dir,'forms.json')))
let sheet,file
const light=v=>M(v&255,(v>>8)&255,(v>>16)&255)
export function sample(row,h){
 if(row.file!==file){
  file=row.file
  sheet=Img.open(join(dir,'art',file))
 }
 let [x,y,w0,h0]=row.rect
 // Measure the silhouette independently of differences in margin and export resolution.
 let l=w0,r=0,t=h0,b=0
 for(let j=0;j<h0;j++)for(let i=0;i<w0;i++)if(light(sheet.get(x+i,y+j))>30){
  l=N(l,i);r=M(r,i);t=N(t,j);b=M(b,j)
 }
 const k=(b+1-t)/h,w=R((r+1-l)/k),im=new Img(w,h)
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  let a=[]
  for(let u=-1;u<=1;u++)for(let v=-1;v<=1;v++){
   let c=sheet.get(x+l+F((i+.5+u*.28)*k),y+t+F((j+.5+v*.28)*k))
   if(light(c)>16)a.push(c)
  }
  if(a.length>=4){
   a.sort((c,d)=>light(c)-light(d))
   const v=a[F(a.length/2)]
   const q=n=>N(255,R((n&255)/10)*10)
   im.dot(i,j,rgba(q(v),q(v>>8),q(v>>16)))
  }
 }
 // Recover dark face masks from the black contact-sheet background.
 const seen=new Set()
 for(let m=0;m<w*h;m++){
  if(im.p[m]||seen.has(m))continue
  let points=[m],border=false;seen.add(m)
  for(let v of points){
   if(v%w===0||v%w===w-1||v<w||v>=w*(h-1))border=true
   for(let n of [v+1,v-1,v+w,v-w]){
    if(n<0||n>=w*h||im.p[n]||seen.has(n)||Math.abs(n%w-v%w)>1)continue
    seen.add(n);points.push(n)
   }
  }
  if(!border&&points.length<w*h*.125)for(let p of points)im.p[p]=hex(0x120e1e)
 }
 return im
}
if(process.argv[1].endsWith('sample.mjs')){
 for(let page=0;page<2;page++){
  let g=new Img(6*210,4*202)
  g.p.fill(hex(0x3e4959))
  roster.slice(page*24,page*24+24).forEach((u,j)=>{
   const im=sample(u,70),X=j%6*210+5,Y=F(j/6)*202+1
   for(let y=0;y<200;y++)for(let x=0;x<200;x++){
    let c=im.get(F(x/200*im.w),F(y/200*im.h))
    if(c)g.dot(X+x,Y+y,c)
    if(x%20===0&&y%4===0||y%20===0&&x%4===0)g.dot(X+x,Y+y,hex(0x849cab))
    if(!x||!y)g.dot(X+x,Y+y,hex(0x17131f))
   }
  })
  g.save(join(out,'map'+page+'.png'))
 }
}
