import {Img,R,M,N,F,A,C,S,PI,hex,ink} from './pixel.mjs'
import {rigs} from './rig.mjs'
function inside(x,y,p){
 let hit=false
 for(let i=0,j=p.length-2;i<p.length;j=i,i+=2){
  if((p[i+1]>y)!=(p[j+1]>y)&&x<p[i]+(p[j]-p[i])*(y-p[i+1])/(p[j+1]-p[i+1]))hit=!hit
 }
 return hit
}
function right(x,y,p){
 for(let i=2;i<p.length;i+=2)if(y>=p[i-2]&&y<p[i])return x>=p[i-1]+(p[i+1]-p[i-1])*(y-p[i-2])/(p[i]-p[i-2])
 return false
}
const colors={knight:0xffcc59,axe:0xff773a,hook:0x31efdb,bow:0xaff13e,mage:0x61d8ff,heal:0xffd34f,tink:0xffac31,blade:0xf363eb,necro:0x57ffc1,luck:0xff3862}
const white=hex(0xfffbe4)
export function animate(id,t,form,height){
 const [axis,jaw,leg,gx,gy,edge,off,[tx,ty],kind]=rigs[id][t]
 const k=height/64, art=form(height), layers={}
 const bow=id==='bow',card=id==='luck'&&t<3, hook=id==='hook',dual=id==='axe'&&t>=2||id==='blade'&&off
 const caster=['mage','heal','necro','luck'].includes(id)&&!card
 const float=kind==='float',tent=kind==='tentacle',mech=kind==='mech'
 const hue=colors[id],glint=hex(hue)
 const parts=['back','head','coat','body','l','r','hand','off']
 for(let p of parts)layers[p]=new Img(art.w,art.h)
 art.each((u,v,c)=>{
  let x=(u+.5)/k,y=(v+.5)/k
  let p=right(x,y,edge)?'hand':off&&inside(x,y,off)?'off':
    y<jaw?'head':x<axis-17&&!tent&&!mech?'back':
    y>=leg&&(tent||A(x-axis)>3||y>=leg+6)?x<axis?'l':'r':
    y>leg-3&&A(x-axis)<6?'coat':'body'
  if(bow&&p==='hand'&&x<tx+1&&x>=tx-1&&y>ty+3&&y<63&&A(y-gy)>3&&A((c&255)-(c>>16&255))<44)return
  layers[p].dot(u,v,c)
  // A small overlapping joint under the jawline and the hem.
  if(p==='head'&&y>jaw-3&&A(x-axis)<9)layers.body.dot(u,v,c)
  if((p==='l'||p==='r')&&y<leg+3)layers.body.dot(u,v,c)
 })
 const frames=[]
 for(let f=0;f<18;f++){
  const a=f%6,walk=f>=6&&f<12,attack=f>=12,s=S(a*PI/3),c=C(a*PI/3),pick=(...vs)=>vs[a]
  let dx=0,dy=0,headX=0,headY=0,hx=0,hy=0,angle=0,ox=0,oy=0,oa=0
  let stride=0,leftLift=0,rightLift=0,pull=0
  if(attack){
   dx=pick(-2,2,6,6,3,1);dy=pick(2,-2,1,2,1,0)
   headX=pick(-1,1,2,2,1,0);headY=pick(1,0,0,1,0,0)
   ox=-dx*.65;oy=pick(-1,-2,2,2,1,0)
   if(bow){
    pull=pick(14,20,2,0,0,0)
    hx=pick(2,5,6,3,1,0);hy=pick(-1,-3,-3,-1,1,0)
    dx=pick(-1,-2,0,-2,-1,0);dy=pick(1,0,-1,1,0,0);headX=-1
   }else if(caster){
    dx*=.55;hx=pick(-1,3,7,6,3,0);hy=pick(-3,-7,-4,-1,0,0)
    angle=pick(-13,-8,29,34,14,0)
    if(id==='necro'&&t===3)angle*=.6
   }else if(hook||card||mech){
    hx=pick(-2,4,12,9,4,0);hy=pick(2,-4,-3,-2,1,0)
    angle=pick(-15,-6,44,50,25,0)*(card?.63:1)
   }else{
    hx=pick(-2,4,9,9,4,0);hy=pick(-5,-9,-3,2,2,0)
    angle=pick(-48,-14,55,88,42,0)*(id==='blade'&&t===3?.64:1)
    if(dual){ox=pick(-2,-4,1,9,5,0);oy=pick(2,-1,-6,-1,1,0);oa=pick(-30,-40,-12,42,19,0)}
   }
  }else if(walk){
   dy=-A(s)*(mech?1.8:3.2);headY=c*.8;headX=1.4
   stride=c*(mech?3:5.5);leftLift=4*M(0,-s);rightLift=4*M(0,s)
   hx=c*2;hy=-s*2;angle=bow?0:s*8;ox=-3*c;oy=s*1.5;oa=-s*9
  }else{
   dy=float?-s*2.4:-s*1.15;headY=pick(0,0,-.6,0,.5,0)
   hy=pick(0,1,-.5,-1,-.5,.5);hx=.65*s;angle=bow?0:pick(0,2,2,0,-2,-2)
   oy=-.9*c;ox=-s*.8;oa=s*2
  }
  if(float)dy-=4
  const body=new Img(320,272),fx=new Img(320,272),world=new Img(320,272)
  const X=x=>136+R((x-axis)*k),Y=y=>192+R((y-68)*k)
  // Inverse sample each independently articulated part on the target pixel grid.
  function put(p,mx,my,deg=0,px=axis,py=leg){
   const layer=layers[p], x0=136-R(axis*k)+R(mx*k),y0=192-R(68*k)+R(my*k)
   if(!deg){body.paste(layer,x0,y0);return}
   let b=deg*PI/180,cos=C(b),sin=S(b),cx=px*k-.5,cy=py*k-.5
   for(let y=-18;y<art.h+19;y++)for(let x=-17;x<art.w+28;x++){
    const color=layer.get(R(cx+(x-cx)*cos+(y-cy)*sin),R(cy+(y-cy)*cos-(x-cx)*sin))
    if(color)body.dot(x+x0,y+y0,color)
   }
  }
  function limb(x,y,u,v,r,color){
   body.line(X(x),Y(y),X(u),Y(v),ink,r*k)
   body.line(X(x),Y(y),X(u),Y(v),color,M(1,r*k-1))
  }
  world.disk(136,192,R(k*(mech||tent?24:18)),M(2,R(k*3.6)),hex(0x20162c,75))
  world.disk(136,192,R(k*13),M(1,R(k*2)),hex(0x20162c,45))
  let sway=attack?-dx*.45:walk?-1.5+s*1.7:s
  put('back',dx+sway,dy,sway*2,axis-17,jaw+4)
  for(let side of [-1,1]){
   let foot=side<0?'l':'r',shift=walk?stride*side:attack?dx*(side>0?.58:-.22):0
   let lift=side<0?leftLift:rightLift
   if(float||tent)put(foot,dx+(tent?s*side*1.2:0),dy+side*s,side*(walk?6:3)*s,axis+side*7,leg)
   else{
    if(walk||attack)limb(axis+dx+side*7,leg+dy-3,axis+shift+side*8,leg+3-lift,3.4,hex(mech?0x474055:0x342039))
    put(foot,shift,-lift,walk?side*s*(mech?4:12):0,axis+side*9,leg+4)
   }
  }
  put('body',dx,dy)
  put('coat',dx,dy*.7)
  if(mech){
   for(let j=0;j<2;j++){
    const phase=((f+3*j)%6)/6
    fx.disk(X(25+dx-6*phase),Y(26+dy-11*phase),k*(1+phase*2),k*(1+phase*2),hex(0xffeecd,R(150*(1-phase))))
   }
  }
  put('head',dx+headX,dy+headY)
  if(off){
   if(walk||attack)limb(axis+dx-8,jaw+dy+6,axis+dx+ox-11,gy+dy+oy,3.2,hex(0x503146))
   put('off',dx+ox,dy+oy,oa,axis-12,gy)
  }
  let handX=gx+dx+hx,handY=gy+dy+hy
  if(walk||attack||A(hy)>0.5){
   const sleeve=art.get(R((gx-5)*k),R(gy*k))||hex(0x3b273d)
   limb(gx+dx-5,gy+dy,handX,handY,mech?4:2.7,sleeve)
   if(attack&&hx>3){
    let mid=(gx+dx-5+handX)*.5
    let elbow=gy+dy+hy*.5
    body.line(X(mid),Y(elbow-2),X(handX-2),Y(handY-2),hex(mech?0xd79733:0xb27b51))
    body.line(X(mid),Y(elbow-2),X(mid+1),Y(elbow+2),hex(mech?0xffdd79:0x794838),mech?1:0)
   }
  }
  if(bow){
   const bx=tx+dx+hx,by=ty+dy+hy,ex=bx-pull
   let string=hex(0xffebbf)
   body.line(X(bx),Y(by),X(ex),Y(handY),string)
   body.line(X(ex),Y(handY),X(bx),Y(65+dy+hy),string)
   if(attack&&a<2){
    const tip=bx+31-pull
    body.line(X(ex-1),Y(handY),X(tip),Y(handY),hex(0xffd97a),1)
    body.line(X(ex),Y(handY-1),X(tip),Y(handY-1),white)
    for(let j=0;j<4;j++)body.line(X(tip+j),Y(handY-3+j),X(tip+j),Y(handY+3-j),white)
    limb(axis+dx-6,gy+dy,ex,handY,3,hex(0x336438))
    body.disk(X(ex),Y(handY),R(3*k),R(3*k),hex(0xffbc83))
   }
  }
  put('hand',dx+hx,dy+hy,angle,gx,gy)
  const rad=angle*PI/180
  let endX=handX+(tx-gx)*C(rad)-(ty-gy)*S(rad),endY=handY+(tx-gx)*S(rad)+(ty-gy)*C(rad)
  function star(x,y,r,alpha=255){
   let u=X(x),v=Y(y),b=M(1,R(r*k)),col=hex(hue,alpha)
   fx.line(u-b,v,u+b,v,col);fx.line(u,v-b,u,v+b,col)
   fx.disk(u,v,F(.45*b),F(.45*b),white)
  }
  if(attack&&a<5){
   if(bow&&a<2){
    star(handX-pull-3,handY,2)
   }else if(caster||card||hook||bow||mech){
    if(bow){endX=handX+3;endY=handY}
    let r=pick(4,7,11,8,4)
    if(a<3)star(endX,endY,r)
    for(let j=0;j<7;j++){
     let q=j*PI*2/7+.45*a,d=pick(11,7,8,13,17)
     let x=endX+C(q)*d+(a>1?d*.6:0),y=endY+S(q)*d*.75
     if(a===2||a===3)fx.line(X(x),Y(y),X(x-4*C(q)),Y(y-3*S(q)),glint)
     if(a!==4||j%2)star(x,y,a===4?0:1+j%2)
    }
   }else if(a>=1&&a<=3){
    let reach=Math.hypot(tx-gx,ty-gy)+3
    let finish=Math.atan2(endY-handY,endX-handX)
    for(let j=0;j<53;j++){
     let p=j/52,b=finish-(1-p)*(a===2?1.9:1.07),r=reach-4*(1-p)
     let x=X(handX+r*C(b)),y=Y(handY+r*S(b))
     let size=k*S(PI*p)*(a===2?3:1.5)
     fx.disk(x,y,size,size,hex(hue,155))
    }
    for(let j=0;j<54;j++){
     const p=j/53,b=finish-(1-p)*(a===2?1.9:1.07),r=reach-4*(1-p)+1
     fx.dot(X(handX+r*C(b)),Y(handY+r*S(b)),white)
    }
    star(endX,endY,a===2?4:1)
   }
  }else if(!attack&&(caster||t===3)&&a===2)star(endX-1,endY-1,2)
  let sprite=body.outline()
  world.paste(sprite,0,0).paste(fx,0,0)
  frames.push({world,icon:sprite.paste(fx,0,0)})
 }
 return frames
}
