// C. Board game pieces. Flat vector, round blue-family heroes against sharp coral monsters, health is the ring of the base.
const C=(()=>{
const NAVY='#26304f',CO='#ef5d50',COD='#c43f44',COL='#ff8570',CRM='#fff8ea';
const p=(g,pts,c)=>{g.fillStyle=c;g.beginPath();pts.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath();g.fill()};
// rounded polygon: the same fill plus a stroke of the same colour
const rp=(g,pts,c,r)=>{g.strokeStyle=c;g.lineWidth=r*2;g.lineJoin='round';p(g,pts,c);g.stroke()};
const e=(g,x,y,rx,ry,c)=>{g.fillStyle=c;g.beginPath();g.ellipse(x,y,rx,ry,0,0,TAU);g.fill()};
const ln=(g,x0,y0,x1,y1,w,c)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(x0,y0);g.lineTo(x1,y1);g.stroke()};
const rr=(g,x,y,w,h,r,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()};
function field(g){g.fillStyle='#e9e0cb';g.fillRect(0,0,W,H);const s=45;for(let j=0;j<11;j++)for(let i=0;i<8;i++)if((i+j)%2){g.fillStyle='#e2d8c0';g.fillRect(i*s,44+j*s,s,s)}
 const r=rng(5);for(let k=0;k<2;k++)for(let i=0;i<9;i++){const x=k?W-2:2,y=74+i*54+r()*10,R=13+r()*7;e(g,x,y+R*.75,R*1.1,R*.45,'#d3c9ae');rp(g,[[x-R*.8,y+R*.5],[x,y-R*1.5],[x+R*.8,y+R*.5]],i%3?'#a9c3a0':'#9ab894',3)}
 rr(g,-10,520,W+20,90,0,'#8fa3bd');for(let i=0;i<11;i++)rr(g,i*36-12,508,22,20,3,'#8fa3bd');for(let i=0;i<11;i++)rr(g,i*36-12,508,22,5,3,'#b1c1d4');g.fillStyle='#7f93ae';g.fillRect(0,534,W,3);
 rr(g,154,528,52,80,[24,24,0,0],'#6a7d9b');rr(g,160,535,40,80,[18,18,0,0],'#f2b84a');g.fillStyle='#d9992f';g.fillRect(179,535,2,60)}
function base(g,u,c,cd,r){const k=clamp(u.hp/u.max,0,1);e(g,0,3,r+3,(r+3)*.46,'rgba(60,52,40,.16)');e(g,0,2.6,r,r*.42,cd);e(g,0,0,r,r*.42,CRM);
 g.lineWidth=u.kind=='boss'?4:2.8;g.lineCap='butt';g.strokeStyle='#cfc6b4';g.beginPath();g.ellipse(0,0,r-1.4,(r-1.4)*.42,0,0,TAU);g.stroke();g.strokeStyle=c;g.beginPath();g.ellipse(0,0,r-1.4,(r-1.4)*.42,0,Math.PI/2,Math.PI/2+TAU*k);g.stroke()}
// a pawn: cone, collar, ball. The hat and the weapon tell who it is
function pawn(g,c,cd,o={}){const w=o.w||0;rp(g,[[-4-w*.5,-17],[4+w*.5,-17],[8+w,-2.5],[-8-w,-2.5]],c,1.6);g.save();g.beginPath();g.rect(-20,-22,17,24);g.clip();rp(g,[[-4-w*.5,-17],[4+w*.5,-17],[8+w,-2.5],[-8-w,-2.5]],cd,1.6);g.restore();
 rr(g,-6.5-w*.5,-19.5,13+w,3.6,1.8,CRM);e(g,0,-26,7.6,7.6,'#ffd9b8');e(g,2.2,-25.6,1.1,1.7,NAVY);e(g,5.6,-25.6,1,1.6,NAVY)}
const K=u=>swing(u.atk);
const HR={
 rowan(g,u){const k=K(u);pawn(g,'#3d78e0','#2f60bb',{w:1});g.fillStyle='#d6dfec';g.beginPath();g.arc(0,-27,8.8,Math.PI,0);g.closePath();g.fill();rr(g,-9.5,-28.5,19,3.2,1.6,'#b3c0d4');rp(g,[[-1,-35.5],[-8,-39],[-8,-33.5]],'#ffc845',1.4);
  g.save();g.translate(9,-12);g.rotate(.45+k*.9);ln(g,0,0,0,-16,3.4,'#ffffff');ln(g,-3.4,-2,3.4,-2,2.4,'#ffc845');g.restore();rp(g,[[-10,-15],[-1,-15],[-1,-8],[-5.5,-3.5],[-10,-8]],'#ffffff',1.6);rp(g,[[-8,-13],[-3,-13],[-3,-8.6],[-5.5,-6],[-8,-8.6]],'#3d78e0',.8)},
 brunn(g,u){const k=u.cast>.4?Math.sin(u.cast*40):K(u);pawn(g,'#2fa08a','#22806f',{w:2.6});rp(g,[[-6,-24],[6.5,-24],[4,-16],[0,-12.5],[-4,-16]],'#f28a35',1.4);e(g,2.2,-26.6,1.1,1.5,NAVY);e(g,5.6,-26.6,1,1.4,NAVY);g.fillStyle='#22806f';g.beginPath();g.arc(0,-28,8.4,Math.PI,0);g.closePath();g.fill();rr(g,-9.4,-30,18.8,3.4,1.7,CRM);
  g.save();g.translate(11,-11);g.rotate(-.1+k*1.3);ln(g,0,5,0,-17,2.8,'#a5714a');rp(g,[[0,-18],[9,-22],[9,-9],[0,-12]],'#ffffff',1.4);g.restore()},
 nyx(g,u){const k=K(u);pawn(g,'#7a5bd0','#6146ad');g.fillStyle='#7a5bd0';g.beginPath();g.moveTo(-8.6,-20);g.quadraticCurveTo(-11,-34,-4,-41);g.quadraticCurveTo(9,-37,8,-29);g.quadraticCurveTo(0,-32,-2,-20);g.closePath();g.fill();rp(g,[[-5,-18],[-15,-20],[-14,-15]],'#ff7fae',1.6);rr(g,-7,-20,14,4,2,'#ff7fae');
  for(const s of[-1,1]){g.save();g.translate(s*9,-10);g.rotate(s*.5+k*1.1*s);rp(g,[[-1,0],[1,0],[0,-10]],'#ffffff',1.2);g.restore()}},
 fern(g,u){const k=u.atk>=0&&u.atk<.45?u.atk/.45:0;pawn(g,'#59b559','#43964a');rp(g,[[-10,-29],[11,-29],[5,-35],[-4,-36]],'#43964a',1.6);rp(g,[[-3,-35],[-11,-41],[-7,-33]],'#f28a35',1);g.strokeStyle='#a5714a';g.lineWidth=2.6;g.beginPath();g.arc(7,-13,11,-1.25,1.25);g.stroke();const q=10.4-k*8;ln(g,10.4,-23.4,q,-13,1,NAVY);ln(g,q,-13,10.4,-2.6,1,NAVY);if(k)ln(g,q,-13,21,-13,1.8,'#ffffff')},
 pip(g,u){const k=u.cast?-1:K(u);pawn(g,'#36a9d6','#2888b4');rp(g,[[-7,-31],[7,-31],[3,-39],[-5,-48],[-4,-38]],'#36a9d6',1.6);rp(g,[[-10.5,-30.5],[10.5,-30.5]],'#2888b4',1.8);e(g,1,-37,1.8,1.8,'#ffc845');const y=-22-k*4;ln(g,12,y,12,-1,2.6,'#a5714a');e(g,12,y-3,u.cast?6:4.2,u.cast?6:4.2,u.cast?'#fff2ad':'#a8f0ff');e(g,10.8,y-4.4,1.4,1.4,'#fff')},
 mira(g,u){const k=u.cast?-1:K(u);pawn(g,'#ffffff','#dfe3ea');g.fillStyle='#ffc845';g.beginPath();g.arc(0,-27,8.6,Math.PI*.75,-.15);g.closePath();g.fill();g.strokeStyle='#ffc845';g.lineWidth=2;g.beginPath();g.ellipse(0,-39,7,2.4,0,0,TAU);g.stroke();const y=-20-k*4;ln(g,12,y,12,-1,2.6,'#e0a432');rr(g,10.2,y-11,3.6,12,1.4,'#59c98b');rr(g,6,y-6.8,12,3.6,1.4,'#59c98b')}
};
HR.turret=(g,u)=>{const k=Math.max(0,swing(u.atk))*3;rp(g,[[-6,-3],[6,-3],[3,-10],[-3,-10]],'#8fa3bd',1.4);rr(g,2-k,-15,14,6,2,NAVY);e(g,0,-12,6.4,6,'#3d78e0');e(g,1.6,-13,2,2,CRM)};
const ang=(g,x,y,s,l)=>{p(g,[[x-s,y-(l?s*.9:0)],[x+s,y-(l?0:s*.9)],[x+s*.7,y+s*.8],[x-s*.7,y+s*.8]],CRM);e(g,x+.2*s,y+s*.2,s*.36,s*.42,NAVY)};
const half=(g,x,f)=>{g.save();g.beginPath();g.rect(x-200,-200,200,400);g.clip();f();g.restore()};
const F={
 grunt(g,u){const k=K(u),b=c=>rp(g,[[-9,-3],[-7,-16],[0,-20],[8,-16],[9,-3]],c,2);p(g,[[-8,-15],[-13,-27],[-1,-20]],COD);p(g,[[1,-20],[12,-28],[8,-14]],COL);b(CO);half(g,-3,()=>b(COD));ang(g,0,-12,3,1);ang(g,7,-12,2.8,0);g.save();g.translate(11,-6);g.rotate(-.4+k);p(g,[[-2,1],[10,-4],[2,5]],CRM);g.restore()},
 spear(g,u){const k=K(u),b=c=>rp(g,[[-12,-3],[-12,-20],[0,-26],[12,-20],[12,-3]],c,2);b(CO);half(g,-4,()=>b(COD));ang(g,1,-17,3,1);ang(g,8,-17,2.8,0);g.save();g.translate(k*6,0);rp(g,[[3,-12],[15,-12],[15,-5],[9,0],[3,-5]],NAVY,1.6);p(g,[[9,-11],[12,-7],[9,-3],[6,-7]],COL);g.restore()},
 archer(g,u){const k=u.atk>=0&&u.atk<.45?u.atk/.45:0,b=c=>rp(g,[[0,-36],[7,-22],[7,-3],[-7,-3],[-6,-22]],c,1.6);b(CO);half(g,-2,()=>b(COD));ang(g,0,-20,2.6,1);ang(g,5.6,-20,2.4,0);g.strokeStyle=NAVY;g.lineWidth=2.4;g.beginPath();g.moveTo(8,-23);g.lineTo(15,-13);g.lineTo(8,-3);g.stroke();const q=8-k*7;ln(g,8,-23,q,-13,1,NAVY);ln(g,q,-13,8,-3,1,NAVY)},
 flyer(g,u,t){const f=Math.sin(t*13+u.seed);g.translate(0,-17-Math.sin(t*4)*2);p(g,[[-3,-9],[-22,-12-f*8],[-15,-3-f*3],[-4,1]],COD);p(g,[[3,-9],[22,-12-f*8],[15,-3-f*3],[4,1]],COL);rp(g,[[0,-14],[8,-6],[0,4],[-8,-6]],CO,1.6);ang(g,-2,-6,2.6,1);ang(g,4.4,-6,2.4,0)},
 elite(g,u){const k=K(u),b=c=>rp(g,[[-18,-4],[-21,-30],[-9,-42],[10,-42],[21,-30],[17,-4]],c,2.6);p(g,[[-13,-38],[-26,-54],[-24,-32]],NAVY);p(g,[[13,-38],[27,-54],[23,-31]],NAVY);b(CO);half(g,-7,()=>b(COD));ang(g,0,-29,5,1);ang(g,12,-29,4.6,0);for(let i=0;i<4;i++)p(g,[[-4+i*5.4,-19],[1+i*5.4,-19],[-1.5+i*5.4,-13]],CRM);g.save();g.translate(24,-16);g.rotate(.5+k*.9);ln(g,0,8,0,-18,4.4,NAVY);rp(g,[[-8,-26],[8,-26],[8,-15],[-8,-15]],NAVY,2.4);g.restore()},
 boss(g,u,t){const k=K(u),j=Math.max(0,k)*5,b=c=>rp(g,[[-30,-5],[-34,-46],[-22,-64],[22,-64],[34,-46],[29,-5]],c,4);p(g,[[-24,-58],[-48,-84],[-40,-44]],NAVY);p(g,[[24,-58],[49,-84],[40,-44]],NAVY);b(CO);half(g,-12,()=>b(COD));rp(g,[[-20,-66],[-22,-84],[-11,-74],[0,-88],[11,-74],[22,-84],[20,-66]],'#ffc845',2);e(g,0,-72,3,3.4,CO);ang(g,-2,-47,8,1);ang(g,18,-47,7.6,0);rp(g,[[-12,-30],[26,-30],[22,-17+j],[-8,-17+j]],NAVY,2);for(let i=0;i<5;i++)p(g,[[-11+i*7.6,-31],[-5+i*7.6,-31],[-8+i*7.6,-23]],CRM);for(const s of[-1,1]){g.save();g.translate(s*36,-24+(s>0?k*12:0));rp(g,[[-6,-7],[6,-7],[8,5],[-8,5]],COD,3);g.restore()}}
};
function render(g,B,t){field(g);
 for(const f of B.fx){const k=f.t/f.d;if(f.k=='aim'){g.fillStyle='rgba(54,169,214,.14)';g.strokeStyle='#36a9d6';g.lineWidth=2;g.setLineDash([7,5]);g.beginPath();g.ellipse(f.x,f.y,f.r,f.r*.5,0,0,TAU);g.fill();g.stroke();g.setLineDash([])}}
 for(const u of B.units.slice().sort((a,b)=>a.y-b.y)){const r=u.kind=='boss'?38:u.kind=='elite'?25:u.kind=='turret'?10:u.kind=='spear'||u.kind=='brunn'?15:13.5;g.save();g.translate(u.x,u.y);if(u.dead){g.globalAlpha=1-u.dead/.4;g.translate(0,u.dead*10);g.rotate(u.dead*3*-u.face)}else base(g,u,u.hero?'#3d78e0':CO,u.hero?'#2f60bb':COD,r);
  if(u.cast&&!u.dead){g.strokeStyle='#ffc845';g.lineWidth=3;g.beginPath();g.ellipse(0,0,r+4,(r+4)*.44,0,0,TAU);g.stroke()}
  const hop=u.mov&&!u.dead?Math.abs(Math.sin(u.walk*.7))*7:0,sq=Math.sin(t*3+u.seed)*.015;g.translate((u.hero&&['fern','pip','mira','turret'].includes(u.kind)?0:swing(u.atk)*4*u.face),-hop);g.scale(u.face*(1-sq)*(u.hero?1.12:1.08),(1+sq)*(u.hero?1.12:1.08));g.rotate(u.mov?Math.sin(u.walk*.7)*.08:swing(u.atk)*.1);(HR[u.kind]||F[u.kind])(g,u,t);
  if(u.hit>.06&&!u.hero){g.globalAlpha=.55;g.globalCompositeOperation='source-over';e(g,0,-14,8,8,'#fff')}g.restore()}
 for(const s of B.shots){if(s.wait>0)continue;const dx=Math.cos(s.a||0),dy=Math.sin(s.a||0);if(s.k=='pip'||s.k=='mira'){e(g,s.x-dx*7,s.y-dy*7,2.6,2.6,s.k=='pip'?'#a8f0ff':'#ffe29a');e(g,s.x,s.y,4.6,4.6,s.k=='pip'?'#36a9d6':'#ffc845');e(g,s.x-1,s.y-1,1.8,1.8,'#fff')}else{const c=s.hero?'#43964a':COD,l=s.big?18:12;ln(g,s.x-dx*l,s.y-dy*l,s.x,s.y,s.big?4:2.6,c);p(g,[[s.x+dx*5,s.y+dy*5],[s.x-dy*3.6,s.y+dx*3.6],[s.x+dy*3.6,s.y-dx*3.6]],c)}}
 for(const f of B.fx){const k=f.t/f.d,o=1-(1-k)**3;g.save();
  if(f.k=='hit'){const r=(f.big?9:5.5);for(let i=0;i<4;i++){const a=i*TAU/4+.6;ln(g,f.x+Math.cos(a)*r*(.5+k),f.y+Math.sin(a)*r*(.5+k),f.x+Math.cos(a)*r*(1+k),f.y+Math.sin(a)*r*(1+k),2.6*(1-k*.6),f.hero?'#ffc845':COD)}}
  if(f.k=='blast'){g.globalAlpha=k<.5?1:2-2*k;e(g,f.x,f.y-4,f.r*o,f.r*o*.52,'#36a9d6');e(g,f.x,f.y-5,f.r*o*.72,f.r*o*.38,'#a8f0ff');e(g,f.x,f.y-6,f.r*o*.4*(1-k),f.r*o*.24*(1-k),'#fff');for(let i=0;i<8;i++){const a=i*TAU/8;e(g,f.x+Math.cos(a)*f.r*o*1.1,f.y-4+Math.sin(a)*f.r*o*.6-Math.sin(k*3)*12,3.4*(1-k),3.4*(1-k),'#36a9d6')}}
  if(f.k=='spin'){g.globalAlpha=1-k*k;g.strokeStyle='#ffffff';g.lineCap='round';for(let i=0;i<14;i++){const a=k*8-i*.17;g.lineWidth=9*(1-i/14);g.beginPath();g.ellipse(f.x,f.y-8,f.r,f.r*.58,0,a-.18,a);g.stroke()}}
  if(f.k=='die'){for(let i=0;i<(f.big?12:6);i++){const a=i/(f.big?12:6)*TAU+.4,r=(f.big?40:18)*o,s=(f.big?6:3.6)*(1-k);p(g,[[f.x+Math.cos(a)*r,f.y-10+Math.sin(a)*r*.7-s],[f.x+Math.cos(a)*r+s,f.y-10+Math.sin(a)*r*.7+s],[f.x+Math.cos(a)*r-s,f.y-10+Math.sin(a)*r*.7+s]],i%2?CO:COD)}}
  if(f.k=='heal'){g.globalAlpha=1-k;for(const d of[-9,9]){const x=f.u.x+d,y=f.u.y-14-k*22-(d>0?6:0);rr(g,x-1.4,y-4,2.8,8,1,'#2fae6d');rr(g,x-4,y-1.4,8,2.8,1,'#2fae6d')}}
  g.restore()}}
return{name:'C. Quân cờ',render,pix:false,ui:{panel:'#ffffff',edge:'#d9cfb8',ink:'#26304f',dim:'#8790a8',good:'#3d78e0',bad:CO,gold:'#e0a432',btn:'#ffc845',btnL:'#ffc845',btnInk:'#26304f',num:'#26304f',numO:'#fff8ea',font:'"Trebuchet MS","Segoe UI"'}}
})();
