# Piezas ilustradas de respaldo: fotos reales del templo llevadas a aguada dorada (correr desde la carpeta con src/)
import cv2,numpy as np,sys
sys.path.insert(0,'C:/Users/aleja/boda-fernanda-y-alan/_src')
from aguada import ramp,hx,G
from PIL import Image
P='C:/Users/aleja/boda-fernanda-y-alan/assets/'
def agu(i,w,lift=.75,sig=30,st=G,cl=3,t=(6,8),sr=.3):
  i=cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA)
  s=cv2.edgePreservingFilter(i,flags=1,sigma_s=sig,sigma_r=sr)
  l=cv2.createCLAHE(cl,t).apply(cv2.cvtColor(s,cv2.COLOR_BGR2GRAY)).astype(np.float32)/255
  lo,hi=np.percentile(l,[1.5,98.5]);l=np.clip((l-lo)/(hi-lo),0,1)**lift
  n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,l.shape).astype(np.float32),(0,0),1.2)*6
  return np.clip(ramp(l,st)+n[...,None],0,255).astype(np.uint8)
def sv(a,n,q=80,al=None):
  a=cv2.cvtColor(a,cv2.COLOR_BGR2RGB)
  if al is not None:a=np.dstack([a,np.clip(al*255,0,255).astype(np.uint8)])
  Image.fromarray(a).save(P+n,quality=q,method=6)
rd=cv2.imread
c20,c34,c31,c30,c29=[rd(f'src/{k}.jpg') for k in ('c20big','c34big','c31','c30','c29')]
CL=[(0,hx('#c9a24a')),(.3,hx('#e6cd8f')),(.6,hx('#f6e8c8')),(.85,hx('#fdf6e8')),(1,hx('#fffcf5'))]
sv(agu(c20,1080,.7,24,sr=.22),'portada.webp',82)
h,w=c34.shape[:2]
sv(agu(c34[1500:4250,560:2680],800,.72),'altar.webp',78)
# rosetón: un gajo de la cúpula repetido en espejo, 16 veces
N=900;yy,xx=np.mgrid[0:N,0:N].astype(np.float32);dx,dy=xx-N/2,yy-N/2;R=np.hypot(dx,dy);T=np.arctan2(dy,dx);g=np.pi/8
q=np.abs((T%(2*g))-g)+np.deg2rad(52);r=R*(430/(N/2))
k=cv2.remap(c30,(362+r*np.cos(q)).astype(np.float32),(232+r*np.sin(q)).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
d=agu(k,N,.8,8,sr=.12);R=R/(N/2);al=np.clip((1-R)/.2,0,1);al=al*al*(3-2*al);sv(d,'roseton.webp',80,al)
sv(agu(c31,900,.7,20,CL),'yeseria-1.webp',66)
sv(agu(c34[60:1500,:2000],900,.7,20,CL),'yeseria-2.webp',66)
# galería reservada: detalles del templo
def cr(i,x,y,w):
  H,W=i.shape[:2];x,y,w=int(x*W),int(y*H),int(w*W);return i[y:y+int(w*1.3),x:x+w]
G8=[(c20,.27,.0,.34),(c31,.42,.38,.5),(c34,.30,.03,.42),(c30,.05,.0,.72),(c20,.36,.40,.36),(c31,.05,.45,.45),(c34,.32,.55,.36),(c29,.1,.05,.75)]
for k,(i,x,yv,w) in enumerate(G8,1): sv(agu(cr(i,x,yv,w),440,.75,20),f'g{k}.webp',76)
# figuras del código de vestimenta (imagen que mandó la pareja)
D=rd('dcbig.jpg');W=D.shape[1]/900;D0=D
TAPA=dict(traje=[(205,325,232,564)],regional=[(858,537,890,562)]) # vecinos que se cuelan en el recorte
for n,(x0,y0,x1,y1) in dict(traje=(44,92,230,562),vestido=(200,108,460,562),guayabera=(436,92,628,562),regional=(596,98,884,560)).items():
  D=D0.copy()
  for a,b,c,d in TAPA.get(n,[]): D[int(b*W):int(d*W),int(a*W):int(c*W)]=254
  c=D[int(y0*W):int(y1*W),int(x0*W):int(x1*W)].copy();h,w=c.shape[:2];m=np.zeros((h+2,w+2),np.uint8);q=c.copy()
  sm=cv2.bilateralFilter(c,5,20,5)
  for s in [(1,1),(w-2,1),(1,h-2),(w-2,h-2),(w//2,h-2),(1,h//2),(w-2,h//2),(1,h//4),(w-2,h//4)]:
    if min(sm[s[1],s[0]])>232: cv2.floodFill(sm,m,s,(0,0,0),(3,)*3,(3,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
  if n=='regional': cv2.floodFill(sm,m,(int((752-x0)*W),int((150-y0)*W)),(0,0,0),(3,)*3,(3,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
  a=255-m[1:-1,1:-1];N,L,S,_=cv2.connectedComponentsWithStats((a>0).astype(np.uint8));a=np.where(np.isin(L,[1+int(np.argmax(S[1:,4]))]),255,0).astype(np.uint8)
  a=cv2.GaussianBlur(cv2.erode(a,np.ones((2,2))),(0,0),.8);c=cv2.resize(c,None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC);a=cv2.resize(a,(c.shape[1],c.shape[0]))
  sv(c,f'v-{n}.webp',86,a/255)
# iconos y vinil en la misma aguada
A='C:/Users/aleja/boda-diana-laura-y-marco-antonio/assets/'
OS=[(0,hx('#1b1306')),(.3,hx('#3a2a10')),(.55,hx('#9a7526')),(.8,hx('#e6c878')),(1,hx('#fff3d2'))]
for s,n,st in [('it-misa','ic-misa',G),('it-recepcion','ic-recepcion',G),('it-coctel','ic-coctel',G),('vinil','vinil',OS)]:
  i=np.array(Image.open(A+s+'.webp').convert('RGBA'));l=cv2.cvtColor(i[...,:3],cv2.COLOR_RGB2GRAY).astype(np.float32)/255
  if n!='vinil':l=l**1.15
  sv(ramp(l,st).astype(np.uint8),n+'.webp',88,i[...,3]/255.);print(n,i.shape)
Image.open(A+'brazo.webp').save(P+'brazo.webp')
Image.open(A+'flare-mini.webp').save(P+'flare-mini.webp')
