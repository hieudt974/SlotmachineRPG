import {profile,newRun,spin,adjust,absorb,finish,price,lines,promote,matches} from './engine.js'
import {army,step} from './combat.js'
const results=Array(11).fill(0)
for(let i=0;i<80;i++){
 const p=profile(),r=newRun(0,0,'Nudge',i)
 for(let w=1;w<=10;w++){
  while(r.gold>=price(r)){
   if(!spin(p,r))throw Error('blocked')
   if(r.offer){r.cores.push(r.offer[0]);r.offer=null}
   if(r.uses)for(let c=0;c<3;c++){
    let b=r.board.slice();b[c+6]=b[c+3];b[c+3]=b[c];b[c]=-1
    if(matches(b).some(m=>!r.paid.includes(m.i))||price(r)>r.gold&&c===2){adjust(p,r,c);break}
   }
   while(r.units.length>5){
    absorb(r,r.units.at(-1).uid,r.units[0].uid)
    while(r.evolve)promote(p,r,0)
   }
  }
  const a=army(p,r)
  let outcome
  for(let t=1;t<=3600&&!outcome;t++)outcome=step(a,r,t)
  if(!outcome)throw Error('stalled')
  finish(p,r,outcome==='win')
  results[w]+=+(outcome==='win')
  if(r.end)break
 }
}
console.log('Wins by wave • 80 fresh runs',results.slice(1))
