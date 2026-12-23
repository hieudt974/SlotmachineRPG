// node check.js: draws every unit of every style in rest, walk and all attack phases, reports errors and art cut by its canvas
global.ImageData=class{constructor(w,h){this.data=new Uint8ClampedArray(w*h*4)}};global.document={createElement:()=>({getContext:()=>({})})};
const fs=require('fs'),r=f=>fs.readFileSync(__dirname+'/'+f,'utf8');
const {S,K}=new Function(['core.js','fx.js','s1_8bit.js','s2_chibi.js','s3_slim.js'].map(r).join('\n')+';return{S:[S1,S2,S3],K:[...HEROES.map(h=>h[0]),...Object.keys(FOES)]}')();
let bad=0;for(const s of S)for(const k of K){const cut=new Set();for(let i=0;i<60;i++){const u={kind:k,atk:i%3?i/60:-1,mov:i%3==0,walk:i*.4,seed:1,cast:i%5?0:.6,face:1};try{const P=s.pix(u);P.clear();s.draw(P,u,i*.17);s.finish(P);for(let y=0;y<P.h;y++){if(P.d[y*P.w])cut.add('L');if(P.d[y*P.w+P.w-1])cut.add('R')}for(let x=0;x<P.w;x++){if(P.d[x])cut.add('T');if(P.d[(P.h-1)*P.w+x])cut.add('B')}}catch(e){bad++;console.log(s.name,k,e.message);break}}if(cut.size){bad++;console.log(s.name,k,'cut',[...cut].join(''))}}
console.log(bad?bad+' problems':'all fine')
