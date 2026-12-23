/* ---------- shared pixel effects, drawn with whole pixels ---------- */
function hspan(g,x,y,w){g.fillRect(Math.round(x),Math.round(y),Math.round(w),1)}
function ellFlat(g,x,y,rx,ry,c){g.fillStyle=c;for(let j=-Math.floor(ry);j<=ry;j++){const w=Math.round(rx*Math.sqrt(Math.max(0,1-(j/(ry+.5))**2)));hspan(g,x-w,y+j,w*2+1)}}
function ring(g,x,y,rx,ry,c,w){g.fillStyle=c;const n=Math.ceil(rx*7);for(let i=0;i<n;i++){const a=i/n*TAU;g.fillRect(Math.round(x+Math.cos(a)*rx),Math.round(y+Math.sin(a)*ry),w||1,w||1)}}
function dash(g,x,y,rx,ry,c){g.fillStyle=c;for(let i=0;i<96;i++){if(i%8>4)continue;const a=i/96*TAU;g.fillRect(Math.round(x+Math.cos(a)*rx),Math.round(y+Math.sin(a)*ry),2,1)}}
function pline(g,x0,y0,x1,y1,w,c){g.fillStyle=c;const n=Math.ceil(Math.hypot(x1-x0,y1-y0));for(let i=0;i<=n;i++)g.fillRect(Math.round(lerp(x0,x1,i/n)-w/2),Math.round(lerp(y0,y1,i/n)-w/2),w,w)}
function pixFx(g,B,C){
 for(const s of B.shots){if(s.wait>0)continue;const c=C.shot[s.k]||C.shot.fern,dx=Math.cos(s.a||0),dy=Math.sin(s.a||0);
  if(s.k=='pip'||s.k=='mira'){ellFlat(g,s.x-dx*6,s.y-dy*6,2,2,c[1]);ellFlat(g,s.x,s.y,3,3,c[1]);ellFlat(g,s.x,s.y,1.6,1.6,c[0])}
  else{const l=(s.big?15:9)*(C.len||1);pline(g,s.x-dx*l,s.y-dy*l,s.x,s.y,C.len?1+!!s.big:s.big?3:2,c[1]);pline(g,s.x-dx*4*(C.len||1),s.y-dy*4,s.x+dx*3*(C.len||1),s.y+dy*3*(C.len||1),C.len?1:2,c[0])}}
 for(const f of B.fx){const k=f.t/f.d;
  if(f.k=='hit'){const r=(f.big?9:5)*(.5+k*.8),c=f.hero?C.hit:C.hitF;g.fillStyle=c;for(let i=0;i<4;i++){const a=i*TAU/4+.6;pline(g,f.x+Math.cos(a)*r*.5,f.y+Math.sin(a)*r*.5,f.x+Math.cos(a)*r*1.3,f.y+Math.sin(a)*r*1.3,k<.5?2:1,c)}}
  if(f.k=='blast'){const e=1-(1-k)**3;{ring(g,f.x,f.y,f.r*e,f.r*e*.5,C.blast[0],k<.5?2:1);for(let i=0;i<9;i++){const a=i*.9;ellFlat(g,f.x+Math.cos(a)*f.r*.6,f.y+Math.sin(a)*f.r*.3-k*f.r*.7,f.r*.09*(1-k)+.6,f.r*.09*(1-k)+.6,i%2?C.blast[0]:C.blast[1])}}}
  if(f.k=='spin'){const a0=k*TAU*1.4;for(let w=0;w<3;w++){g.fillStyle=C.spin;for(let i=0;i<46*(1-k*.5);i++){const a=a0-i*.075;g.fillRect(Math.round(f.x+Math.cos(a)*(f.r-w*2-i*.12)),Math.round(f.y-8+Math.sin(a)*(f.r-w*2)*.6),i<18?3:1,i<18?2:1)}}}
  if(f.k=='die'){const n=f.big?16:7;for(let i=0;i<n;i++){const a=i/n*TAU+i,r=(f.big?34:15)*(1-(1-k)**2);const s=(f.big?6:3.4)*(1-k);if(s>.6)ellFlat(g,f.x+Math.cos(a)*r,f.y-10+Math.sin(a)*r*.7-k*6,s,s,C.die[i%C.die.length])}}
  if(f.k=='heal'){g.fillStyle=C.heal;for(let i=0;i<3;i++){const z=C.len?.5:1,x=Math.round(f.u.x+(i*10-10)*z),y=Math.round(f.u.y-(10+k*24+(i%2)*7)*z);if(k<.8){if(C.len){g.fillRect(x,y-1,1,3);g.fillRect(x-1,y,3,1)}else{g.fillRect(x-1,y-3,2,6);g.fillRect(x-3,y-1,6,2)}}}}}}
/// A bar shows only on a unit that is hurt, below its feet, where it never covers a face.
function bars(g,B,C){for(const u of B.units){if(u.dead||u.kind=='boss'||u.hp>=u.max)continue;const w=u.kind=='elite'?34:18,x=Math.round(u.x-w/2),y=Math.round(u.y+5);g.fillStyle=C.back;g.fillRect(x-1,y-1,w+2,4);g.fillStyle=u.hero?C.hero:C.foe;g.fillRect(x,y,Math.max(1,Math.round(w*u.hp/u.max)),2)}}
