// Shared by the three styles: one battle, one clock, one pixel raster. Units are on a 360 x 640 grid (1 = 3 px at 1080 x 1920).
const W=360,H=640,TAU=Math.PI*2;
const clamp=(v,a,b)=>v<a?a:v>b?b:v, lerp=(a,b,k)=>a+(b-a)*k;
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}

/* ---------- battle ---------- */
const HEROES=[
 ['rowan',88,352,520,17,1.0,1],['brunn',180,362,460,22,1.15,1],['nyx',272,352,400,19,.75,1],
 ['fern',104,436,300,17,.85,0],['mira',180,452,300,8,1.3,0],['pip',256,436,280,21,1.25,0],['turret',322,418,220,9,.7,0]];
const FOES={ // hp, atk, interval, speed, radius
 grunt:[190,7,1.1,62],spear:[300,8,1.4,56],archer:[170,7,1.7,56],flyer:[150,6,1.0,72],elite:[620,20,1.9,48],boss:[1150,30,2.3,42]};
const WAVES=[
 [.2,'grunt',90],[.5,'grunt',180],[.8,'grunt',270],[1.3,'archer',130],
 [2.2,'spear',60],[2.6,'spear',310],[3,'flyer',210],[3.4,'archer',240],[4.5,'grunt',120],[5,'grunt',240],
 [11,'elite',180],[11.4,'grunt',70],[11.6,'grunt',290],[12,'spear',120],[12.2,'spear',250],[12.6,'archer',110],[12.8,'archer',250],[13.2,'flyer',300],[13.6,'flyer',50],
 [23,'boss',180],[23.6,'flyer',80],[23.9,'flyer',290],[24.2,'spear',60],[24.5,'spear',300],[25,'grunt',110],[25.3,'grunt',250],[25.8,'archer',70]];
