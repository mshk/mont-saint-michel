"""Original painted signs. Four columns of cells, each with a blade and a fascia."""
import json,math
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
shops=json.load(open('data/shops.json'))
out=Image.new('RGBA',(4096,3072))
fonts=Path('/System/Library/Fonts/Supplemental')
def label(t,x,y,w,h,col,font='Georgia Bold'):
 f=ImageFont.truetype(str(fonts/(font+'.ttf')),128)
 a,b,c,e=f.getbbox(t)
 ink=Image.new('RGBA',(c-a+8,e-b+8))
 ImageDraw.Draw(ink).text((4-a,4-b),t,font=f,fill=col)
 ink=ink.resize((int(w),int(h)),Image.Resampling.LANCZOS)
 im.alpha_composite(ink,(round(x-w/2),round(y-h/2)))
for i,r in enumerate(shops):
 im=Image.new('RGBA',(1024,512))
 d=ImageDraw.Draw(im)
 bg='#'+r['bg'];fg='#'+r['fg'];gold='#ddaf65';dark='#211d1a'
 k=r['motif'];oval=k in ['oval','sheep','mermaid','elf','shell']
 area=(14,20,466,470)
 if k=='mere':area=(70,12,410,480)
 if k=='vieille':area=(45,9,435,475)
 x,y,u,v=area
 for j,col,t in [(0,dark,10),(7,gold,6),(18,fg,2)]:
  rect=(x+j,y+j,u-j,v-j)
  if oval:d.ellipse(rect,bg if not j else None,col,t)
  else:d.rounded_rectangle(rect,16 if k in ['bell','mere'] else 43,bg if not j else None,col,t)
 if k in ['mermaid','sheep','elf']:
  d.ellipse((56,63,424,428),dark if k!='elf' else '#59a4b3',gold,6)
  for a in range(32):
   A=a*math.pi/16;xx=240+202*math.cos(A);yy=245+202*math.sin(A)
   d.ellipse((xx-5,yy-5,xx+5,yy+5),gold)
 if k=='mermaid':
  sea='#a7dad1'
  d.ellipse((214,134,254,178),fg)
  d.polygon([(212,150),(193,158),(157,196),(191,194),(224,163),(227,192),(211,223),(258,230),(242,192),(256,175),(303,157),(314,137),(274,158),(250,165)],fg)
  d.polygon([(212,217),(257,221),(281,250),(275,281),(239,296),(192,289),(149,255),(128,258),(101,226),(135,235),(145,205),(154,249),(204,269),(230,253)],sea)
  for j in range(4):d.arc((130+j*52,270,198+j*52,320),0,169,sea,6)
 elif k=='sheep':
  for a,b in [(216,244),(280,243),(175,216),(218,207),(267,207),(304,224)]:d.ellipse((a-49,b-36,a+49,b+36),fg,gold,2)
  d.ellipse((114,201,176,268),fg);d.ellipse((127,221,134,228),dark)
  d.line([(109,188),(150,215),(177,195)],gold,9)
 elif k=='elf':
  for j,(coat,cap) in enumerate([('#fff4d8','#ffcf39'),('#6b477d','#aa2f2e'),('#a5d090','#b02627')]):
   a=148+j*90;b=191-j*10
   d.polygon([(a-24,b+60),(a-56,b+121),(a-34,b+114),(a,b+79),(a+22,b+120),(a+47,b+129),(a+24,b+58)],cap)
   d.polygon([(a-37,b+69),(a-17,b+11),(a-65,b-14),(a-16,b-7),(a+62,b-17),(a+21,b+11),(a+37,b+69)],coat)
   d.ellipse((a-21,b-43,a+21,b-1),'#ffc996')
   d.polygon([(a-25,b-30),(a+38,b-72),(a+24,b-36)],cap)
   d.ellipse((a+6,b-27,a+10,b-23),dark)
 elif k=='mere':
  d.rectangle((101,36,379,322),dark,gold,4)
  d.ellipse((217,75,267,126),'#e4be94')
  d.polygon([(184,155),(214,120),(260,120),(302,154),(277,197),(306,294),(174,294),(199,199)],'#ece4d2')
  d.line([(184,181),(232,192),(303,158)],'#928576',12)
  d.ellipse((210,59,277,89),'#fffbed')
 elif k=='keys':
  d.polygon([(128,66),(352,66),(346,181),(322,218),(240,260),(159,218),(134,181)],'#085b83',gold,7)
  for s in [-1,1]:
   a=240+s*51;d.ellipse((a-19,81,a+19,119),None,fg,8)
   d.line([(a,116),(240-s*58,212),(240-s*66,198),(240-s*43,176)],fg,10)
 elif k=='bell':
  d.polygon([(171,296),(191,261),(200,227),(224,206),(257,206),(280,227),(290,261),(309,296)],gold,dark,5)
  d.ellipse((229,292,251,311),gold)
  label('CRÊPERIE',240,76,320,43,fg)
 elif k=='shell':
  for j in range(-5,6):
   a=j*.235;d.line([(240,270),(240+110*math.sin(a),223-120*math.cos(a))],gold,13)
 elif k=='cross':
  d.rectangle((215,61,265,210),fg);d.rectangle((166,112,314,162),fg)
 elif k=='crown':
  d.polygon([(133,94),(185,133),(240,78),(295,133),(348,94),(321,184),(159,184)],gold)
  d.line((157,198,324,198),fg,7)
 elif k not in ['vieille','hotel']:
  label('✦',240,110,64,62,gold,'Arial Unicode')
 if k in ['elf','mermaid','sheep']:
  d.rounded_rectangle((38,311,442,380),14,'#8b2229' if k=='elf' else bg,gold,4)
  label(r['lines'][0],240,346,360,47,fg,'Georgia Bold Italic')
  if k!='elf':label(r['sub'],240,400,191,24,fg)
 elif k=='mere':
  for n,t in enumerate(r['lines']):label(t,240,361+n*57,248,41,fg)
 else:
  if k in ['hotel','vieille']:label('Hôtel',240,89,139,44,fg,'Georgia Italic')
  dy=154 if k=='bell' else 248 if k!='keys' else 279
  for n,t in enumerate(r['lines']):
   label(t,240,dy+77*(n-(len(r['lines'])-1)*.5),min(len(t)*46,330 if k=='vieille' else 368),61 if len(t)<12 else 46,fg,'Georgia Bold' if t.isupper() else 'Georgia Bold Italic')
  d.line((126,346,354,346),gold,4)
  label(r['sub'],240,385,min(len(r['sub'])*21,271),32,fg,'Georgia')
 # Long lintel and optional awning strip
 fascia='#f0dfc1' if k in ['keys','sheep'] else bg
 for j in [0,1]:
  top=12+j*128
  d.rounded_rectangle((488,top,1014,top+106),5,fascia,gold if k!='mere' else fg,3)
  d.line((495,top+9,1006,top+9),gold,1);d.line((495,top+96,1006,top+96),gold,1)
  name=r['name'].upper() if k not in ['sheep','hotel','plate'] else r['name']
  if j:name={'mermaid':'BAR • CRÊPERIE    AU 1er ÉTAGE','keys':'HÔTEL  •  RESTAURANT','sheep':'HÔTEL','mere':'LA MÈRE POULARD'}.get(k,r['sub'])
  label(name,751,top+53,min(477,len(name)*42),52 if len(name)<19 else 43,'#74322a' if fascia!=bg else fg,'Arial Bold' if k=='mere' else 'Georgia Bold')
 out.alpha_composite(im,(i%4*1024,i//4*512))
out.save('data/enseignes.png',optimize=True)
