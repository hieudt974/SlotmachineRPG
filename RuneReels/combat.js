import {growth,paths} from './engine.js'
import {heroes} from './legacy/engine.js'
const groups=[[12,16,18,21,17],[17,12,19,14,25],[14,13,21,17,24],[16,23,20,22,26],[22,17,20,23,27],[23,19,24,26,27]]
export const goods=[['Khiên','Khiên đầu trận'],['Sách huấn luyện','Sức tấn công'],['Giáp','Máu tối đa']]
export function factions(r){
 const sets={}
 for(const u of r.units)if(u.faction)(sets[u.faction]??=new Set()).add(u.name)
 return Object.fromEntries(Object.entries(sets).map(([k,v])=>[k,v.size]))
}
// The GDD only supplies the first ten encounter groups. Later waves reuse the sequence in test mode.
function monster(r,letter,i,n){
 const boss=letter==='B',tier=Math.min(3,Math.floor(r.w/10))
 const [hp,dmg]=({G:[45,6],T:[55,10],O:[220,13],A:[130,12],W:[60,7],B:[[1900,20],[1900,20],[5900,28],[14000,34]][tier]})[letter]
 const id=letter==='W'?17:groups[r.c]['GTOAB'.indexOf(letter)]
 const factor=r.c===0?1:1+.255*r.c
 const extra=Math.max(0,r.w-30)
 const max=hp*factor*1.036**extra
 return {id,foe:true,big:boss,letter,x:210+(i-(n-1)/2)*82,y:boss?160:122+i%2*46,hp:max,max,dmg:dmg*factor*1.018**extra,range:boss&&tier===3?125:37,period:letter==='T'?.7:1,shield:0,cd:.3,atk:0,dir:i>=n/2?-1:1,attacks:0}
}
export function army(p,r){
 const f=p.crest?factions(r):{}
 const item=i=>(r.items[i]||0)+(r.items[i]&&f.Engineer>=(i===1?3:2)?1:0)
 const a=r.units.map(u=>{
  const [,,baseHp,baseDmg,range]=heroes[u.id],g=growth(u.lv)
  const mult=1+.105*(Math.min(4,u.t)+u.stars-1),emp=u.faction==='Empire'?f.Empire:0,tribe=u.faction==='Tribe'?f.Tribe:0
  const hp=baseHp*g[0]*mult*(1+(u.trait[0]==='HP'?u.trait[1]/100:0)+.35*item(2))
  const dmg=baseDmg*g[1]*mult*(1+.25*item(1)+(u.faction==='Outlaw'&&f.Outlaw>=6?.6:0))
  const speed=g[2]*(1+(u.trait[0]==='AS'?u.trait[1]/100:0)+(tribe>=6?.3:tribe>=4?.16:tribe>=2?.08:0))
  const shield=hp*((emp>=6?.35:emp>=4?.2:emp>=2?.1:0)+item(0)*.1)
  return {...u,hp,max:hp,dmg,range,shield,period:([7,11].includes(u.id)?.65:.94)/speed,cd:.18,dir:u.x>210?-1:1,atk:0,attacks:0,dealt:0,marks:[paths[u.base][6],...u.marks.map(m=>m.name)]}
 })
 return a.concat([...r.group].map((letter,i)=>monster(r,letter,i,r.group.length)))
}
const dist=(u,v)=>Math.hypot(u.x-v.x,u.y-v.y)
export function step(a,r,tick,fx=()=>{}){
 const dt=1/30
 const living=()=>a.filter(x=>x.hp>0)
 function strike(u,v,h,skill){
  let dealt=Math.min(v.hp+v.shield,h),block=Math.min(h,v.shield)
  v.shield-=block;v.hp-=h-block
  if(!u.foe)u.dealt+=dealt
  if(u.marks?.includes('Lifesteal'))u.hp=Math.min(u.max,u.hp+dealt*.2)
  fx(u,v,dealt,skill)
 }
 for(const u of living()){
  if(u.hp<=0)continue
  u.walk=false;u.atk-=dt;u.cd-=dt
  const targets=living().filter(v=>v.foe!==u.foe).sort((x,y)=>dist(u,x)-dist(u,y))
  const v=targets[0]
  if(!v)return u.foe?'loss':'win'
  const d=dist(u,v)
  if(Math.abs(v.x-u.x)>3)u.dir=Math.sign(v.x-u.x)
  if(d>Math.max(u.range,u.big||v.big?55:40)){
   u.walk=true;u.x+=(v.x-u.x)/d*75*dt;u.y+=(v.y-u.y)/d*75*dt
  }else if(u.cd<=0){
   u.aimX=(v.x-u.x)/(d||1);u.aimY=(v.y-u.y)/(d||1);u.cd=u.period;u.atk=.34;u.attacks++
   if(u.big&&r.w===20&&u.attacks%3===0){
    for(const x of targets.slice(0,3)){strike(u,x,u.dmg*2,'roar');x.y=Math.min(365,x.y+30)}
   }else if(u.big&&r.w>=30){
    strike(u,v,u.dmg*(u.attacks%3===0?1.4:1),'spell')
    for(const x of targets.slice(1))if(dist(x,v)<62)strike(u,x,u.dmg*.5,'blast')
   }else{
    const charged=u.attacks>1&&u.marks?.includes('Buildup')
    const spell=u.h===3||u.h===6
    strike(u,v,u.dmg*(charged?1.25:1),spell?'spell':u.h===1?'arrow':u.h===2?'spear':u.h===5?'flurry':u.h===4||u.big?'axe':'slash')
    if(u.h===4||u.marks?.includes('Pierce')||u.marks?.includes('Volley')){
     const other=targets.slice(1).find(x=>dist(x,v)<62)
     if(other)strike(u,other,u.dmg*.45,'hit')
    }
    if(/Healer|High Priest/.test(u.name)){
     const ally=living().filter(x=>!x.foe).sort((x,y)=>x.hp/x.max-y.hp/y.max)[0]
     if(ally){const heal=Math.min(ally.max-ally.hp,u.dmg*1.2);ally.hp+=heal;if(heal)fx(u,ally,-heal,'heal')}
    }
   }
  }
  for(const t of living())if(t!==u&&t.foe===u.foe&&dist(t,u)<53){
   u.x+=(u.x-t.x||1)*dt*1.6;u.y+=(u.y-t.y)*dt*1.3
  }
  u.x=Math.min(384,Math.max(36,u.x));u.y=Math.min(365,Math.max(90,u.y))
 }
 if(tick%150===0&&r.w===10&&a.some(x=>x.big&&x.hp>0)){
  for(let i=0;i<2;i++){const wolf=monster(r,'W',i,2);a.push(wolf);fx(wolf,wolf,0,'spawn')}
 }
 if(!living().some(x=>x.foe))return 'win'
 if(!living().some(x=>!x.foe))return 'loss'
}
