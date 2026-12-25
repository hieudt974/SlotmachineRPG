"""Generate only the Unity march sheets, leaving idle and concept art intact."""
from rear import HEROES, Image, art, render, root

target=art/'Home'/'Walk'
target.mkdir(exist_ok=True)
review=Image.new('RGB',(900,544),'#edd79f')
for j,(h,_,_,forms) in enumerate(HEROES):
 for i,parts in enumerate(forms,1):
  uid=f'hero_{h}_f{i}'
  strip=Image.new('RGBA',(448,48))
  for f in range(8):
   sprite=render(h,i,parts,f,walk=True)
   strip.paste(sprite,(56*f,0))
   if f==3:
    sample=sprite.resize((168,144),0)
    review.paste(sample,(90*j-39,136*i-140),sample)
  strip.save(target/(uid+'.png'))
review.save(root/'Concept/Home_v02/WalkRoster.png')
samples=[]
for f in range(8):
 page=Image.new('RGB',review.size,'#edd79f')
 for j,(h,_,_,forms) in enumerate(HEROES):
  for i,parts in enumerate(forms,1):
   sprite=render(h,i,parts,f,walk=True).resize((168,144),0)
   page.paste(sprite,(90*j-39,136*i-140),sprite)
 samples.append(page)
samples[0].save(root/'Concept/Home_v02/WalkRoster.gif',save_all=True,append_images=samples[1:],duration=110,loop=0)
