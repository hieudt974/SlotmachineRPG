const STY={a:A,b:Bk,c:C};
const low=document.createElement('canvas');low.width=W;low.height=H;const lg=low.getContext('2d');
/// One full frame of a style at 1080 x 1920 on g.
function frame(g,key,B){const S=STY[key],U=S.ui,t=B.t;g.save();g.setTransform(1,0,0,1,0,0);
 const sx=B.shake>0?Math.round(Math.sin(t*90)*1.5):0;
 if(S.pix){lg.clearRect(0,0,W,H);S.render(lg,B,t);g.imageSmoothingEnabled=false;g.drawImage(low,sx*3,0,1080,1920)}
 else{g.save();g.scale(3,3);g.translate(sx,0);S.render(g,B,t);g.restore()}
 numbers(g,B,S);hud(g,B,S);g.restore()}
function txt(g,s,x,y,size,c,al,font,w,o){g.font=(w||'700')+' '+size+'px '+font;g.textAlign=al||'left';g.textBaseline='middle';if(o){g.lineJoin='round';g.strokeStyle=o;g.lineWidth=size*.26;g.strokeText(s,x,y)}g.fillStyle=c;g.fillText(s,x,y)}
/// Only skills print a number, one per target, above the head.
function numbers(g,B,S){for(const n of B.nums){const k=n.t/.8,s=k<.12?lerp(1.5,1,k/.12):1;g.globalAlpha=k>.7?(1-k)/.3:1;txt(g,String(n.v),n.x*3,(n.y-k*14)*3,54*s,S.ui.num,'center',S.ui.font,S.pix?'400':'800',S.ui.numO);g.globalAlpha=1}}
function box(g,S,x,y,w,h,c,e){if(S.pix){g.fillStyle=e;g.fillRect(x+6,y,w-12,h);g.fillRect(x,y+6,w,h-12);g.fillStyle=c;g.fillRect(x+6,y+6,w-12,h-12)}else{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,Math.min(26,h/2));g.fill()}}
function hud(g,B,S){const U=S.ui,F=U.font,w=S.pix?'400':'800';
 // top: one line of text, one progress line
 if(S.pix){g.fillStyle=U.panel;g.fillRect(0,0,1080,126);g.fillStyle=U.edge;g.fillRect(0,126,1080,6)}else{g.fillStyle='rgba(80,66,40,.14)';g.beginPath();g.roundRect(24,30,1032,120,34);g.fill();g.fillStyle=U.panel;g.beginPath();g.roundRect(24,22,1032,120,34);g.fill()}
 const o=S.pix?0:18;g.fillStyle=U.ink;g.fillRect(48+o,40+o,14,46);g.fillRect(76+o,40+o,14,46);
 txt(g,'Wave 10/15',540,46+o,56,U.ink,'center',F,w);
 const boss=B.units.find(u=>u.kind=='boss'&&!u.dead),x0=300,bw=480,by=90+o;
 g.fillStyle=S.pix?'#00000055':'#e6e2d8';rrect(g,x0,by,bw,14,S);g.fillStyle=boss?U.bad:U.gold;rrect(g,x0,by,Math.max(14,bw*(boss?boss.hp/boss.max:B.kills/WAVES.length)),14,S);
 txt(g,'601',1032-o,46+o,46,U.ink,'right',F,w);g.fillStyle=U.dim;const cx=(S.pix?916:896)-o,cy=30+o;g.fillRect(cx,cy+10,42,26);for(let i=0;i<3;i++)g.fillRect(cx+i*16,cy,10,14);
 g.fillStyle=S.pix?'#00000055':'#e6e2d8';rrect(g,872-o,by,160,14,S);g.fillStyle=U.good;rrect(g,872-o,by,96,14,S);
 // bottom: the bag that used to hang over the field, foes left, speed
 const y=1770;if(S.pix){g.fillStyle=U.edge;g.fillRect(0,y,1080,6);g.fillStyle=U.panel;g.fillRect(0,y+6,1080,150)}else{g.fillStyle='#d8ccb2';g.fillRect(0,y,1080,150)}
 txt(g,'Còn '+B.left(),48,y+78,54,S.pix?U.ink:U.ink,'left',F==='Pixelta'?'"Trebuchet MS"':F,'700');
 for(let i=0;i<6;i++){const x=290+i*82;box(g,S,x,y+44,68,68,S.pix?'#00000040':'#fff',U.edge);const c=[U.gold,U.good,U.dim,U.bad,U.gold,U.dim][i];g.fillStyle=c;g.save();g.translate(x+34,y+78);if(i%3==0){g.rotate(Math.PI/4);g.fillRect(-13,-13,26,26)}else if(i%3==1){g.fillRect(-6,-18,12,36);g.fillRect(-18,-6,36,12)}else{g.beginPath();g.arc(0,0,17,0,TAU);g.fill()}g.restore()}
 box(g,S,836,y+30,196,96,U.btn,U.btnL);txt(g,'x1',934,y+80,58,U.btnInk||'#fff',"center",F,w)}
function rrect(g,x,y,w,h,S){if(S.pix)g.fillRect(x,y,w,h);else{g.beginPath();g.roundRect(x,y,w,h,h/2);g.fill()}}
function advance(B,s){for(let i=0,n=Math.round(s*60);i<n;i++)B.step(1/60)}
