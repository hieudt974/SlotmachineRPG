import paths from './classes.json' with {type:'json'}
import catalog from './cores.json' with {type:'json'}
export {paths,catalog}
export const worlds=['Open Forest','Deep Cave','Wasteland','Lost Ruins','Crimson Hell','Split Space']
export const modes=['Easy','Normal','Hard','Endless']
export const types=['Warrior','Archer','Spearman','Mage','Cavalry','Duelist','Jester']
export const pics=[0,11,10,3,1,7,9], tiers=['Normal','Advanced','Rare','Legendary','Prism','Special']
export const lines=['012','345','678','036','147','258','048','246'].map(s=>[...s].map(Number))
export const costs=[4,12,28,70],names=['Advanced Unlock','Advanced I','Advanced II','Rare Unlock']
export const gates=[5,15,25,40,55,70]
export const profile=()=>({origin:0,research:0,clears:{},claims:{},collection:[],speed:1,sound:true,fx:true,blast:false,crest:false})
export const rand=(r,k='boardSeed')=>((r[k]=(Math.imul(1664525,r[k])+1013904223)>>>0)/4294967296)
export const pick=(r,a,k='choiceSeed')=>a[Math.floor(rand(r,k)*a.length)]
export function sample(r,a,n){
 let pool=[...a],out=[]
 while(pool.length&&out.length<n)out.push(...pool.splice(Math.floor(rand(r,'choiceSeed')*pool.length),1))
 return out
}
export const kind=w=>w%10===0?'Boss':w%5===0?'Judgment':'Thường'
export const limit=d=>[10,20,30,Infinity][d]
export const unlocked=(p,c,d)=>d===3?!!p.clears['5-0']:d===0?!c||!!p.clears[(c-1)+'-1']:!!p.clears[c+'-'+(d-1)]
export function newRun(c=0,d=0,machine='Nudge',seed=Date.now()>>>0){
 const r={c,d,machine,w:1,gold:450,ess:0,lives:5,units:[],cores:[],items:[],spins:0,total:0,miss:0,dry:0,seed,boardSeed:seed,choiceSeed:seed^6742,battleSeed:seed^498,ledger:[],history:[],bank:0}
 prepare(r);return r
}
export function prepare(r){
 Object.assign(r,{board:[],paid:[],hit:[],index:0,uses:1,free:false,discount:0,refund:false,pearl:0,deposit:0,got:false,absorbed:false,contract:0,spore:null,preview:{},flags:{},msg:'Quay để triệu hồi • Ghép 3 hình thẳng hàng'})
 if(r.w%2===1)stock(r)
 const sets=['G','GG','GGG GT GGT','GGGG GGT GTT','OGG OT OTG','OO OTT OAG','OOT OAA OATT','OOA OAAT OOTT','OOAA OAAA OOAT','B']
 r.group=pick(r,sets[(r.w-1)%10].split(' '),'battleSeed')
 if(has(r,39))r.flags.clover=Math.floor(rand(r)*9)
}
export function stock(r){r.shop=sample(r,[0,1,2],3);r.shopCost=2}
export const has=(r,id)=>r.cores.includes(id)
export const price=r=>r.free?0:Math.max(0,Math.ceil((100+r.index*50)*(r.half?.5:1))-r.discount)
export function symbol(r){
 const x=rand(r)
 return x<.2?0:x<.4?1:x<.6?2:x<.75?3:x<.9?4:5
}
function cell(r){
 let h=symbol(r)
 if(r.ban!=null)while(h===r.ban)h=symbol(r)
 if(r.favor!=null&&rand(r)<.05)h=r.favor
 if(r.spore!=null&&rand(r)<.4)h=r.spore
 if((has(r,18)&&rand(r)<.015)||(has(r,44)&&rand(r)<.02))return 6
 return h
}
export function matches(b){
 if(b.length!==9)return []
 let out=[]
 for(let i=0;i<8;i++){
  const l=lines[i],h=l.map(j=>b[j]).find(h=>h!==6)??6
  if(l.every(j=>b[j]===h||b[j]===6))out.push({i,h,l})
 }
 return out
}
function rarity(p,r){
 const [a,b]=[[0,0],[5,0],[10,0],[15,0],[15,2]][p.research],x=rand(r,'choiceSeed')*100
 return x<b?2:x<a+b?1:0
}
export function summon(p,r,h,t=rarity(p,r)){
 if(h===6)t=5
 const pos=Array.from({length:10},(_,i)=>({x:58+i%5*76,y:i<5?257:329}))
 const target=[2,1,3,0,4,7,6,8,5,9].map(j=>pos[j]).find(q=>r.units.every(u=>Math.hypot(q.x-u.x,q.y-u.y)>42))||pos[r.units.length%10]
 const base=h===6?60:t*12+h*2
 const trait=rand(r,'choiceSeed')<.5?['HP',8+Math.floor(rand(r,'choiceSeed')*5)]:['AS',4+Math.floor(rand(r,'choiceSeed')*5)]
 const u={...target,uid:++r.total,h,t,id:pics[h],base,name:paths[base][2],lv:1,stars:1,marks:[],trait,locked:false}
 r.units.push(u)
 if(!p.collection.includes(u.name))p.collection.push(u.name)
 return u
}
export function settle(p,r){
 const list=matches(r.board),hits=list.filter(m=>!r.paid.includes(m.i))
 r.hit=[];const start=r.total
 const first=!r.got
 for(const {i,l,h} of hits){
  r.paid.push(i);r.hit.push(...l)
  const joker=l.some(j=>r.board[j]===6)
  let t=rarity(p,r)
  if(has(r,26)&&joker&&!r.flags.grin){t=Math.max(t,rarity(p,r));r.flags.grin=true}
  if(has(r,45)&&r.spins%5===0)t=Math.min(4,t+1)
  let n=1+Number(has(r,23)&&r.last===h)+Number(has(r,34)&&r.board.filter(x=>x===h).length>=4)+Number(has(r,44)&&joker)
  if(l.includes(r.flags.clover)){n+=2;delete r.flags.clover}
  for(let j=0;j<n*(r.double?2:1);j++)summon(p,r,h,t)
  r.last=h
 }
 if(list.length===8&&!r.jackpot){r.jackpot=true;summon(p,r,list[0].h,4)}
 if(hits.length){
  if(first&&has(r,27))r.free=true
  r.got=true;r.miss=0;r.discount=0
  const cascade=has(r,2)&&!r.cascade,torch=has(r,24)&&first
  if(cascade||torch){
   r.cascade=true
   const old=r.hit.slice()
   if(cascade)drop(r,old)
   else r.board=r.board.map((x,j)=>old.includes(j)||x===6?x:cell(r))
   if(cascade)r.paid=r.paid.filter(i=>!lines[i].some(j=>old.includes(j)))
   settle(p,r)
   if(!r.hit.length&&!cascade)r.hit=old
  }
 }
 const count=r.total-start
 r.msg=count?(r.jackpot?'Jackpot! ':'')+'Triệu hồi '+count+' quân • '+r.units[r.units.length-count]?.name:'Trượt • '+(r.uses?'Thử '+r.machine:'Chưa có đường mới')
 return count
}
function drop(r,ids,up=false){
 for(let c=0;c<3;c++){
  let key=[c,c+3,c+6],v=key.filter(i=>!ids.includes(i)).map(i=>r.board[i])
  while(v.length<3){const h=r.preview[c]??cell(r);delete r.preview[c];if(up)v.push(h);else v.unshift(h)}
  key.forEach((i,j)=>r.board[i]=v[j])
 }
}
export function assist(r){
 const n=r.miss+1
 if(r.spins===3&&r.total===0)return 1
 let rate=0
 if(r.w===2&&r.total<=1)rate=[0,0,0,.25,.6][n]??1
 if(r.w===3&&r.total<=2&&!r.flags.rescue)rate=[0,0,0,0,.2,.55][n]??1
 if(r.w>=4)rate=[0,0,0,0,.15,.3,.5,.75][n]??1
 if(!r.got&&r.index>=3&&r.w>=2)rate=Math.max(rate,r.w<=5?.7:r.w===6?.45:r.w===7?.2:0)
 if(r.dry>=3&&r.gold<price(r)&&!r.got)return 1
 return rate
}
export function spin(p,r){
 const cost=price(r)
 if(r.units.length>5||r.offer||r.evolve||r.gold<cost+(r.double?200:0))return false
 const paid=!r.free
 r.gold-=cost+(r.double?200:0)
 if(paid)r.index++
 r.spins++
 Object.assign(r,{free:false,half:false,discount:0,cascade:false,jackpot:false,paid:[],preview:{},extra:null})
 if(r.refund){r.uses++;r.refund=false}
 const roll=()=>Array.from({length:9},()=>cell(r))
 r.board=roll();r.raw=r.board.slice()
 if(r.blood!=null){for(const j of sample(r,[0,1,2,3,4,5,6,7,8],3))r.board[j]=r.blood;r.blood=null}
 if((has(r,33)&&r.index===1)||(has(r,19)&&r.spins%6===0))r.board[Math.floor(rand(r)*9)]=6
 r.ban=r.spore=null
 const miss=()=>!matches(r.board).length
 if(miss()&&paid&&rand(r)<assist(r)){
  const h=symbol(r);for(let j of pick(r,lines,'boardSeed'))r.board[j]=h
  r.flags.rescue=true
 }
 r.rescued=r.board.slice()
 if(miss()&&has(r,1)&&r.index===1)r.board=roll()
 if(miss()&&has(r,8)&&r.index===3)for(let i=0;i<2&&miss();i++)r.board=roll()
 if(miss()&&has(r,17)&&r.index===1)for(const j of [0,3,6])r.board[j+2]=r.board[j]
 if(miss()&&has(r,22))for(let j=0;j<3;j++)if(r.board[j]===r.board[j+6])r.board[j+3]=r.board[j]
 if(miss()&&has(r,5))for(let j of [0,3,6])if(r.board[j]===r.board[j+1]){r.board[j+2]=cell(r);break}
 if(has(r,41))r.preview[Math.floor(rand(r)*3)]=6
 if(miss()&&has(r,12)){const j=Math.floor(rand(r)*3);r.preview[j]??=cell(r)}
 if(has(r,16))for(let j of sample(r,[0,1,2],2))r.preview[j]=cell(r)
 if(miss()&&has(r,36)){
  for(let j=0;j<3;j++){
   let b=r.board.slice();b[j+6]=b[j+3];b[j+3]=b[j];b[j]=-1
   if(matches(b).length){b[j]=cell(r);r.board=b;break}
  }
 }
 const hits=settle(p,r)
 if(!hits){
  if(paid)r.miss++
  if(has(r,7)&&r.board.some(x=>r.board.filter(h=>h===x).length>=4))r.ess++
  if(has(r,21))r.discount=25
 }
 if(has(r,25))r.deposit=hits?Math.min(300,r.deposit+100):0
 r.double=false;r.twist=false
 if(gates.includes(r.spins)&&r.cores.length<8)offer(r)
 r.history.push({w:r.w,cost,raw:r.raw,rescue:r.rescued,board:r.board.slice(),hits})
 return true
}
export function adjust(p,r,c,up=false,second=null,row=false){
 if(r.board.length!==9||r.offer||r.evolve)return false
 const old=r.board.slice(),blast=r.machine==='Blast'
 if(blast){
  const ids=old.flatMap((v,i)=>(row?Math.floor(i/3)===c:v===c||v===second)?[i]:[])
  const free=has(r,48)&&ids.length>=5&&!row&&second===null
  if(ids.length<2||(!free&&!r.uses))return false
  if(!free)r.uses--
  else{summon(p,r,c);summon(p,r,c)}
  if(has(r,30)&&ids.length>=4)r.gold+=150
  if(has(r,32)&&!row)r.spore=c
  drop(r,ids,up)
 }else{
  if(r.extra===c)r.extra=null
  else if(r.uses){r.uses--;if(has(r,40))r.extra=c}
  else return false
  const [a,b,d]=up?[c+6,c+3,c]:[c,c+3,c+6]
  r.board[d]=old[b];r.board[b]=old[a];r.board[a]=has(r,29)?old[d]:r.preview[c]??cell(r)
  delete r.preview[c]
  if(has(r,14)&&old[d]!==6&&r.pearl<100){r.gold+=50;r.pearl+=50}
 }
 const n=settle(p,r)
 if(!blast&&n&&has(r,47))r.uses++
 if(!blast&&!n&&has(r,13))r.refund=true
 if(r.history.length)r.history.at(-1).manual=r.board.slice()
 return true
}
export function offer(r,reroll=false){
 const pool=catalog.filter(([id,,,,,m,t])=>(m==='Cả hai'||m===r.machine)&&!r.cores.includes(+id)&&(r.cores.length||t!=='Legend')&&!r.offer?.includes(+id)&&![5,11,38,43,46].includes(+id))
 if(!pool.length||reroll&&(r.ess<r.fee||r.fee>2))return
 if(reroll)r.ess-=r.fee++
 else r.fee=1
 r.offer=sample(r,pool,3).map(c=>+c[0])
}
export function absorbGain(u){
 return 1+Math.floor(u.lv/3)+u.marks.reduce((n,m)=>n+m.t+m.lv,0)
}
export function absorb(r,from,to,replace=-1){
 const u=r.units.find(x=>x.uid===from),v=r.units.find(x=>x.uid===to)
 if(!u||!v||u===v||u.locked)return false
 const name=paths[u.base][6],mark=v.marks.find(m=>m.name===name)
 let bonus=0
 if(mark&&mark.lv<5)mark.lv++
 else if((!mark&&v.marks.length<5)||(!mark&&replace>=0)){
  if(replace>=0)v.marks.splice(replace,1)
  v.marks.push({name,lv:1,t:Math.min(4,u.t)})
 }else bonus=[1,2,3,5,8,1][u.t]
 v.lv+=absorbGain(u)+bonus
 r.units=r.units.filter(x=>x!==u)
 if(!r.absorbed){r.half=has(r,10);if(has(r,20))r.blood=v.h;r.absorbed=true}
 evolve(r,v)
 return true
}
export const threshold=(u,b=0)=>Number(paths[u.base+(u.branch??b)][u.stars+2]?.match(/\((\d+)\)/)?.[1]||Infinity)
export function evolve(r,u){
 r.evolve=u.stars<3&&u.lv>=threshold(u)?u.uid:null
}
export function promote(p,r,b){
 const u=r.units.find(x=>x.uid===r.evolve)
 if(!u||u.lv<threshold(u,b))return
 u.branch??=b;u.stars++
 const path=paths[u.base+u.branch]
 u.name=path[u.stars+1].replace(/ \(\d+\)$/,'');u.faction=path[5]
 if(!p.collection.includes(u.name))p.collection.push(u.name)
 evolve(r,u)
}
export function growth(l){
 const a=Math.min(29,l-1),b=Math.min(170,Math.max(0,l-30)),c=Math.max(0,l-200)
 return [1+.015*a+.0075*(b+c),1+.01*a+.005*(b+c),1+.005*a+.0025*b+.0005*c]
}
export function finish(p,r,win,quit=false){
 if(r.end)return
 if(!win&&!quit&&r.w%5)r.lives--
 if(win&&r.w%5===0){
  const key=[r.c,r.d,r.w].join('-'),base=r.w/5*[2,3,4,6,9,13][r.c]*Math.min(3,r.d+1)
  r.ledger.push({key,base,first:!p.claims[key]})
 }
 if(quit||!win&&(!r.lives||!(r.w%5))||win&&r.w===limit(r.d)){
  r.end=quit?'Rút lui':win?'Chiến thắng':'Thất bại'
  if(win)p.clears[r.c+'-'+r.d]=true
  r.award=0
  for(const m of r.ledger){r.award+=m.base*(m.first?2:1);p.claims[m.key]=true}
  p.origin+=r.award;return
 }
 if(has(r,4)){
  if(!win)r.bank=0
  else{for(let g=r.gold,n=price(r);g>=n&&n>0;n+=50){r.bank+=20;g-=n}
  if(r.bank>=300){r.gold+=300;r.bank-=300}}
 }
 r.gold+=400+(win?100:0)+r.deposit
 r.ess+=win&&r.w%5===0?(r.w%10===0?6:4):1
 r.dry=r.got?0:r.index?r.dry+1:r.dry
 r.w++;prepare(r)
}