class Battle{
 constructor(){this.reset()}
 reset(){this.t=0;this.r=rng(7);this.units=[];this.shots=[];this.fx=[];this.nums=[];this.wi=0;this.skillT=3.2;this.skillI=0;this.over=0;this.kills=0;this.uid=0;this.shake=0;
  for(const h of HEROES)this.units.push({id:++this.uid,kind:h[0],hero:true,x:h[1],y:h[2],hx:h[1],hy:h[2],hp:h[3],max:h[3],dmg:h[4],iv:h[5],melee:!!h[6],cd:this.r()*.6,atk:-1,hit:0,face:1,walk:0,mov:false,cast:0,dead:0,seed:this.r()*9})}
 foes(){return this.units.filter(u=>!u.hero&&!u.dead)}
 heroes(){return this.units.filter(u=>u.hero)}
 spawn(k,x){const f=FOES[k];this.units.push({id:++this.uid,kind:k,hero:false,x,y:k=='boss'?30:44,hp:f[0],max:f[0],dmg:f[1],iv:f[2],sp:f[3],cd:.3,atk:-1,hit:0,face:-1,walk:0,mov:true,cast:0,dead:0,seed:this.r()*9,born:this.t})}
 slot(u){ // every foe owns one place, so bodies never pile up
  const big=u.kind=='elite'||u.kind=='boss';
  if(u.kind=='archer'){const xs=[56,304,118,242,180];const used=this.foes().filter(f=>f!=u&&f.sx&&f.kind=='archer').map(f=>f.sx);xs.sort((a,b)=>Math.abs(a-u.x)-Math.abs(b-u.x));u.sx=xs.find(x=>!used.includes(x))||u.x;u.sy=172;return}
  const F=this.heroes().slice(0,3),used=new Set(this.foes().filter(f=>f!=u&&f.key).map(f=>f.key));let best=null,bd=1e9;
  if(big){const i=u.kind=='boss'?1:0,h=F[i];u.key=i+'c';u.sx=h.hx;u.sy=h.hy-(i?70:58);u.tg=h;for(const f of this.foes())if(f!=u&&f.key==u.key){f.key=f.tg=null;f.sx=0}return}
  F.forEach((h,i)=>[['a',-31,-16],['b',31,-16],['c',0,-50]].forEach(s=>{const key=i+s[0];if(used.has(key))return;if(i==1&&s[0]!='c')return;
   const x=h.hx+s[1],y=h.hy+s[2],d=Math.hypot(x-u.x,y-u.y)+(s[0]=='c'?70:0);if(d<bd){bd=d;best={key,x,y,h}}}));
  if(best){u.key=best.key;u.sx=best.x;u.sy=best.y;u.tg=best.h}else{const q=this.foes().filter(f=>f!=u&&f.wait).map(f=>f.sx);u.wait=1;u.key=null;u.sx=[226,300,150,48].find(x=>!q.includes(x))||u.x;u.sy=226;u.tg=null;return}u.wait=0}
 hurt(u,d,big){if(u.dead)return;u.hp-=d;u.hit=.12;
  if(big){const n=this.nums.find(n=>n.u==u&&n.t<.25);if(n)n.v+=d;else this.nums.push({u,x:u.x,y:u.y-(u.kind=='boss'?92:u.kind=='elite'?64:36),v:d,t:0})}
  if(u.hp<=0){if(u.hero){u.hp=1;return}u.dead=.001;this.kills++;this.fx.push({k:'die',x:u.x,y:u.y,t:0,d:.45,big:u.kind=='boss'||u.kind=='elite'})}}
 near(h,rng){let b=null,bd=rng;for(const f of this.foes()){if(f.y<78)continue;const d=Math.hypot(f.x-h.x,f.y-h.y);if(d<bd){bd=d;b=f}}return b}
 skill(){const f=this.foes().filter(f=>f.y>110);if(!f.length)return false;const H=Object.fromEntries(this.heroes().map(h=>[h.kind,h]));const k=['pip','brunn','fern','mira'][this.skillI%4];const c=H[k];
  if(k=='brunn'&&!f.some(e=>Math.hypot(e.x-c.x,e.y-c.y)<70)){this.skillI++;return false}
  this.skillI++;c.cast=.9;
  if(k=='pip'){let b=f[0],n=-1;for(const e of f){const m=f.filter(o=>Math.hypot(o.x-e.x,o.y-e.y)<56).length;if(m>n){n=m;b=e}}
   this.fx.push({k:'aim',x:b.x,y:b.y,t:0,d:.55,r:50,end:()=>{this.fx.push({k:'blast',x:b.x,y:b.y,t:0,d:.55,r:50});this.shake=.18;for(const e of this.foes())if(Math.hypot(e.x-b.x,e.y-b.y)<56)this.hurt(e,95,1)}})}
  if(k=='brunn'){this.fx.push({k:'spin',u:c,x:c.x,y:c.y,t:0,d:.5,r:54});c.atk=0;for(const e of this.foes())if(Math.hypot(e.x-c.x,e.y-c.y)<74)this.hurt(e,70,1)}
  if(k=='fern')f.slice().sort((a,b)=>a.y-b.y).slice(0,3).forEach((e,i)=>this.shots.push({k:'power',x:c.x,y:c.y-16,tg:e,sp:430,dmg:80,big:1,wait:i*.1,hero:true}));
  if(k=='mira'){for(const h of this.heroes()){h.hp=Math.min(h.max,h.hp+130);this.fx.push({k:'heal',x:h.x,y:h.y,u:h,t:0,d:.8})}}
  return true}
 step(dt){this.t+=dt;this.shake=Math.max(0,this.shake-dt);
  while(this.wi<WAVES.length&&WAVES[this.wi][0]<=this.t){const w=WAVES[this.wi++];this.spawn(w[1],w[2])}
  if((this.skillT-=dt)<=0)this.skillT=this.skill()?3.1:.3;
  for(const u of this.units){u.hit=Math.max(0,u.hit-dt);u.cast=Math.max(0,u.cast-dt);
   if(u.dead){u.dead+=dt;continue}
   let tg=null;
   if(u.hero){
    if(u.kind=='mira'){tg=this.near(u,210)}else tg=this.near(u,u.melee?92:300);
    let gx=u.hx,gy=u.hy;if(u.melee&&tg){const d=Math.hypot(tg.x-u.hx,tg.y-u.hy)||1,m=Math.min(8,d);gx+=(tg.x-u.hx)/d*m;gy+=(tg.y-u.hy)/d*m}
    this.go(u,gx,gy,40,dt)
   }else{
    if(!u.sx||(!u.tg&&u.kind!='archer'))this.slot(u);
    const there=this.go(u,u.sx,u.sy,u.sp,dt);
    if(there)tg=u.kind=='archer'?this.heroes()[u.id%3]:u.tg}
   if(tg&&Math.abs(tg.x-u.x)>3)u.face=tg.x>u.x?1:-1;
   u.cd-=dt;
   if(u.atk>=0){const p=u.atk;u.atk+=dt/(u.kind=='boss'?.7:.42);
    if(p<.45&&u.atk>=.45&&u.tgA&&!(u.tgA.dead)){const e=u.tgA;
     if(u.hero&&u.melee||!u.hero&&u.kind!='archer'){this.hurt(e,u.dmg);this.fx.push({k:'hit',x:(u.x+e.x)/2,y:(u.y+e.y)/2-13,t:0,d:.16,hero:u.hero,big:u.kind=='boss'})
      if(u.kind=='boss')this.shake=.12}
     else this.shots.push({k:u.kind,x:u.x+u.face*8,y:u.y-16,tg:e,sp:u.hero?330:210,dmg:u.dmg,hero:u.hero,wait:0})}
    if(u.atk>=1)u.atk=-1}
   else if(tg&&u.cd<=0){u.atk=0;u.tgA=tg;u.cd=u.iv}}
  for(const s of this.shots){if((s.wait-=dt)>0)continue;const tx=s.tg.x,ty=s.tg.y-12,d=Math.hypot(tx-s.x,ty-s.y),m=s.sp*dt;s.a=Math.atan2(ty-s.y,tx-s.x);
   if(d<=m+4){s.done=1;this.hurt(s.tg,s.dmg,s.big);this.fx.push({k:'hit',x:tx,y:ty,t:0,d:.16,hero:s.hero,big:s.big})}else{s.x+=(tx-s.x)/d*m;s.y+=(ty-s.y)/d*m}
   if(s.tg.dead)s.done=1}
  this.shots=this.shots.filter(s=>!s.done);
  for(const f of this.fx.slice()){f.t+=dt;if(f.t>=f.d&&f.end){f.end();f.end=null}}
  this.fx=this.fx.filter(f=>f.t<f.d);for(const n of this.nums)n.t+=dt;this.nums=this.nums.filter(n=>n.t<.8);
  this.units=this.units.filter(u=>u.dead<.4);
  if(this.wi>=WAVES.length&&!this.foes().length&&(this.over+=dt)>2)this.reset()}
 go(u,x,y,sp,dt){const d=Math.hypot(x-u.x,y-u.y);u.mov=d>1.5;if(!u.mov)return true;const m=Math.min(d,sp*dt);u.x+=(x-u.x)/d*m;u.y+=(y-u.y)/d*m;u.walk+=dt*11;return d<3}
 left(){return this.foes().length+WAVES.length-this.wi}
}

