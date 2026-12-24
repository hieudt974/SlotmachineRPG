"""Run with python Tools/dev/behaviour.py after changing combat data."""
from pathlib import Path
import csv, re, html, textwrap
root=Path(__file__).resolve().parents[2]/"SlotBattlerUnity/SlotBattler"
a=root/"Assets"
db=(a/"Scripts/Core/Db.cs").read_text(encoding="utf-8-sig")
battle={p.name:p.read_text(encoding="utf-8-sig") for p in (a/"Scripts/Battle").glob("*.cs")}
def rows(name):
    with (a/f"Resources/Config/{name}.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))
def code(name,start,end):
    src=battle[name]
    line=src.count("\n",0,start)+1
    return f'<details class=code><summary>{name} · L{line}</summary><pre>{html.escape(textwrap.dedent(src[start:end]).strip())}</pre></details>'
def cases(key):
    out=''
    for name in ['BattleSkills.cs','BattleTraits.cs']:
        src=battle[name]
        for m in re.finditer(r'^ +case .*?"'+re.escape(key)+r'":',src,re.M):
            end=re.search(r'^                case |^            }',src[m.end():],re.M)
            if end: out+=code(name,m.start(),m.end()+end.start())
    return out
def refs(key):
    out=''
    for name,src in battle.items():
        lines=src.splitlines()
        found=[f'{i+1}   {s.strip()}' for i,s in enumerate(lines) if f'"{key}"' in s]
        if found: out+=f'<details class=code><summary>{name} · {len(found)} vị trí</summary><pre>'+html.escape('\n'.join(found))+'</pre></details>'
    return out
skills={
'heal_slam':'Trong 2,6 ô → hồi 8% HP tối đa cho bản thân, gây 120% ATK trong 2,4 ô.',
'charge':'Trong 6,5 ô → khóa hướng, lao theo đường thẳng và đánh trúng các hero trên đường.',
'heavy_bolt':'Chọn hero xa nhất. Nếu xa hơn 12 ô thì không bắn, kể cả khi có hero khác gần hơn.',
'sweep':'Quét hình quạt 130° theo hướng đã khóa, gây sát thương và đẩy lùi.',
'stomp':'Giậm vùng tròn quanh mình. Elite gây 200% ATK, choáng 1s. Boss gây 250% ATK, choáng 1,5s.',
'blink':'Nhắm hero có HP tuyệt đối thấp nhất, ẩn thân rồi dịch chuyển và đánh lan.',
'thrust':'Đâm dọc đường thẳng theo hướng đã khóa và đẩy lùi.',
'breath':'Phun lửa hình quạt, sát thương đến theo khoảng cách và gây bỏng 4s.',
'wail':'Sóng xung kích gây sát thương, làm chậm 40% trong 3s.',
'howl':'Tăng 15% ATK, 30% tốc đánh và di chuyển cho phe quái trong 5s. Dưới 3 sói thì gọi thêm 2.',
'barrage':'Trong 9 ô → thả 3 bom quanh vị trí mục tiêu ngẫu nhiên, lệch nhau 0,25s.',
'raid':'Ném 5 dao vào mục tiêu ngẫu nhiên, ẩn thân 1,2s. Nếu có dưới 2 quái chạy tường thì gọi thêm 2.',
'shaman':'Cần ít nhất 2 quái sống hoặc bản thân còn tối đa 80% HP. Hồi máu trong 6 ô, cấp khiên cho quái thường.',
'quake':'Đập đất, gây 190% ATK trong 3 ô và đẩy lùi. Xem cả phần báo chiêu bên dưới.'}
traits={'flying':'Bay · nhận 50% sát thương cận chiến khi chưa bị kéo xuống','armored':'Giáp · giảm 50% sát thương đánh thường','runner':'Bỏ qua hero, chạy thẳng tới tường. Không dùng đòn thường trong AI bình thường.','bomber':'Tự nổ khi đánh trúng thay vì đánh thường','pack':'Mỗi quái khác chết tăng 15% tốc đánh và 10% tốc chạy, tối đa 5 cộng dồn','splitInto':'Chết sinh 2 Sprout'}
notes={'H_KNIGHT':'Trong 4 ô, điểm khoảng cách bình phương để chọn Rowan được nhân 0,35. Không ép đổi mục tiêu ngay.','H_HEAL':'Mira xét đồng minh trong tầm + 2,5. Chọn điểm HP / HP tối đa thấp nhất dưới 0,93, cộng 0,25 nếu là lính triệu hồi. Không có ai đạt thì đánh thường.','H_NECRO':'Vào trận gọi 1 xương. Corpse Blast cần xương của chính Morrow ở gần địch.','H_TINK':'Dựng trụ khi vào trận. Twin Turrets tăng giới hạn từ 1 lên 2 trụ.','H_BOW':'Hệ số 1,4 chỉ áp dụng một lần dù mục tiêu vừa bay vừa đánh xa.'}
cards=[]
for group in ['heroes','enemies']:
    for r in rows(group):
        uid=r['id']; hero=group=='heroes'
        pos=db.index(('H' if hero else 'E')+'("'+uid+'"')
        line=db.count('\n',0,pos)+1
        first=db[pos:db.index('\n',pos)]
        mode='Cận chiến' if ', true,' in first else 'Đánh xa'
        kind='Hero' if hero else r['type']
        body=''; tags=[]
        if hero:
            block=db[pos:db.index(';\n',pos)]
            title,desc=re.search(r'\.Trait\("([^"]+)", "([^"]+)"',block).groups()
            tags=[title+' · '+desc]
            if uid in notes:tags.append(notes[uid])
            body=refs(uid)
            options=re.findall(r'(Act|Atk|Pas)\("([^"]+)", "([^"]+)", (?:([\d.]+)f?, )?"([^"]+)"',block)
            assert len(options)==6,(uid,options)
            for i,(typ,key,name,cd,desc) in enumerate(options):
                t={'Act':'Chủ động','Atk':'Đòn thường','Pas':'Bị động'}[typ]
                body+=f'<section><b>F{i//2+2}{"AB"[i%2]} · {name}</b> <small>{t} {cd+"s" if cd else ""} · {key}</small><p>{html.escape(desc)}</p>{cases(key) or refs(key)}</section>'
            role=r['role']
        else:
            role='C'+r['camp']+' · '+re.findall('"([^"]+)"',first)[2]
            extra=first+' '+' '.join(re.findall(r'Enemies\["'+uid+r'"\].*',db))
            for k,v in traits.items():
                if '.'+k+' =' in extra:tags.append(v)
            for k,v in [('dodge','Né đòn thường khi không choáng'),('knockback','Xác suất đẩy lùi'),('start_shield','Khiên đầu trận'),('thorns','Phản sát thương cận chiến')]:
                if float(r[k]):tags.append(f'{v} {float(r[k]):.0%}')
            splash=re.search(r'\.splash = ([\d.]+)',extra)
            if splash:tags.append('Đánh lan bán kính '+splash[1])
            keymatch=re.search(r', [\d.]+f?, "([a-z_]+)"\)',first)
            if keymatch:
                key=keymatch[1];base=key.removeprefix('boss_')
                tags.append(f'{key} · hồi {r["skill_cd"]}s · '+skills[base])
                body=cases(key)+(cases(base) if key!=base else '')
            if not tags:tags.append('Đánh thường theo quy tắc chung.')
            body+=refs(uid)
        stats=' · '.join(f'{k} {r[v]}' for k,v in [('HP','hp'),('ATK','atk'),('Giáp','armor'),('Tốc chạy','move_speed')])
        cards.append(f"""<details class="unit" data-kind="{kind}" data-camp="{r.get('camp','')}"><summary><div><small>{kind} / {role}</small><h2>{r['name']}</h2><small>{uid}</small></div><div>{mode}<br>Tầm {r['range']} · {100/float(r['atk_speed']):.2f}s/đòn</div><div>{'<br>'.join(tags)}</div><strong>＋</strong></summary><article><small>{stats} · Db.cs L{line}</small>{body}</article></details>""")
sim=battle['BattleSim.cs']
common=code('BattleSim.cs',sim.index('        void TickUnit('),sim.index('        Unit Nearest('))+code('BattleSim.cs',sim.index('        Unit Nearest('),sim.index('        void HitWall('))
for file,method in [('BattleSim.cs','BasicAttack'),('BattleSim.cs','BasicHit'),('BattleSkills.cs','HeroAttack'),('BattleTraits.cs','LaterHeroAttack'),('BattleSim.cs','Damage')]:
    src=battle[file]
    m=re.search(r'^        (?:public )?(?:void|bool) '+method+r'[(]',src,re.M)
    end=src.index('\n        }',m.end())+10
    common+=f'<b>{method}</b>'+code(file,m.start(),end)
page=Path(__file__).with_suffix('.html').read_text(encoding='utf8').replace('<!--rules-->',common).replace('<!--units-->',''.join(cards))
(root/'Behaviour.html').write_text(page,encoding='utf8')
print(len(cards),'units')
