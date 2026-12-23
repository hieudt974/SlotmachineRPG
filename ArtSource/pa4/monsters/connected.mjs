import {Img,ink,hex,R,F,M,N,S,C,PI,bounds} from '../pixel.mjs'

// Coordinates in the sampled concept, in native pixels. Every leg includes
// its whole foot. The first row stays locked to the pelvis throughout a step.
// [startY, endY, [left, right, gait phase] ...]
const legs={
 king:[96,111,[28,52,-1],[83,111,1]],
 duelist:[51,61,[15,30,-1],[42,57,1]],
 moonfang:[83,107,[32,61,-1],[77,108,1]],
 werewolf:[63,82,[8,35,-1],[47,75,1]],
 wolf:[32,46,[9,22,-1],[22,31,1],[31,44,1],[44,61,-1]]
}
const sizes={king:[146,111],duelist:[79,61],werewolf:[83,82],moonfang:[120,107],wolf:[66,46],wisp:[33,33],banshee:[61,66]}
const sat=x=>M(0,N(1,x))
const rad=PI/180
export function bindConnected(id,source,polygon,joint){
 if(!Object.hasOwn(sizes,id))return
 const {w,h}=source
 if(w!==sizes[id][0]||h!==sizes[id][1])throw Error('Recalibrate pixel joints for '+id)
 const king=id==='king',moon=id==='moonfang',claw=moon||id==='werewolf',fox=id==='duelist'
 const wolf=id==='wolf',ghost=id==='banshee',wisp=id==='wisp'
 const base=source.crop(0,0,w,h),under=new Img(w,h)
 // Extract only the part that rotates. Restore the material hidden behind it.
 function cut(x,y,path){
  const im=new Img(w,h)
  base.each((u,v,col)=>{
   if(polygon(u+.5,v+.5,path)){im.dot(u,v,col);base.dot(u,v,0)}
  })
  return joint(im,x,y)
 }
 function patch(x,y,a,b,color){under.disk(x,y,a,b,hex(color))}
 let rear,front
 if(fox){
  // Keep the pale edge of the knife distinct from the tail beneath it.
  const knife=new Img(w,h)
  const edges=[[8,10],[8,11],[9,12],[9,12],[10,13],[10,14],[11,14],[11,15],[12,16],[13,18],[13,17],[14,16]]
  for(const [j,[a,b]] of edges.entries()){
   const y=28+j
   for(let x=a;x<b;x++){
    knife.dot(x,y,base.get(x,y))
    base.dot(x,y,base.get(a-1,y))
   }
  }
  const grip=cut(22,40,[12,40,17,38,19,37,21,34,25,34,28,37,26,41,23,44,21,47,13,46,11,42])
  const blade=joint(knife,22,40)
  rear=(...args)=>{blade(...args);grip(...args)}
  front=cut(52,32,[46,30,52,28,57,25,80,22,80,36,60,36,53,39,46,36])
  // Continue the white tip and three orange bands behind the second blade.
  patch(14,39,4,3,0xe47837)
  patch(18,40,6,4,0xa24624);patch(22,40,5,4,0x692039)
  patch(26,38,4,4,0x3b1933);patch(46,33,4,3,0x43172b)
 }else if(king){
  // Hammer, both grips and the pommel form a single rigid object.
  front=cut(80,66,[30,86,40,84,35,79,37,71,42,66,50,64,57,68,63,71,
   80,63,87,58,91,51,99,48,107,48,110,46,104,41,102,36,103,20,127,14,148,25,148,68,
   119,65,114,58,114,67,110,73,104,77,96,76,91,72,89,69,67,80,65,85,58,90,44,91,39,97,30,97])
  patch(52,76,21,15,0x242445);patch(68,71,20,6,0x283957)
  patch(65,78,12,4,0x132039);patch(44,89,15,6,0x131530)
  patch(95,62,10,12,0x345071);patch(100,62,5,9,0x223653)
  patch(46,71,10,9,0x385377);patch(37,70,7,7,0x4b7490)
  patch(36,89,6,7,0x430e24)
  patch(83,66,9,7,0x243557)
  patch(99,72,10,8,0x441329)
  // The outer edge of the beard, clasp and cloak stays behind the wrist.
  for(let y=64;y<78;y++)for(let x=105;x<116;x++)base.dot(x,y,0)
  for(let y=76;y<82;y++)for(let x=106;x<113;x++)base.dot(x,y,hex(x<109?0x480d23:0x861028))
 }else if(claw){
  if(moon){
   rear=cut(39,61,[25,50,31,50,43,54,49,61,57,61,63,65,63,69,58,70,60,78,56,84,51,81,48,88,42,86,36,82,32,74,26,70,24,59])
   front=cut(94,60,[85,58,91,54,99,58,102,49,121,48,121,81,97,81,90,71,83,69,81,63])
   patch(42,66,12,10,0x282244);patch(42,58,9,8,0x7665ac)
   patch(47,81,12,7,0x8c84c0);patch(57,74,9,9,0xb77113)
   patch(83,62,9,6,0x695494)
   patch(47,64,11,11,0x322d5a);patch(41,78,11,7,0x695790)
   patch(36,79,9,5,0x8873ba);patch(43,78,7,4,0xb7abe5)
   patch(54,72,8,8,0xbe7219)
  }else{
   rear=cut(19,43,[6,40,16,36,26,40,29,43,35,45,35,57,28,61,18,60,12,56,9,51,7,48])
   front=cut(61,44,[55,40,61,39,66,43,74,37,84,37,84,64,69,63,63,55,58,53,54,50])
   patch(23,47,8,10,0x24203c);patch(29,56,7,6,0x4f2654)
   patch(17,52,7,6,0x2d274b);patch(56,44,6,5,0x201933)
   patch(24,48,9,8,0x272043);patch(19,55,7,5,0x201836)
   patch(22,57,5,4,0x4c2756)
  }
 }
 under.paste(base,0,0)
 const [hip,bottom,...ranges]=legs[id]||[h,h]
 const lower=ranges.map(([a,b,dir])=>({a,b,dir,img:new Img(w,h)}))
 under.each((x,y,col)=>{
  if(y<hip)return
  if(moon&&x<37&&y<93)return
  // Follow the two slanted gaps between the wolf's fore and hind paws.
  let u=x
  if(wolf&&x>=30)u-=F((y-hip)*.28)
  const leg=lower.find(l=>u>=l.a&&u<l.b)
  if(leg){leg.img.dot(x,y,col);under.dot(x,y,0)}
 })
 return ({body,left,top,dx,dy,lean,phase,p,c,s,at,walk,pick})=>{
  const ox=left+R(dx),oy=top+R(dy)
  const sway=at?pick(-2,2,4,2,-2,0):S(p+.3)*(walk?3:2)
  const shift=y=>R((hip-y)*lean*.013)
  // Hair, flame and tails use a displacement that falls to zero at the
  // root. Sample as one continuous surface, including the face and neck.
  for(let v=-8;v<h+8;v++){
   const xx=shift(v)
   for(let u=-6;u<w+6;u++){
    let x=u,y=v
    if(ghost){
     y-=R(sat((32-u)/30)*(sway+1.8*S(p+u*.16)))
     x-=R(sat((v-41)/24)*2.6*S(p+v*.09))
     if(u>43)y-=R(sat((u-43)/16)*(at?pick(1,-6,-2,2,1,0):s*2))
    }else if(wisp){
     x-=R(sat((13-v)/12)*sway*.7)
     y-=R(sat((v-21)/12)*S(p+u*.23)*1.5)
    }else if(wolf){
     y-=R(sat((19-u)/16)*sway)
     if(at&&u>34)x-=R(sat((u-34)/22)*pick(-1,0,4,3,1,0))
    }else if(fox||claw){
     const edge=moon?35:fox?19:14
     y-=R(sat((edge-u)/edge)*sway*sat((v-(moon?40:fox?19:36))/10))
    }
    const col=under.get(x,y)
    if(col)body.dot(ox+xx+u,oy+v,col)
   }
  }
  for(const {a,b,dir,img} of lower){
   const stride=wolf?3:king?5:fox?3:6
   const step=walk?dir*c*stride:at?-dx*(dir<0?.92:.25):0
   const lift=walk?-M(0,dir*s)*(wolf?3:fox?3:5):0
   const length=bottom-hip
   const height=M(5,length+R(lift)-R(dy))
   for(let t=0;t<height;t++){
    const f=t/(height-1),y=hip+R(f*(length-1))
    const offset=R(step*sat(f*1.55))
    for(let x=a;x<b+(wolf?4:0);x++){
     const col=img.get(x,y)
     if(col)body.dot(ox+x+offset,oy+hip+t,col)
    }
   }
  }
  function link(x,y,u,v,r,shadow,mid,shine){
   body.line(x,y,u,v,ink,r+1)
   body.line(x,y,u,v,hex(shadow),r)
   body.line(x,y-r*.22,u,v-r*.22,hex(mid),r*.74)
   body.line(x,y-r*.55,u,v-r*.55,hex(shine),M(1,r*.22))
  }
  // Return the actual transformed weapon tip for the attack trail.
  function swing(layer,x,y,ax,ay,a){
   const mx=ox+R(ax)+shift(y),my=oy+R(ay)
   layer(body,mx,my,a)
   return (u,v)=>[mx+x+(u-x)*C(a*rad)-(v-y)*S(a*rad),my+y+(u-x)*S(a*rad)+(v-y)*C(a*rad)]
  }
  if(king){
   const a=at?pick(-19,-24,12,34,15,0):(walk?3:2)*s
   const ax=at?pick(-2,3,11,12,5,0):(walk?2:1)*c
   const ay=at?pick(-4,-7,-4,1,1,0):2*c
   const point=(u,v)=>[ox+shift(66)+R(ax)+80+(u-80)*C(a*rad)-(v-66)*S(a*rad),oy+R(ay)+66+(u-80)*S(a*rad)+(v-66)*C(a*rad)]
   link(ox+33+shift(68),oy+68,...point(46,75),9,0x243456,0x416385,0x58869c)
   link(ox+95+shift(60),oy+58,...point(101,61),8,0x1f2544,0x395b7b,0x527793)
   const pos=swing(front,80,66,ax,ay,a)
   return [...pos(80,66),...pos(144,39)]
  }
  if(fox||claw){
   const scale=moon?1.25:fox?.7:1
   const a=at?pick(-15,-28,4,18,8,0):s*(walk?8:3)
   const b=at?pick(8,19,-6,-25,-10,0):-s*(walk?9:4)
   const ax=R((at?pick(-2,2,8,7,3,0):walk?3*c:s)*scale)
   const ay=R((at?pick(-1,-5,-3,1,1,0):walk?-2*s:c)*scale)
   const bx=R((at?pick(-1,-3,2,6,3,0):walk?-3*c:-s)*scale)
   const by=R((at?pick(1,-1,-5,-3,1,0):walk?2*s:-c)*scale)
   const [x,y,u,v]=moon?[94,60,39,61]:fox?[52,32,22,40]:[61,44,19,43]
   const fur=moon?[0x584e8b,0x9991d6,0xd2c9fc]:fox?[0x29142e,0x552042,0x8d3c46]:[0x19142d,0x343153,0x504c7a]
   const radius=moon?7:fox?2:5
   link(ox+shift(y)+x-radius,oy+y-3,ox+shift(y)+x+ax,oy+y+ay,radius,...fur)
   link(ox+shift(v)+u+radius,oy+v-radius,ox+shift(v)+u+bx,oy+v+by,radius,...fur)
   swing(rear,u,v,bx,by,b)
   const pos=swing(front,x,y,ax,ay,a)
   return [...pos(x,y),...pos(...(moon?[118,63]:fox?[77,25]:[81,49]))]
  }
  if(ghost)return [ox+42,oy+34,ox+60+shift(28),oy+28+(at?pick(1,-6,-2,2,1,0):s*2)]
  if(wolf)return [ox+50,oy+24,ox+65+shift(24)+(at?pick(-1,0,4,3,1,0):0),oy+26]
 }
}

