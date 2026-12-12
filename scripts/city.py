import bpy as b, os,random as R,math,sys,time
from math import *
from mathutils import Vector,Euler
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.render.fps=24;s.frame_end=720
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Storm');s.world.color=(.048,.115,.23)
s.cycles.samples=24;s.cycles.device='GPU'
s.render.resolution_x=1920;s.render.resolution_y=804
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.38
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=3
s.cycles.sample_clamp_indirect=4
R.seed(73);u=R.uniform;pick=R.choice
def anim(o,k,points):
 for f,v in points:
  setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def mat(n,c=(.04,.06,.08),met=.5,r=.35,e=0,tex='',grain=0):
 m=b.data.materials.new(n);m.use_nodes=True
 t=m.node_tree;N=t.nodes.new;L=t.links.new
 p=t.nodes.get('Principled BSDF');i=p.inputs
 i['Base Color'].default_value=(*c,1);i['Metallic'].default_value=met;i['Roughness'].default_value=r
 if e:
  i['Emission Color'].default_value=(*c,1);i['Emission Strength'].default_value=e
  m.cycles.emission_sampling='NONE'
 if tex:
  a=N('ShaderNodeTexImage');a.image=b.data.images.load(str(root/'textures'/tex))
  L(a.outputs[0],i['Emission Color'])
  if tex!='grid.png':
   anim(i['Emission Strength'],'default_value',[(f,e*u(.55,1.25)) for f in range(1,740,17)])
 if grain:
  co=N('ShaderNodeTexCoord').outputs['Object']
  def noise(sc):
   a=N('ShaderNodeTexNoise');L(co,a.inputs[0]);a.inputs['Scale'].default_value=sc;a.inputs['Detail'].default_value=4
   return a.outputs[0]
  def ramp(src,lo,hi):
   a=N('ShaderNodeValToRGB');L(src,a.inputs[0])
   for x,v,h in zip(a.color_ramp.elements,(lo,hi),(.39,.59)):x.position=h;x.color=(*v,1)
   return a.outputs[0]
  w=noise(.85);a=N('ShaderNodeBump')
  a.inputs['Strength'].default_value=.48;a.inputs['Distance'].default_value=.016 if grain==2 else .034
  L(noise(64 if grain==2 else 9),a.inputs['Height']);L(a.outputs[0],i['Normal'])
  L(ramp(w,[v*.25 for v in c],c),i['Base Color'])
  L(ramp(w,(r*.35,)*3,(r*1.55,)*3),i['Roughness'])
  if grain==2:
   L(ramp(w,(.035,)*3,(.88,)*3),a.inputs['Strength'])
   i['Coat Weight'].default_value=.45;i['Coat Roughness'].default_value=.09
 return m
steel=mat('Gunmetal',(.105,.14,.17),.82,.32,grain=1);rust=mat('Oxide',(.23,.085,.036),.66,.5,grain=1)
wall=mat('Clinker',(.21,.24,.26),.13,.52,grain=1)
ink=mat('Graphite',(.011,.016,.025),.46,.32);glass=mat('Obsidian',(.015,.042,.058),.7,.117)
road=mat('Water seal',(.055,.057,.067),.17,.245,grain=2)
paint=mat('Resin',(.74,.48,.12),.21,.32,grain=1)
ice,blue,red,pink,gold,white,lime=[mat('Tube',c,e=8) for c in [( .18,.86,1),(.05,.27,1),(1,.016,.005),(1,.006,.18),(1,.32,.046),(1,.84,.6),(.8,1,.06)]]
fac=mat('Habitat',(.032,.056,.081),.54,.27,1.9,'grid.png')
ads=[mat('Lightbox',e=5,tex=f'sign{i}.png') for i in range(16)]
nami=mat('NAMI',e=3.3,tex='nami.png')
buf=defaultdict(lambda:[[],[],[]])
def obj(name,d,par=None):
 o=b.data.objects.new(name,d);s.collection.objects.link(o);o.parent=par;return o
