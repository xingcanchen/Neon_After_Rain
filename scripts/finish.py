"""Scene-referred rendering is in Blender. This is the display finishing pass."""
import os,sys,subprocess as sp,time
from pathlib import Path
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
os.chdir(Path(__file__).resolve().parents[1])
cv.setNumThreads(5)
@lru_cache(None)
def lens(w,h):
 y,x=np.ogrid[-1:1:h*1j,-1:1:w*1j]
 return (1-.147*x*x-.093*y*y).astype('f')[:,:,None]
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
@lru_cache(None)
def typography(w,h,cover):
 im=Image.new('L',(w,h));d=ImageDraw.Draw(im)
 q=w/1920
 def text(y,font,size,spacing,txt):
  f=ImageFont.truetype('C:/Windows/Fonts/'+font,round(size*q))
  lengths=[f.getlength(c)+spacing*q for c in txt]
  x=(w-sum(lengths)+spacing*q)/2
  for c,l in zip(txt,lengths):
   d.text((round(x),round(h*y)),c,font=f,anchor='lm',fill=255);x+=l
 text(.755 if cover else .489,'bahnschrift.ttf',108 if cover else 93,17,'NEON AFTER RAIN')
 text(.874 if cover else .61,'msyhl.ttc',36,24,'雨夜霓虹')
 return np.array(im,dtype='f')[:,:,None]/255
def finish(img,f,cover=False,still=False):
 h,w=img.shape[:2];q=w/1920
 rng=np.random.default_rng(f)
 # fine lens rain, in addition to physical rain in Cycles
 rain=np.zeros((h,w),np.uint8)
 for j in range(620):
  x,y=rng.integers([0,0],[w,h]);l=int(q*rng.uniform(5,32))
  cv.line(rain,(x,y),(x+int(l*.113),y+l),int(rng.uniform(7,54)),round(q),cv.LINE_AA)
 rain=cv.GaussianBlur(rain,(0,0),q*.77)
 small=cv.resize(img,(w//4,h//4),interpolation=cv.INTER_AREA).astype('f')
 glow=np.maximum(small-125,0)
 glow=cv.GaussianBlur(glow,(0,0),3*q)*.28+cv.GaussianBlur(glow,(0,0),12*q)*.37
 a=img.astype('f')
 a=(a-10)*1.083+5
 a+=cv.resize(glow,(w,h))
 a+=rain[:,:,None]*(1-a/285)
 a*=lens(w,h)
 a+=rng.normal(0,1.32,(h,w,1)).astype('f')
 if cover or (not still and f>=669):
  alpha=1 if cover else smooth((f-669)/16)
  mask=typography(w,h,cover)*alpha
  if cover:a*=1-.82*np.linspace(0,1,h,dtype='f')[:,None,None]**3
  else:a*=1-.67*alpha
  a=a*(1-mask)+mask*np.array([248,247,235],dtype='f')
 if not cover and not still:a*=smooth((721-f)/19)*smooth(f/10)
 return cv.copyMakeBorder(np.clip(a,0,255).astype('uint8'),round(q*138),round(q*138),0,0,cv.BORDER_CONSTANT)
def keys():
 Path('output/Keyframes').mkdir(exist_ok=True)
 for i,f in enumerate([64,215,350,516,665],1):
  im=cv.imread(f'previews/keys/{f:04}.png')
  if im is None:continue
  cv.imwrite(f'output/Keyframes/S0{i}.png',finish(im,f,still=True))
  if f==215:cv.imwrite('output/Cover.png',finish(im,f,True))
def movie():
 dst=Path('output/Neon_After_Rain_Final.mp4')
 enc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size','1920x1080','-framerate','24','-i','-','-i','audio/Master.wav','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','6','-preset','slow','-crf','15','-c:a','aac','-b:a','320k','-movflags','+faststart',str(dst.with_suffix('.tmp.mp4'))],stdin=sp.PIPE)
 for f in range(1,721):
  p=Path(f'renders/final/{f:04}.png')
  start=time.time()
  while not p.exists():
   if time.time()-start>180:raise RuntimeError(p)
   time.sleep(.45)
  frame=finish(cv.imread(str(p)),f)
  enc.stdin.write(frame.tobytes())
  if f%24==0:print(f,flush=True)
 enc.stdin.close()
 assert enc.wait()==0
 os.replace(dst.with_suffix('.tmp.mp4'),dst)
if __name__=='__main__':
 if 'keys' in sys.argv:keys()
 if 'movie' in sys.argv:movie()
