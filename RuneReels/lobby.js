import {worlds} from './engine.js'
export function lobby(p,r,btn,icon){
 const ongoing=r.w>1||r.price>100||!r.swap
 const controls=[
  ['team','role_tanker','Đội hình'],['heroes','helmet','Tướng'],
  ['summon','key_summon','Triệu hồi'],['loot','chest_closed','Rương']
 ]
 return `<section class="lobby" style="--scene:url(${art.home})">
 <header>
 ${btn('maps',icon('scroll'),'mapbtn')}
 <div class="counter">${icon('gold')}${p.gold}</div>
 <div class="counter">${icon('diamond')}${p.gems}</div>
 ${btn('menu',icon('gear'),'mapbtn')}
 </header>
 <div class="chapter">
 ${btn('maps','✦　CHIẾN DỊCH 0'+(r.c+1)+'　✦','eyebrow')}
 <h1 style="--title:${worlds[r.c].length>10?33:41}px">${worlds[r.c]}</h1>
 <div>Đợt ${r.w} / 5　·　${p.wins[r.c]?'Đã vượt qua':ongoing?'Đang chơi':'Chưa vượt qua'}</div>
 </div>
 ${btn('go'+((r.c+4)%5),'‹','prev')}${btn('go'+((r.c+1)%5),'›','next')}
 ${btn('team',p.team.map((id,i)=>'<span style="--i:'+i+'">'+icon('p'+id)+'</span>').join(''),'party')}
 <div class="shortcuts">${controls.map(([id,img,label])=>btn(id,icon(img)+label,id==='loot'&&p.wins.includes(1)?'claimable':'')).join('')}</div>
 ${btn('play',icon('swords')+(ongoing?'TIẾP TỤC':'BẮT ĐẦU'),'action orange play')}
 ${btn('maps','Chọn chiến dịch　›','choose')}
 </section>`
}

