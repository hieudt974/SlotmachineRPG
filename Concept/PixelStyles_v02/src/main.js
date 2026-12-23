// The stage is the real one: Camp 6 ground, wall and HUD out of the game. Only the unit layer changes with the style.
const STY={1:S1,2:S2,3:S3},stage=new Image(),bag=new Image();
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]};
const[low1,g1]=mk(W,H),[low2,g2]=mk(W/2,H/2);
const FXC={shot:{fern:['#ffffff','#a5683a'],turret:['#fff0b0','#f0a030'],power:['#ffffff','#7ee06a'],pip:['#ffffff','#58c8f8'],mira:['#ffffff','#ffc83c'],archer:['#ffe0c0','#e0463c']},hit:'#ffffff',hitF:'#ffb060',blast:['#ffffff','#a8ecff','#4a9cf0'],spin:'#ffffff',die:['#8a8098','#b8b0c0','#6a6078'],heal:'#9cf07a'};
function units(g,B,S){const s=S.scale,t=B.t,X=v=>v/s;
 const V=s==1?B:{shots:B.shots.map(o=>({...o,x:X(o.x),y:X(o.y)})),fx:B.fx.map(f=>({...f,x:X(f.x),y:X(f.y),r:X(f.r||0),u:f.u&&{x:X(f.u.x),y:X(f.u.y)}}))};
 for(const u of B.units){if(u.dead)continue;const r=(u.kind=='boss'?30:u.kind=='elite'?19:u.kind=='spear'?13:11)/s,x=X(u.x),y=X(u.y)+1;ellFlat(g,x,y,r,r*.36,'#4a4940');ring(g,x,y,r,r*.36,u.hero?'#6cc8f0':'#e8504a');if(u.cast)ring(g,x,y,r+3/s,r*.36+2/s,'#ffe07a',s==1?2:1)}
 for(const f of V.fx){const k=f.t/f.d;if(f.k=='blast'&&k<.6){const e=1-(1-k)**3;ellFlat(g,f.x,f.y,f.r*e,f.r*e*.5,FXC.blast[2]);if(k<.35)ellFlat(g,f.x,f.y,f.r*e*.7,f.r*e*.35,FXC.blast[1])}if(f.k=='aim')dash(g,f.x,f.y,f.r,f.r*.5,'#ffe9a8');if(f.k=='heal')ring(g,f.u.x,f.u.y,(7+k*10)/s,(3+k*4)/s,'#c8ffb0')}
 for(const u of B.units.slice().sort((a,b)=>a.y-b.y)){const P=S.pix(u);P.clear();S.draw(P,u,t);S.finish(P);if(u.hit>.06&&!u.hero)P.flash('#fff6e0');if(u.dead)P.dissolve(u.dead/.4);P.blit(g,X(u.x),X(u.y),u.face<0)}
 pixFx(g,V,s==1?FXC:{...FXC,len:.6});
 for(const u of B.units){if(u.dead||u.hp>=u.max||u.kind=='boss')continue;const w=s==1?(u.kind=='elite'?34:18):(u.kind=='elite'?18:10),h=s==1?2:1,x=Math.round(X(u.x)-w/2),y=Math.round(X(u.y)+(s==1?6:3));g.fillStyle='#1c1428';g.fillRect(x-1,y-1,w+2,h+2);g.fillStyle=u.hero?'#6cc850':'#e8504a';g.fillRect(x,y,Math.max(1,Math.round(w*u.hp/u.max)),h)}}
function txt(g,s,x,y,size,c,al,o){g.font=size+'px Pixelta';g.textAlign=al||'left';g.textBaseline='middle';if(o){g.lineJoin='round';g.strokeStyle=o;g.lineWidth=size*.26;g.strokeText(s,x,y)}g.fillStyle=c;g.fillText(s,x,y)}
function frame(g,key,B){const S=STY[key],s=S.scale,[c,lg]=s==1?[low1,g1]:[low2,g2],sx=B.shake>0?Math.round(Math.sin(B.t*90)*1.5)*3:0;
 g.setTransform(1,0,0,1,0,0);g.imageSmoothingEnabled=false;g.drawImage(stage,0,0);lg.clearRect(0,0,c.width,c.height);units(lg,B,S);g.drawImage(c,sx,0,1080,1920);g.drawImage(stage,0,0,1080,150,0,0,1080,150);
 for(const n of B.nums){const k=n.t/.8,z=k<.12?lerp(1.5,1,k/.12):1;g.globalAlpha=k>.7?(1-k)/.3:1;txt(g,String(n.v),n.x*3,(n.y-k*14)*3,54*z,S.num,'center','#1c1428');g.globalAlpha=1}
 const boss=B.units.find(u=>u.kind=='boss'&&!u.dead);if(boss){g.fillStyle='#1c1428';g.fillRect(300,162,480,24);g.fillStyle='#e8504a';g.fillRect(306,168,468*boss.hp/boss.max,12)}
 g.fillStyle='rgb(44,37,63)';g.fillRect(24,1794,500,110);txt(g,'Enemies left: '+B.left(),30,1846,42,'#f4e6c8');
 g.drawImage(bag,0,0,198,22,360,1824,396,44)}
function advance(B,s){for(let i=0,n=Math.round(s*60);i<n;i++)B.step(1/60)}
