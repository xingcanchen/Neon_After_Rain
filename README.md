# NEON AFTER RAIN ｜ 雨夜霓虹

![NEON AFTER RAIN](previews/cover.jpg)

[下载正片 · 1080p MP4](https://github.com/xingcanchen/Neon_After_Rain/releases/download/v1.0.0/Neon_After_Rain_Final.mp4) · [打开剪辑用场景](blender/Neon_Edit.blend) · [封面](output/Cover.png) · [五张 4K 画面](output/Keyframes/) · [质检](QC.md) · [素材](assets/SOURCES.md)

这座城市在雨中运行。两架快递艇穿过塔群，轨道 07 的蓝色灯箱把视线引入商业街。路面倒影被一辆夜车打散。经过夜航店和售货机，镜头随飞行器升向 NAMI 塔。

成片单独发布在 GitHub Releases。克隆后如需本地校验，请把 MP4 放入 output 目录。仓库省略逐帧渲染缓存和本机日志。

## 修改画面

Blender 5.3 打开 blender/Neon_Edit.blend。初始停在第 350 帧，按小键盘 0 切换相机视角。视口用随机物体色区分网格，按 F12 查看材质与照明。时间线标记驱动五台摄影机，单位为米。分组 06 的 Night cab 控制车身位移，Rotor 控制轮转。分组 08 有空气、排气和降雨。按材质合并了静态网格，可在编辑模式用 L 选取独立连通部分，P 分离。修改招牌时在对应 Lightbox 材质里替换图像。

| 帧 | 时间（秒） | 摄影机 | 4K 定帧 |
|---|---|---|---|
| 1–144 | 0–6 | 俯冲，21 mm | 64 |
| 145–288 | 6–12 | 连廊，22 mm | 215 |
| 289–456 | 12–19 | 路面，27 mm | 350 |
| 457–600 | 19–25 | 横移，21 mm | 516 |
| 601–720 | 25–30 | 升镜，20 mm | 665 |

blender/Neon.blend 为实际批渲底本。Neon_Edit 另加集合、节点排版、工作视口和声音条，保留三维相机渲染。正片采用 2.39:1 构图，Cycles 输出 1920×804 有效画面，后期加入上下各 138 像素黑边。片名、细雨补层、辉光、暗角、颗粒和淡出由 scripts/finish.py 合成，不会在 Blender F12 中出现。声音条用于时间定位，最终封装直接读取 audio/Master.wav。

## 重跑

在项目根目录用 PowerShell 执行。使用本机 Blender 5.3、RTX 4090、Python 3.13、NumPy、SciPy、Pillow、OpenCV 及 PATH 中的 FFmpeg / ffprobe / nvidia-smi。默认仅开 OptiX 4090，未找到则中止。更换显卡需相应修改 scripts/render.py 的设备筛选。监控脚本使用 Windows 进程接口。

~~~powershell
$env:BLENDER_USER_RESOURCES=(Resolve-Path assets).Path
$blender='D:/blender/blender.exe'
# 修改后先单测，全程使用编辑版
& $blender -b --factory-startup blender/Neon_Edit.blend --python-exit-code 1 -P scripts/render.py -- review 960 10 64,215,350,516,665
# 用原批渲底本续跑，已有的序号直接跳过
python scripts/monitor.py final 1920 24 all
python scripts/monitor.py keys 3840 64 64,215,350,516,665
python scripts/finish.py keys movie
python scripts/inspect_film.py final
~~~

正式帧先写 working.png，完成才改成四位帧号。若要重渲修改版，请先把 renders/final 另存或更名，避免沿用旧帧。使用上面单测命令并把 review 960 10 及帧号列表改为 final 1920 24 all 即可从编辑版输出。改动工程前推荐复制整个目录。合成会写入同名交付文件。

仅需从代码重建时才运行以下命令，会重写同名纹理、声音和工程。保留 textures/nami.png。

~~~powershell
python scripts/printshop.py
python scripts/sound.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/city.py
& $blender -b --factory-startup blender/Neon.blend --python-exit-code 1 -P scripts/organize.py
& $blender -b --factory-startup blender/Neon.blend --python-exit-code 1 -P scripts/render.py -- prev 480 2 all
ffmpeg -framerate 24 -i previews/prev/%04d.png -i audio/Master.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac previews/review.mp4
~~~

city.py 会调用 weather.py。音频分轨 Rain、Engines、Nocturne 分别为环境、事件及配乐，Master 在总线上做非线性峰值控制，独立 WAV 相加会与原混音有细微区别。previews/animatic.mp4 保留早期审片版，车头、雨量和涟漪在后续调整过。references/blocking 是首轮构图。若需移机编辑只需带走编辑版工程，重跑合成还需脚本和声音文件。
