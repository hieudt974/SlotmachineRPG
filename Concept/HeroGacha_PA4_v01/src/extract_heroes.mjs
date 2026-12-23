import {forms} from 'file:///D:/ClaudeProject/SlotmachineRPG/ArtSource/pa4/forms.mjs'
import {names,Img} from 'file:///D:/ClaudeProject/SlotmachineRPG/ArtSource/pa4/pixel.mjs'
const only=process.argv.slice(3).map(Number)
for(const n of only) forms(n).forEach((f,t)=>f(88).outline().save(process.argv[2]+`/${names[n]}_${t+1}.png`))
