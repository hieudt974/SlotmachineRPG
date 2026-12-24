import * as T from 'three'
const canvas=document.querySelector('canvas')
const gl=canvas.getContext('webgl2',{alpha:true})
const renderer=gl?new T.WebGLRenderer({canvas,context:gl,alpha:true}):null
const scene=new T.Scene(),cam=new T.OrthographicCamera(0,420,730,0,.1,100)
cam.position.z=50
const flat=gl?null:canvas.getContext('2d')
const circle=new T.CircleGeometry(.5,32)
const cache={},pool=[],geo=new T.PlaneGeometry()
let idx=0,H=0
function draw(key,x,y,w,h,color=0xffffff,dir=1,angle=0){
 let map=null
 if(key&&key!=='shade'){
  if(!cache[key]){
   const t=new T.TextureLoader().load(art[key])
   t.colorSpace=T.SRGBColorSpace
   cache[key]=t
  }
  map=cache[key]
  if(!map.image)return
 }
 if(flat){
  flat.save();flat.translate(x,y);flat.rotate(-angle);flat.scale(dir,1)
  if(key==='shade'){flat.fillStyle='#1d143969';flat.beginPath();flat.ellipse(0,0,w/2,h/2,0,0,Math.PI*2);flat.fill()}
  else if(map)flat.drawImage(map.image,-w/2,-h/2,w,h)
  else{flat.fillStyle='#'+color.toString(16).padStart(6,'0');flat.fillRect(-w/2,-h/2,w,h)}
  flat.restore();return
 }
 let m=pool[idx]
 if(!m){
  m=new T.Mesh(geo,new T.MeshBasicMaterial({transparent:true,depthTest:false,depthWrite:false,side:T.DoubleSide}))
  pool.push(m);scene.add(m);m.renderOrder=idx
 }
 idx++;m.visible=true
 m.geometry=key==='shade'?circle:geo;m.material.opacity=key==='shade'?.37:1
 if(m.material.map!==map){
  m.material.map=map;m.material.needsUpdate=true
 }
 m.material.color.setHex(color)
 m.rotation.z=angle;m.scale.set(w*dir,h,1);m.position.set(x,H-y,0)
}
export const screenY=(y,battle)=>58+(y-48)*((battle?730:514)-101)/314
export function paint(a,r,time,battle){
 const height=battle?730:514
 if(H!==height){
  H=height;canvas.width=840;canvas.height=H*2;canvas.style.height=H+'px'
  renderer?.setSize(840,H*2,false);flat?.setTransform(2,0,0,2,0,0)
  cam.top=H;cam.updateProjectionMatrix()
 }
 idx=0;flat?.clearRect(0,0,420,H)
 draw('map'+r.c,210,H/2,420,H)
 for(let j=0;j<22;j++){
  const x=(j*119.47+Math.sin(time+j)*9)%420,y=H-((time*12+j*57.31)%H)
  draw(null,x,y,2,2,0xfff699)
 }
 for(const u of [...a].sort((a,b)=>a.y-b.y)){
  if(u.hp<=0)continue
  const stride=Math.sin(time*(u.walk?17:3)+u.id)
  const attack=u.atk>0?Math.sin(Math.PI*u.atk/.34):0
  const entrance=Math.min(1,Math.max(0,(time-(u.arrived??-2))/.4))
  const size=(u.big?88:u.foe?56:62)*(battle&&!u.big?.91:1)*Math.sin(entrance*Math.PI/2)
  const y=screenY(u.y,battle),x=u.x
  const lift=(u.walk?Math.abs(stride)*9:stride*1.6)+attack*9
  draw('shade',x,y-2,size*.8,size*.22,0x191030)
  draw('p'+u.id,x+attack*(u.aimX??u.dir)*11,y-size/2-lift+attack*(u.aimY??0)*11,size,size,u.flash>time?0xff8076:0xffffff,u.dir,(u.walk?.11*stride:0)-attack*u.dir*.22)
  if(battle&&u.big)continue
  const w=u.big?66:44,b=y+4,hp=Math.max(0,(w-4)*u.hp/u.max)
  draw(null,x,b,w,8,0x20182d)
  draw(null,x-(w-4-hp)/2,b,hp,4,u.foe?0xff5043:0x39f59f)
  if(!u.foe)for(let j=0;j<u.stars;j++)draw('star_gold',x-22+j*13,b,14,14)
  if(u.shield>0)draw('role_tanker',x+23,b,15,15)
 }
 for(let i=idx;i<pool.length;i++)pool[i].visible=false
 renderer?.render(scene,cam)
}