/* ---------- pixel raster: hard edges only, colours never blend ---------- */
const CC={};
function col(c){if(typeof c=='number')return c;if(CC[c]!=null)return CC[c];const n=parseInt(c.slice(1,7),16),a=c.length>7?parseInt(c.slice(7),16):255;return CC[c]=((a<<24)|((n&255)<<16)|(n&0xff00)|(n>>16))>>>0}
class Pix{
 constructor(w,h,ox,oy){this.w=w;this.h=h;this.ox=ox||0;this.oy=oy||0;this.id=new ImageData(w,h);this.d=new Uint32Array(this.id.data.buffer);this.c=document.createElement('canvas');this.c.width=w;this.c.height=h;this.g=this.c.getContext('2d')}
 clear(){this.d.fill(0)}
 set(X,Y,c,on){if(X<0||Y<0||X>=this.w||Y>=this.h)return;const i=Y*this.w+X;if(on!=null&&this.d[i]!==on)return;this.d[i]=c}
 px(x,y,c){this.set(Math.round(x+this.ox),Math.round(y+this.oy),col(c))}
 rect(x,y,w,h,c,on){c=col(c);on=on?col(on):null;x=Math.round(x+this.ox);y=Math.round(y+this.oy);for(let j=0;j<h;j++)for(let i=0;i<w;i++)this.set(x+i,y+j,c,on)}
 ell(x,y,rx,ry,c,on){c=col(c);on=on?col(on):null;x+=this.ox;y+=this.oy;for(let Y=Math.floor(y-ry);Y<=y+ry;Y++)for(let X=Math.floor(x-rx);X<=x+rx;X++){const a=(X-x)/(rx+.2),b=(Y-y)/(ry+.2);if(a*a+b*b<=1)this.set(X,Y,c,on)}}
 poly(p,c,on){c=col(c);on=on?col(on):null;let y0=1e9,y1=-1e9;const q=p.map(v=>{const y=v[1]+this.oy;y0=Math.min(y0,y);y1=Math.max(y1,y);return[v[0]+this.ox,y]});
  for(let Y=Math.floor(y0);Y<=Math.ceil(y1);Y++){const yy=clamp(Y,y0+.01,y1-.01),xs=[];if(Math.abs(yy-Y)>.6)continue;for(let i=0;i<q.length;i++){const a=q[i],b=q[(i+1)%q.length];if((a[1]<=yy)!=(b[1]<=yy))xs.push(a[0]+(yy-a[1])/(b[1]-a[1])*(b[0]-a[0]))}
   xs.sort((a,b)=>a-b);for(let i=0;i+1<xs.length;i+=2)for(let X=Math.round(xs[i]);X<=Math.round(xs[i+1]);X++)this.set(X,Y,c,on)}}
 line(x0,y0,x1,y1,w,c,on){if(w<=1.2){const n=Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(y1-y0)))||1;c=col(c);on=on?col(on):null;for(let i=0;i<=n;i++)this.set(Math.round(lerp(x0,x1,i/n)+this.ox),Math.round(lerp(y0,y1,i/n)+this.oy),c,on);return}
  const d=Math.hypot(x1-x0,y1-y0)||1,nx=-(y1-y0)/d*(w-1)/2,ny=(x1-x0)/d*(w-1)/2;this.poly([[x0+nx,y0+ny],[x1+nx,y1+ny],[x1-nx,y1-ny],[x0-nx,y0-ny]],c,on)}
 outline(c){c=col(c);const s=this.d.slice(),w=this.w;for(let y=0;y<this.h;y++)for(let x=0;x<w;x++){const i=y*w+x;if(s[i])continue;if(x&&s[i-1]||x<w-1&&s[i+1]||y&&s[i-w]||y<this.h-1&&s[i+w])this.d[i]=c}}
 selout(k){const s=this.d.slice(),w=this.w,h=this.h,mix=c=>{const r=c&255,g=c>>8&255,b=c>>16&255;return((255<<24)|((b*k+34*(1-k)*.6)<<16)|((g*k+16*(1-k)*.6)<<8)|(r*k+30*(1-k)*.6))>>>0};for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;if(s[i])continue;const c=(y<h-1&&s[i+w])||(x<w-1&&s[i+1])||(x&&s[i-1])||(y&&s[i-w]);if(c)this.d[i]=mix(c)}}
 rim(a,b){const s=this.d.slice(),w=this.w,h=this.h,f=(c,k)=>{const m=v=>k>0?v+(255-v)*k:v*(1+k);return((255<<24)|(m(c>>16&255)<<16)|(m(c>>8&255)<<8)|m(c&255))>>>0};for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){const i=y*w+x;if(!s[i])continue;if(!s[i-w]||!s[i-1]&&!s[i-w-1])this.d[i]=f(s[i],a);else if(!s[i+1]||!s[i+w])this.d[i]=f(s[i],-b)}}
 flash(c){c=col(c);for(let i=0;i<this.d.length;i++)if(this.d[i])this.d[i]=c}
 dissolve(k){for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++)if((((x*7+y*13)^(x*y))&15)/16<k)this.d[y*this.w+x]=0}
 blit(g,x,y,flip){this.g.putImageData(this.id,0,0);x=Math.round(x);y=Math.round(y);if(flip){g.save();g.translate(x+1,0);g.scale(-1,1);g.drawImage(this.c,-this.ox,y-this.oy);g.restore()}else g.drawImage(this.c,x-this.ox,y-this.oy)}
}
const P_S=new Pix(80,72,40,56),P_L=new Pix(170,140,85,122);
/// swing(k): 0 = rest, -1 = wound up, 1 = struck
const swing=k=>k<0?0:k<.35?-Math.sin(k/.35*Math.PI/2):k<.5?lerp(-1,1,(k-.35)/.15):lerp(1,0,(k-.5)/.5);
const bobOf=(u,t)=>u.mov?Math.abs(Math.sin(u.walk))*1.6:(Math.sin(t*3.2+u.seed)>.2?1:0);
function pixUnits(g,B,t,draw,outline){
 for(const u of B.units.slice().sort((a,b)=>a.y-b.y)){const P=u.kind=='boss'||u.kind=='elite'?P_L:P_S;P.clear();draw(P,u,t);outline(P,u);if(u.hit>.06&&!u.hero)P.flash('#fff6e0');if(u.dead)P.dissolve(u.dead/.4);P.blit(g,u.x,u.y,u.face<0)}}
