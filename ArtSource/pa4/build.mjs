import {existsSync,copyFileSync,mkdirSync,readdirSync} from 'node:fs'
import {join,resolve,relative,sep} from 'node:path'
import {spawnSync} from 'node:child_process'
import {game,out,src} from './pixel.mjs'

if (!out || out.startsWith('-')) throw Error('Usage: node ArtSource/pa4/build.mjs OUTPUT [--install]')
const root=resolve(out)
const fromGame=relative(game,root)
if(!fromGame || (!fromGame.startsWith('..'+sep) && !fromGame.includes(':')))throw Error('Choose an output directory outside Resources/Art')
mkdirSync(root,{recursive:true})
for(const job of ['heroes','summons','effects','projectiles','monsters/build','monsters/effects','monsters/projectiles']){
 const args=[join(src,job+'.mjs'),root]
 if(job==='monsters/build')args.push('--merge')
 const result=spawnSync(process.execPath,args,{stdio:'inherit'})
 if(result.status!==0)throw Error('Build failed in '+job)
}
const assets=[]
for(const [dir,n] of Object.entries({Units:228,Vfx:66,Props:41})){
 const files=readdirSync(join(root,dir)).filter(f=>f.endsWith('.png'))
 if(files.length!==n)throw Error('Unexpected files in '+dir)
 for(const file of files)assets.push(join(dir,file))
}
assets.push('units.json','vfx.json')
for(const f of assets){
 if(!existsSync(join(game,f))||!existsSync(join(game,f+'.meta')))throw Error('Missing project asset or meta: '+f)
}
if(process.argv.includes('--install')){
 for(const f of assets)copyFileSync(join(root,f),join(game,f))
}
console.log('Built '+assets.length+' files in '+root)
