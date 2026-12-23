// node record.mjs : ../video/<style>.mp4, 720 x 1280, 30 fps, the three styles at the same time
import http from 'http';import fs from 'fs';import os from 'os';import path from 'path';import{spawn}from'child_process';import{fileURLToPath}from'url';
const here=path.dirname(fileURLToPath(import.meta.url)),out=path.join(here,'../video');fs.mkdirSync(out,{recursive:true});
const FROM=5,SEC=36,FPS=30,EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const html=fs.readFileSync(path.join(here,'../battle_styles_demo.html'),'utf8').replace('</body>',`<script>addEventListener('load',async()=>{const k=q.get('rec');if(!k)return;await document.fonts.load('20px Pixelta');play=false;cv=[];const B2=new Battle();advance(B2,${FROM});
const c=document.createElement('canvas');c.width=1080;c.height=1920;const g=c.getContext('2d');const s=document.createElement('canvas');s.width=720;s.height=1280;const h=s.getContext('2d');h.imageSmoothingQuality='high';
for(let i=0;i<${SEC*FPS};i++){B2.step(1/60);B2.step(1/60);frame(g,k,B2);h.drawImage(c,0,0,720,1280);const b=await new Promise(r=>s.toBlob(r,'image/jpeg',.95));await fetch('/f/'+k,{method:'POST',body:b})}await fetch('/end/'+k,{method:'POST'})})</script></body>`);
const ff={},kids={};let left=3;
const srv=http.createServer(async(q,r)=>{const[,a,k]=q.url.split('?')[0].split('/');if(q.method=='GET'){r.setHeader('content-type','text/html; charset=utf-8');return r.end(html)}
 const b=[];for await(const c of q)b.push(c);if(a=='f'){if(!ff[k].stdin.write(Buffer.concat(b)))await new Promise(s=>ff[k].stdin.once('drain',s));r.end()}else{r.end();ff[k].stdin.end();ff[k].on('close',c=>{console.log(k,'ffmpeg',c);kids[k].kill();if(!--left)process.exit()})}}).listen(0,'127.0.0.1',()=>{
 for(const[k,n]of[['a','A_dang_manh'],['b','B_sang_va_toi'],['c','C_quan_co']]){ff[k]=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-threads','3','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',path.join(out,n+'.mp4')],{stdio:['pipe','inherit','inherit']});
  kids[k]=spawn(EDGE,['--headless=new','--disable-gpu','--user-data-dir='+fs.mkdtempSync(path.join(os.tmpdir(),'rec')),`http://127.0.0.1:${srv.address().port}/?rec=${k}`],{stdio:'ignore'})}});
