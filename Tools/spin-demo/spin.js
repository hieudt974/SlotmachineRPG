const $=s=>document.querySelector(s), board=$('#board'), ctx=board.getContext('2d')
ctx.imageSmoothingEnabled=false
const logo=$('#title'), g=logo.getContext('2d')
const letters={S:'f888f111f',L:'88888888f',O:'699999996',T:'f66666666',B:'e999e999e',A:'6999f9999',E:'f888e888f',R:'e999ea999'}
;[...'SLOT BATTLER'].forEach((ch,j)=>{
  if(ch===' ')return
  ;[...letters[ch]].forEach((h,y)=>{
    for(let x=0;x<4;x++)if(parseInt(h,16)&(8>>x)){
      g.fillStyle='#742e36';g.fillRect(j*11+x*2,y+1,2,2)
      g.fillStyle=j<4?(y<5?'#fff5d9':'#dfd5ef'):(y<5?'#ffdf64':'#ffa635')
      g.fillRect(j*11+x*2,y,2,1)
    }
  })
})
const heroes=['knight','bow','axe','mage','heal'].map(n=>{
  const img=new Image();img.src='art/hero_'+n+'.png';return img
})
const cases=[
 ['Bất ngờ','Trộn các kịch bản','101010101','#ccafff'],
 ['Suýt trúng','Hai ô khớp, cột cuối hụt','000110000','#ff947d','012334142'],
 ['Trúng một đường','Chốt hàng ngang ở nhịp cuối','000111000','#ffce52','012333142'],
 ['Trúng ba đường','Sáng lần lượt từng đường','111010101','#ffce52','000101200'],
]
const lines=[[0,3,6],[1,4,7],[2,5,8],[0,1,2],[3,4,5],[6,7,8],[0,4,8],[6,4,2]]
const hits=b=>lines.filter(([a,c,d])=>b[a]===b[c]&&b[c]===b[d])
const pairs=b=>lines.slice(3).filter(([a,c])=>b[a]===b[c])
let selected=1,modern=true,busy=false,last=0,sound=true,audio
function press(el,v){el.setAttribute('aria-pressed',v)}
cases.forEach(([name,hint,mask,tone],i)=>{
  const btn=document.createElement('button')
  btn.className='choice';press(btn,i===selected)
  btn.innerHTML='<div class="grid" style="--tone:'+tone+'">'+[...mask].map(n=>'<i class="'+(+n?'on':'')+'"></i>').join('')+'</div><div>'+name+'<small>'+hint+'</small></div>'
  btn.onclick=()=>{selected=i;document.querySelectorAll('.choice').forEach((b,j)=>press(b,i===j))}
  $('#choices').append(btn)
})
const modes=document.querySelectorAll('.modes button')
modes.forEach((btn,i)=>btn.onclick=()=>{modern=!!i;modes.forEach((b,j)=>press(b,i===j))})
$('#sound').onclick=()=>{sound=!sound;press($('#sound'),sound);$('#waves').style.opacity=sound?1:0}
function fx(freq,end,len=.08,volume=.07,type='triangle'){
  if(!sound||!audio)return
  const t=audio.currentTime,o=audio.createOscillator(),v=audio.createGain()
  o.type=type;o.frequency.value=freq;o.frequency.exponentialRampToValueAtTime(end,t+len)
  v.gain.value=volume;v.gain.exponentialRampToValueAtTime(.0001,t+len)
  o.connect(v).connect(audio.destination);o.start();o.stop(t+len)
}
function rect(x,y,w,h,color){ctx.fillStyle=color;ctx.fillRect(Math.round(x),Math.round(y),w,h)}
function panel(x,y,w,h,...colors){colors.forEach((c,i)=>rect(x+i,y+i,w-2*i,h-2*i,c))}
const ink='#170f22',gold='#ffbd43',cream='#fff2a3'
let sweep=1, glow=1
let b='031214403',offset=[0,0,0], lit=[],win=[],message='SẴN SÀNG',focus=false,particles=[],bounce=0
function status(s){message=s;$('#live').textContent=s}
function burst(i){
 for(let j=0;j<26;j++)particles.push({x:51+i%3*60,y:80+Math.floor(i/3)*50,v:Math.random()*6-3,u:Math.random()*-6,t:performance.now(),c:[cream,gold,'#fff','#ffda52'][j%4]})
}
function draw(t){
 ctx.clearRect(0,0,222,230)
 panel(4,7,214,219,ink,ink,'#723436','#ad5529','#f19834','#ffe87a',gold,'#9b4526','#592838')
 panel(9,3,204,38,ink,ink,'#a04c29',gold,cream,'#cc7326','#612439','#341b35')
 panel(25,10,172,24,'#9f4a31','#22152b')
 ctx.textAlign='center';ctx.font='900 12px Arial';ctx.fillStyle=focus||win.length?'#ffe768':'#ffe4a2'
 ctx.fillText(message,111,26,164)
 for(const x of [17,205])for(const y of [15,26,214]){
   panel(x-4,y-4,9,9,'#351832','#af502b',gold,cream)
 }
 panel(13,47,196,166,ink,'#e79535','#401f30',ink)
 for(let i=0;i<17;i++)for(const y of [43,217]){
   const x=23+i*11,bright=(i+Math.floor(t/(busy?75:300)))%4<2
   rect(x,y,5,4,'#4c2230');rect(x+1,y,3,3,bright?cream:'#df772a')
 }
 // Three independent strips, clipped to the reel windows.
 for(let c=0;c<3;c++){
   const x=21+c*60
   ctx.save();ctx.beginPath();ctx.rect(x,55,60,150);ctx.clip()
   for(let r=-1;r<=3;r++){
     let k=Math.floor(offset[c]/50),row=((r-k)%3+3)%3,i=row*3+c
     let y=55+r*50+offset[c]-k*50
     if(y>=205||y+50<=55)continue
     const confirmed=win.some(line=>line.includes(i))
     const active=confirmed||lit.includes(i)
     panel(x,y,60,50,ink,'#965644','#e7ad6b','#fff5c8','#ffe5ac')
     rect(x+4,y+41,52,5,'#f4cd92')
     if(active){
       ctx.globalAlpha=glow
       rect(x+4,y+4,52,42,'#fff584')
       rect(x+4,y+41,52,5,'#ffd64e')
       const col='#ffb31a'
       for(const d of [1,2,3]){ctx.strokeStyle=col;ctx.strokeRect(x+d+.5,Math.round(y)+d+.5,59-d*2,49-d*2)}
       ctx.globalAlpha=1
     }
     let id=r-k>2?(r-k+c*2)%5:+b[i]
     const pulse=bounce && win.at(-1)?.includes(i) ? bounce*6 : 0
     const size=active?42+Math.round(glow*(4+pulse)):42
     rect(x+17,y+40,26,3,'#bd804e77')
     if(heroes[id].naturalWidth)ctx.drawImage(heroes[id],x+30-size/2,Math.round(y+24-size/2),size,size)
     if(focus&&!active&&c!==2){
       ctx.globalAlpha=glow
       rect(x,y,60,50,'#26122ca6')
       ctx.globalAlpha=1
     }
   }
   ctx.restore()
 }
 win.forEach(([a,,d],j)=>{
   ctx.beginPath();ctx.moveTo(51+a%3*60,80+Math.floor(a/3)*50);const progress=j===win.length-1?sweep:1
   ctx.lineTo(51+(a%3+(d%3-a%3)*progress)*60,80+(Math.floor(a/3)+(Math.floor(d/3)-Math.floor(a/3))*progress)*50)
   ctx.lineCap='round'
   for(const [width,color] of [[5,'#ed9417'],[2,'#fffad9']]){
     ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()
   }
 })
 particles=particles.filter(p=>t-p.t<650)
 for(const p of particles){const f=(t-p.t)/18;rect(p.x+p.v*f,p.y+p.u*f+.18*f*f,2,3,p.c)}
 requestAnimationFrame(draw)
}
requestAnimationFrame(draw)
function animate(ms,step=()=>{}){
 return new Promise(resolve=>{
   const start=performance.now()
   function frame(now){
     let f=Math.min(1,Math.max(0,(now-start)/ms))
     step(f)
     if(f===1)resolve();else requestAnimationFrame(frame)
   }
   requestAnimationFrame(frame)
 })
}
async function spin(repeat=false){
 if(busy)return
 busy=true
 if(window.AudioContext){audio??=new AudioContext();audio.resume()}
 const id=repeat?last:selected||1+Math.floor(Math.random()*cases.length)
 last=id
 const initial=id===cases.length?'012430124':cases[id][4]
 const pending=pairs(initial),wins=hits(initial),hold=pending.length>0
 const slow=modern&&hold
 const stops=modern?[490,840,hold?3140:1180]:[200,300,hold?650:400]
 const controls=document.querySelectorAll('button:not(#sound)')
 controls.forEach(btn=>btn.disabled=true)
 $('#spin span').textContent='ĐANG QUAY'
 win=[];lit=[];particles=[];status('ĐANG QUAY')
 fx(110,550,.17)
 if(modern)await animate(85,f=>offset.fill(-6*Math.sin(f*Math.PI)))
 b=initial
 let stopped=0,tick=0,previousCell
 await animate(stops[2]+100,f=>{
   const t=f*(stops[2]+100)
   if(t>=tick&&t<(slow?stops[1]:stops[2])){
     fx(670,230,.035,.028,'square')
     tick=t+62
   }
   stops.forEach((end,c)=>{
     const left=end-t
     if(c===2&&slow){
       // Twelve symbols after reel two locks. Match speed at the transition.
       const u=Math.max(0,left)/(stops[2]-stops[1])
       offset[c]=-600*(u>1?1+2.3*(u-1):u**2.3)
       const cell=Math.ceil(-offset[c]/50)
       if(cell>0&&cell<12&&cell!==previousCell)fx(620,140,.095,.055,'square')
       previousCell=cell
     }else{
       offset[c]=left>0?-left*(modern?.65:1):left>-100?-6*Math.sin(left*Math.PI/100):0
     }
     if(left<=0&&stopped===c){
       stopped++;fx(240+c*80,55,.14,.19,'triangle')
       if(modern&&c<2&&wins.includes(lines[c])){
         win.push(lines[c]);sweep=1
         status('TRÚNG '+win.length+' ĐƯỜNG')
         fx(640,1450,.24,.11)
         lines[c].forEach(burst)
       }
       if(slow&&c<2){
         // Reveal each part of a potential line on its own reel stop.
         lit=[...new Set(pending.flatMap(line=>line.slice(0,c+1)))]
         if(c===1){
           focus=true
           status(win.length?'ĐÃ TRÚNG '+win.length+' • CHỜ THÊM':'CHỜ CỘT CUỐI')
         }
       }
       if(c===2&&slow)status(wins.length>win.length?'TRÚNG!':win.length?'TRÚNG '+win.length+' ĐƯỜNG':'SUÝT TRÚNG')
     }
   })
 })
 if(!wins.length){
   status(hold?'SUÝT TRÚNG':'KHÔNG TRÚNG')
   if(slow)await animate(220)
   fx(205,62,.32)
   if(slow)await animate(380,f=>glow=1-f)
   else await animate(230)
   focus=false;lit=[];glow=1
 }else{
   focus=false;lit=[]
   for(const line of wins){
     if(win.includes(line))continue
     sweep=0;win.push(line);status('TRÚNG '+win.length+' ĐƯỜNG')
     fx(480+win.length*160,1450,.24,.11)
     if(modern)line.forEach(burst)
     await animate(modern?560:300,f=>{sweep=Math.min(1,f*2.3);bounce=Math.sin(f*Math.PI)})
     bounce=0
   }
 }
 controls.forEach(btn=>btn.disabled=false)
 $('#spin span').textContent='QUAY'
 busy=false
}
$('#spin').onclick=()=>spin()
$('#replay').onclick=()=>spin(true)
window.addEventListener('keydown',e=>{
 if(e.code==='Space'&&!e.repeat&&e.target===document.body){e.preventDefault();spin()}
})