def flush(name,par=None,bev=0):
 for m,(vs,fs,uv) in buf.items():
  d=b.data.meshes.new(name);d.from_pydata(vs,[],fs);d.materials.append(m);d.update()
  if uv:d.uv_layers.new().data.foreach_set('uv',uv)
  o=obj(name+' • '+m.name,d,par)
  if bev:
   a=o.modifiers.new('Edge','BEVEL');a.width=bev;a.segments=3;a.harden_normals=True
 buf.clear()
def mesh(m,v,f):
 vs,fs,_=buf[m];j=len(vs);vs.extend(v);fs.extend([tuple(j+k for k in g) for g in f])
cube=[(i,j,k) for k in [-.5,.5] for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
faces=[(0,3,2,1),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
def box(m,x,y,z,w,d,h,rot=None):
 v=[(a*w,b*d,c*h) for a,b,c in cube]
 if rot:
  M=Euler(rot).to_matrix();v=[M@Vector(q) for q in v]
 mesh(m,[(x+a,y+b,z+c) for a,b,c in v],faces)
def panel(m,x,y,z,w,h,side=0,win=False):
 dx,dy=(0,-side*w/2) if side else (w/2,0)
 mesh(m,[(x+a*dx,y+a*dy,z+c*h/2) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)])
 X,Y,W,H=(u(0,1),u(0,1),w/94,h/202) if win else (0,0,1,1)
 buf[m][2].extend([X,Y,X+W,Y,X+W,Y+H,X,Y+H])
def pipe(m,a,c,r,n=10):
 A=Vector(a);C=Vector(c);M=(C-A).to_track_quat('Z','Y')
 vs=[P+M@Vector((cos(j*tau/n)*r,sin(j*tau/n)*r,0)) for P in [A,C] for j in range(n)]
 mesh(m,vs,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))])
def lamp(x,y,z,c,p,r=1,par=None):
 d=b.data.lights.new('Pool','POINT');d.color=c;d.energy=p;d.shadow_soft_size=r
 o=obj('Pool',d,par);o.location=(x,y,z);return o
cyan=(.09,.64,1);rose=(1,.018,.089);amber=(1,.29,.06)
def tower(x,y,w,d,h,detail):
 col=pick([blue,ice,gold,red,pink]);skin=pick([wall,steel,ink])
 box(skin,x,y,h/2,w,d,h)
 panel(fac,x,y-d/2-.025,h/2,w-.45,h-.7,0,True)
 for a in [-1,1]:
  X=x+a*w/2
  panel(fac,X+a*.025,y,h/2,d-.42,h-.7,a,True)
  for j in range(3 if detail else 1):
   box(skin,X,y+u(-.48,.48)*d,h/2,u(.4,1.6),u(.3,2),h+1)
  box(steel,X,y-d/2,h/2,1,1,h+2)
  if R.random()<.57:box(col,X,y-d/2-.51,h*.81,.115,.11,h*.37)
 for j in range(0,int(h),pick([5,9,14,21])):
  box(ink,x,y,j,w+.53,d+.53,.52)
  if detail:box(steel,x,y,j+.39,w+.68,d+.68,.12)
 for j in range(int(w/4)):
  box(skin,x-w*.45+j*4,y-d/2,h/2,.38,u(.45,1.8),h+u(0,4))
 for i in range(6):
  X=x+u(-.32,.32)*w;Y=y+u(-.33,.33)*d;H=u(2,h*.144)
  box(steel,X,Y,h+H/2,w*u(.08,.31),d*u(.12,.28),H)
  if i%2:
   box(ink,X,Y,h+H,.23,.23,H*1.94);box(red,X,Y,h+H*2,.34,.34,.47)
 if detail:
  for j in range(34):
   z=u(8,h);X=x+u(-.46,.46)*w
   box(steel,X,y-d/2-.62,z,u(1,4),1.26,u(.65,2))
   box(pick([ink,ink,ice,gold]),X,y-d/2-1.27,z,1,.08,.09)
for i in range(-8,9):
 for j in range(-1,12):
  if i==0 and j<4 or abs(i)==1 and j<4:continue
  tower(i*39+u(-4,4),j*39+u(-4,4),u(18,30),u(19,30),u(62,263),j<6 and abs(i)<5)
