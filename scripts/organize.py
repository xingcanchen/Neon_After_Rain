"""Optional artist copy of production file, with grouping and non-overlapping nodes."""
import bpy as b
from pathlib import Path
s=b.context.scene
root=Path(b.data.filepath).parents[1]
groups={}
for o in list(s.objects):
 a=o
 while a.parent:a=a.parent
 n=a.name
 group=('01   Camera cuts' if a.type=='CAMERA' else '02   Lighting' if a.type=='LIGHT' else
 '03   Skyline' if n.startswith(('Outer','Beacon')) else '04   Avenue' if n.startswith(('Spine','Crossings')) else
 '05   Arcade' if n.startswith(('Food','Market','Orbital')) else '06   SR 52' if n.startswith('Night') else
 '07   Traffic' if n.startswith(('Shuttle','Skiff','Customs')) else '08   Weather')
 if group not in groups:
  g=groups[group]=b.data.collections.new(group);s.collection.children.link(g)
 groups[group].objects.link(o);s.collection.objects.unlink(o)
for m in b.data.materials:
 if not m.node_tree:continue
 depth={}
 def assign(node,level=0):
  if depth.get(node,-1)>=level:return
  depth[node]=level
  for p in node.inputs:
   for l in p.links:assign(l.from_node,level+1)
 for node in m.node_tree.nodes:
  if node.type=='OUTPUT_MATERIAL':assign(node)
 y={}
 for node,d in depth.items():
  node.location=(420-d*340,y.get(d,200))
  y[d]=node.location.y-(640 if node.type in ['TEX_NOISE','TEX_VORONOI','TEX_IMAGE','BSDF_PRINCIPLED'] else 360)
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active
  v.clip_end=1200;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
  v.shading.color_type='RANDOM'
s.frame_set(350)
s.render.filepath='//../renders/manual/'
s.render.use_sequencer=False
seq=s.sequence_editor_create()
track=seq.strips.new_sound('NEON / Monitor mix',str(root/'audio/Master.wav'),1,1)
track.sound.filepath='//../audio/Master.wav'
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all()
print('Packed textures',sum(bool(i.packed_file) for i in b.data.images),'sound',bool(track.sound.packed_file),len(s.objects),'objects')
b.ops.wm.save_as_mainfile(filepath=str(root/'blender/Neon_Edit.blend'))
