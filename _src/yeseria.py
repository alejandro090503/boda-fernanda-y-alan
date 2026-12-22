"""Yesería de Tonantzintla por código: roleos de acanto como mapa de altura (motor relieve.py), dorados en aguada.
python yeseria.py ramo [escala] -> ../assets/ramo-yeseria.webp (alfa) y prueba"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2
from PIL import Image
from relieve import Hoja,petalo,hoja,abierta,rosa,perfil,florecita,ilumina,ss,ruido,R
cv2.setNumThreads(3)
def tubo(h,P,G,base,surco=.35):
    """cinta redondeada con dos surcos; G=ancho en cada punto"""
    k=h.k;P=np.asarray(P,np.float32);n=len(P)
    lo=np.maximum(((P.min(0)-G.max()*1.3)*k).astype(int),0);hi=np.minimum(((P.max(0)+G.max()*1.3)*k).astype(int),[h.W,h.H])
    if (hi-lo<4).any(): return
    sl=(slice(lo[1],hi[1]),slice(lo[0],hi[0]));D=np.full((hi[1]-lo[1],hi[0]-lo[0]),9.,np.float32);S=np.zeros_like(D);A=np.zeros_like(D)
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-6
    for i in range(n):
        g=G[i]/2;c=P[i];r=g*1.35;x0,x1=int(max(lo[0],(c[0]-r)*k)),int(min(hi[0],(c[0]+r)*k+1));y0,y1=int(max(lo[1],(c[1]-r)*k)),int(min(hi[1],(c[1]+r)*k+1))
        if x1<=x0 or y1<=y0: continue
        Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);X=X/k-c[0];Y=Y/k-c[1];d=np.hypot(X,Y)/g;s=(slice(y0-lo[1],y1-lo[1]),slice(x0-lo[0],x1-lo[0]));m=d<D[s]
        D[s]=np.where(m,d,D[s]);S[s]=np.where(m,(-X*T[i,1]+Y*T[i,0])/g,S[s]);A[s]=np.where(m,g,A[s])
    px=1.2/k/np.maximum(A,1);m=1-ss(1-px,1+px,D);z=base+A*.42*np.sqrt(np.clip(1-D*D,0,1))-A*.10*surco*3*np.exp(-((np.abs(S)-.45)/.13)**2)
    h.pon(sl,m,z)
def acanto(h,x,y,ang,L,gira,base,rng,n=7):
    """hoja de acanto ancha: lóbulos traslapados sobre un nervio curvo, con la punta volteada"""
    t=np.linspace(0,1,60);a=ang+gira*t**1.3;P=np.stack([x+np.cumsum(np.cos(a))*L/60,y+np.cumsum(np.sin(a))*L/60],1)
    for i in range(n):
        f=i/(n-1);j=int((.02+.80*f)*59);q=(.62+.75*f-1.0*f*f)
        for l in(1,-1):
            k=1.15 if l*gira<0 else .82
            petalo(h,*P[j],a[j]+l*(.98-.38*f)+rng.uniform(-.05,.05),L*.46*q*k,L*.33*q,base+i*L*.006,L*.045,rng,.055,estria=.9,punta=.12)
    petalo(h,*P[46],a[52]+gira*.2,L*.30,L*.24,base+L*.05,L*.06,rng,.05,estria=.9,punta=.15)
    tubo(h,P,np.linspace(L*.075,L*.022,60),base+L*.055,.15)
def granada(h,x,y,ang,r,base,rng):
    for d in(-.42,.42,0): petalo(h,x+np.cos(ang)*r*.75,y+np.sin(ang)*r*.75,ang+d,r*.75,r*.5,base+1,r*.07,rng,.03,punta=.8)
    p=h.parche(x,y,r*1.15)
    if not p: return
    sl,X,Y=p;d=np.hypot(X,Y)/r;m=1-ss(.97,1.0,d);z=base+r*.30*np.sqrt(np.clip(1-d*d,0,1))
    c,s=np.cos(ang),np.sin(ang);u=(X*c+Y*s)/r;v=(-X*s+Y*c)/r;ab=1-ss(.95,1.05,np.hypot(u/.78,v/.34));ce=np.maximum(np.cos(u*20)*np.cos(v*20),0)**.5
    h.pon(sl,m,z-ab*r*.09+ab*ce*r*.12+(1-ab)*.35*np.cos(v*26))
def espiral(x,y,ang,sg,Rr,vueltas=1.5,fin=.30,recta=0.):
    """tallo que sale tangente y se enrolla; devuelve puntos, rumbos y centro final"""
    n=320;t=np.linspace(0,1,n);r=Rr*(1-(1-fin)*t**.85);dth=vueltas*2*np.pi/n
    th=ang+sg*np.cumsum(np.full(n,dth));ds=r*dth;P=np.stack([x+np.cumsum(np.cos(th)*ds),y+np.cumsum(np.sin(th)*ds)],1)
    c=P[-1]+r[-1]*sg*np.array([-np.sin(th[-1]),np.cos(th[-1])]);return P,th,c,r[-1]
def rolo(h,x,y,ang,sg,Rr,rng,base,flor,hojas=((.10,.95),(.24,.86),(.39,.72),(.55,.55)),vueltas=1.35):
    P,th,c,rf=espiral(x,y,ang,sg,Rr,vueltas);n=len(P)
    for i,(q,e) in enumerate(hojas):
        j=int(q*n);acanto(h,*P[j],th[j]-sg*.34,Rr*e*1.02,sg*1.25,base+i*.4,rng)           # por fuera, siguiendo la curva
    for q,e in((.17,.50),(.36,.42)):
        j=int(q*n);acanto(h,*P[j],th[j]+sg*.30,Rr*e,-sg*1.0,base,rng,5)                      # zarcillo interior
    tubo(h,P,np.interp(np.linspace(0,1,n),[0,.2,1],[Rr*.115,Rr*.105,Rr*.04]),base+4.5,.3)
    f=rf*1.32
    if flor==0: abierta(h,*c,f,base+6,rng)
    elif flor==1: rosa(h,*c,f,base+6,rng)
    else:
        for d in np.arange(7)*.8976: petalo(h,*c,d+.3,f*1.05,f*.72,base+5,f*.09,rng,.06,punta=.2)
        granada(h,*c,ang+.8,f*.56,base+8,rng)
    return P,th
def ramo(h,rng,dx=0):
    """roleos encadenados que nacen en la esquina superior izquierda y bajan"""
    P,th=[None]*5,[None]*5
    L=[]                                                      # (x,y,rumbo,sentido,radio,base,flor)
    P0,t0,_,_=espiral(170+dx,48,.12,1,232,1.35)
    a=P0[64],t0[64];b=P0[118],t0[118]
    P1,t1,_,_=espiral(*b[0],b[1],-1,190,1.35);d=P1[70],t1[70];g=P1[128],t1[128]
    rolo(h,*g[0],g[1],1,98,rng,1,2)
    rolo(h,*d[0],d[1],1,118,rng,1.5,0)
    rolo(h,*a[0],a[1]-.15,-1,128,rng,2,2)
    rolo(h,*b[0],b[1],-1,190,rng,3,1)
    t=np.linspace(0,1,60)[:,None];tubo(h,(1-t)**2*np.array([-30.+(dx*1.02 if dx else 0),96-(150 if dx else 0)])+2*t*(1-t)*np.array([60.+dx,34])+t*t*np.array([172.+dx,48]),np.linspace(20,26,60),8.9,.3)
    rolo(h,170+dx,48,.12,1,232,rng,4.5,0)
    acanto(h,60+dx,52,-.1,150,.9,6,rng);acanto(h,66+dx,60,.75,110,-.8,5,rng,6)
def dora(h,rng,claro=1.):
    """relieve -> aguada dorada con alfa"""
    b=np.full(3,190.);G=ilumina(h,b,np.full(3,255.),np.full(3,38.),rng,trama=0,grano=.3,blando=1.5,fuerza=.95)[...,0]
    O=cv2.GaussianBlur(h.O,(0,0),1.0*h.k);H,W=G.shape
    pig=ruido(H,W,90*h.k,rng)*.5+ruido(H,W,28*h.k,rng)*.3;G=np.clip((G-188)*1.45+196+pig*17,0,255)
    st=[(0,(110,76,12)),(45,(140,100,28)),(100,(186,146,52)),(150,(222,186,98)),(195,(247,226,178)),(235,(255,247,228)),(255,(255,253,247))]
    C=np.stack([np.interp(G,[s[0] for s in st],[s[1][j] for s in st]) for j in range(3)],2)
    som=np.zeros_like(O)
    for d,s,a in((5,4,.42),(15,13,.26)): som=np.maximum(som,a*cv2.GaussianBlur(cv2.warpAffine(O,np.float32([[1,0,d*.7*h.k],[0,1,d*h.k]]),(W,H)),(0,0),s*h.k))
    A=O+(1-O)*som;C=(C*O[...,None]+np.array([176,132,44.])*(som*(1-O))[...,None])/np.maximum(A,1e-3)[...,None]
    return np.dstack([np.clip(C,0,255),A*255*claro])
PAP,PCL,PSO=np.array([249,245,236.]),np.array([255,254,250.]),np.array([176,160,130.])
def papel(h,rng): return ilumina(h,PAP,PCL,PSO,rng,trama=.5,grano=.8,blando=1.7,fuerza=.95)
def sobre(k):
    W,H=1080,1920;tr=lambda C:cv2.resize(C.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    u=Hoja(640,980,k);ramo(u,R(4));r=R(8)
    def pega(piezas):
        """coloca el ramo volteado y escalado, pegado a un borde; gana el relieve más alto"""
        h=Hoja(W,H,k)
        for fx,fy,e,x,y in piezas:
            Z,O=u.Z[::fy,::fx],u.O[::fy,::fx];M=np.float32([[e,0,(x if fx>0 else W-x-640*e)*k],[0,e,(y if fy>0 else H-y-980*e)*k]])
            z,o=[cv2.warpAffine(np.ascontiguousarray(q),M,(h.W,h.H),flags=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC) for q in(Z,O)];g=z>h.Z;h.Z=np.where(g,z,h.Z);h.O=np.maximum(h.O,o)
        return tr(papel(h,r))
    B=pega([(1,-1,1.12,0,0),(-1,-1,.74,0,0),(-1,-1,.62,0,760),(1,-1,.55,0,1010)]);F=pega([(1,1,1.0,0,0),(-1,1,.80,0,-10)])
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array([[-60,-60],[W+60,-60],[W+60,400],[540,1010],[-60,400]])*16],255,cv2.LINE_AA,4);m=ss(.46,.54,cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),15))
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5);som=np.zeros((H,W))
    for q,o,a in((5,4,.34),(16,14,.22),(40,36,.17)): som+=a*cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,q*.6],[0,1,q]]),(W,H),borderValue=1),(0,0),o)
    som=np.clip(som,0,.6)[...,None];B=B*(1-som)+np.array([140,120,88.])*som
    # margen liso y filo dorado en la solapa
    li=(1-ss(22,58,d))[...,None];F=F*(1-li)+(PAP+3)*li;F+=(9*np.exp(-(d/2.4)**2)-8*np.exp(-((d-20)/2.)**2)+6*np.exp(-((d-24)/2.)**2))[...,None]
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);t=.5+.5*np.sin((xx*.8+yy*.55)/95);oro=np.stack([np.interp(t,[0,.5,1],v) for v in((168,214,246),(124,170,222),(44,88,150))],2);f=(np.exp(-((d-5)/2.6)**2)*(d>0))[...,None]*.95;F=F*(1-f)+oro*f
    C=B*(1-m[...,None])+F*m[...,None]
    n=cv2.GaussianBlur(ruido(H,W,150,R(5)),(0,0),26)+.6*cv2.GaussianBlur(ruido(H,W,75,R(6)),(0,0),16);n=(n-n.mean())/n.std();v=cv2.GaussianBlur(ss(-.6,1.1,n+1.5*np.cos(((xx*.62+yy)/H-.62)*3.4)).astype(np.float32),(0,0),14)[...,None];C=C*(np.array([.972,.966,.955])*(1-v)+np.array([1.012,1.008,.998])*v)
    D=390;se=np.array(Image.open('../assets/sello.webp').convert('RGBA').resize((D,D),Image.LANCZOS)).astype(np.float32);x0,y0=540-D//2,972-D//2;A=np.zeros((H,W),np.float32);A[y0:y0+D,x0:x0+D]=se[...,3]/255
    for o,g,a in((4,3,.45),(12,11,.34),(26,26,.22)): z=(cv2.GaussianBlur(cv2.warpAffine(A,np.float32([[1,0,o*.6],[0,1,o]]),(W,H)),(0,0),g)*a)[...,None];C=C*(1-z)+np.array([98,72,30.])*z
    q=se[...,3:]/255;C[y0:y0+D,x0:x0+D]=C[y0:y0+D,x0:x0+D]*(1-q)+se[...,:3]*q
    return C+R(1).normal(0,.8,(H,W,1))
if __name__=='__main__':
    q=sys.argv[1];k=float(sys.argv[2]) if len(sys.argv)>2 else 1.
    if q=='ramo':
        W,H=640,980;h=Hoja(W,H,k);ramo(h,R(4));Z,O=h.Z.copy(),h.O.copy();S={}
        for n,(fy,fx) in dict(a=(1,1),b=(-1,-1),c=(1,-1),d=(-1,1)).items():        # voltea el relieve antes de iluminar: la luz siempre viene de arriba a la izquierda
            h.Z,h.O=Z[::fy,::fx].copy(),O[::fy,::fx].copy();I=cv2.resize(dora(h,R(4)).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
            al=I[...,3:]/255;P=np.dstack([I[...,:3]*al,al]);P=cv2.GaussianBlur(P,(0,0),.9);I=np.dstack([P[...,:3]/np.maximum(P[...,3:],1e-3),P[...,3]*255])  # apenas fuera de foco
            im=Image.fromarray(np.clip(I,0,255).astype(np.uint8),'RGBA');im.save(f'../assets/yeso-{n}.webp',quality=80,method=6);S[n]=im
        f=Image.new('RGB',(1080,1920),'#FFFCF5');f.paste(S['a'],(0,0),S['a']);f.paste(S['b'],(440,940),S['b']);f=Image.blend(Image.new('RGB',(1080,1920),'#FFFCF5'),f,.72);f.save('../assets/fondo-yeseria.webp',quality=84,method=6);f.save('prueba-fondo.jpg',quality=88)
    if q=='sobre': Image.fromarray(np.clip(sobre(k),0,255).astype(np.uint8)).save('prueba-sobre.png')
