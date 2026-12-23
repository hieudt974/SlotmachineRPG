import {encodePNG} from '../../Tools/pixelfx/tools/lib/png.mjs'
import {spawnSync} from 'node:child_process'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {dirname,join} from 'node:path'
import {fileURLToPath} from 'node:url'
export const src=dirname(fileURLToPath(import.meta.url)), game=join(src,'../../SlotBattlerUnity/SlotBattler/Assets/Resources/Art')
export const out=process.argv[2]
export const {round:R,ceil,floor:F,cos:C,sin:S,PI,abs:A,max:M,min:N}=Math
export const rgba=(r,g,b,a=255)=>(r|g<<8|b<<16|a<<24)>>>0
export const hex=(c,a=255)=>rgba(c>>16&255,c>>8&255,c&255,a)
export const ink=hex(0x1b1022)
export class Img{
 constructor(w,h){this.w=w;this.h=h;this.p=new Uint32Array(w*h)}
 static open(file){
  const b=readFileSync(file), i=new Img(b.readUInt32BE(16),b.readUInt32BE(20))
  const t=spawnSync('ffmpeg',['-v','error','-i',file,'-pix_fmt','rgba','-f','rawvideo','pipe:1'],{maxBuffer:64000000})
  if(t.stdout?.length!==i.p.length*4)throw Error(file+': '+t.stderr)
  new Uint8Array(i.p.buffer).set(t.stdout);return i
 }
 save(file){mkdirSync(dirname(file),{recursive:true});writeFileSync(file,encodePNG(this.w,this.h,new Uint8Array(this.p.buffer)))}
 get(x,y){return x<0||x>=this.w||y<0||y>=this.h?0:this.p[y*this.w+x]}
 dot(x,y,c){x=R(x);y=R(y);if(x>=0&&x<this.w&&y>=0&&y<this.h)this.p[y*this.w+x]=c}
 line(x,y,X,Y,c,r=0){
  let d=M(1,ceil(M(A(X-x),A(Y-y))))
  for(let k=0;k<=d;k++)this.disk(x+(X-x)*k/d,y+(Y-y)*k/d,r,r,c)
 }
 disk(x,y,a,b,c){x=R(x);y=R(y)
  for(let i=-F(a);i<=a;i++)for(let j=-F(b);j<=b;j++)if((i/(a||1))**2+(j/(b||1))**2<=1)this.dot(x+i,y+j,c)
 }
 each(fn){for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++){let c=this.get(x,y);if(c>>>24)fn(x,y,c)}}
 paste(i,x,y){i.each((u,v,c)=>this.dot(u+x,v+y,c));return this}
 crop(x,y,w,h){let i=new Img(w,h);for(let u=0;u<w;u++)for(let v=0;v<h;v++)i.dot(u,v,this.get(x+u,y+v));return i}
 zoom(s){let i=new Img(this.w*s,this.h*s);for(let k=0;k<i.p.length;k++)i.p[k]=this.get(F(k%i.w/s),F(k/i.w/s));return i}
 outline(c=ink){let i=new Img(this.w,this.h);this.each((x,y)=>i.disk(x,y,1,1,c));return i.paste(this,0,0)}
}
export function bounds(images){
 let x=Infinity,y=x,X=-x,Y=-x
 for(let i of images)i.each((a,b)=>{x=N(x,a);y=N(y,b);X=M(X,a);Y=M(Y,b)})
 return [x,y,X-x+1,Y-y+1]
}
export const names=['knight','bow','mage','heal','tink','axe','blade','hook','necro','luck']
