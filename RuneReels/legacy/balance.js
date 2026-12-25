import {fresh,army,step,wave,roll,pick} from './engine.js'
for(let c=0;c<5;c++){
 for(const level of new Set([1,1+c,8])){
 let wins=[0,0,0,0,0]
 for(let i=0;i<40;i++){
 const p=fresh(),rank=[0,0,0,0,0],buff=[]
 p.lv=p.lv.map(x=>x?level:0)
 for(let w=1;w<=5;w++){
 const r=wave(c,w,rank,buff)
 while(r.coins>=r.price)roll(r)
 const a=army(p,r)
 let result
 for(let j=0;j<1000&&!result;j++)result=step(a,r,.05)
 if(result!=='win')break
 wins[w-1]++
 buff.push(pick([0,1,2,3,4,5,6,7].filter(i=>!buff.includes(i))))
 }
 }
 console.log('Campaign',c+1,'level',level,wins)
 }
}