// Inspect the outlined character before compositing the cast sparks, slashes
// and shadow. Flood only enclosed pinholes, leaving the outside contour open.
export function checkJoints(im,id,frame){
 const [l,t,w,h]=bounds([im]),stride=im.w
 const seen=new Uint8Array(im.p.length)
 const neighbors=[1,-1,stride,-stride]
 const adjacent=[...neighbors,stride-1,stride+1,-stride-1,-stride+1]
 let pieces=0
 for(let y=t;y<t+h;y++)for(let x=l;x<l+w;x++){
  const start=y*stride+x
  if(seen[start])continue
  const solid=!!im.p[start],queue=[start],steps=solid?adjacent:neighbors
  seen[start]=1
  let exterior=false
  for(const pos of queue){
   const u=pos%stride,v=F(pos/stride)
   if(u===l||v===t||u===l+w-1||v===t+h-1)exterior=true
   for(const delta of steps){
    const n=pos+delta
    if(seen[n]||!!im.p[n]!==solid)continue
    if(!solid&&(n%stride<l||n%stride>=l+w||n<t*stride||n>=(t+h)*stride))continue
    queue.push(n);seen[n]=1
   }
  }
  if(solid)pieces++
  else if(!exterior&&queue.length<=16)for(const n of queue)im.p[n]=ink
 }
 if(pieces!==1)throw Error(id+' frame '+frame+' has '+pieces+' disconnected parts')
}