flush('Outer city')
for a in [-1,1]:
 for j in range(-1,5):
  y=27*j;h=pick([51,76,99,147,176])
  tower(a*20,y,22,23,h,True)
  for k in range(6):
   Y=y+u(-11,11);r=u(.08,.38)
   pipe(pick([rust,steel]),(a*8.54,Y,4),(a*8.54,Y,h),r)
   for z in range(6,int(h),5):box(ink,a*8.54,Y,z,r*2.4,r*2.4,.2)
  for k in range(7,46,6):
   box(steel,a*8.1,y,k,1.86,13,.21)
   for Z in [k+.6,k+1.1]:box(steel,a*7.19,y,Z,.05,13,.06)
   for Y in range(-6,7):box(steel,a*7.19,y+Y,k+.58,.07,.07,1.16)
   for Y in [4,4.6]:box(steel,a*7.04,y+Y,k+3,.065,.065,6)
   for l in range(18):box(steel,a*7.04,y+4.3,k+l/3,.06,.66,.045)
  if j!=1 or a<0:
   panel(pick(ads[8:]),a*6.97,y,25,4.7,21,a)
  for k in range(3):
   z=u(6,17);Y=y+k*7-8
   box(steel,a*6.75,Y,z,1.38,.37,5.8)
   panel(pick(ads[8:]),a*6.75,Y-.2,z,1.31,5.7)
tower(0,127,42,34,212,True)
for a in [-1,1]:
 box(steel,a*16,108,110,6,6,220)
 for j in range(3):box(ice,a*(14+j),104.9,149,.17,.14,138)
for x,y,z,w,side in [(0,103,132,31,0),(6.89,27,21,16,1),(-20,40,98,21,0),(0,103,32,25,0)]:
 panel((mat('ID',e=3,tex='id0.png' if z==32 else 'id1.png') if z in (32,98) else nami),x,y,z,w,w*1.5,side)
 lamp(x,y-2,z,rose,2100,4)
flush('Spine')
for y,z in [(9,27),(36,16),(62,43),(83,9),(96,78),(69,105)]:
 box(wall,0,y,z,46,4,1.3)
 for a in [-1,1]:
  for k in [0,1.3,2.1]:box(steel,0,y+a*2,z+k,46,.15,.18)
  for x in range(-20,21):box(steel,x,y+a*2,z+1.4,.076,.08,1.42)
  pipe(rust,(-25,y+a*1.4,z-1),(25,y+a*1.4,z-1),.33)
 for x in range(-18,19,4):
  box(pick([gold,ice]),x,y-2.13,z,2,.09,.084)
  box(steel,x,y,z-.82,.31,4.4,.46)
 if y==36:
  box(glass,0,y,z+2,21,3.9,3)
  for x in range(-9,10):
   box(steel,x,y-2,z+2,.12,.33,3)
   box(white,x,y-2,z+2.88,.75,.11,.12)
for j in range(32):
 y=u(-14,92);z=u(7,44);sag=u(1,5);slope=u(-.36,.36)
 for l in range(pick([1,2,4])):
  def pt(i):return (i,y+slope*i,z+.16*l-(sag+.17*l)*(1-(i/10)**2))
  for i in range(-10,10):pipe(ink,pt(i),pt(i+1),.025+l*.012,6)
