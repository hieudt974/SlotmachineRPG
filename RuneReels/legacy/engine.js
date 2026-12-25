export const heroes=[
 ['Alden','Hộ vệ',230,17,39,'Giảm 25% sát thương nhận'],
 ['Bran','Tiều phu',163,27,38,'Đánh lan'],
 ['Pip','Pháo thủ',105,19,125,'Nổ diện rộng'],
 ['Rune','Pháp sư',107,31,134,'Đòn phép mạnh từ xa'],
 ['Sol','Tu sĩ',110,15,128,'Hồi máu đồng minh'],
 ['Eira','Băng sư',118,24,138,'Làm chậm mục tiêu'],
 ['Bo','Thùng nổ',180,26,38,'Đánh lan'],
 ['Kira','Sát thủ',150,28,37,'Đánh nhanh'],
 ['Zig','Độc sư',120,23,121,'Đánh lan'],
 ['Nyx','Hắc pháp',129,37,142,'Hút máu'],
 ['Finn','Thương sĩ',200,24,62,'Phản đòn'],
 ['Lyn','Cung thủ',103,23,150,'Bắn nhanh']
]
export const worlds=['Rừng Ngọc','Đồi Hổ Phách','Đèo Băng Giá','Thung Lũng Ma','Thành Tro Tàn']
export const cores=[
 ['Cuồng nộ','Tăng 25% sát thương','role_attacker'],['Thành đồng','Tăng 35% máu tối đa','role_tanker'],['Gió lốc','Đánh nhanh hơn 25%','energy'],['Huyết ấn','Hồi 20% sát thương gây ra','heart'],['Vận may','Thêm 250 xu mỗi đợt','gold'],['Ma thuật','Tăng gấp ba tỉ lệ sao thay thế','star_gold'],['Dịch chuyển','Thêm một lần đổi ô mỗi đợt','refresh'],['Sấm sét','25% cơ hội đánh gấp đôi','soul']
]
export const lines=['012','345','678','036','147','258','048','246'].map(s=>[...s].map(Number))
export const pick=a=>a[Math.floor(Math.random()*a.length)]
export function fresh(){return {gold:500,gems:300,team:[0,1,11,2,4],lv:heroes.map((_,i)=>+[0,1,11,2,4].includes(i)),wins:[],speed:1,sound:true}}
export function wave(c=0,w=1,rank=[0,0,0,0,0],buff=[]){
 return {c,w,rank,buff,coins:450+250*buff.includes(4),price:100,swap:1+buff.includes(6),board:[0,2,1,3,4,0,2,1,3],paid:[],hit:[],msg:'Ghép 3 biểu tượng để cường hóa tướng'}
}
export function roll(r){
 r.coins-=r.price;r.price+=50;r.paid=[]
 r.board=r.board.map(()=>Math.random()<(r.buff.includes(5)?.18:.06)?5:Math.floor(Math.random()*5))
 if(r.price===150){
  const h=pick([0,1,2,3,4])
  pick(lines).forEach(i=>r.board[i]=h)
 }
 resolve(r)
}
export function resolve(r){
 r.hit=[];let count=0
 lines.forEach((l,i)=>{
  const h=l.map(j=>r.board[j]).find(v=>v!==5)??0
  if(!r.paid.includes(i)&&l.every(j=>[h,5].includes(r.board[j]))){
   r.paid.push(i);r.hit.push(...l);r.rank[h]++;count++
  }
 })
 r.msg=count?'✦  Trúng '+count+' đường  •  +'+count+' bậc sức mạnh':'Chưa trúng đường nào'
}
export function army(p,r){
 const has=i=>r.buff.includes(i)
 const a=p.team.map((id,i)=>{
  const [name,,hp,dmg,range]=heroes[id], f=(1+.105*(p.lv[id]-1))*(1+.22*r.rank[i])
  return {id,name,x:[151,269,83,210,337][i],y:i<2?260:335,hp:hp*f*(has(1)?1.35:1),dmg:dmg*f*(has(0)?1.25:1),range,period:([7,11].includes(id)?.65:.94)/(has(2)?1.25:1)}
 })
 const n=5+Math.floor(r.w/2),boss=r.w===5
 const types=[[12,13,15,14,18],[17,12,15,21,25],[14,13,20,19,24],[16,23,20,22,26],[22,17,20,23,27]][r.c]
 for(let i=0;i<n;i++){
  const big=boss&&i===1
  const id=types[big?4:i===1&&r.w>=3?3:i>=3?2:i%2]
  const f=(1.12+.255*r.c)*(1+.175*(r.w-1))
  a.push({id,foe:true,big,x:i<3?110+i*100:210+(i-3-(n-4)/2)*77,y:big?167:i<3?156:92,
   hp:(big?296:i>=3?56:id>=18?115:86)*f,dmg:(big?28:13)*f,range:i>=3?122:38,period:id===16?.7:1})
 }
 return a.map((u,i)=>({...u,max:u.hp,cd:.15+i*.024,dir:u.x>210?-1:1,atk:0,slow:0}))
}
const dist=(u,v)=>Math.hypot(u.x-v.x,u.y-v.y)
export function step(a,r,dt,fx=()=>{}){
 for(const u of a){
  if(u.hp<=0)continue
  u.walk=false;u.atk-=dt;u.slow-=dt
  const speed=u.slow>0?.55:1
  u.cd-=dt*speed
  const v=a.filter(v=>v.hp>0&&v.foe!==u.foe).sort((x,y)=>dist(u,x)-dist(u,y))[0]
  if(!v)return u.foe?'loss':'win'
  let d=dist(u,v)
  if(Math.abs(v.x-u.x)>3)u.dir=Math.sign(v.x-u.x)
  if(d>u.range){
   u.walk=true
   u.x+=(v.x-u.x)/d*75*dt*speed;u.y+=(v.y-u.y)/d*75*dt*speed
  }else if(u.cd<=0){
   u.cd=u.period;u.atk=.34
   let hit=u.dmg*(v.id===0?.75:1)*(!u.foe&&r.buff.includes(7)&&Math.random()<.25?2:1)
   v.hp-=hit;fx(u,v,hit)
   if(v.id===10)u.hp-=hit*.4
   if(u.id===5)v.slow=1.6
   if(!u.foe&&(r.buff.includes(3)||u.id===9))u.hp=Math.min(u.max,u.hp+.2*hit)
   if(u.id===4){
    const ally=a.filter(x=>!x.foe&&x.hp>0).sort((x,y)=>x.hp/x.max-y.hp/y.max)[0]
    if(ally)ally.hp=Math.min(ally.max,ally.hp+u.dmg*1.2)
   }
   if([1,2,6,8].includes(u.id)||u.big)for(const t of a)if(t!==v&&t.foe===v.foe&&dist(v,t)<62)t.hp-=hit*.45
  }
  for(const t of a)if(t!==u&&t.hp>0&&dist(t,u)<32){
   u.x+=(u.x-t.x)*dt;u.y+=(u.y-t.y)*dt
  }
  u.x=Math.min(384,Math.max(36,u.x));u.y=Math.min(365,Math.max(90,u.y))
 }
}


