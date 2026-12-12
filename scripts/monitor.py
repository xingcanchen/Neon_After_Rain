import os,time,subprocess as sp,ctypes as ct,csv,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
os.environ['BLENDER_USER_RESOURCES']=str(Path('assets').resolve())
args=sys.argv[1:]
with open('previews/'+args[0]+'.log','a') as log,open('previews/'+args[0]+'_gpu.csv','a',newline='') as out:
 p=sp.Popen(['D:/blender/blender.exe','-b','--factory-startup','blender/Neon.blend','--python-exit-code','1','-P','scripts/render.py','--',*args],stdout=log,stderr=sp.STDOUT)
 w=csv.writer(out);w.writerow(['sec','gpu_pct','VRAM_MiB','watts','BlenderCPU_pct','BlenderRSS_MiB'])
 start=prev=time.time();cpu=0
 while p.poll() is None:
  vals=sp.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,power.draw','--format=csv,noheader,nounits'],text=True).strip().split(',')
  h=ct.c_void_p(int(p._handle));a,b,k,u=[ct.c_ulonglong() for i in range(4)]
  ct.windll.kernel32.GetProcessTimes(h,*map(ct.byref,[a,b,k,u]))
  mem=(ct.c_size_t*10)();ct.windll.psapi.GetProcessMemoryInfo(h,ct.byref(mem),ct.sizeof(mem))
  now=time.time();cur=(k.value+u.value)/1e7
  w.writerow([round(now-start,2),*vals,round(100*(cur-cpu)/(now-prev)/os.cpu_count(),2),round(mem[2]/1048576)])
  out.flush();cpu=cur;prev=now;time.sleep(1.5)
 sys.exit(p.returncode)
