"""Rebuild the offline review after build.py. Reads the Unity tree only."""
import re, json, base64, struct
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
a=root/'SlotBattlerUnity/SlotBattler/Assets'
art=a/'Resources/Art'
out=root/'Concept/PA4_ArtReview'
out.mkdir(exist_ok=True)
db=(a/'Scripts/Core/Db.cs').read_text('utf-8-sig')
units={u['id']:u for u in json.loads((art/'units.json').read_text())['items']}
fx={u['file']:u for u in json.loads((art/'vfx.json').read_text())['items']}
heroes={}
for match in re.split(r'\bH\("H_',db)[1:]:
 name=match.split('"')[2]
 for skill in re.findall(r'\b(?:Act|Pas|Atk)\("([^"]+)"',match):
  heroes[skill]=name
rar=dict(re.findall(r'\bC\("([^"]+)", "[^"]+", Rarity\.(\w+)',db))
assert len(heroes)==60 and len(rar)==28
groups={}
def group(section,priority,title,issue,concept,src):
 groups[section]=[priority,title,issue,concept,src]
group('slot',0,'Máy chiến đấu','Khung mảnh với bốn chốt, nền gỗ phẳng, cần gạt và mặt hề ít chuyển sắc. Đặt cạnh 9 chân dung PA4, máy trông như lớp UI tạm.','Ốp gỗ mận, khóa đồng, khe trục tối. Joker dùng mặt nạ sứ và đá lam. Viền thắng vàng có góc sáng, Bomb thêm dấu ngắm, Clover thêm lá. Dành khoảng trống cho mặt và mũ.','Run/RunSlotUI.cs · BuildSlotPanel / SetSymbol')
group('base',0,'Khung, nút và điều hướng','Panel xanh trơn, tab chỉ có vạch trên, nút gần như chỉ khác màu. Mỗi màn thiếu một tâm điểm.','Giữ nền chàm. Dùng nẹp đồng trên tiêu đề, góc vát ở nút chính, rãnh tối cho số. Nút phụ thép mờ. Tắt nút bằng hạ độ sáng và ký hiệu khóa khi thực sự bị khóa.','Core/Art.cs · borders / Pal · Core/UI.cs')
group('frames',0,'Khung đang mang ba ý nghĩa','card_rare / epic / legendary tô màu vai trò ở Heroes. Evolution dùng epic / rare cho Active và phần còn lại. Pick Card lại dùng rare cho cả Common và Uncommon.','Tách kiểu theo ngữ cảnh. Hero dùng huy hiệu vai trò. Skill dùng dấu hành động. Thẻ dùng 1–4 khía và màu độ hiếm, áp dụng cả dải thẻ đã nhận.','Meta/HeroesScreen.cs · Frame / Run/RunUnitUI.cs · ShowEvolve / Run/RunFlow.cs · RarityFrame')
group('wall',0,'Tường và cổng thành','Bề mặt đá xám liền khối, cờ giống nhau xuyên bảy vùng. Sát đường phân cách với máy nên dễ thấy lệch chất liệu.','Giữ chân tường và điểm neo. Đá có mặt trên sáng, khe tím lạnh, cờ xẻ đuôi, huy hiệu riêng của vùng và cổng đồng. Phần giữa thấp để thấy hàng quân cuối.','Run/RunController.cs · BuildWorld')
group('skills',1,'Kỹ năng','Mảng nền màu đặc, biểu tượng thường nằm chính giữa. Một số cặp có cùng hình dễ lẫn, như hai chuỗi phép hoặc các nhóm đầu lâu.','Giữ 40 × 40. Chọn một vật hoặc hành động lớn, có hướng lực và một điểm sáng. Dùng cùng chất liệu vũ khí với chủ nhân. Xem riêng cả 10 bộ ở danh mục.','Meta/HeroesScreen.cs · Run/RunUnitUI.cs · Core/Db.cs')
group('cards',1,'Thẻ thay đổi máy','Vật phẩm nhỏ, khối phẳng, nhất là các biến thể Joker và đồ vàng. Icon 40 px còn được thu vào ô 50 đơn vị canvas.','Vẽ bản chi tiết 40 px và bản giản lược khoảng 16 px cho dải bên. Đặt biểu tượng thật lớn trên nền tối. Giữ chữ và khía độ hiếm ngoài tranh.','Run/RunFlow.cs · BuildCardOverlay / ShowOwnedCards · Run/RunController.cs · RefreshCardStrip')
group('prize',1,'Phần thưởng và tiền tệ','Rương mở và đóng gần giống nhau. Chìa khóa, huy chương, token và sao thiếu phân lớp khi phóng to ở popup.','Tạo bản lớn cho phần thưởng. Rương mở nâng nắp lộ lõi sáng, ba huy chương khắc khiên / kiếm / trượng. Giữ bản gọn cho thanh tài nguyên.','Meta/Meta.cs · Meta/Popups.cs · Meta/QuestsPage.cs')
group('nav',1,'Biểu tượng nhận diện','Túi, mũ trụ, kiếm, cuộn giấy và tường mang nét khối phẳng của bộ cũ. Hình túi khó liên hệ với máy triệu hồi.','Tạo bộ huy hiệu đồng. Dùng chìa khóa có lõi Soul cho Summon, mũ có lông cho Heroes, song kiếm cho Campaign và cuộn niêm sáp cho Quests. Đồng bộ icon tường với cổng.','Meta/HomeScreen.cs · Meta/Popups.cs · Run/RunController.cs')
group('home',1,'Trại chính','Lâu đài xa, lều và lửa ở giữa dễ bị bảng Campaign che. Các dải trời và bãi đất lớn có độ chi tiết thấp hơn nhân vật.','Giữ hoàng hôn. Đưa cờ, dây đèn và mép lều ra hai biên, ánh lửa ở chân bảng. Trong màn đội hình, để nhân vật đứng quanh bếp.','Meta/HomeScreen.cs · CampaignPage / Concept/HeroGacha_PA4_v01')
group('field',1,'Bảy chiến trường','Bảng màu từng vùng đã tách tốt. Cây tròn viền đậm, vệt đường và cụm trang trí lặp làm một số mép giống bản đồ nhìn từ trên cao.','Giữ nền giữa và bố cục. Dồn chất liệu vào cụm nhỏ ở mép, giảm tương phản ngay dưới chân quân. Mỗi vùng có mốc riêng và cờ cổng riêng.','Core/Db.cs · AddCamp / Run/RunController.cs · BuildWorld')
group('combat',2,'Vai trò, quái và trait','Ký hiệu nhỏ đã rõ. Nét viền và độ sáng chưa đồng đều, nhất là khi đặt cạnh portrait mới.','Giữ hình và kích cỡ. Cân viền, tăng độ tách của boss / elite, tia sáng 1 px ở kim loại. Không nhồi họa tiết vào trait.','Core/Db.cs · Meta/Popups.cs · HeroesScreen.cs')
group('hud',2,'Thanh, bảng cấp và vùng báo đòn','Bảng cấp là miếng màu mỏng. Các thanh hiện hữu và vòng chân cần ưu tiên độ rõ trên nền sáng lẫn tối.','Thêm đầu chặn và khía theo form trên bảng cấp. Giữ số 5 × 7, bóng, mask trắng, cone và circle. Kiểm tra biên cảnh báo trên cát / tuyết.','Battle/Views.cs · Core/Art.cs · TeamRing')
group('utility',3,'Điều khiển và chữ','Nét đơn giúp đọc nhanh. Phần chữ nhỏ cần xem trực tiếp khi nhiều mô tả xuất hiện cùng lúc.','Giữ Pixelta thường / đậm và ký hiệu cơ bản. Dành khoảng đệm cho dòng dài. Không thêm viền vàng vào mọi nút.','Core/UI.cs · PixelLabel.cs · Tutorial.cs')
group('summons',3,'Bảy đơn vị triệu hồi','Đã qua PA4, giữ dáng cũ và thêm ánh kim, lõi sáng. Turret và Flamer vẫn có chân máy tương tự nhau.','Giữ cả bảy bộ. Thử ở kích cỡ chiến đấu, chỉ nhấn miệng phun cam của Flamer và nòng đôi của Turret nếu khó phân biệt.','ArtSource/pa4/summons.mjs')
group('proj',3,'Đạn và vật thể PA4','Đã có viền tối, đầu đạn sáng và đuôi theo hệ. Các biến thể của địch đã có hình riêng.','Giữ 28 sprite chung và 13 của quái. Kiểm tra hướng, độ nổi của đạn băng trên tuyết và lửa trên nền đá đỏ.','ArtSource/pa4/projectiles.mjs · monsters/projectiles.mjs')
group('fx',3,'Hiệu ứng PA4','Có 38 sheet chung và 28 sheet của quái. Một số vòng phép mảnh, một số đòn diện rộng dùng nhiều mảng sáng.','Giữ bộ hiện có. Thử nhiều hiệu ứng cùng lúc ở x2, giảm hạt hoặc thời gian sáng nếu che HP hay vòng báo trước. Gallery dùng một frame để soi hình.','ArtSource/pa4/effects.mjs · monsters/effects.mjs · Battle/Views.cs')
group('reserve',3,'Dự phòng và fallback','Chưa thấy gọi trực tiếp các icon này bằng đúng tên trong C#. slot_bomb còn là tên ảnh chụp tự động. Nút Bomb lấy Icons/bomb. card_generic là fallback.','Giữ lại, chưa tính giờ vẽ lại. Xác minh đường dẫn tạo động trước khi dọn file.','Core/Art.cs · Card / Run/RunSlotUI.cs')
def cat(d,n):
 if d=='Bg':return {'bg_slot':'slot','wall':'wall','bg_home':'home'}.get(n,'field')
 if d=='UI':
  if n=='slot_bomb':return 'reserve'
  if n.startswith('slot_'):return 'slot'
  if n.startswith('card_'):return 'frames'
  if n.startswith('bar_'):return 'hud'
  return 'base'
 if d=='Icons':
  if n in 'clock gem heart mail plus speed1 home'.split():return 'reserve'
  if n in 'gold diamond energy key_summon token_upgrade token_break soul gift chest_open chest_closed'.split() or n.startswith(('medal_','star_')):return 'prize'
  if n in 'bag helmet swords scroll calendar patrol wall'.split():return 'nav'
  if n in 'melee ranged'.split() or n.startswith(('tr_','role_','skull')):return 'combat'
  if n in ['bomb','nudge']:return 'slot'
  return 'utility'
 if d=='Props':return 'hud' if n.startswith(('lv_','num_','shadow','telegraph_','white')) else 'proj'
 if d=='Cards':return 'cards' if n in rar else 'reserve'
 return {'Skills':'skills','Vfx':'fx','Units':'summons','Font':'utility'}[d]
