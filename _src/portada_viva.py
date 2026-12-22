"""Portada en bucle exacto (6 s, 24 fps): nubes de aguada, sombra de nube, hojas y campanas. Método de escena-viva.
python portada_viva.py [cuadros]  -> prueba-viva.jpg, o ../assets/portada.mp4"""
import sys,subprocess,numpy as np,cv2
cv2.setNumThreads(3);N=144;rng=np.random.default_rng(5)
I=cv2.imread('../assets/portada.webp').astype(np.float32);I=cv2.resize(I,(960,1280),interpolation=cv2.INTER_AREA);H,W=I.shape[:2];k=W/1080
I=I*np.array([245,252,255],np.float32)/255                       # papel ya multiplicado: el video no necesita mix-blend
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def pol(P,s):
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[(np.array(P)*k*16).astype(np.int32)],255,cv2.LINE_AA,4);return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),s)
lum=I.mean(2);G=cv2.cvtColor(np.clip(I,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
zona=pol([(-9,-9),(1090,-9),(1090,745),(1034,750),(842,588),(842,530),(738,532),(690,515),(585,497),(480,560),(200,592),(80,597),(62,572),(48,603),(30,775),(-9,775)],1)>.5
g=cv2.GaussianBlur(cv2.morphologyEx(cv2.GaussianBlur(G,(0,0),1.6),cv2.MORPH_GRADIENT,np.ones((3,3))).astype(np.float32),(0,0),1.5)
_,lab=cv2.connectedComponents(((g<5.5)&zona).astype(np.uint8));ci=np.isin(lab,[q for q in {lab[int(y*k),int(x*k)] for x,y in((60,200),(700,200),(960,400),(120,500),(600,430))} if q]).astype(np.uint8)
ci=cv2.dilate(cv2.morphologyEx(ci,cv2.MORPH_CLOSE,np.ones((5,5))),np.ones((5,5)));cielo=cv2.GaussianBlur((ci*zona).astype(np.float32),(0,0),1.6)
tierra=1-cv2.GaussianBlur(cv2.dilate(ci,np.ones((9,9))).astype(np.float32),(0,0),5)
hoj=np.maximum.reduce([pol([(-20,900),(60,890),(180,900),(290,975),(305,1080),(270,1150),(-20,1160)],14),pol([(1100,680),(1030,690),(985,840),(930,960),(960,1050),(1100,1110)],14),pol([(815,1130),(900,1090),(1100,1090),(1100,1190),(1000,1215),(860,1160)],10)])
def nube(e,a):
    z=sum(cv2.resize(rng.normal(0,1,(int(a*2**o)+2,int(3*2**o)+2)).astype(np.float32),(W+360,H),interpolation=cv2.INTER_CUBIC)/1.75**o for o in range(5));z=(z-z.mean())/z.std();return np.clip((z-e)/1.5,0,1)
NU=[nube(.05,7) for _ in(0,1)];SO=[cv2.GaussianBlur(nube(-.1,4),(0,0),26) for _ in(0,1)]
fa=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),26);fa=fa/fa.std()*1.5;fb=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),7);fb=fb/fb.std()*1.6
CAM=[(352,283,46,.0),(343,507,46,2.2)]
def cuadro(n):
    u=n/N;t=2*np.pi*u;r=.65+.35*np.sin(t-X*.004)                     # ráfaga que cruza
    dx=hoj*r*(2.6*np.sin(t+fa)+1.1*np.sin(3*t+fb)+.5*np.sin(5*t+fb*2));dy=hoj*r*(1.2*np.sin(t+fa+1.3)+.8*np.sin(4*t+fb))
    for x,y,L,f in CAM:
        x*=k;y*=k;q=np.clip((Y-y)/(L*k),0,1.2)*np.exp(-((X-x)/(24*k))**4)*(1-np.clip((Y-y-L*k)/(9*k),0,1));dx+=q*3.4*np.sin(2*t+f)
    F=cv2.remap(I,X+dx,Y+dy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    w=np.sin(np.pi*u)**2;a=np.zeros((H,W),np.float32);s=np.zeros_like(a)
    for j,(p,g) in enumerate(((u,w),((u+.5)%1,1-w))):
        o=300-p*150;i=int(o);f=o-i;a+=g*(NU[j][:,i:i+W]*(1-f)+NU[j][:,i+1:i+1+W]*f);s+=g*(SO[j][:,i:i+W]*(1-f)+SO[j][:,i+1:i+1+W]*f)
    a=(a*cielo*.42)[...,None];F=F*(1-a)+np.array([132,210,241],np.float32)*a
    s=(s*tierra*.12)[...,None];F=F*(1-s*np.array([1.9,1.0,.62],np.float32))
    return np.clip(F,0,255).astype(np.uint8)
if len(sys.argv)>1:
    a=[cuadro(int(q)) for q in sys.argv[1].split(',')];print('hojas px',np.abs(a[0].astype(int)-a[1]).mean());cv2.imwrite('prueba-viva.jpg',np.hstack(a),[1,88]);sys.exit()
p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -an -c:v libx264 -preset slow -crf 22 -aq-mode 3 -x264-params no-fast-pskip=1:no-dct-decimate=1:deadzone-inter=6:deadzone-intra=6:keyint=36:ipratio=1.1 -maxrate 3200k -bufsize 6400k -pix_fmt yuv420p -profile:v high -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 4 -movflags +faststart ../assets/portada.mp4'.split(),stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(cuadro(n).tobytes())
p.stdin.close();print('ffmpeg',p.wait())
