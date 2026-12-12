import bpy as b,sys,os,time
from pathlib import Path
root=Path(b.data.filepath).parents[1]
s=b.context.scene
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX' and '4090' in d.name
assert any(d.use for d in p.devices)
print('Enabled:',[(d.type,d.name) for d in p.devices if d.use],flush=True)
mode,W,N,F=sys.argv[sys.argv.index('--')+1:]
out=root/('renders' if mode=='final' else 'previews')/mode
out.mkdir(parents=True,exist_ok=True)
s.render.use_persistent_data=True
s.render.resolution_x=int(W);s.render.resolution_y=round(int(W)*.41875/2)*2
s.cycles.samples=int(N);s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=12
T=time.time()
for f in (range(1,721) if F=='all' else map(int,F.split(','))):
 path=out/f'{f:04}.png'
 if mode in ('final','prev') and path.exists():continue
 t=time.time();s.frame_set(f);s.render.filepath=str(out/'working.png')
 b.ops.render.render(write_still=True)
 os.replace(s.render.filepath,path)
 print('FRAME',f,s.camera.name,round(time.time()-t,3),round(time.time()-T,2),flush=True)