assets={};items=[]
def put(key,file):
 data=file.read_bytes()
 assets[key]='data:image/png;base64,'+base64.b64encode(data).decode()
 return struct.unpack('>II',data[16:24])
for path in sorted(art.glob('*/*.png')):
 d,n=path.parent.name,path.stem
 k=d+'/'+n
 if d=='Units' and not n.startswith('sum_'):
  if n.endswith('_face') or n.endswith('_icon'):put(k,path)
  continue
 w,h=put(k,path)
 items.append([k,cat(d,n),w,h,heroes.get(n,rar.get(n,''))])
assert len(items)==327
put('study',here/'studies.png')
for i,file in enumerate(sorted((root/'Concept/HeroGacha_PA4_v01/screens').glob('*.png')),1):
 if i in [1,2,6,9]:put('ref'+str(i),file)
js=['IMG','ITEMS','GROUPS','FX','UNITS']
html=(here/'review.html').read_text('utf8')
payload=''.join('const '+k+'='+json.dumps(v,ensure_ascii=False,separators=(',',':'))+';\n' for k,v in zip(js,[assets,items,groups,fx,units]))
(out/'index.html').write_text(html.replace('/*DATA*/',payload),encoding='utf8')
from collections import Counter
print(Counter(i[1] for i in items))
print(Counter(groups[i[1]][0] for i in items))


