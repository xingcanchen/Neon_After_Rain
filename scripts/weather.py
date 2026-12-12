# Expanding capillary waves in the asphalt normal
t=road.node_tree;N=t.nodes.new;L=t.links.new
p=t.nodes.get('Principled BSDF');bump=next(a for a in t.nodes if a.type=='BUMP')
co=next(a for a in t.nodes if a.type=='TEX_COORD')
v=N('ShaderNodeTexVoronoi');v.voronoi_dimensions='2D';v.inputs['Scale'].default_value=2.9;L(co.outputs['Object'],v.inputs['Vector'])
def mathnode(method,x,y=0):
 a=N('ShaderNodeMath');a.operation=method
 for i,V in enumerate((x,y)):
  if isinstance(V,(float,int)):a.inputs[i].default_value=V
  else:L(V,a.inputs[i])
 return a.outputs[0]
clock=N('ShaderNodeValue').outputs[0];anim(clock,'default_value',[(i,i/16) for i in range(0,750,16)])
dist=v.outputs['Distance'];age=mathnode('FRACT',mathnode('ADD',clock,v.outputs['Color']))
diff=mathnode('SUBTRACT',mathnode('MULTIPLY',age,.53),dist)
pulse=mathnode('MULTIPLY',mathnode('SINE',mathnode('MULTIPLY',diff,69)),mathnode('MAXIMUM',0,mathnode('SUBTRACT',1,mathnode('MULTIPLY',mathnode('ABSOLUTE',diff,0),8))))
a=N('ShaderNodeBump');a.inputs['Distance'].default_value=.0027;a.inputs['Strength'].default_value= .63
L(mathnode('MULTIPLY',pulse,mathnode('SUBTRACT',1,age)),a.inputs['Height']);L(bump.outputs[0],a.inputs['Normal']);L(a.outputs[0],p.inputs['Normal'])
# Jet of condensation with animated noise and spherical falloff
m=fog('Vapour',1,(.34,.45,.51));t=m.node_tree;N=t.nodes.new;L=t.links.new
p=next(a for a in t.nodes if a.type=='PRINCIPLED_VOLUME')
p.inputs['Color'].default_value=(.69,.75,.83,1)
co=N('ShaderNodeTexCoord').outputs[0]
dist=N('ShaderNodeVectorMath');dist.operation='DISTANCE';L(co,dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,.5)
noise=N('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=5;L(co,noise.inputs[0]);anim(noise.inputs['W'],'default_value',[(i,i/38) for i in range(0,751,25)])
val=mathnode('MULTIPLY',mathnode('MAXIMUM',0,mathnode('SUBTRACT',.5,dist.outputs['Value'])),mathnode('MAXIMUM',0,mathnode('SUBTRACT',noise.outputs[0],.446)))
L(mathnode('MULTIPLY',val,13),p.inputs['Density']);L(mathnode('MULTIPLY',val,6),p.inputs['Emission Strength'])
for X,Y in [(4.38,0),(-4.38,8),(4.38,16),(-4.38,-8),(4,38)]:
 box(m,X,Y,1.02,1.72,2.3,2.59)
flush('Steam')
# Rain streaks distributed along the camera paths
rain=mat('Rain',(.37,.61,.73),e=1.23)
for j,Z in enumerate([0,68,174]):
 cloud=obj('Squall',None)
 for k in range(12000):
  x=u(-10,10);y=u(-44,40);z=u(-6,160);l=u(.075,.21);r=u(.001,.005)
  mesh(rain,[(x-r,y,z),(x+r,y,z),(x-.017,y,z+l)],[(0,1,2)])
 flush('Rain',cloud)
 anim(cloud,'location',[(i,(0,0,Z-(i%800)*.139)) for i in range(0,722,800) for i in (i,i+799)])
 for fc in cloud.animation_data.action.layers[0].strips[0].channelbag(cloud.animation_data.action_slot).fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
spray=mat('Spray',(.22,.35,.44),e=1.16)
for a in [-1,1]:
 for Y in [-1.6,1.55]:
  for k in range(750):
   t=u(.001,1);x=a*(1+t*u(.18,.8));y=Y+t*u(.7,2.3);z=max(.009,t*(u(.15,1.2)-t))
   mesh(spray,[(x,y,z),(x+.012,y,z),(x+.03*a,y+.068,z+.043-.079*t)],[(0,1,2)])
flush('Wheel wake',car)
for y,z in [(36,16),(83,9),(62,43)]:
 for i in range(4):
  pod=obj('Shuttle',None)
  box(steel,0,0,1.63,5,1.7,1.85)
  box(glass,0,-.85,1.83,4.74,.06,.87)
  for j in range(7):box(gold if i%2 else ice,j*.64-1.98,-.91,1.97,.54,.08,.17)
  flush('Shuttle',pod,.075)
  anim(pod,'location',[(1,(-185+i*46,y,z)),(720,(54+i*46,y,z))])
# Rooftop antennas, aerial beacons, illuminated decks
for i in range(75):
 x=u(-155,155);y=u(45,195);z=u(145,267)
 if abs(x)<25:continue
 box(ink,x,y,z/2,.21,.22,z)
 box(red,x,y,z,.52,.52,.66)
for y,z in [(9,27),(36,16),(62,43),(69,105),(83,9)]:
 for x in [-5,5]:lamp(x,y-1,z-1.42,cyan if y!=36 else amber,560,1.5)
flush('Beacon')

# Noren, lantern cages and market stalls
for a in [-1,1]:
 for j in range(-2,9):
  Y=j*7
  if j%3==1:
   for i in range(28):box(steel,a*7.64,Y+1,.21+i*.095,.078,3.65,.084)
   for i in range(5):
    box(paint,a*7.58,Y+i*.48,.78,.033,.18,.52,(.49,0,0))
  if j%3==0:
   for k in range(5):
    y=Y+.56*k-.97
    box(rust if a==1 else ink,a*6.59,y,2.48,.042,.524,.78)
    box(gold,a*6.559,y,2.18,.016,.47,.012)
   for y in [Y-1.76,Y+1.76]:
    x=a*6.25
    pipe(ink,(x,y,1.92),(x,y,2.96),.05)
    pipe(red if a>0 else gold,(x,y,2.04),(x,y,2.67),.182,24)
    for k in range(12):pipe(ink,(x,y,2.045+k*.055),(x,y,2.058+k*.055),.187,24)
    lamp(x,y,2.31,amber,36,.26)
   box(steel,a*7.04,Y,.65,.94,2.78,.96)
   box(rust,a*7.04,Y,1.17,1.07,3.28,.098)
   for k in [-1,0,1]:
    y=Y+k*.92
    pipe(steel,(a*6.04,y,.15),(a*6.04,y,.8),.053)
    pipe(ink,(a*6.04,y,.75),(a*6.04,y,.83),.264,20)
  if j%3==2:
   for k in range(11):box(paint if k%2 else ink,a*6.72,Y-2.7+k*.54,2.91,1.98,.53,.06,(0,-a*.23,0))
  for k in range(6):
   x=a*u(4.86,6.66);y=Y+u(-3,3)
   box(pick([wall,paint,steel]),x,y,.165,.17,.24,.009,(0,.04,u(0,3)))
flush('Food stalls',bev=.008)
for m in [nami]+ads[8:]:
 t=m.node_tree;N=t.nodes.new;L=t.links.new
 p=t.nodes.get('Principled BSDF');tex=next(a for a in t.nodes if a.type=='TEX_IMAGE')
 uv=N('ShaderNodeTexCoord');split=N('ShaderNodeSeparateXYZ');L(uv.outputs['UV'],split.inputs[0])
 tm=N('ShaderNodeValue').outputs[0];anim(tm,'default_value',[(f,-f*.082) for f in range(0,781,60)])
 stripe=mathnode('POWER',mathnode('MAXIMUM',0,mathnode('SINE',mathnode('ADD',tm,mathnode('MULTIPLY',split.outputs[1],8)))),36)
 mix=N('ShaderNodeMixRGB');mix.blend_type='ADD';L(stripe,mix.inputs[0]);L(tex.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.019,.047,.066,1)
 L(mix.outputs[0],p.inputs['Emission Color'])
# approach lane above roofs
for i in range(2):
 o=obj('Customs',None)
 loft(steel,[(-4,.68,-.32,.14),(-2,1.62,-.6,1.11),(1,1.48,-.58,.77),(3,.95,-.31,.33)])
 for a in [-1,1]:
  box(ink,a*1.66,0,0,.6,4,.89)
  box(ice,a*1.66,-2,0,.5,.18,.39)
  box(red,a*1.66,2,0,.5,.18,.39)
  box(gold,a*1.66,0,.46,.126,3,.054)
 flush('Courier',o,.09)
 o.rotation_euler.z=1.38
 anim(o,'location',[(1,(-44-i*27,-13+i*3,202-i*3)),(144,(52-i*27,-24+i*3,181-i*3))])



