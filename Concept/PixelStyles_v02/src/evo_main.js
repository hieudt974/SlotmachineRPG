// Left: the real battle with Rowan in one form. Right: the four forms next to the art in the game now.
const now=new Image(),q=new URLSearchParams(location.search);let form=+(q.get('form')||1),flash=0,auto=!q.has('form'),play=!q.has('t');
const B=new Battle(),SW=1600,SH=1920;
const pose=(f,o)=>({kind:'rowan',form:f,atk:-1,mov:false,walk:0,seed:0,cast:0,face:1,hit:0,...o});
const[pc,pg]=mk(64,56);
function sprite(g,f,o,t,x,y,s,dark){const P=S1.PX,u=pose(f,o);P.clear();S1.draw(P,u,t);S1.finish(P);if(dark)P.flash('#1c1428');pg.clearRect(0,0,64,56);pg.putImageData(P.id,0,0);g.imageSmoothingEnabled=false;g.drawImage(pc,x-P.ox*s,y-P.oy*s,64*s,56*s)}
function label(g,s,x,y,z,c,al){g.font='600 '+z+'px "Segoe UI",system-ui,sans-serif';g.textAlign=al||'center';g.fillStyle=c||'#eeeaf2';g.fillText(s,x,y)}
function sheet(g,t){g.setTransform(1,0,0,1,0,0);g.fillStyle='#64634f';g.fillRect(0,0,SW,SH);const X=[210,560,850,1130,1490];
 ['Đang có trong game','8-bit: đứng yên','Vung lên','Chém','Bóng dáng'].forEach((s,i)=>label(g,s,X[i],60,30,'#f4e6c8'));
 for(let f=1;f<=4;f++){const y=84+f*445;g.fillStyle=f==form?'#747258':'#6b6a58';g.fillRect(16,y-428,SW-32,432);
  g.imageSmoothingEnabled=false;g.drawImage(now,(f-1)*100,0,100,79,X[0]-200,y-70-79*4+28,400,316);
  const S=10,Y=y-70;sprite(g,f,{},t,X[1],Y,S);sprite(g,f,{atk:.3},t,X[2],Y,S);const k=(t*.5+f*.2)%1;sprite(g,f,{atk:play?.4+k*.3:.53},t,X[3],Y,S);sprite(g,f,{},0,X[4]+10,Y,7,1);
  label(g,f+'. '+RW.names[f]+'  ·  từ level '+RW.lv[f],40,y-16,30,'#f4e6c8','left')}}
function battle(g){for(const u of B.units)if(u.kind=='rowan')u.form=form;frame(g,1,B);
 if(flash>0){const u=B.units.find(u=>u.kind=='rowan'),k=1-flash/.6;const[c,h]=[low2,g2];h.clearRect(0,0,180,320);for(let i=0;i<3;i++)ring(h,u.x/2,u.y/2-6,4+k*(16+i*5),(4+k*(16+i*5))*.8,i%2?'#ffffff':'#ffe07a',k<.6?2:1);if(k<.3)ellFlat(h,u.x/2,u.y/2-7,9,10,'#fff6e0');g.drawImage(c,0,0,1080,1920)}}
function set(f){form=f;flash=.6}
