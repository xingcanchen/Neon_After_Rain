from pathlib import Path
import os,json,subprocess as sp, re, numpy as np,hashlib
from PIL import Image
os.chdir(Path(__file__).resolve().parents[1])
file='output/Neon_After_Rain_Final.mp4'
summary=sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',file])
Path('previews/streams.json').write_bytes(summary)
v,a=json.loads(summary)['streams']
assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==('h264',1920,1080,'24/1','720')
assert (a['channels'],a['sample_rate'])==(2,'48000')
assert all(abs(float(i['duration'])-30)<.003 for i in [v,a])
sp.run(['ffmpeg','-v','error','-xerror','-i',file,'-f','null','-'],check=True)
r=sp.run(['ffmpeg','-hide_banner','-i',file,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace').split('Summary:')[-1]
Path('previews/loudness.txt').write_text(r)
peak=float(re.search(r'Peak:\s+(-?[0-9.]+)',r)[1]);lufs=re.search(r'I:\s+(-?[0-9.]+)',r)[1]
assert peak<0
for name in ['Cover']+[f'Keyframes/S0{i}' for i in range(1,6)]:
 with Image.open('output/'+name+'.png') as im:
  assert im.size==(3840,2160);im.verify()
def timings(mode):
 text=Path('previews/'+mode+'.log').read_text(encoding='utf8',errors='ignore')
 return {int(i):float(t) for i,t in re.findall(r'FRAME (\d+) S\d+ ([.\d]+)',text)}
frames=timings('final')
assert len(frames)==720
times=np.array([frames[i] for i in range(1,721)])
gpu=np.genfromtxt('previews/final_gpu.csv',delimiter=',',skip_header=1)
gpu=gpu[np.isfinite(gpu[:,0])]
stats=np.loadtxt('previews/final.csv',delimiter=',')
assert len(stats)==720
rows=[]
for j,(x,y) in enumerate([(1,144),(145,288),(289,456),(457,600),(601,720)]):
 t=times[x-1:y];z=stats[x:y];maxdiff=int(z[z[:,2].argmax(),0])
 rows.append(f'| S0{j+1} | {x}–{y} | {t.mean():.3f} | {t.sum():.1f} | {maxdiff} |')
print(r,rows)
s=f"""# NEON AFTER RAIN ｜ 本机渲染及验收

## 文件实测

- 成片 {Path(file).stat().st_size/1048576:.1f} MiB。H.264，1920×1080，24 fps，720 帧，{v['duration']} 秒。音频 AAC 双声道，48 kHz，{a['duration']} 秒。FFmpeg 全程解码未报错。
- 编码后综合响度 {lufs} LUFS，真峰值 {peak} dBTP。五张定帧及封面经 PNG 校验，3840×2160。定帧单独渲染，64 采样，五帧合计 {sum(timings('keys').values()):.1f} 秒。
- 逐帧解码后按有效画面降采样至 240×100 统计。除首帧，相邻帧平均绝对亮度差为零的帧数 {int((stats[1:,2]==0).sum())}。逐帧数据见 previews/final.csv，按秒及关键事件的抽样图见 previews/final.jpg。表中帧差峰值排除了镜头切换。

## 性能

Blender 5.3.0，Cycles，OptiX 仅启用 RTX 4090，驱动 621.40。24 采样上限，OptiX 逐帧降噪，运动模糊快门 0.38 帧。镜头景深和光线追踪反射在三维渲染内完成。首次五镜基准在预览同时运行时测得热帧 1.45–2.07 秒，原估约 22 分钟。正式序列合计 {times.sum()/60:.2f} 分钟，平均 {times.mean():.3f} 秒，P95 为 {np.percentile(times,95):.3f} 秒。含首帧初始化和 PNG 写入，部分时间与 4K 渲染和编码重叠。

| 镜头 | 帧 | 秒/帧 | 小计秒 | 镜内帧差峰值位置 |
|---|---|---|---|---|
{chr(10).join(rows)}

约每 1.55 秒采样，共 {len(gpu)} 次。整卡 GPU 忙碌率均值 {gpu[:,1].mean():.1f}%，峰值 {gpu[:,1].max():.0f}%，整卡显存峰值 {gpu[:,2].max()/1024:.2f} GiB，功耗峰值 {gpu[:,3].max():.1f} W。主 Blender 进程按系统逻辑处理器数归一后的 CPU 均值 {gpu[:,4].mean():.1f}%，工作集峰值 {gpu[:,5].max()/1024:.2f} GiB。整卡读数含其他进程，采样峰值不代表理论上限。见 previews/final_gpu.csv 和 final.log。

## 视觉复核与限制

首轮构图留在 references/blocking。片头拉高扩大视野，片尾避开遮挡相机的桥面，替换重复人像广告。修复蒸汽体积的实体表面，追加灯笼、摊位、卷帘及车轮转动。预览逐帧跑完 720 帧，用时 191.66 秒。复核后进一步收窄车灯、补充格栅并调整雨丝和波纹。编辑版重新加载后实渲第 350、665 帧。Blender 在用户缩略图目录写缓存时有权限警告，工程文件本身已保存并复开。

风格偏写实化的程序 CG。水波来自动态法线，喷溅来自随轮运动的粒子几何，蒸汽使用噪声体积。没有做流体求解、人物表演或全城交通仿真。广告为扫描光和亮度动画。街区部分模块重复，细线、雨丝和车灯反射可能出现逐帧噪点。抽检及帧差统计无法保证每个背景物体在所有时刻都没有相交。
"""
Path('QC.md').write_text(s,encoding='utf8')
with open('output/SHA256.txt','w') as out:
 for p in sorted(Path('output').rglob('*')):
  if p.suffix in ['.mp4','.png']:print(hashlib.sha256(p.read_bytes()).hexdigest(),p.as_posix(),file=out)