flush('Crossings')
box(road,0,35,-.14,16,180,.28)
for a in [-1,1]:
 for j in range(-13,49):
  box(wall,a*6.75,j*2,.052,4.5,1.982,.20)
  box(steel,a*4.52,j*2,.08,.19,1.97,.18)
  box(paint,a*4.16,j*2,.001,.09,1.93,.002)
  if j%4==0:
   box(ink,a*4.34,j*2,.006,.22,.84,.012)
   for k in range(13):box(steel,a*4.34,j*2-.39+k*.065,.013,.22,.019,.017)
   box(steel,a*4.87,j*2,.61,.105,.12,1)
   box(gold,a*4.87,j*2,.98,.11,.125,.09)
   if j%8:
    for Y in [-1.24,1.24]:box(steel,a*4.87,j*2+Y,.61,.1,.1,1)
    for Z in [.6,1.08]:box(steel,a*4.87,j*2,Z,.08,2.5,.072)
 for j in range(-3,11):
  y=j*7
  idx=(j+2 if a==1 else 6-j)%8
  c=[amber,cyan,rose,amber,cyan,amber,rose,cyan][idx]
  box(ink,a*8.95,y,2.5,1.45,7,5)
  box(glass,a*8.15,y,1.66,.1,6.6,2.96)
  box(steel,a*7.96,y,3.87,.56,6.96,1.57)
  panel(ads[idx],a*7.66,y,3.87,6.52,1.49,a)
  box(ink,a*7.23,y,3.01,1.95,7,.18)
  box(pick([ice,gold,white]),a*6.29,y,2.95,.043,6.74,.045)
  lamp(a*6.53,y,2.69,c,195,1.22)
  if j%2==0:lamp(a*5.86,y,4.3,c,440,1.35)
  for k in range(-3,4):
   Y=y+k
   box(ink,a*7.88,Y,1.59,.25,.078,2.87)
   box(pick([gold,ice,white]),a*8.04,Y+.45,2.54,.08,.81,.054)
   for Z in [.62,1.09,1.55,2.03]:
    box(steel,a*7.99,Y,Z,.23,1,.048)
    for l in range(5):
     box(pick([rust,steel,ink,wall,paint,glass]),a*7.97,Y+.12+l*.16,Z+.13,.126,.118,u(.11,.32))
  box(wall,a*7.73,y+3.26,1.62,.84,.5,3)
  for k in range(3):
   Y=y-2.4+1.81*k;X=a*8.04
   box(steel,X,Y,5.48,1,1.66,1.1)
   pipe(ink,(X,Y,5.48),(a*7.51,Y,5.48),.438,24)
   for l in range(-5,6):box(steel,a*7.49,Y,5.48+l*.072,.04,.89,.023)
  if j%2==0:
   X=a*6.91;Y=y-2.35
   box(pick([rust,steel]),X,Y,1.15,.84,1.29,2)
   box(ink,X-a*.43,Y,1.39,.04,1.16,1.29)
   for k in range(4):
    box(white,X-a*.48,Y,1.99-k*.27,.038,1.04,.026)
    for l in range(7):
     yy=Y-.45+l*.146
     pipe(pick([paint,rust,steel,blue,red,glass]),(X-a*.48,yy,1.78-k*.27),(X-a*.48,yy,1.954-k*.27),.049)
   box(ink,X-a*.43,Y,.49,.07,.81,.204)
   box(ice,X-a*.49,Y+.39,.72,.07,.20,.11)
  for l in range(3):
   Y=y+u(2.1,3.13);X=a*u(5.44,6.89)
   box(rust,X,Y,.38,.55,.47,.46,(0,0,u(-1,1)))
   pipe(ink,(X+.24,Y,.18),(X+.28,Y,.55),.23,8)
   pipe(ink,(X+.28,Y,.55),(X+.24,Y,.67),.086,6)
 for y in [-2,19,44]:
  pipe(steel,(a*5,y,.1),(a*5,y,6),.088)
  pipe(steel,(a*5,y,5.9),(a*2.9,y,5.9),.074)
  box(ink,a*3,y,5.58,.49,.43,1.26)
  for l in range(3):pipe(red if l==0 else glass,(a*3,y,6-.4*l),(a*3,y-.24,6-.4*l),.154,20)
  lamp(a*3,y,5.3,rose,64)
for j in range(-8,27):
 box(paint,0,j*4,.002,.124,1.86,.003)
 if j%2:
  pipe(steel,(-2,j*4,-.03),(-2,j*4,.009),.433,48)
  for k in range(-5,6):box(ink,-2+k*.061,j*4,.011,.025,.53,.005)
for j in range(120):
 x=u(-4,4);y=u(-19,38)
 for l in range(9):
  X=x+u(-.16,.14);Y=y+u(.02,.23)
  pipe(ink,(x,y,.001),(X,Y,.001),u(.002,.009),4);x,y=X,Y
