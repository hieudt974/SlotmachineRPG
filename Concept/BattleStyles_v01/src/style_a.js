// A. Slender figures on pale moss. Heroes are tall and narrow, the camp is one plum family behind bone masks.
const A=(()=>{
const O='#2a2438',SK='#e9b58d';
const M={d:'#4a2440',m:'#74385a',l:'#9a5070',bone:'#f3e6cc',boneD:'#cdb594',wood:'#5d3a3a',eye:'#2a1424'};
let bg;
function field(){if(bg)return bg;const P=new Pix(W,H),r=rng(3);
 P.rect(0,0,W,H,'#a9b48c');
 for(let i=0;i<9;i++)P.ell(r()*W,60+r()*460,40+r()*50,14+r()*20,'#a1ad86');
 P.poly([[158,0],[206,0],[214,150],[196,300],[210,430],[204,560],[152,560],[146,430],[164,300],[150,150]],'#b9b592');
 for(let i=0;i<70;i++){const x=r()*W,y=60+r()*460;P.rect(x,y,1,3,'#8f9d78');P.rect(x+2,y+1,1,2,'#8f9d78')}
 // the wood closes the field on both sides and stays darker and flatter than any unit
 for(let s=0;s<2;s++)for(let i=0;i<19;i++){const y=50+i*27,x=s?W-3+r()*12:3-r()*12,R=15+r()*8;P.ell(x,y+6,R+2,R*.8,'#8a9872');P.ell(x,y,R,R*.85,'#6f8468');P.ell(x+(s?-3:-2),y-4,R*.6,R*.45,'#7c9172')}
 // wall
 P.rect(0,522,W,6,'#8a8a72');P.rect(0,528,W,62,'#6d6a72');for(let i=0;i<13;i++)P.rect(i*30-6,516,18,14,'#85818a');for(let i=0;i<13;i++)P.rect(i*30-6,516,18,3,'#a19ca3');
 for(let j=0;j<4;j++)for(let i=0;i<10;i++)P.rect(i*40-(j%2)*20,536+j*14,38,1,'#5b5862');
 P.rect(160,524,40,66,'#4a4350');P.rect(164,530,32,60,'#7d5a48');P.rect(179,530,2,60,'#4a4350');P.rect(164,542,32,2,'#c79a5a');
 P.g.putImageData(P.id,0,0);return bg=P.c}
function man(P,u,t,o){const b=bobOf(u,t),mv=u.mov?Math.sin(u.walk)*3.4:0,sw=u.mov?3:Math.sin(t*2.4+u.seed)*1.2,y=-b,s=o.wide||0;
 if(o.cape){P.poly([[-3,y-23],[3,y-23],[-2-sw,y-5],[-9-sw,y-6]],o.cape);P.line(-4,y-21,-8-sw,y-6,1,o.capeL||o.cape)}
 if(!o.robe){P.line(-2-s*.4,-11,-2-mv,-1,3,o.leg);P.line(2+s*.4,-11,2+mv,-1,3,o.leg);P.rect(-3-mv,-1,4,2,o.boot||O);P.rect(1+mv,-1,4,2,o.boot||O)}
 const hem=o.robe?[[5+s,0],[-5-s,0]]:[[4+s,y-9],[-4-s,y-9]];
 P.poly([[-3-s,y-23],[3+s,y-23],...hem],o.body);P.poly([[1,y-23],[3+s,y-23],hem[0],[2,hem[0][1]]],o.bodyD,o.body);
 if(o.belt)P.rect(-4-s,y-13,8+2*s,2,o.belt,null);
 P.ell(0,y-27,3.4,3.8,o.skin||SK);P.px(2,y-27,O);
 return y}
const hand=(x,y,a,l)=>[x+Math.cos(a)*l,y+Math.sin(a)*l];
const draw={
 rowan(P,u,t){const y=man(P,u,t,{body:'#2f62b4',bodyD:'#24498c',leg:'#5c6684',belt:'#e8c266'});const k=swing(u.atk);
  P.ell(0,y-28,4,4.4,'#c4cede');P.rect(1,y-28,4,2,O);P.poly([[-1,y-33],[-8,y-34],[-10,y-28],[-6,y-31]],'#d8433c');
  const h=hand(3,y-20,.3+k*.9,6);P.line(3,y-20,h[0],h[1],3,'#c4cede');const e=hand(h[0],h[1],-.95+k*1.25,16);P.line(h[0],h[1],e[0],e[1],2.4,'#f2f6fb');P.line(h[0]-2,h[1]-1,h[0]+2,h[1]+1,2,'#e8c266');
  P.poly([[-8,y-20],[0,y-20],[0,y-9],[-4,y-4],[-8,y-9]],'#dfe6ef');P.poly([[-6,y-18],[-2,y-18],[-2,y-10],[-4,y-7],[-6,y-10]],'#2f62b4')},
 brunn(P,u,t){const y=man(P,u,t,{body:'#2f7a5c',bodyD:'#235c49',leg:'#5a4638',belt:'#d9a552',wide:2.2});const k=u.cast>.4?Math.sin(t*30):swing(u.atk);
  P.poly([[-5,y-26],[5,y-26],[3,y-17],[0,y-14],[-3,y-17]],'#e07a2e');P.ell(0,y-29,4.4,3.6,SK);P.rect(-4,y-28,9,2,'#e07a2e');P.px(2,y-29,O);P.poly([[-5,y-30],[5,y-30],[3,y-35],[-3,y-35]],'#235c49');
  const h=hand(4,y-20,.1+k,7);P.line(4,y-20,h[0],h[1],3,SK);const e=hand(h[0],h[1],-1.2+k*1.3,17),b=hand(h[0],h[1],-1.2+k*1.3+Math.PI,7);P.line(b[0],b[1],e[0],e[1],2,'#8a5a38');
  const a=-1.2+k*1.3,n=[Math.cos(a+1.57),Math.sin(a+1.57)],q=hand(h[0],h[1],a,13);P.poly([[q[0]+n[0],q[1]+n[1]],[q[0]+n[0]*8-Math.cos(a)*4,q[1]+n[1]*8-Math.sin(a)*4],[q[0]+n[0]*8+Math.cos(a)*5,q[1]+n[1]*8+Math.sin(a)*5]],'#eef3f8')},
 nyx(P,u,t){const y=man(P,u,t,{body:'#4d3a78',bodyD:'#392a5c',leg:'#2f2848'});const k=swing(u.atk),w=Math.sin(t*5+u.seed)*2;
  P.poly([[0,y-24],[-8,y-22+w],[-15,y-24-w],[-9,y-19+w],[0,y-20]],'#f0699a');P.ell(0,y-28,4,4.6,'#5d4694');P.poly([[-3,y-31],[-8,y-33],[-3,y-26]],'#5d4694');P.rect(1,y-28,3,3,SK);P.px(3,y-27,O);P.rect(-3,y-24,7,2,'#f0699a');
  for(const s of[0,1]){const h=hand(s?3:-2,y-19,.5+k*.8*(s?1:-.6),6),e=hand(h[0],h[1],-.4+k*.9,9);P.line(s?3:-2,y-19,h[0],h[1],2,'#4d3a78');P.line(h[0],h[1],e[0],e[1],2,'#eef0fb')}},
 fern(P,u,t){const y=man(P,u,t,{body:'#5aa545',bodyD:'#3f7f3a',leg:'#7a5636',belt:'#7a5636',cape:'#3c7238',capeL:'#5aa545'});const k=u.atk>=0&&u.atk<.45?u.atk/.45:0;
  P.ell(0,y-28,4,4.6,'#3f7f3a');P.poly([[-2,y-32],[-8,y-32],[-3,y-26]],'#3f7f3a');P.rect(0,y-29,4,4,SK);P.px(3,y-28,O);P.rect(-1,y-30,5,1,'#e58a3a');
  P.line(2,y-20,9,y-19,2,'#5aa545');P.line(10,y-34,13,y-24,2,'#9a6234');P.line(13,y-24,13,y-15,2,'#9a6234');P.line(13,y-15,10,y-5,2,'#9a6234');const q=10-k*7;P.line(10,y-34,q,y-20,1,'#fff6e0');P.line(q,y-20,10,y-5,1,'#fff6e0');if(k)P.line(q,y-20,17,y-20,1,'#fff6e0')},
 pip(P,u,t){const y=man(P,u,t,{body:'#3b86c9',bodyD:'#2b659f',robe:1,belt:'#e8c266'});const k=u.cast?-1:swing(u.atk);
  P.poly([[-7,y-29],[7,y-29],[2,y-37],[-4,y-45],[-3,y-37]],'#2b5fa8');P.rect(-7,y-30,15,2,'#e8c266');P.poly([[-2,y-24],[4,y-24],[2,y-16]],'#f4efe6');
  const x=9+k*2;P.line(2,y-20,x,y-18-k*2,3,'#3b86c9');P.line(x,y-34-k*3,x-1,1-Math.max(0,-k*3),2,'#8a5a38');P.ell(x,y-36-k*3,u.cast?4:2.6,u.cast?4:2.6,u.cast?'#fff0a8':'#7fe3f2');P.px(x-1,y-37-k*3,'#ffffff')},
 mira(P,u,t){const y=man(P,u,t,{body:'#f4ecdc',bodyD:'#d8c8b4',robe:1,belt:'#e6b044'});const k=u.cast?-1:swing(u.atk);
  P.ell(0,y-28,4.6,5,'#f6d36b');P.poly([[-4,y-29],[-7,y-15],[-2,y-19]],'#f6d36b');P.rect(0,y-29,4,5,SK);P.px(3,y-27,O);
  const x=9;P.line(2,y-20,x,y-19-k*3,3,'#f4ecdc');P.line(x,y-33-k*3,x,-k*-3,2,'#e6b044');P.ell(x,y-37-k*3,4,4,'#e6b044');P.ell(x,y-37-k*3,2,2,u.cast?'#ffffff':'#8fe88a')},
 turret(P,u,t){const k=Math.max(0,swing(u.atk))*2;P.line(0,-7,-5,0,2,'#7a5636');P.line(0,-7,5,0,2,'#7a5636');P.rect(-4-k,-13,9,6,'#4d6f9c');P.rect(-4-k,-13,9,2,'#7fa0c4');P.rect(5-k,-12,7,3,'#e8c266')},
 mask(P,x,y,s,horn){P.ell(x,y,3.4*s,4*s,M.bone);P.ell(x-1.5*s,y+1,2*s,3*s,M.boneD,M.bone);P.rect(x-s,y-s,Math.ceil(1.6*s),Math.ceil(2*s),M.eye);P.rect(x+1.4*s,y-s,Math.ceil(1.2*s),Math.ceil(2*s),M.eye);
  if(horn){P.line(x-2*s,y-3*s,x-5*s,y-8*s,1.6*s,M.bone);P.line(x+2*s,y-3*s,x+4*s,y-8*s,1.6*s,M.bone)}},
 beast(P,u,t,s){const b=bobOf(u,t),mv=u.mov?Math.sin(u.walk)*3*s:0,y=-b;P.line(-4*s,-7*s,-4*s-mv,0,3*s,M.d);P.line(3*s,-7*s,3*s+mv,0,3*s,M.d);
  P.poly([[-8*s,y-8*s],[-7*s,y-17*s],[-1*s,y-21*s],[5*s,y-18*s],[6*s,y-7*s],[0,y-4*s]],M.m);P.poly([[-7*s,y-17*s],[-1*s,y-21*s],[5*s,y-18*s],[-2*s,y-16*s]],M.l,M.m);return y},
 grunt(P,u,t){const y=draw.beast(P,u,t,.95),k=swing(u.atk);const h=hand(4,y-14,.9-k*.9,10);P.line(-5,y-13,-8,y-2,3,M.m);P.line(4,y-14,h[0],h[1],3,M.l);P.line(h[0],h[1],h[0]+4,h[1]-1,1,M.bone);P.line(h[0],h[1],h[0]+3,h[1]+3,1,M.bone);draw.mask(P,6,y-17,1,1)},
 spear(P,u,t){const y=draw.beast(P,u,t,1.05),k=swing(u.atk);draw.mask(P,5,y-21,1,0);P.poly([[3,y-25],[8,y-25],[5,y-31]],M.bone);P.line(0+k*5,y-13,20+k*5,y-16,2,M.wood);P.poly([[19+k*5,y-18],[19+k*5,y-13],[26+k*5,y-17]],M.bone);P.ell(1,y-10,7,8,M.wood);P.ell(1,y-10,5,6,'#80504a');P.rect(0,y-14,2,8,M.bone);P.rect(-3,y-11,8,2,M.bone)},
 archer(P,u,t){const y=man(P,u,t,{body:M.m,bodyD:M.d,leg:M.d,cape:M.d,capeL:M.l,skin:M.m});draw.mask(P,2,y-27,1,0);P.line(0,y-31,-4,y-37,2,M.bone);const k=u.atk>=0&&u.atk<.45?u.atk/.45:0,q=9-k*7;P.line(2,y-19,9,y-18,2,M.l);P.line(9,y-30,13,y-19,2,M.bone);P.line(13,y-19,9,y-8,2,M.bone);P.line(9,y-30,q,y-19,1,M.boneD);P.line(q,y-19,9,y-8,1,M.boneD)},
 flyer(P,u,t){const f=Math.sin(t*13+u.seed),y=-16-Math.sin(t*4)*2;P.poly([[-2,y-7],[-19,y-10-f*8],[-14,y-3-f*4],[-9,y-2-f*2],[-2,y]],M.m);P.poly([[3,y-7],[19,y-10-f*8],[14,y-3-f*4],[9,y-2-f*2],[3,y]],M.l);P.ell(0,y-4,4,6,M.d);P.line(-2,y+2,-5,y+7,1,M.d);draw.mask(P,2,y-9,.9,0);P.poly([[3,y-7],[9,y-5],[3,y-4]],M.bone)},
 elite(P,u,t){const y=draw.beast(P,u,t,1.75),k=swing(u.atk);P.line(-10,y-26,-14,y-4,5,M.m);const h=hand(9,y-27,.9-k*1.1,17);P.line(9,y-27,h[0],h[1],6,M.l);const e=hand(h[0],h[1],-1+k*1.5,20);P.line(h[0],h[1],e[0],e[1],4,M.wood);P.ell(e[0],e[1],5,5,M.wood);for(const a of[-1,.2,1.4])P.line(e[0],e[1],e[0]+Math.cos(a)*8,e[1]+Math.sin(a)*8,2,M.bone);
  draw.mask(P,9,y-35,1.7,0);for(const s of[-1,1]){P.line(9+s*3,y-41,9+s*9,y-50,2.4,M.bone);P.line(9+s*9,y-50,9+s*8,y-57,2,M.bone);P.line(9+s*7,y-47,9+s*14,y-50,2,M.bone)}},
 boss(P,u,t){const y=draw.beast(P,u,t,2.7),k=swing(u.atk);for(let i=0;i<7;i++)P.line(-18+i*5,y-46-(i%2)*5,-23+i*5,y-55-(i%2)*6,3,M.d);
  P.line(-14,y-42,-24,y-20,7,M.m);P.line(-24,y-20,-22,y-3,6,M.l);const h=hand(13,y-42,.7-k*1.1,16),h2=hand(h[0],h[1],1.3-k*1.3,17);P.line(13,y-42,h[0],h[1],8,M.m);P.line(h[0],h[1],h2[0],h2[1],7,M.l);for(const a of[-.3,.3,.9])P.line(h2[0],h2[1],h2[0]+Math.cos(a-k)*9,h2[1]+Math.sin(a-k)*9,2.4,M.bone);
  draw.mask(P,12,y-54,2.7,0);P.rect(8,y-47,9,1,M.eye);for(const s of[-1,1]){P.line(12+s*5,y-63,12+s*15,y-76,3.4,M.bone);P.line(12+s*15,y-76,12+s*13,y-88,3,M.bone);P.line(12+s*11,y-71,12+s*22,y-74,3,M.bone);P.line(12+s*15,y-78,12+s*23,y-84,2,M.bone)}P.rect(10,y-62,4,4,'#e2503f')}
};
function render(g,B,t){g.drawImage(field(),0,0);
 for(const u of B.units){if(u.dead)continue;const r=u.kind=='boss'?26:u.kind=='elite'?17:9;ellFlat(g,u.x,u.y,r,r*.36,'#7f8c6b');if(u.cast)ring(g,u.x,u.y,14,6,'#fff6d0')}
 for(const f of B.fx){const k=f.t/f.d;if(f.k=='aim')dash(g,f.x,f.y,f.r,f.r*.5,'#fff3c4');if(f.k=='heal')ring(g,f.u.x,f.u.y,6+k*10,3+k*4,'#e9ffd8')}
 pixUnits(g,B,t,(P,u,t)=>draw[u.kind](P,u,t),()=>O);
 pixFx(g,B,{shot:{fern:['#fff6e0','#7a5636'],power:['#fffbe0','#8fd16a'],pip:['#bff4ff','#3b86c9'],mira:['#fff','#e6b044'],archer:[M.bone,M.d]},hit:'#fffbe8',hitF:M.bone,blast:['#fff7d8','#ffd36b','#ee8a3c'],spin:'#fffbe8',die:['#9a5070','#74385a','#f3e6cc'],heal:'#5fae4c'});
 bars(g,B,{hero:'#4f9b46',foe:'#c23e4e',back:O})}
return{name:'A. Dáng mảnh',render,pix:true,ui:{panel:'#3a3448',edge:'#6a6078',ink:'#f6ecd8',dim:'#b8aec0',good:'#7fbf62',bad:'#c23e4e',gold:'#f0c35a',btn:'#d9803a',btnL:'#f0a45a',num:'#fffbe8',numO:'#2a2438',font:'Pixelta'}}
})();
