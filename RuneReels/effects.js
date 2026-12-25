import {createFrame,createFx,clearFrame,composite} from '../Tools/pixelfx/src/core/index.js'
import * as spawn from '../Tools/pixelfx/src/fx/arcane/mana-burst.js'
import * as heal from '../Tools/pixelfx/src/fx/holy/heal-aoe.js'
import * as slash from '../Tools/pixelfx/src/fx/melee/sword-slash.js'
import * as spear from '../Tools/pixelfx/src/fx/melee/thrust.js'
import * as flurry from '../Tools/pixelfx/src/fx/melee/dagger-flurry.js'
import * as axe from '../Tools/pixelfx/src/fx/melee/heavy-cleave.js'
import * as death from '../Tools/pixelfx/src/fx/spawn/poof.js'
import * as hit from '../Tools/pixelfx/src/fx/impacts/hit-spark.js'
import * as spell from '../Tools/pixelfx/src/fx/lightning/lightning-strike.js'
import * as shield from '../Tools/pixelfx/src/fx/impacts/shield-block.js'
const mods={spawn,heal,slash,spear,flurry,axe,death,hit,spell,shield}
const surface=document.createElement('canvas')
surface.width=420;surface.height=730;surface.id='sparks'
document.getElementById('fx').append(surface)
const ctx=surface.getContext('2d'),frame=createFrame(420,730),pixels=ctx.createImageData(420,730)
let active=[],dirty=false
export function clear(){active=[];ctx.clearRect(0,0,420,730)}
export function burst(type,x,y,flip=false,delay=0){
 const mod=mods[type]||hit
 const fx=createFx(mod,{x:Math.round(x),y:Math.round(y),flip,seed:Math.floor(Math.random()*10000)})
 const speed=type==='spell'?3:type==='axe'||type==='heal'?2.2:type==='spawn'?1.35:1.45
 active.push({fx,delay,speed})
}
export function drawFx(dt){
 if(!active.length){if(dirty)clear();dirty=false;return}
 dirty=true;clearFrame(frame)
 for(const a of active){
  a.delay-=dt;if(a.delay>0)continue
  a.fx.update(dt*a.speed);a.fx.draw(frame)
 }
 active=active.filter(a=>!a.fx.done())
 composite(frame,pixels.data)
 ctx.putImageData(pixels,0,0)
}