flush('Market',bev=.009)
# rotating orbital sign
orb=obj('Orbital hologram',None);orb.location=(5.94,1,4.68)
for j in range(6):
 q=Euler((j*.52,.4,j*.52)).to_matrix()
 def arc(t):return q@Vector((cos(t),sin(t),0))
 for l in range(48):pipe(ice if j<5 else pink,arc(l*tau/48),arc((l+1)*tau/48),.013,5)
flush('Projection',orb);anim(orb,'rotation_euler',[(1,(0,0,0)),(720,(4,0,20))])
lamp(5.94,1,4.68,cyan,267)
# Bodywork loft sections (y, half width, low, high)
def loft(m,sections):
 v=[];f=[]
 for j,(y,w,z,h) in enumerate(sections):
  v.extend([(x*w,y,z+(h-z)*t) for x,t in [(-.8,0),(.8,0),(1,.27),(.96,.72),(.76,1),(-.76,1),(-.96,.72),(-1,.27)]])
  if j:
   for i in range(8):
    k=(j-1)*8+i;l=(j-1)*8+(i+1)%8;f.append((k,k+8,l+8,l))
 mesh(m,v,f+[tuple(range(8)),tuple(reversed(range(len(v)-8,len(v))))])
car=obj('Night cab',None)
lac=mat('Petrol enamel',(.074,.16,.183),.76,.18)
loft(lac,[(-2.55,.84,.18,.59),(-2.31,1.04,.124,.74),(-1,1.07,.13,.88),(1.4,1.065,.13,.94),(2.36,.96,.21,.89)])
loft(glass,[(-1.29,.95,.76,.82),(-.34,.89,.79,1.374),(.68,.88,.81,1.39),(1.96,.94,.81,.93)])
box(lac,0,.18,1.377,1.37,1.09,.069)
flush('Chassis',car,.025)
for a in [-1,1]:
 flush('Trim',car,.01)
 for Y in [-1.61,1.53]:
  wheel=obj('Rotor',None,car);wheel.location=(0,Y,.378)
  for x,r,m in [(1.084,.374,ink),(1.094,.266,steel),(1.107,.208,ink),(1.118,.104,lac)]:
   pipe(m,(a*.86,Y,.378),(a*x,Y,.378),r,40)
  for j in range(24):
   t=tau*j/24
   box(steel,a*1.113,Y+.183*cos(t),.378+.183*sin(t),.021,.158,.023,(t+.35,0,0))
  for vs,fs,uv in buf.values():
   for ii,(xx,yy,zz) in enumerate(vs):vs[ii]=(xx,yy-Y,zz-.378)
  flush('Turbine',wheel,.005)
  anim(wheel,'rotation_euler',[(258,(0,0,0)),(453,(177,0,0))])
 box(ink,a*1.04,0,.28,.09,2.4,.21)
 box(gold,a*1.09,0,.317,.022,1.78,.025)
 box(lac,a*.853,.24,1.09,.069,.138,.558)
 box(lac,a*1.039,-.86,1.01,.269,.245,.095)
 box(ink,a*.554,-2.555,.491,.677,.095,.149)
 for k in range(6):box(ice,a*(.319+.093*k),-2.61,.51,.079,.027,.042)
 box(white,a*.556,-2.608,.454,.558,.025,.011)
 box(gold,a*.879,-2.55,.464,.039,.081,.094)
 box(steel,a*.71,-2.54,.317,.096,.08,.27,(0,a*.31,0))
 box(ink,a*.48,-2.60,.197,.724,.15,.052)
 for k in range(5):box(ink,a*.602,-2.143+k*.065,.77+k*.008,.23,.021,.026)
 pipe(lac,(a*.837,-1.21,.83),(a*.669,-.34,1.362),.038)
 box(ink,a*1.053,.29,.61,.018,.029,.56)
 box(red,a*.48,2.36,.72,.92,.073,.079)
 lamp(a*.72,-2.74,.5,cyan,42,.21,car);lamp(a*.77,2.59,.63,rose,65,.18,car)
 d=b.data.lights.new('Headlights','SPOT');d.energy=935;d.spot_size=1.14;d.spot_blend=.66
 o=obj('Beam',d,car);o.location=(a*.71,-2.6,.5);o.rotation_euler=(-1.42,0,0)
