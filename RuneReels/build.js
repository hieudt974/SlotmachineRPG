import {build} from 'esbuild'
import {readFileSync as read,readdirSync,writeFileSync} from 'node:fs'
const art=Object.fromEntries(readdirSync('textures').map(f=>[f.slice(0,-5),'data:image/webp;base64,'+read('textures/'+f).toString('base64')]))
const js=(await build({entryPoints:['main.js'],bundle:true,write:false,minify:true})).outputFiles[0].text
writeFileSync('RuneReels.html',`<!doctype html><html lang="vi"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Rune Reels • Vệ binh cổ ngữ</title><style>${read('game.css')}</style>
<body><main><canvas width="840" height="1460"></canvas><div id="hud"></div><div id="fx"></div><div id="overlay"></div><div id="toast"></div></main>
<script>const art=${JSON.stringify(art)};Object.assign(art,{info:art.scroll,role_attacker:art.swords,chest_open:art.chest_closed,lock:art.skull_boss});${js.replace(/<\/script/gi,'<\\/script')}</script>
<!-- ${read('../Tools/pixelfx/LICENSE')}
${read('../Tools/pixelfx/NOTICE.md')}
Three.js license
${read('node_modules/three/LICENSE')} --></body></html>`)

