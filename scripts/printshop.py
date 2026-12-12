from PIL import Image,ImageDraw,ImageFont
import random as r
r.seed(33)
def label(x,y,t,size,c,font='msyhbd.ttc'):
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/'+font,size),fill=c,anchor='mm')
for j,(name,sub,color) in enumerate([
('深海食堂','ABYSS   /   NOODLES     24H','#ff4225'),('月面通信','LUNA   //   NETWORKS','#32ecff'),('夜航','NIGHT   FERRY    09','#ff1166'),('修理工房','MOTOR    +    SERVICE','#ffc232'),('雲端旅館','CLOUD   INN   406','#74ffe5'),('光子薬局','PHOTON    LABS','#ffd949'),('雨音','AMANE    •    AUDIO','#ff4767'),('環状線','ORBITAL   TRANSIT   07','#bcfaff')]):
 for v in range(2):
  w,h=(320,1440) if v else (1536,384)
  a=Image.new('RGB',(w,h),'#080b10');d=ImageDraw.Draw(a)
  d.rounded_rectangle((9,9,w-10,h-10),24,outline=color,width=6)
  if v:
   for i,c in enumerate(name):label(160,180+i*1060/len(name),c,224,color)
   label(160,1310,'//  0'+str(j+1),85,'white','bahnschrift.ttf')
  else:
   label(768,143,'  '.join(name),214,color)
   label(768,316,sub,63,'#fff2de','bahnschrift.ttf')
   for x in [90,1370]:
    for i in range(7):d.rectangle((x,69+i*38,x+70,85+i*38),color)
  a.save(f'textures/sign{j+8*v}.png')
a=Image.new('RGB',(2048,4096),'black');d=ImageDraw.Draw(a)
for y in range(0,4096,64):
 for x in range(0,2048,48):
  c=r.choice([(114,193,224),(189,235,255),(255,175,101),(75,145,197),(255,233,200)])
  k=r.uniform(.24,1) if r.random()<.34 else r.uniform(.01,.098)
  def col(f):return tuple(min(255,int(b*k*f)) for b in c)
  t=r.choice([10,17,22])
  d.rectangle((x+3,y+t,x+44,y+52),col(.77))
  d.rectangle((x+4,y+t,x+43,y+t+3),col(1.6))
  for i in range(6):
   u=x+r.randrange(4,41)
   d.rectangle((u,y+r.randint(26,50),u+r.randint(1,6),y+53),col(r.random()*.65))
  d.line((x+21,y+t,x+21,y+53),0,3)
  if r.random()<.3:
   for i in range(t,51,4):d.line((x+3,y+i,x+44,y+i),0)
a.save('textures/grid.png')

for j in range(2):
 a=Image.new('RGB',(1024,1536),'#010509');d=ImageDraw.Draw(a)
 c=['#35dcff','#ff4a20'][j]
 for i in range(30):
  x=86+i*12;y=130+i*16
  d.ellipse((x,y,1024-x,1100-i*9),outline=c,width=6)
 label(512,586,['07','溯'][j],390,'#ffefdf')
 label(512,1220,['ORBIT','SOMA'][j],296,c,'bahnschrift.ttf')
 label(512,1420,['T R A N S I T    +    0 7','S Y N T H    /    2 0 7'][j],53,'white')
 a.save(f'textures/id{j}.png')
