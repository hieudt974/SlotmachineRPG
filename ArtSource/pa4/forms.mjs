import {Img,src,R,M,N,F,rgba,names} from './pixel.mjs'
import {readdirSync} from 'node:fs'
import {join} from 'node:path'
const files=readdirSync(join(src,'art')).filter(f=>/^[01]\d-.+png$/.test(f)).sort()
const bright=c=>M(c&255,c>>8&255,c>>16&255)
export function forms(n){
 const i=Img.open(join(src,'art',files[n]))
 const cols=new Array(i.w).fill(0)
 i.each((x,y,c)=>{if(bright(c)>35)cols[x]++})
 const gaps=Array.from(cols.map(x=>x>1?'X':' ').join('').matchAll(/ {6,}/g),m=>R(m.index+m[0].length/2))
 if(gaps.length!==5)throw Error(files[n])
 return gaps.slice(1).map((end,t)=>{
  let l=end,r=0,b=0,a=i.h
  for(let x=gaps[t];x<end;x++)for(let y=0;y<i.h;y++)if(bright(i.get(x,y))>34){l=N(x,l);r=M(x,r);a=N(a,y);b=M(b,y)}
  // All sockets in the rig use the same 96 by 72 authoring grid.
  return (height=64)=>{
   const d=(b-a+1)/height,k=height/64,w=R(96*k),h=R(72*k),img=new Img(w,h)
   for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    let u=(l+r)/2+(x+.5-48*k)*d,v=a+(y+.5-4*k)*d
    if(u<l-d||u>r+d)continue
    const cs=[]
    for(let m=-1;m<=1;m++)for(let p=-1;p<=1;p++){
     let c=i.get(R(u+d*m*.29),R(v+d*p*.29))
     if(bright(c)>23)cs.push(c)
    }
    if(cs.length<4)continue
    cs.sort((x,y)=>bright(x)-bright(y))
    let c=cs[F(cs.length/2)]
    let q=x=>N(255, R((x&255)/12)*12)
    img.dot(x,y,rgba(q(c),q(c>>8),q(c>>16)))
   }
   return img
  }
 })
}
if(process.argv[1].endsWith('forms.mjs')){
 for(let j=0;j<2;j++){
  let grid=new Img(96*4,72*5)
  grid.p.fill(rgba(62,71,86))
  for(let n=0;n<5;n++)forms(j*5+n).forEach((f,t)=>grid.paste(f().outline(),96*t,72*n))
  let z=grid.zoom(4)
  for(let y=0;y<z.h;y++)for(let x=0;x<z.w;x++){
   if(x%384===0||y%288===0)z.dot(x,y,rgba(0,0,0))
   else if(x%384%40===0&&y%4===0||y%288%40===0&&x%4===0)z.dot(x,y,rgba(169,190,199))
  }
  z.save(join(process.argv[2],'grid'+j+'.png'))
 }
}
