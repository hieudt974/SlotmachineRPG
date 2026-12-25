import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
const page=await browser.newPage({viewport:{width:420,height:830}})
page.setDefaultTimeout(6000)
page.on('pageerror',err=>{console.error(err);process.exitCode=1})
page.on('console',msg=>console.log(msg.text().slice(0,130)))
await page.goto(pathToFileURL('RuneReels.html').href)
const click=async id=>page.locator('[data-act="'+id+'"]').first().click()
const save=()=>page.evaluate(()=>JSON.parse(localStorage.runeReels1))
await page.waitForTimeout(850)
await page.screenshot({path:'preview.png'})
console.log(await page.evaluate(()=>!!document.querySelector('canvas').getContext('webgl2')))
await click('team');await click('put1');await click('close')
await click('heroes');await click('upgrade');await click('close')
await click('summon');await click('pull');await click('close')
assert.equal((await save()).p.gems,200)
await click('play');await page.waitForTimeout(450);await page.screenshot({path:'field.png'})
await click('home');await click('play')
await click('speed');await click('speed')
for(let i=1;i<=5;i++){
 for(let j=0;j<3;j++){await click('roll');await page.waitForSelector('.spin',{state:'detached'})}
 await click('cell0');await click('cell1')
 await click('fight')
 await page.waitForSelector('.panel')
 console.log((await save()).state,i)
 if(i<5)await page.locator('[data-act^="core"]').first().click()
}
await click('finish');await click('next');await page.reload()
assert.equal((await save()).p.wins[0],2)
assert.equal((await save()).r.c,1)
}finally{await browser.close()}
