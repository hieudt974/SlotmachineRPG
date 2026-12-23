// node probe.js: foes on the field and foes in contact over time, to pick honest (crowded) moments
global.ImageData=class{constructor(w,h){this.data=new Uint8ClampedArray(w*h*4)}};global.document={createElement:()=>({getContext:()=>({})})};
const src=require('fs').readFileSync(__dirname+'/core.js','utf8');const Battle=new Function(src+';return Battle')();
const B=new Battle();let o='',last=0;for(let i=0;i<60*70;i++){B.step(1/60);if(B.t<last){console.log('loop after',last.toFixed(1));break}last=B.t;if(i%60==0){const f=B.foes();o+=Math.round(B.t)+':'+f.length+'/'+f.filter(u=>!u.mov).length+' '+B.fx.map(x=>x.k).filter(k=>k!='hit')+'  '}}console.log(o)
