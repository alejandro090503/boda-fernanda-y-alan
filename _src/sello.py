# Sobre: cambia J&J por F&A en el sello (imagen y video) y corta el video antes de voltear la solapa
import cv2,numpy as np,glob,sys
cv2.setNumThreads(2)
from PIL import Image,ImageDraw,ImageFont
EV,OUT,FT=sys.argv[1:4]
f=ImageFont.truetype(FT,300);f.set_variation_by_axes([700])
g=Image.new('L',(900,900),0);d=ImageDraw.Draw(g)
d.text((450,450),'F&A',font=f,fill=255,anchor='mm');g=np.array(g)
ys,xs=np.where(g>40);g=g[ys.min():ys.max()+1,xs.min():xs.max()+1]
prev=[360,641,130]
def det(i):
  # borde de la cera: muy saturado; se busca solo alrededor de la posicion anterior
  h=cv2.cvtColor(i,cv2.COLOR_BGR2HSV);m=((h[...,1]>128)&(h[...,0]>8)&(h[...,0]<32)).astype(np.uint8)
  z=np.zeros_like(m);cv2.circle(z,(int(prev[0]),int(prev[1])),int(prev[2]*1.22),1,-1);m&=z
  m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((4,4)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((35,35)))
  c=max(cv2.findContours(m,0,2)[0],key=cv2.contourArea);x,y,w,hh=cv2.boundingRect(c)
  r=min(w,hh)/2;prev[:]=[x+w/2,y+r,min(max(r,124),146)];return prev[:]
fr=[cv2.imread(p) for p in sorted(glob.glob(EV+'/f*.png'))[:60]]
T=np.array([det(i) for i in fr],float)
K=9;pad=np.pad(T,((K//2,K//2),(0,0)),'edge');T=np.array([np.median(pad[k:k+K],0) for k in range(len(T))])
pad=np.pad(T,((3,3),(0,0)),'edge');T=np.array([pad[k:k+7].mean(0) for k in range(len(T))])
print("T",T[::8].round(1))
def sella(i,cx,cy,r):
  S=int(r*1.1);x0,y0=int(cx)-S,int(cy)-S;c=i[y0:y0+2*S,x0:x0+2*S].astype(np.float32)
  yy,xx=np.mgrid[0:c.shape[0],0:c.shape[1]];R=np.hypot(xx-(cx-x0),yy-(cy-y0))/r
  # fondo de la cera: gradiente suave del disco interior sin letras
  m=(R<.64);k=int(r*.55)|1
  q4=cv2.resize(c,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).astype(np.uint8);med=cv2.resize(cv2.medianBlur(q4,(k//4)|1),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32)
  med=cv2.GaussianBlur(med,(0,0),r*.07)
  n=cv2.GaussianBlur(np.random.default_rng(4).normal(0,1,R.shape).astype(np.float32),(0,0),r*.018);n=n/n.std()*3.2
  a=np.clip((.70-R)/.05,0,1)[...,None];a=a*a*(3-2*a)
  c=c*(1-a)+(med+n[...,None])*a
  w=int(r*.98);G=cv2.resize(g,(w,int(g.shape[0]*w/g.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32)/255
  H=np.zeros(R.shape,np.float32);gx,gy=int(cx-x0-w/2),int(cy-y0-G.shape[0]/2);H[gy:gy+G.shape[0],gx:gx+w]=G
  h=cv2.GaussianBlur(H,(0,0),max(.8,r*.012))
  dx=cv2.Sobel(h,cv2.CV_32F,1,0);dy=cv2.Sobel(h,cv2.CV_32F,0,1);l=(dx+dy);l=l/(np.abs(l).max()+1e-6)
  sh=cv2.GaussianBlur(np.roll(H,(int(r*.03),int(r*.03)),(0,1)),(0,0),r*.025)*(1-h)
  c=c*(1-.38*sh[...,None])
  c=c*(1+.16*h[...,None])+np.clip(l,0,1)[...,None]*np.array([90,150,175],np.float32)*.75-np.clip(-l,0,1)[...,None]*85
  i=i.copy();i[y0:y0+2*S,x0:x0+2*S]=np.clip(c,0,255).astype(np.uint8);return i
for k,i in enumerate(fr):
  o=sella(i,*T[k]).astype(np.float32)
  v=np.clip((k-48)/14,0,1);v=v*v*(3-2*v);o=o*(1-v)+np.array([242,250,255],np.float32)*v
  cv2.imwrite(f'{OUT}/o{k:03d}.png',o.astype(np.uint8))
  if k==0:
    cv2.imwrite(OUT+'/sobre.png',o.astype(np.uint8));cx,cy,r=T[0];S=int(r*1.03)
    s=o[int(cy)-S:int(cy)+S,int(cx)-S:int(cx)+S].astype(np.uint8)
    hs=cv2.cvtColor(s,cv2.COLOR_BGR2HSV);m=(hs[...,1]>90).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((31,31)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)))
    q=max(cv2.findContours(m,0,2)[0],key=cv2.contourArea);m=np.zeros_like(m);cv2.drawContours(m,[cv2.convexHull(q)],-1,255,-1);m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),1)
    cv2.imwrite(OUT+'/sello.png',np.dstack([s,m]))
