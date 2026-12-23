// B. Three values: light heroes, a mid field, black monsters. Only the monsters glow red.
const Bk=(()=>{
const O='#2b3550',CR='#fbf3e2',CS='#d9cdbd',INK='#12101c',IN2='#262138',E1='#ff4b33',E2='#ffd36b';
let bg;
function field(){if(bg)return bg;const P=new Pix(W,H),r=rng(11);P.rect(0,0,W,H,'#6d8f96');
 for(let i=0;i<10;i++)P.ell(r()*W,80+r()*430,34+r()*46,10+r()*14,'#668891');
 P.poly([[166,0],[198,0],[222,180],[206,330],[216,560],[144,560],[154,330],[138,180]],'#789a9f');
 for(let i=0;i<34;i++){const x=20+r()*320,y=70+r()*440;P.rect(x,y,5,1,'#5f818b');P.rect(x+1,y-1,3,1,'#5f818b')}
 for(let s=0;s<2;s++)for(let i=0;i<10;i++){const y=66+i*50+r()*16,x=s?W-2-r()*8:2+r()*8,h=46+r()*30,d=s?-1:1;P.line(x,y+26,x,y-h*.4,6,'#466674');P.line(x,y,x+d*14,y-14,3,'#466674');P.line(x,y+10,x+d*10,y+2,2,'#466674');P.ell(x,y+28,12,4,'#587a85')}
 P.rect(0,524,W,70,'#3d4f66');for(let i=0;i<10;i++){P.rect(i*40-10,512,24,18,'#4c6078');P.rect(i*40-10,512,24,2,'#7c93a3')}P.rect(0,530,W,2,'#5a7085');
 for(let j=0;j<4;j++)for(let i=0;i<9;i++)P.rect(i*44-(j%2)*22,542+j*13,18,1,'#4c6078');
 P.poly([[154,594],[154,544],[164,528],[196,528],[206,544],[206,594]],'#27334a');P.poly([[160,594],[160,546],[168,534],[192,534],[200,546],[200,594]],'#f3c566');P.rect(179,534,2,60,'#27334a');P.rect(160,556,40,2,'#27334a');
 P.g.putImageData(P.id,0,0);return bg=P.c}
const hand=(x,y,a,l)=>[x+Math.cos(a)*l,y+Math.sin(a)*l];
// a cream body, one accent colour, two dots for a face
function chib(P,u,t,ac,acD,o={}){const b=bobOf(u,t),mv=u.mov?Math.sin(u.walk)*2.6:0,y=-b;
 if(o.cape)P.poly([[-5,y-14],[3,y-14],[1,y-2],[-9-(u.mov?3:Math.sin(t*2+u.seed)),y-2]],ac);
 if(!o.robe){P.rect(-5-mv,-4,4,5,O);P.rect(1+mv,-4,4,5,O)}
 P.poly([[-5,y-14],[5,y-14],[o.robe?8:6,o.robe?0:y-3],[o.robe?-8:-6,o.robe?0:y-3]],o.dress||CR);P.poly([[-7,y-3],[-8,1],[-2,1],[-2,y-14],[-5,y-14]],CS,o.dress||CR);
 P.ell(1,y-20,8,7.4,CR);P.ell(-4,y-18,4,6,CS,CR);P.rect(2,y-21,2,4,O);P.rect(6,y-21,2,4,O);return y}
const HR={
 rowan(P,u,t){const y=chib(P,u,t,'#3f7de0','#2c5cb0',{cape:1}),k=swing(u.atk);P.poly([[-8,y-22],[-6,y-28],[1,y-30],[8,y-28],[9,y-23]],'#3f7de0');P.poly([[-8,y-22],[-6,y-28],[-2,y-29],[-3,y-23]],'#2c5cb0');P.rect(-8,y-23,18,2,'#ffd76a');P.poly([[0,y-30],[-4,y-37],[-9,y-34],[-4,y-30]],'#ffd76a');
  const h=hand(6,y-10,-.2+k,5),e=hand(h[0],h[1],-1+k*1.4,16);P.line(h[0],h[1],e[0],e[1],3.4,'#ffffff');P.line(h[0]-2,h[1]-2,h[0]+3,h[1]+2,2,'#ffd76a');P.ell(h[0],h[1],2,2,CR);P.ell(-4,y-8,6,7,'#3f7de0');P.ell(-4,y-8,4,5,CR);P.rect(-5,y-11,2,7,'#3f7de0');P.rect(-7,y-9,6,2,'#3f7de0')},
 brunn(P,u,t){const y=chib(P,u,t,'#ff8a3c','#c8602a',{}),k=u.cast>.4?Math.sin(t*30):swing(u.atk);P.poly([[-6,y-18],[9,y-18],[7,y-9],[1,y-5],[-4,y-10]],'#ff8a3c');P.poly([[-6,y-18],[-1,y-18],[-1,y-7],[-4,y-10]],'#c8602a','#ff8a3c');P.poly([[-8,y-23],[-6,y-29],[7,y-29],[9,y-23]],'#8a93a8');P.rect(-8,y-24,18,2,O);P.poly([[-7,y-26],[-13,y-32],[-10,y-25]],CR);P.poly([[8,y-26],[14,y-32],[11,y-25]],CR);
  const a=-1.1+k*1.4,h=hand(8,y-9,k*.7,4),e=hand(h[0],h[1],a,17),b=hand(h[0],h[1],a+Math.PI,6);P.line(b[0],b[1],e[0],e[1],2.4,'#7a5a4a');const n=[Math.cos(a+1.57),Math.sin(a+1.57)],q=hand(h[0],h[1],a,14);for(const s of[1,-1])P.poly([q,[q[0]+n[0]*s*9-Math.cos(a)*5,q[1]+n[1]*s*9-Math.sin(a)*5],[q[0]+n[0]*s*9+Math.cos(a)*5,q[1]+n[1]*s*9+Math.sin(a)*5]],'#ffffff');P.ell(h[0],h[1],2,2,CR)},
 nyx(P,u,t){const y=chib(P,u,t,'#b46cf0','#7e44b8',{dress:'#e6d8f4'}),k=swing(u.atk),w=Math.sin(t*5+u.seed)*2;P.poly([[-2,y-14],[-10,y-12+w],[-18,y-15-w],[-11,y-9+w],[-2,y-10]],'#b46cf0');P.poly([[-9,y-16],[-8,y-26],[-1,y-31],[8,y-27],[10,y-23],[0,y-23],[-3,y-14]],'#b46cf0');P.poly([[-9,y-16],[-8,y-26],[-4,y-29],[-5,y-15]],'#7e44b8','#b46cf0');P.poly([[-5,y-28],[-7,y-36],[1,y-30]],'#b46cf0');P.rect(-5,y-15,13,3,'#b46cf0');
  for(const s of[0,1]){const h=hand(s?7:-3,y-8,k*(s?1:-.7),4),e=hand(h[0],h[1],-.5+k,10);P.line(h[0],h[1],e[0],e[1],2.6,'#ffffff');P.ell(h[0],h[1],2,2,CR)}},
 fern(P,u,t){const y=chib(P,u,t,'#55c25a','#378a48',{cape:1}),k=u.atk>=0&&u.atk<.45?u.atk/.45:0;P.poly([[-10,y-22],[10,y-22],[6,y-29],[-3,y-30]],'#55c25a');P.poly([[-10,y-22],[-3,y-30],[0,y-22]],'#378a48','#55c25a');P.poly([[-3,y-28],[-12,y-35],[-8,y-26]],'#ff8a3c');const q=11-k*7;P.line(10,y-21,14,y-15,2.4,'#7a5a4a');P.line(14,y-15,14,y-7,2.4,'#7a5a4a');P.line(14,y-7,10,y-1,2.4,'#7a5a4a');P.line(10,y-21,q,y-11,1,'#ffffff');P.line(q,y-11,10,y-1,1,'#ffffff');if(k)P.line(q,y-11,18,y-11,1.2,'#ffffff');P.ell(q+1,y-10,2,2,CR)},
 pip(P,u,t){const y=chib(P,u,t,'#35c3d6','#2389a8',{robe:1}),k=u.cast?-1:swing(u.atk);P.poly([[-8,y-23],[9,y-23],[4,y-31],[-6,y-41],[-5,y-31]],'#35c3d6');P.poly([[-8,y-23],[-1,y-23],[-3,y-32],[-6,y-41],[-5,y-31]],'#2389a8','#35c3d6');P.rect(-11,y-24,23,3,'#35c3d6');const x=12+k*2,yy=y-21-k*4;P.line(x,yy,x-1,-1+Math.min(0,-k*-3),2.4,'#7a5a4a');P.ell(x,yy-3,u.cast?5:3.4,u.cast?5:3.4,'#8ff3ff');P.ell(x-1,yy-4,1.4,1.4,'#ffffff');P.ell(x-1,y-9,2,2,CR)},
 mira(P,u,t){const y=chib(P,u,t,'#ffd04f','#d99c2e',{robe:1}),k=u.cast?-1:swing(u.atk);P.poly([[-9,y-13],[-9,y-25],[-3,y-29],[6,y-28],[9,y-23],[-1,y-24],[-4,y-12]],'#ffd04f');P.poly([[-9,y-13],[-9,y-25],[-6,y-27],[-6,y-12]],'#d99c2e','#ffd04f');ell2(P,0,y-34,8,2.4,'#fff3b0');const x=12,yy=y-19-k*4;P.line(x,yy,x,0+k*2,2.4,'#d99c2e');P.rect(x-4,yy-4,9,3,'#ffd04f');P.rect(x-1,yy-8,3,10,'#ffd04f');P.ell(x-1,y-9,2,2,CR)}
};
HR.turret=(P,u,t)=>{const k=Math.max(0,swing(u.atk))*2;P.line(0,-7,-6,0,2.4,CS);P.line(0,-7,6,0,2.4,CS);P.ell(0,-10,6,5,CR);P.ell(-3,-9,3,4,CS,CR);P.rect(4-k,-13,9,5,'#ffd04f');P.rect(11-k,-14,3,7,O);P.rect(-1,-12,3,3,O)};
function ell2(P,x,y,rx,ry,c){for(let i=0;i<40;i++){const a=i/40*TAU;P.px(x+Math.cos(a)*rx,y+Math.sin(a)*ry,c)}}
const eye=(P,x,y,s,sl)=>{P.poly([[x-s,y-s*sl],[x+s,y+s*.2],[x+s*.6,y+s],[x-s*.7,y+s*.6]],E1);P.rect(x-.5,y,Math.max(1,s*.7),Math.max(1,s*.6),E2)};
const eye2=(P,x,y,s,sl)=>{P.poly([[x+s,y-s*sl],[x-s,y+s*.2],[x-s*.6,y+s],[x+s*.7,y+s*.6]],E1);P.rect(x-.5,y,Math.max(1,s*.7),Math.max(1,s*.6),E2)};
// smoke off the back keeps the shape alive while the body stays one flat black
function wisps(P,u,t,w,h,n){for(let i=0;i<n;i++){const k=(t*.8+i/n+u.seed)%1;const s=(1-k)*3.2*(w/10);if(s>.8)P.ell(-w*.6+Math.sin(i*4+t*3)*w*.4-k*w*.5,-h*.5-k*h*.7-i%3*2,s,s,INK)}}
const F={
 grunt(P,u,t){const y=-bobOf(u,t),k=swing(u.atk),mv=u.mov?Math.sin(u.walk)*3:0;wisps(P,u,t,10,20,4);P.rect(-6-mv,-5,4,6,INK);P.rect(2+mv,-5,4,6,INK);P.ell(0,y-11,10,9,INK);P.poly([[-8,y-15],[-13,y-26],[-2,y-19]],INK);P.poly([[2,y-19],[10,y-28],[9,y-13]],INK);P.poly([[-9,y-7],[-4,y-19],[0,y-20],[-6,y-6]],IN2,INK);eye(P,1,y-13,2.6,.8);eye2(P,7,y-13,2.4,.8);const h=hand(8,y-8,.6-k,7);P.line(8,y-8,h[0],h[1],4,INK);for(const a of[-.5,.1,.7])P.line(h[0],h[1],h[0]+Math.cos(a-k)*6,h[1]+Math.sin(a-k)*6,1.4,k>.2?E1:INK)},
 spear(P,u,t){const y=-bobOf(u,t),k=swing(u.atk),mv=u.mov?Math.sin(u.walk)*2:0;P.rect(-8-mv,-5,6,6,INK);P.rect(3+mv,-5,6,6,INK);P.poly([[-12,y-4],[-13,y-18],[-6,y-26],[6,y-26],[12,y-18],[12,y-4]],INK);P.poly([[-12,y-4],[-13,y-18],[-6,y-26],[-2,y-26],[-8,y-17],[-8,y-4]],IN2,INK);P.poly([[-9,y-23],[-10,y-33],[-3,y-26]],INK);P.poly([[4,y-26],[10,y-34],[10,y-21]],INK);P.rect(-1,y-18,11,3,E1);P.rect(4,y-18,3,3,E2);const x=9+k*7;P.poly([[x,y-15],[x+14,y-9],[x,y-5]],INK);P.line(x+3,y-11,x+13,y-9,1.2,E1)},
 archer(P,u,t){const y=-bobOf(u,t),k=u.atk>=0&&u.atk<.45?u.atk/.45:0,mv=u.mov?Math.sin(u.walk)*3:0;wisps(P,u,t,8,26,4);P.line(-2,-8,-3-mv,0,2.4,INK);P.line(2,-8,3+mv,0,2.4,INK);P.poly([[-2,y-32],[5,y-25],[6,y-6],[-7,y-5],[-6,y-20]],INK);P.poly([[-2,y-32],[-6,y-20],[-7,y-5],[-4,y-5],[-2,y-20]],IN2,INK);eye(P,1,y-22,2,.6);eye2(P,5,y-22,1.8,.6);const q=11-k*7;P.line(9,y-24,14,y-14,2,INK);P.line(14,y-14,9,y-3,2,INK);P.line(9,y-24,q,y-14,1,E1);P.line(q,y-14,9,y-3,1,E1);P.line(2,y-14,q,y-14,2,INK)},
 flyer(P,u,t){const f=Math.sin(t*13+u.seed),y=-16-Math.sin(t*4)*2;for(const s of[-1,1])P.poly([[s*2,y-8],[s*13,y-15-f*7],[s*22,y-6-f*9],[s*16,y-6-f*4],[s*12,y-1-f*3],[s*8,y-4-f],[s*2,y]],s<0?IN2:INK);P.ell(0,y-5,6,6,INK);P.poly([[-5,y-8],[-6,y-16],[0,y-10]],INK);P.poly([[1,y-10],[6,y-16],[6,y-7]],INK);eye(P,-1,y-6,2,.7);eye2(P,4,y-6,2,.7)},
 elite(P,u,t){const y=-bobOf(u,t),k=swing(u.atk),mv=u.mov?Math.sin(u.walk)*3:0;wisps(P,u,t,20,44,7);P.rect(-13-mv,-9,9,10,INK);P.rect(5+mv,-9,9,10,INK);P.poly([[-18,y-10],[-22,y-32],[-10,y-44],[8,y-44],[19,y-32],[16,y-8]],INK);P.poly([[-18,y-10],[-22,y-32],[-10,y-44],[-4,y-44],[-14,y-30],[-11,y-9]],IN2,INK);P.poly([[-11,y-42],[-24,y-52],[-20,y-62],[-14,y-52],[-4,y-45]],INK);P.poly([[8,y-43],[20,y-50],[19,y-62],[25,y-52],[17,y-38]],INK);eye(P,1,y-34,4,.8);eye2(P,11,y-34,4,.8);
  for(let i=0;i<5;i++)P.poly([[i*3-1,y-26],[i*3+2,y-26],[i*3+.5,y-22]],E1);const h=hand(15,y-28,.8-k*1.2,16);P.line(15,y-28,h[0],h[1],8,INK);P.ell(h[0],h[1],7,6,INK);if(k>.1||k<-.2)P.line(h[0]-4,h[1]+3,h[0]+5,h[1]+3,1.4,E1);P.line(-17,y-28,-24,y-10,7,INK)},
 boss(P,u,t){const y=-bobOf(u,t),k=swing(u.atk),j=6+Math.max(0,k)*6;wisps(P,u,t,34,62,10);P.poly([[-30,1],[-24,-14],[-12,-14],[-12,1]],INK);P.poly([[10,1],[12,-14],[24,-14],[26,1]],INK);P.poly([[-32,y-8],[-40,y-34],[-30,y-56],[-8,y-68],[16,y-66],[32,y-50],[32,y-20],[22,y-6]],INK);P.poly([[-32,y-8],[-40,y-34],[-30,y-56],[-8,y-68],[0,y-67],[-20,y-50],[-26,y-32],[-20,y-8]],IN2,INK);
  for(let i=0;i<5;i++){const x=-24+i*12,h=[12,18,24,18,12][i]+Math.sin(t*7+i)*2.5;P.poly([[x-5,y-58-(i>0&&i<4?6:0)],[x+6,y-58-(i>0&&i<4?6:0)],[x+1,y-64-h]],E1);P.poly([[x-2,y-58-(i>0&&i<4?6:0)],[x+3,y-58-(i>0&&i<4?6:0)],[x+1,y-62-h*.5]],E2)}
  eye(P,2,y-46,6,.8);eye2(P,20,y-46,6,.8);eye(P,-12,y-42,2.6,.8);eye2(P,29,y-40,2.4,.8);P.poly([[-6,y-30],[30,y-32],[28,y-30+j],[14,y-24+j],[-2,y-28+j]],'#7a1420');for(let i=0;i<6;i++){P.poly([[-5+i*6,y-31],[0+i*6,y-31],[-2+i*6,y-25]],CR);if(i<5)P.poly([[0+i*5.5,y-26+j],[5+i*5.5,y-27+j],[3+i*5.5,y-31+j]],CR)}
  const h=hand(28,y-28,.9-k*1.2,16);P.line(27,y-28,h[0],h[1],10,INK);for(const a of[-.4,.2,.8])P.poly([[h[0],h[1]-3],[h[0]+Math.cos(a-k)*14,h[1]+Math.sin(a-k)*14],[h[0],h[1]+3]],INK)}
};
function render(g,B,t){g.drawImage(field(),0,0);
 for(const u of B.units){if(u.dead)continue;const r=u.kind=='boss'?34:u.kind=='elite'?20:u.hero?9:10;ellFlat(g,u.x,u.y+1,r,r*.32,'#4c6b78');if(u.cast)ring(g,u.x,u.y+1,16,6,'#fff3c4',2)}
 for(const f of B.fx){const k=f.t/f.d;if(f.k=='aim')dash(g,f.x,f.y,f.r,f.r*.5,'#fff3c4');if(f.k=='heal')ring(g,f.u.x,f.u.y,7+k*10,3+k*4,'#fff3c4')}
 pixUnits(g,B,t,(P,u,t)=>(HR[u.kind]||F[u.kind])(P,u,t),u=>u.hero?O:null);
 pixFx(g,B,{shot:{fern:['#ffffff','#55c25a'],power:['#ffffff','#9cf07a'],pip:['#ffffff','#35c3d6'],mira:['#ffffff','#ffd04f'],archer:[E2,E1]},hit:'#ffffff',hitF:E1,blast:['#ffffff','#b8f7ff','#35c3d6'],spin:'#ffffff',die:[INK,IN2,INK,E1],heal:'#fff3b0'});
 bars(g,B,{hero:'#8df07a',foe:E1,back:INK})}
return{name:'B. Sáng và tối',render,pix:true,ui:{panel:'#1d2236',edge:'#4a5a78',ink:'#fbf3e2',dim:'#93a5b8',good:'#8df07a',bad:'#ff4b33',gold:'#ffd04f',btn:'#f0a53c',btnL:'#ffcb6a',num:'#ffffff',numO:'#12101c',font:'Pixelta'}}
})();
