import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import {fresh,wave} from './engine.js'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
 const page=await browser.newPage({viewport:{width:375,height:812},isMobile:true,hasTouch:true})
 page.setDefaultTimeout(10000)
 page.on('pageerror',error=>{console.error(error);process.exitCode=1})
 const url=pathToFileURL('RuneReels.html').href
 const load=async(p,r)=>{
  await page.evaluate(data=>localStorage.setItem('runeReels1',JSON.stringify(data)),{p,r,state:'ready'})
  await page.reload();await tap('play')
 }
 const read=()=>page.evaluate(()=>JSON.parse(localStorage.runeReels1))
 const tap=id=>page.locator('[data-act="'+id+'"]').first().tap()
 await page.goto(url)
 const p=fresh();p.speed=4
 await load(p,wave(4,5))
 await tap('fight');await page.waitForSelector('.panel')
 assert.equal((await read()).state,'loss')
 await tap('restart');assert.equal((await read()).r.w,1)
 console.log('Loss and retry passed')
 p.lv=p.lv.map(l=>l*9)
 await load(p,wave())
 for(let c=0;c<5;c++){
  assert.equal((await read()).r.c,c)
  for(let w=1;w<=5;w++){
   await tap('roll')
   await page.waitForSelector('.spin',{state:'detached'})
   assert.ok(Math.abs(await page.locator('main').evaluate(el=>el.getBoundingClientRect().x))<1);if(c===4&&w===5){await page.waitForTimeout(1200);await page.screenshot({path:'boss.png'})}
   await tap('fight')
   if(w===1&&c===0){
    await page.waitForTimeout(300);await page.screenshot({path:'combat.png'})
    await tap('menu');await tap('close')
   }
   await page.waitForSelector('.panel')
   let d=await read()
   assert.equal(d.state,w<5?'core':'win')
   if(w<5)await tap('core'+[0,2,1,7,3,5,4,6].find(i=>d.r.options.includes(i)))
  }
  await tap('finish')
  const d=await read()
  assert.equal(d.p.wins[c],2)
  await tap('next');await tap('home');await tap('loot');await tap('claim'+c)
  assert.equal((await read()).p.gold,d.p.gold)
  await tap('close');await tap('play')
  console.log('Campaign',c+1,'passed')
 }
}finally{await browser.close()}

