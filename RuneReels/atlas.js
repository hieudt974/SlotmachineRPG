// Export individual game textures from the four original sheets using Chrome's WebP encoder.
import {chromium} from 'playwright-core'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
mkdirSync('textures',{recursive:true})
const browser=await chromium.launch({channel:'chrome'})
try{
 const page=await browser.newPage()
 for(const name of ['heroes','enemies','maps','icons']){
  const parts=await page.evaluate(async([name,src])=>{
   const image=new Image();image.src=src;await image.decode()
   const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d')
   const icons='gold diamond helmet swords scroll chest_closed key_summon refresh heart star_gold gem energy role_tanker soul skull_boss gear'.split(' ')
   const results={}
   for(let i=0;i<({heroes:12,maps:6}[name]||16);i++){
    const map=name==='maps',size=map?512:Math.round(image.width/4),x=i%(map?3:4),y=Math.floor(i/(map?3:4))
    let box=[x*size,y*size,size,size],key
    if(map){key=i?'map'+(i-1):'home';box=[x*512+4,y*512+4,504,504]}
    if(name==='heroes')key='p'+i
    if(name==='enemies'){
      key='p'+(i+12)
      if(i===5)box=[314,314,281,312]
      if(i===6)box=[596,314,350,312]
    }
    if(name==='icons'){
      key=icons[i]
      const edges=[0,326,638,926,image.height]
      box=[x*size,edges[y],size,edges[y+1]-edges[y]]
    }
    canvas.width=canvas.height=map?504:name==='icons'?128:200
    ctx.imageSmoothingQuality='high'
    ctx.drawImage(image,...box,0,0,canvas.width,canvas.height)
    results[key]=canvas.toDataURL('image/webp',.92).split(',')[1]
   }
   return results
  },[name,'data:image/png;base64,'+readFileSync('chibi/'+name+'.png').toString('base64')])
  for(const [k,v] of Object.entries(parts))writeFileSync('textures/'+k+'.webp',Buffer.from(v,'base64'))
 }
}finally{await browser.close()}
