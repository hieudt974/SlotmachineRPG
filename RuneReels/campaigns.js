import assert from 'node:assert/strict'
import {profile,newRun,matches,spin,settle,symbol,adjust,summon,absorb,growth,finish,offer,promote,price,prepare} from './engine.js'
import {army,step} from './combat.js'
const p=profile(),r=newRun()
assert.deepEqual(r.units,[])
assert.equal(r.group,'G')
assert.equal(army(p,r)[0].hp,45)
r.board=Array(9).fill(0)
assert.equal(matches(r.board).length,8)
assert.equal(settle(p,r),9)
assert.equal(settle(p,r),0)
assert.equal(r.units[8].t,4)
assert.equal(spin(p,r),false)
const b=newRun();b.board=[0,1,2,3,0,0,1,2,3];b.history.push({})
assert.equal(matches(b.board).length,0)
assert.equal(adjust(p,b,2),true)
assert.equal(b.units[0].h,0)
assert.equal(adjust(p,b,2),false)
const j=newRun();j.board=[6,6,6,0,2,3,1,4,5];settle(p,j)
assert.equal(j.units[0].name,'Jester')
const f=newRun()
const w=summon(p,f,0)
for(let i=0;i<4;i++){
 const v=summon(p,f,0);v.locked=true
 assert.equal(absorb(f,v.uid,w.uid),false)
 v.locked=false;absorb(f,v.uid,w.uid)
 if(!i){assert.equal(w.lv,2);assert.deepEqual(w.marks,[{name:'Buildup',lv:1,t:0}])}
}
assert.equal(f.evolve,w.uid)
promote(p,f,0);assert.equal(w.name,'Soldier')
for(let l of [29,30,31,199,200,201])assert.ok(growth(l+1).every((x,i)=>x>growth(l)[i]))
const d=newRun()
for(let n of [100,150,200]){assert.equal(price(d),n);spin(p,d)}
assert.ok(d.units.length);assert.equal(d.gold,0)
const copy=JSON.stringify(d)
assert.equal(spin(p,d),false);assert.equal(JSON.stringify(d),copy)
finish(p,d,false);assert.equal(d.lives,4)
spin(p,d);spin(p,d);assert.equal(d.offer.length,3);assert.ok(d.offer.every(i=>i<44))
d.w=5;finish(p,d,false);assert.ok(d.end)
for(let i=0;i<2;i++){
 const run=newRun();run.w=5;finish(p,run,true);run.w=10;finish(p,run,true);finish(p,run,true)
 assert.equal(run.award,i?6:12)
}
assert.equal(p.origin,18)
const boss=newRun();boss.w=10;prepare(boss);summon(p,boss,0)
const a=army(p,boss);assert.equal(a[1].hp,1900)
for(let tick=1;tick<=150;tick++)step(a,boss,tick)
assert.equal(a.filter(x=>x.letter==='W').length,2)
const rng=newRun(0,0,'Nudge',17)
let hits=0
for(let i=0;i<1000000;i++)if(matches(Array.from({length:9},()=>symbol(rng))).length)hits++
console.log('1M raw spins',hits/10000,'%')
assert.ok(Math.abs(hits/10000-22.7405)<.15)
console.log('GDD checks passed')
