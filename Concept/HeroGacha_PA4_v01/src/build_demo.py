"""One self-contained HTML file: ../hero_gacha_demo.html"""
import base64, os
H = os.path.dirname(os.path.abspath(__file__)); b = lambda f: base64.b64encode(open(os.path.join(H, f), 'rb').read()).decode()
page = open(H + '/demo_page.html', encoding='utf8').read()
page = page.replace('%FONT%', b('Pixelta.ttf')).replace('%ATLAS%', b('atlas.png')).replace('%DATA%', open(H + '/atlas.json', encoding='utf8').read().replace('</', '<\\/')).replace('%JS%', open(H + '/concept.js', encoding='utf8').read())
open(H + '/../hero_gacha_demo.html', 'w', encoding='utf8').write(page); print(len(page)//1024, 'KB')
