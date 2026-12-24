import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {profile,newRun,summon} from './engine.js'
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
 const page=await browser.newPage({viewport:{width:420,height:830},hasTouch:true,isMobile:true})
 page.setDefaultTimeout(7000)
 page.on('pageerror',e=>{console.error(e);process.exitCode=1})
 const tap=id=>page.locator('[data-act="'+id+'"]').first().tap()
 const snap=async(name,ms=250)=>{await page.waitForTimeout(ms);await page.screenshot({path:name+'.png'})}
 const read=()=>page.evaluate(()=>JSON.parse(localStorage['rune-summon-v1']))
 const load=async(p,r)=>{
  await page.evaluate(data=>localStorage.setItem('rune-summon-v1',JSON.stringify(data)),{p,r})
  await page.reload();await tap('play')
 }
 await page.goto(pathToFileURL('RuneReels.html').href)
 await snap('preview')
 const p=profile(),r=newRun(0,0,'Nudge',2)
 await load(p,r);await snap('field',500)
 assert.equal((await read()).r.units.length,0)
 for(let i=0;i<3;i++){await tap('roll');await page.waitForSelector('.spin',{state:'detached'})}
 await snap('summon',200);assert.equal((await read()).r.units.length,1)
 await tap('home');await page.reload();await tap('play')
 await tap('fight');await snap('combat',1250)
 await tap('continue')
 await tap('roll');await page.waitForSelector('.spin',{state:'detached'})
 await tap('roll');await page.waitForSelector('[data-act^=pick]');await snap('draft')
 const offer=(await read()).r.offer
 await page.reload();assert.deepEqual((await read()).r.offer,offer)
 await tap('pick'+offer[0])
 const trial=newRun();summon(p,trial,0);summon(p,trial,0)
 await load(p,trial);await tap('unit1');await tap('donor1');await tap('unit2');await tap('abs2')
 assert.equal((await read()).r.units[0].lv,2)
 trial.w=10;trial.group='B';for(let h of [1,2,3])summon(p,trial,h)
 await load(p,trial);await tap('fight');await snap('boss',1800)
 await tap('pause');await tap('close')
 await page.waitForTimeout(4200);await snap('wolves')
 console.log('Smoke tests complete')
}finally{await browser.close()}