box(ink,0,-2.565,.31,.42,.082,.144)
for k in range(3):box(gold,(k-1)*.044,-2.613,.31,.021,.008,.068,(0,.4,0))
for j in range(6):box(ink,0,-2.556,.23+j*.038,1.34,.047,.021)
flush('SR 52',car,.023)
anim(car,'location',[(258,(1.65,31,0)),(453,(1.65,-36,0))])
for j in range(13):
 jet=obj('Skiff',None)
 loft(steel,[(-3,.53,.02,.34),(-1.4,1.5,-.44,.77),(1.81,1.34,-.38,.64),(3,.91,-.16,.52)])
 loft(glass,[(-2.72,.52,.2,.46),(-.67,.85,.58,1.1),(.78,.79,.55,.69)])
 for a in [-1,1]:
  box(ink,a*1.34,.2,.07,.62,4,.64)
  for l in range(5):box(steel,a*1.34,l*.32,-.278,.58,.17,.16)
  box(ice,a*1.34,2.217,.06,.53,.15,.28);box(red,a*1.34,-1.81,0,.47,.08,.09)
  box(white,a*.61,0,-.412,.048,2,.048)
 flush('Skiff',jet,.076)
 if j==0:
  jet.scale=(1.8,)*3;anim(jet,'location',[(584,(-4,-65,35)),(720,(4,102,171))])
  jet.rotation_euler=(.68,0,-.048)
 else:
  y=u(16,87);z=u(67,167);jet.rotation_euler.z=-pi/2
  anim(jet,'location',[(1,(-j*9,y,z)),(720,(u(115,290),y,z+12))])
def fog(n,d,c):
 m=b.data.materials.new(n);m.use_nodes=True;t=m.node_tree
 t.nodes.remove(t.nodes.get('Principled BSDF'))
 p=t.nodes.new('ShaderNodeVolumePrincipled')
 p.inputs['Density'].default_value=d;p.inputs['Color'].default_value=(0,0,0,1)
 p.inputs['Emission Strength'].default_value=d;p.inputs['Emission Color'].default_value=(*c,1)
 t.links.new(p.outputs[0],t.nodes.get('Material Output').inputs['Volume'])
 return m
box(fog('Air',.007,(.029,.079,.135)),0,120,130,980,970,300)
flush('Atmosphere')
for j,(start,end,A,B,C,D,lens,focus) in enumerate([
 (1,144,(-14,-61,241),(0,-36,207),(15,64,142),(6,66,118),21,140),
 (145,288,(-4,-14,22),(2,17,17),(1,33,18),(4,51,15),22,32),
 (289,456,(-.68,-10,.19),(-.48,-6,.53),(2,4,-1.55),(2,7,1.42),27,5),
 (457,600,(.48,-10,1.44),(.75,-1,1.9),(7,1,2.96),(7,7,2.81),21,9),
 (601,720,(0,-9,52),(0,20,125),(0,60,91),(0,80,176),20,70)]):
 d=b.data.cameras.new('Lens');cam=obj('S0'+str(j+1),d)
 d.lens=lens;d.clip_end=900;d.dof.use_dof=True;d.dof.focus_distance=focus;d.dof.aperture_fstop=2 if j!=2 else 1.9
 anim(cam,'location',[(start,A),(end,B)])
 anim(cam,'rotation_euler',[(f,(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()) for f,p,q in [(start,A,C),(end,B,D)]])
 s.timeline_markers.new(cam.name,frame=start).camera=cam
 if j==0:s.camera=cam
for o in [car,jet,orb]+[a for a in s.objects if a.name.startswith(('Skiff','Rotor')) and a.type=='EMPTY']:
 for fc in o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
exec((root/'scripts/weather.py').read_text(encoding='utf-8-sig'))
s.frame_set(1)
b.ops.file.pack_all()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'blender/Neon.blend'))
if '--' in sys.argv:exec((root/'scripts/render.py').read_text(encoding='utf-8-sig'))



