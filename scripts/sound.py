"""Original 48 kHz stereo sound design. No samples."""
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1])
rng=np.random.default_rng(74321)
sr=48000;n=sr*30;t=np.arange(n)/sr;pi=np.pi
def band(x,lo,hi):
 return sosfilt(butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos'),x)
def noise(lo,hi):
 x=band(rng.normal(size=n),lo,hi)
 return x/x.std()
def env(*pts):
 return np.interp(t,*zip(*pts))
def osc(freq):
 return np.sin(2*pi*np.cumsum(np.broadcast_to(freq,t.shape))/sr)
def bus():return np.zeros((n,2))
def pan(track,x,p):
 track[:,0]+=x*np.sqrt(.5-.5*p);track[:,1]+=x*np.sqrt(.5+.5*p)
def hit(start,d,att=.016):
 x=np.maximum(t-start,0)
 return np.exp(-x/d)*(1-np.exp(-x/att))
rain=bus();score=bus();fx=bus()
close=env((0,.25),(5.75,.31),(6.24,.6),(11.84,.66),(12.12,1.1),(18.98,.95),(19.21,.77),(24.93,.84),(25.31,.43),(30,.23))
for ch in [0,1]:
 rain[:,ch]=close*(.052*noise(840,9000)+.03*noise(200,1200)+.012*noise(7300,13700))*(1+.061*np.sin(t*1.94+ch)+.045*np.cos(t*4.3))
 rain[:,ch]+=.026*noise(44,140)+.007*noise(220,520)
 for start in rng.uniform(0,29.9,3700):
  j=int(start*sr);x=np.arange(2300)/sr;f=rng.uniform(590,5000)
  rain[j:j+len(x),ch]+=close[j]*rng.uniform(.018,.14)*np.exp(-x*rng.uniform(135,470))*(np.sin(2*pi*f*x*(1+4*x))+.54*rng.normal(size=len(x)))
for st in [1.76,22.78]:
 pan(rain,(noise(31,96)*.19+noise(109,246)*.037)*(hit(st,2,.44)+.65*hit(st+.73,1.66,.11)),.28*np.sin(t))
# D minor ninth, shifts to Bb major seventh, suspended resolve
for j,(start,end,notes) in enumerate([(0,8,[38,45,52,53,60]),(6,14,[34,41,48,53,57]),(12,21,[31,38,45,53,58]),(19,27,[33,40,47,52,55]),(25,31,[38,45,52,53,60,64])]):
 amp=env((start,0),(start+1.66,1),(end-2,.79),(end,0))
 for i,note in enumerate(notes):
  f=440*2**((note-69)/12)
  for k in [-1,1]:
   q=f*(1+k*.0021+.0012*np.sin(t*.83+i))
   wave=osc(q)+.205*osc(2*q)+.1*osc(3*q)+.052*osc(q*5)
   pan(score,amp*wave*(.071 if i==0 else .032)/(1+.17*i),k*(.15+i*.129))
for j,nt in enumerate([74,69,65,64,62,57,60,64,69,65,64,60,62]):
 start=2+j*2.08;f=440*2**((nt-69)/12)
 pan(score,.064*hit(start,1.42,.056)*(osc(f)+.31*osc(f*2.006)+.13*osc(f*3.96)),.56*np.cos(j*2))
for i in range(31):
 st=5+i*.714
 pan(score,.12*hit(st,.21,.009)*osc(47+58*np.exp(-np.maximum(t-st,0)*28)),0)
# short delays and diffuse synthetic tail
for ch in range(2):
 ir=rng.normal(size=sr*3)*np.exp(-np.arange(sr*3)/sr*2.55)
 ir[:1800]=0;ir/=np.linalg.norm(ir)
 from scipy.signal import fftconvolve
 score[:,ch]+=.4*fftconvolve(score[:,ch],ir)[:n]
for at,width,pitch,gain,side in [(2.9,.84,146,.51,1),(4.48,.55,218,.27,1),(9.3,1.8,95,.32,-1),(15.01,.43,87,1,1),(27.11,.69,116,1.13,-1)]:
 x=(t-at)/width;v=x/np.sqrt(1+x*x);f=pitch*(1-.198*v)
 a=gain/(1+x*x)
 pan(fx,a*(.18*osc(f)+.087*osc(f*2.015)+.046*osc(f*4.996)+.132*noise(58,462)+.049*noise(550,2910)+.126*osc(f/2)),side*v*.79)
for st in [14.81,15.16]:
 pan(fx,hit(st,.42,.046)*(.22*noise(410,4600)+.086*noise(120,457)),.69)
for j in range(3):
 at=19.34+1.79*j
 pan(fx,hit(at,.45,.09)*noise(1200,6900)*.052,.77-j*.49)
for st in [7.7,10.15,19.42,22.77]:
 for j,f in enumerate([988,1480,1318]):
  pan(fx,.037*hit(st+j*.163,.194)*(osc(f)+.3*osc(f*2)),.69*np.cos(st))
pan(fx,close*(.028*osc(59.95)+.016*osc(119.9)+.026*noise(163,194))*(.72+.26*np.cos(t*7)),.52)
fade=env((0,0),(.65,1),(28.54,1),(29.994,0))[:,None]
for name,a in [('Rain',rain),('Engines',fx),('Nocturne',score),('Master',score+rain+fx)]:
 y=np.tanh(a*fade*1.24)*.9
 print(name,20*np.log10(np.abs(y).max()),np.sqrt((y*y).mean(axis=0)))
 write('audio/'+name+'.wav',sr,(y*32767).astype('int16'))
