import cv2 as cv,numpy as np,sys
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1])
mode=sys.argv[1]
cap=cv.VideoCapture('output/Neon_After_Rain_Final.mp4') if mode=='final' else None
old=None;stats=[];tiles=[]
for i in range(1,721):
 if cap:
  ok,img=cap.read()
  if not ok:break
  img=img[138:942]
 else:
  path=Path('previews/prev')/f'{i:04}.png'
  if not path.exists():break
  img=cv.imread(str(path))
 assert img is not None
 gray=cv.resize(cv.cvtColor(img,cv.COLOR_BGR2GRAY),(240,100),interpolation=cv.INTER_AREA)
 delta=cv.absdiff(old,gray).mean() if old is not None else 0
 stats.append((i,round(gray.mean(),3),round(delta,3),round(100*(gray>249).mean(),3)))
 if (i-1)%24==0 or i in [144,288,336,352,360,368,456,600,656,664,672,720]:
  tile=cv.resize(img,(336,140),interpolation=cv.INTER_AREA)
  cv.putText(tile,str(i),(5,18),0,.48,(255,255,255),1,cv.LINE_AA);tiles.append(tile)
 old=gray
print('Frames',len(stats))
for a,b in [(1,144),(145,288),(289,456),(457,600),(601,720)]:
 seq=stats[a:b]
 if seq:print(a,b,'min/max luma',min(x[1] for x in seq),max(x[1] for x in seq),'largest changes',sorted(seq,key=lambda x:-x[2])[:4])
while len(tiles)%3:tiles.append(np.zeros_like(tiles[0]))
cv.imwrite('previews/'+mode+'.jpg',np.vstack([np.hstack(tiles[i:i+3]) for i in range(0,len(tiles),3)]))
np.savetxt('previews/'+mode+'.csv',stats,fmt='%d,%.3f,%.3f,%.3f',header='frame,luma,delta,white_percent')
