import {Img,hex,ink,bounds,R,F,M,N,S,C,A,PI,ceil} from '../pixel.mjs'
import {rigs} from './rigs.mjs'
import {sample} from './sample.mjs'
import {bindConnected,checkJoints} from './connected.mjs'

const colors=[0,0xff7c37,0x63f7d2,0xffc653,0xff8031,0x88ebff,0xff5867,0x73caff]
const accent={geode:0xcc68ff,shroom:0xffd54c,hexer:0xbfff41,scorpion:0xff3c56,cactling:0xff4948,tyrant:0x29ffe7,mummy:0xb2ff34,raven:0xd481ff,moonfang:0xe6b4ff,blaster:0xffc246,sapper:0xff9e25,powder:0xff9b30,duelist:0xffdc87}
const white=hex(0xfff9ce)
const rad=PI/180
export const X0=170,Y0=207
function polygon(x,y,p){
 let hit=false
 for(let i=0,j=p.length-2;i<p.length;j=i,i+=2)
  if((p[i+1]>y)!=(p[j+1]>y)&&x<p[i]+(p[j]-p[i])*(y-p[i+1])/(p[j+1]-p[i+1]))hit=!hit
 return hit
}
function joint(layer,x,y){
 let [l,t,w,h]=bounds([layer])
 if(!w||!Number.isFinite(l))return ()=>{}
 let s=layer.crop(l,t,w,h),cx=x-l-.5,cy=y-t-.5
 return (dst,mx,my,angle=0)=>{
  const ox=R(l+mx),oy=R(t+my)
  if(!angle){dst.paste(s,ox,oy);return}
  const c=C(angle*rad),d=S(angle*rad),xx=[],yy=[]
  for(const i of [0,w])for(const j of [0,h]){
   xx.push(cx+c*(i-cx)-d*(j-cy));yy.push(cy+d*(i-cx)+c*(j-cy))
  }
  for(let v=F(N(...yy))-2;v<=ceil(M(...yy))+2;v++)for(let u=F(N(...xx))-2;u<=ceil(M(...xx))+2;u++){
   const col=s.get(R(cx+c*(u-cx)+d*(v-cy)),R(cy+c*(v-cy)-d*(u-cx)))
   if(col)dst.dot(ox+u,oy+v,col)
  }
 }
}
export function animate(row){
 const id=row.id.split('_').pop()
 const {mode,move,core,tool,extra,glow}=rigs[id]
 const [axis,neck,hip,cx,cy,rx,ry]=core,[hx,hy,tx,ty,...hand]=tool,[ax,ay,...off]=extra
 const flying=move==='fly',floating=move==='float',heavy=move==='heavy',air=flying||floating
 const beast=move==='quad',slide=move==='slide',hop=move==='hop',multi=beast||move==='scuttle'
 const twoHands=id==='boar'
 const hover=air?(id==='bat'?7:10):0
 const source=sample(row,row.height-hover-2),{w,h}=source,k=h/64
 const connected=bindConnected(id,source,polygon,joint)
 const color=accent[id]||colors[row.camp],light=hex(color)
 const masks={},parts={}
 const pivots={head:[axis,neck],body:[axis,mode==='spin'?54:hip],hand:[hx,hy],extra:[ax,ay],l:[axis-14,hip],r:[axis+14,hip],l2:[axis-20,hip],r2:[axis+21,hip]}
 for(const p in pivots)masks[p]=new Img(w,h)
 // Shadows under hats are opaque ink even if the source mask shares the backdrop.
 if(rx)for(let v=0;v<h;v++)for(let u=0;u<w;u++)
  if(!source.get(u,v)&&(((u+.5)*100/w-cx)/rx)**2+(((v+.5)*100/h-cy)/ry)**2<1)source.dot(u,v,hex(0x100d19))
 const legs=!(air||slide)
 if(!connected)source.each((u,v,col)=>{
  const x=(u+.5)/w*100,y=(v+.5)/h*100
  let p=polygon(x,y,hand)?'hand':polygon(x,y,off)?'extra':'body'
  if(twoHands&&p==='hand'&&x<60) return
  if(twoHands&&x<40&&x>32&&y>72&&y<89&&A(y-(101-x*.71))<5) {
   masks.body.dot(u,v,hex(0x64292a));return
  }
  if(p==='body'){
   if(legs&&y>=hip&&A(x-axis)<(multi?48:mode==='spin'?45:29)){
    p=x<axis?'l':'r'
    if(multi&&((x>axis-18&&x<axis)||(x>axis+19)))p+='2'
    if(y<hip+4)masks.body.dot(u,v,col)
   }else if(y<neck&&!['spin','bite','flame','ram'].includes(mode)&&!multi&&id!=='geode'&&id!=='stump'){
    p='head'
    if(y>neck-4&&A(x-axis)<15)masks.body.dot(u,v,col)
   }
  }
  masks[p].dot(u,v,col)
 })
 if(!connected)for(const [p,[a,b]] of Object.entries(pivots))parts[p]=joint(masks[p],w*a/100,h*b/100)
 const left=R(X0-w*axis/100),top=Y0-h-hover
 const X=a=>left+w*a/100,Y=b=>top+h*b/100
 const frames=[]
 for(let f=0;f<18;f++){
  const phase=f%6,p=phase*PI/3,c=C(p),s=S(p),at=f>=12,walk=f>=6&&!at,pick=(...a)=>a[phase]
  const strike=at&&(phase===2||phase===3),canvas=()=>new Img(370,270)
  const body=canvas(),fx=canvas(),world=canvas()
  const pose=(part,x,y,a=0)=>parts[part](body,left+x*k,top+y*k,a)
  const idle=pick(0,-1,-1.8,-.4,.7,.35)
  let dx=0,dy=idle,lean=0,nod=0,headX=0,armX=.8*s,armY=1.25*c,angle=3*s,bx=-s,by=-c,ba=-3*s
  if(walk){
   dy=-(heavy?2:3)*A(s);lean=3+1.3*c;headX=1;nod=c*.9
   armX=2*c;armY=-s*2;angle=7*s;bx=-2*c;by=s*2;ba=-6*s
  }
  if(air){dy=(walk?3.7:2.2)*s;lean=walk?4:0;headX=0}
  if(!walk&&!at&&['briar','tadling','scarab','sprout','wisp'].includes(id)){
   lean=pick(-1.5,-2.2,-1,.8,2,1.5)
   dx=pick(-.7,-.8,0,.7,.8,0)/k
   dy=pick(0,-1,-1,-1,0,0)/k+(air?-s:0)
  }
  if(slide){dy=(walk?2.2:1.4)*s;dx=(walk?1.5:.5)*c;ba=(walk?9:4)*s}
  if(hop&&walk){dy=-9*M(0,S(p/2));lean=-8*c}
  if(at){
   dx=pick(-3,1,7,6,3,1);dy=pick(2,-2,-1,2,1,0)
   lean=pick(-4,-1,5,6,2,0);nod=pick(1,0,-1,1,0,0);headX=dx*.3
   bx=-dx*.45;by=pick(1,-2,1,2,1,0);ba=pick(5,-3,-7,-4,1,0)
   armX=pick(-2,3,9,8,4,0);armY=pick(-3,-8,-3,2,1,0);angle=pick(-46,-14,53,78,33,0)
   switch(mode){
    case 'sweep':case 'smash':
     angle*=mode==='smash'?.77:.68;armY-=phase===1?2:0;break
    case 'thrust':case 'drill':case 'punch':
     angle=pick(-8,1,1,2,1,0)+(id==='jackal'||id==='sentry'?pick(-4,20,42,43,21,0):0)
     armY=pick(2,-1,-2,0,1,0);armX=pick(-3,4,13,11,4,0)
     break
    case 'dual':case 'claw':case 'slam':case 'fan':
     bx=pick(-1,-2,5,10,5,0);by=pick(-2,-6,-1,3,1,0);ba=pick(-9,-20,14,25,12,0)
     angle=pick(-19,-26,12,23,8,0)
     if(mode==='slam'){dy=pick(3,-6,3,4,2,0);dx*=.45;armY=pick(-4,-11,6,7,3,0);by=armY;bx=-armX*.55}
     break
    case 'throw':case 'toss':case 'shot':case 'bow':case 'spell':
     dx*=.46;armX=pick(-2,2,7,4,2,0);armY=pick(-2,-6,-3,-1,1,0)
     angle=mode==='bow'?0:pick(-12,-18,21,26,9,0)
     if(mode==='throw'||mode==='toss'){armY=pick(-4,-10,-7,-3,1,0);angle*=.6}
     break
    case 'ram':case 'flame':case 'bite':
     armX=pick(-1,1,4,5,2,0);armY=pick(1,-1,-2,1,0,0);angle=pick(-6,-11,4,9,3,0)
     ba=pick(12,5,-10,-12,-6,0)
     break
    case 'sting':
     ba=pick(-12,4,28,34,10,0);armY=pick(1,-2,1,0,1,0);angle=0;break
    case 'spin':lean=pick(-21,50,152,258,342,359);dy=pick(-1,-5,-4,-2,0,0);break
    case 'pulse':case 'blast':case 'dash':dy-=phase===1?4:0;break
   }
  }
  if(flying){
   const wing=(at?pick(-18,-38,32,44,-7,-20):-(walk?35:23)*C(p+.25))
   ba=-wing;by=0;bx=0
   if(id!=='dartfly'){angle=wing;armY=0;armX=0}
  }
  const shadow=R(N(w*.36,h*.46))
  world.disk(X0,Y0,shadow,M(2,R(h*.061)),hex(0x100c21,83))
  world.disk(X0,Y0,shadow*.68,M(1,R(h*.038)),hex(0x1c1329,47))
  const held=tool.length&&!flying
  let px=X(hx)+(dx+armX)*k,py=Y(hy)+(dy+armY)*k
  const ex0=X(tx)-X(hx),ey0=Y(ty)-Y(hy)
  let ex=px+ex0*C(angle*rad)-ey0*S(angle*rad),ey=py+ex0*S(angle*rad)+ey0*C(angle*rad)
  if(connected){
   const tip=connected({body,left,top,dx:dx*k,dy:dy*k,lean,phase,p,c,s,at,walk,pick})
   if(tip)[px,py,ex,ey]=tip
  }else drawParts()
  function drawParts(){
   const back=!!extra.length&&(flying||['slide','quad','hop'].includes(move)||['archer','boar','hexer','shroom','jackal','mummy','miner','blaster','scorpion','cutthroat','crossbow','looter','sapper','powder'].includes(id))
   if(back)pose('extra',dx+bx*.63,dy+by*.58,ba)
   if(flying)pose('hand',dx,dy,angle)
   // Underpaint surfaces hidden by equipment at rest.
   const plate=(u,v,r,q,col)=>body.disk(X(u)+dx*k,Y(v)+dy*k,w*r/100,h*q/100,hex(col))
   if(twoHands){
    plate(51,62,20,18,0x5e2b24)
    plate(53,69,13,8,0x412032)
   }
   if(id==='thrower'){
    plate(49,62,20,21,0x583326)
    plate(60,42,10,7,0x517882)
   }
   if(legs)for(let part of ['l','r','l2','r2']){
    const side=part[0]==='l'?-1:1,dir=part.length===2?-side:side
    let step=walk?dir*c*(heavy?3.7:multi?4:5):at?dx*(side<0?-.12:.76):0
    let lift=walk?-M(0,dir*s)*(heavy?3:4.5):0
    if(hop||mode==='spin'&&at){step=dx;lift=dy}
    if(at&&mode==='slam'&&phase===1)lift=-5
    if((walk||at)&&!part.endsWith('2')&&!hop&&mode!=='spin'){
     let x=X(axis+side*14),y=Y(hip)
     body.line(x+dx*k,y+(dy-2)*k,x+step*k,y+(lift+3)*k,hex(0x332035),M(1,3.4*k))
    }
    if(mode!=='spin'||!at||phase===5)pose(part,step,lift,walk?dir*s*9:0)
   }
   pose('body',dx,dy,lean)
   pose('head',dx+headX+S(lean*rad)*(hip-neck)*.5,dy+nod,lean*.55+(at?0:s*1.5))
   const arm=(x,y,offsetX,offsetY,side)=>{
    const a=X(x)+dx*k,b=Y(y)+dy*k
    const end=a+offsetX*k,ey=b+offsetY*k
    let col=source.get(F(w*(x-side*5)/100),F(h*y/100))||hex(0x583041)
    const thick=heavy||mode==='claw'||mode==='slam'?4:2.7
    const startX=a-side*k*(heavy?7:5)
    body.line(startX,b,end,ey,ink,thick*k)
    body.line(startX,b,end,ey,col,M(1,(thick-.9)*k))
    if(at&&A(offsetX)>6)body.line(end-side*3*k,ey-k*2,end-side*3*k,ey+k*2,hex(0xa66532))
   }
   if(extra.length&&!back){
    if(at)arm(ax,ay,bx,by,-1)
    pose('extra',dx+bx,dy+by,ba)
   }
   if(held){
    if(!beast&&(walk||at||A(armY)>.8))arm(hx,hy,armX,armY,1)
    if(twoHands){
     const dir=(angle-34)*rad
     const x=n=>px-C(dir)*n*k,y=n=>py-S(dir)*n*k
     const reach=22,grip=reach-7
     const skin=hex(0x89452d)
     const jointX=X(38)+dx*k,jointY=Y(70)+dy*k
     body.line(jointX,jointY,x(grip),y(grip),ink,k*5)
     body.line(jointX,jointY,x(grip),y(grip),skin,k*4)
     const bend=Math.atan2(y(grip)-jointY,x(grip)-jointX)
     const sleeve=(f,offset)=>[jointX+(x(grip)-jointX)*f-S(bend)*k*offset,jointY+(y(grip)-jointY)*f+C(bend)*k*offset]
     body.line(...sleeve(.07,2.5),...sleeve(.87,2.5),hex(0x582230),1.3*k)
     body.line(...sleeve(.04,-2.6),...sleeve(.75,-2.6),hex(0xce7750),k)
     body.line(...sleeve(.46,-3.9),...sleeve(.46,3.9),ink,k*1.65)
     body.line(...sleeve(.46,-3.8),...sleeve(.46,3.8),hex(0xb76123),k*1.15)
     body.line(...sleeve(.46,-3.8),...sleeve(.46,1),hex(0xffcf59),k*.9)
     body.line(x(reach),y(reach),px,py,ink,3.2*k)
     body.line(x(reach),y(reach),px,py,hex(0x6d3526),2.3*k)
     body.line(x(reach),y(reach)-k,px,py-k,hex(0xad6433),k*.55)
     body.disk(x(reach),y(reach),k*2.3,k*2.3,hex(0xffad27))
     body.disk(x(grip),y(grip),k*4.9,k*5,ink)
     body.disk(x(grip),y(grip),k*4.2,k*4.3,skin)
     body.line(x(grip)-2*k,y(grip)-2*k,x(grip)+k,y(grip)-3*k,hex(0xd68352),.8*k)
    }
    if((mode==='toss'||mode==='throw')&&at&&phase>=2&&phase<=4){
     body.disk(px,py,4*k,4*k,mode==='toss'?hex(0x5a8aa0):hex(0x925842))
     body.disk(px,py-1,2*k,2*k,mode==='toss'?hex(0x87b2cd):hex(0xe5ab77))
     ex=px+6*k;ey=py
    }else pose('hand',dx+armX,dy+armY,angle)
    if(mode==='bow'&&id==='archer'&&at&&phase<2){
     let draw=phase?17:10
     body.line(px-5*k,py-19*k,px-draw*k,py,white)
     body.line(px-5*k,py+14*k,px-draw*k,py,white)
     body.line(px-draw*k,py,px+7*k,py,hex(0xf6c780))
     body.disk(px-draw*k,py,3*k,3*k,hex(0x84b53e))
    }
   }
  }
  function spark(x,y,size){
   let r=M(1,R(k*size))
   fx.line(x-r,y,x+r,y,light);fx.line(x,y-r,x,y+r,light)
   fx.disk(x,y,F(.36*r),F(.36*r),white)
  }
  function arc(x,y,r,a,b,thickness){
   if(connected){
    // Trace contiguous pixel lines even on long hammer and sword arcs.
    const n=ceil(r*A(b-a)*1.5)
    let u=x+(r-4*k)*C(a),v=y+(r-4*k)*S(a)
    for(let j=1;j<=n;j++){
     const f=j/n,d=a+(b-a)*f,rr=r-(1-f)*4*k
     const xx=x+rr*C(d),yy=y+rr*S(d)
     fx.line(u,v,xx,yy,hex(color,208),M(1,thickness*S(f*PI)*k))
     u=xx;v=yy
    }
    for(let j=0;j<=n;j++){
     const f=j/n,d=a+(b-a)*f,rr=r-(1-f)*4*k
     fx.dot(x+rr*C(d),y+rr*S(d),white)
    }
    return
   }
   for(let j=0;j<=52;j++){
    let f=j/52,d=a+(b-a)*f,rr=r-(1-f)*4*k
    fx.disk(x+rr*C(d),y+rr*S(d),thickness*S(f*PI)*k,thickness*S(f*PI)*k,hex(color,188))
   }
   for(let j=0;j<48;j++){
    let f=j/47,d=a+(b-a)*f,rr=r-(1-f)*4*k
    fx.dot(x+rr*C(d),y+rr*S(d),white)
   }
  }
  if(glow.length&&!at&&phase>=1&&phase<=3){
   const [u,v]=glow
   const tip=mode==='spell'||mode==='throw'
   spark(tip?ex:X(u)+dx*k,tip?ey:Y(v)+dy*k,phase===2?2.6:1)
  }
  if(at&&phase<5){
   const slash=['chop','sweep','smash','dual','claw'].includes(mode)
   if(slash&&phase>0&&phase<4){
    const end=Math.atan2(ey-py,ex-px),r=Math.hypot(ex-px,ey-py)+3*k
    const count=mode==='claw'?3:1
    for(let j=0;j<count;j++)arc(px,py+j*4*k,r,end-(phase===2?1.85:1),end+.09,count>1?1:phase===2?3:1.4)
    spark(ex,ey,strike?3:1)
   }else if(mode==='spell'||mode==='shot'||mode==='pulse'||mode==='fan'){
    if(!held){ex=X(89)+dx*k;ey=Y(53)+dy*k}
    const size=pick(3,6,8,4,2)
    spark(ex,ey,size)
    for(let j=0;j<6;j++){
     let a=j*PI/3+phase*.7,r=k*pick(7,5,10,14,16)
     fx.disk(ex+C(a)*r,ey+S(a)*r,M(1,k),M(1,k),j%2?light:white)
    }
   }else if(strike){
    let x=held?ex:X(99)+dx*k,y=held?ey:Y(66)+dy*k
    if(mode==='sting'){x=X(ax)+dx*k+w*.6;y=Y(ay)+dy*k}
    if(mode==='slam'){x=X0;y=Y0-2}
   if(mode==='spin')arc(X0+dx*k,Y(54)+dy*k,h*.47,-2,1,2)
    if(mode==='flame')for(let i=0;i<12;i++)fx.disk(x+i*k,y+S(i)*k,(8-i*.5)*k,(7-i*.45)*k,i<5?hex(0xffe353):hex(0xff6828))
    if(mode==='bite')for(let sign of [-1,1])fx.line(x-5*k,y+sign*8*k,x+3*k,y+sign*k,white,1)
    if(mode==='drill'||mode==='thrust'||mode==='dash'||mode==='ram')
     for(let j of [-1,1])fx.line(x-k*13,y+j*4*k,x+4*k,y+j*2*k,light)
    spark(x,y,phase===2?4:2)
   }
  }
  const icon=body.outline()
  if(connected)checkJoints(icon,id,f)
  icon.paste(fx,0,0)
  world.paste(icon,0,0)
  frames.push({world,icon})
 }
 return frames
}
