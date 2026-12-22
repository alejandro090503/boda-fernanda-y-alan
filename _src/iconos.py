"""Iconos a pluma y aguada dorada (misma mano): python iconos.py -> prueba-ic.jpg y prueba-ic-*.png"""
import numpy as np,cv2
from PIL import Image
cv2.setNumThreads(3);S=1600;R=np.random.default_rng(3)
def ruido(s,r=R): n=r.normal(0,1,(S//s+3,S//s+3)).astype(np.float32);return cv2.resize(n,(S,S),interpolation=cv2.INTER_CUBIC)
NX,NY=ruido(130)*2.2+ruido(40)*.8,ruido(130)*2.2+ruido(40)*.8   # temblor de mano
RU=ruido(90)*.07+ruido(24)*.035
class Lam:
    def __init__(s): s.C=np.zeros((S,S,3),np.float32);s.C[:]=(255,252,245);s.A=np.zeros((S,S),np.float32);s.T=np.zeros((S,S),np.float32)
    def masc(s,P,hoyos=()):
        m=np.zeros((S,S),np.uint8);cv2.fillPoly(m,[(np.array(P)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        for h in hoyos: cv2.fillPoly(m,[(np.array(h)*16).astype(np.int32)],0,cv2.LINE_AA,4)
        return m.astype(np.float32)/255
    def lava(s,P,tono,fuerza=.8,luz=.5,opaco=True,hoyos=()):
        """relleno de aguada: más claro hacia la izquierda, borde de pigmento y charcos; tapa los trazos de atrás"""
        P=np.array(P,float);x0,y0=np.maximum(P.min(0).astype(int)-30,0);x1,y1=np.minimum(P.max(0).astype(int)+30,S);sl=(slice(y0,y1),slice(x0,x1))
        m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[((P-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4);m=m.astype(np.float32)/255
        X=(np.arange(x0,x1)[None]-P[:,0].min())/max(1,np.ptp(P[:,0]));dx,dy=R.integers(0,S,2);N=np.roll(RU,(dy,dx),(0,1))[sl]
        v=np.clip(fuerza*(1-luz+luz*np.clip(X,0,1))+N+np.clip(m-cv2.GaussianBlur(m,(0,0),9),0,1)*.38,0,1)[...,None]
        c=np.array([255,252,245.])*(1-v)+np.array(tono,float)*v;k=m[...,None];s.C[sl]=s.C[sl]*(1-k)+c*k;s.T[sl]*=1-m;s.A[sl]=np.maximum(s.A[sl],m)
    def pluma(s,P,g=5,cierra=False,pre=1.):
        P=np.array(P,np.float32);P=np.vstack([P,P[:1]]) if cierra else P
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=max(2,int(d[-1]/7));t=np.linspace(0,d[-1],n);Q=np.stack([np.interp(t,d,P[:,i]) for i in(0,1)],1)
        m=np.zeros((S,S),np.uint8);f=R.uniform(0,6.28)
        for i in range(n-1):
            w=g*(.78+.30*np.sin(t[i]*.012+f)+.14*np.sin(t[i]*.05+f*2));w*=min(1,.55+i/6,.55+(n-i)/6);cv2.line(m,tuple(int(a*16) for a in Q[i]),tuple(int(a*16) for a in Q[i+1]),255,max(1,int(round(w))),cv2.LINE_AA,4)
        s.T=np.maximum(s.T,m.astype(np.float32)/255*pre)
    def fin(s,n):
        T=cv2.remap(s.T,*[a.astype(np.float32) for a in(np.arange(S)[None]+NX,np.arange(S)[:,None]+NY)],cv2.INTER_LINEAR);C=cv2.remap(s.C,(np.arange(S)[None]+NX*1.6+3).astype(np.float32),(np.arange(S)[:,None]+NY*1.6+3).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);A=cv2.remap(s.A,(np.arange(S)[None]+NX*1.6+3).astype(np.float32),(np.arange(S)[:,None]+NY*1.6+3).astype(np.float32),cv2.INTER_LINEAR)
        T=T*np.clip(.86+ruido(60)*.12,.5,1);C=C*(1-T[...,None])+np.array([126,88,18.])*T[...,None];A=np.maximum(A,T)
        I=np.dstack([C,A*255]);I=cv2.resize(I.astype(np.float32),(800,800),interpolation=cv2.INTER_AREA);im=Image.fromarray(np.clip(I,0,255).astype(np.uint8),'RGBA');im.save(f'prueba-ic-{n}.png');return im
ORO=(203,158,52);OSC=(138,98,24);CLA=(240,205,120);SOM=(168,122,36)
def rec(x,y,w,h): return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def arco(cx,y,w,h,n=30):
    r=w/2;t=np.linspace(np.pi,0,n);return [(cx-r,y+h)]+[(cx+r*np.cos(a),y+r-r*np.sin(a)) for a in t]+[(cx+r,y+h)]
def hojita(L,x,y,a,l,w=.42,t=CLA,f=.9):
    u=np.linspace(0,1,24);p=np.sin(np.pi*u**.8)*l*w/2;c,s=np.cos(a),np.sin(a);k=.16*l*np.sin(np.pi*u)
    G=lambda v:[(x+U*l*c-(V+K)*s,y+U*l*s+(V+K)*c) for U,V,K in zip(u,v,k)]
    o=G(p)+G(-p)[::-1];L.lava(o,t,f,.45);L.pluma(o,4.2,True);L.pluma(G(p*0)[:-2],2.8,pre=.8)
def ramita(L,x,y,a,l,n=7,cur=.8,h=105):
    t=np.linspace(0,1,40);b=a+cur*t;X=x+np.cumsum(np.cos(b))*l/40;Y=y+np.cumsum(np.sin(b))*l/40
    for i in range(n):
        j=int((.14+.8*i/(n-1))*39);hojita(L,X[j],Y[j],b[j]+(1 if i%2 else -1)*.75,h*(1-.35*i/n),t=CLA if i%3 else ORO)
    hojita(L,X[-1],Y[-1],b[-1],h*.62);L.pluma(np.stack([X,Y],1),6)
def flor(L,x,y,r,n=6,t=CLA):
    for q,o in((1,0),(.62,.5)):
        for i in range(n):
            a=(i+o)*2*np.pi/n;u=np.linspace(-1,1,16);ra=r*q*(.72+.30*np.cos(u*np.pi/2)**.6-.05*np.cos(u*9));P=[(x,y)]+[(x+k*np.cos(a+v*np.pi/n*1.08),y+k*np.sin(a+v*np.pi/n*1.08)) for v,k in zip(u,ra)]
            L.lava(P,t,.78 if q==1 else .95,.5);L.pluma(P,4,True)
    c=[(x+r*.2*np.cos(a),y+r*.2*np.sin(a)) for a in np.linspace(0,6.2,20)];L.lava(c,OSC,.9);L.pluma(c,4,True)
def templo():
    L=Lam();b=1270
    # muros laterales lisos
    for P in ([(300,760),(560,760),(560,b),(300,b)],[(1080,740),(1310,880),(1310,b),(1080,b)]): L.lava(P,CLA,.42,.4);L.pluma(P,6,True)
    # torre: dos cuerpos, cúpula y linterna
    def cuerpo(x,y,w,h):
        L.lava(rec(x,y,w,h),ORO,.95,.35);L.pluma(rec(x,y,w,h),6,True);a=arco(x+w/2,y+h*.24,w*.36,h*.70);L.lava(a,OSC,1,.2);L.pluma(a,5.5,True)
        cx=x+w/2;cy=y+h*.62;c=[(cx-26,cy+34),(cx-17,cy-12),(cx,cy-26),(cx+17,cy-12),(cx+26,cy+34)];L.lava(c,CLA,.8);L.pluma(c,4,True)
        for q in(.10,.90):
            X=x+w*q;P=rec(X-17,y+10,34,h-20);L.lava(P,(255,240,205),.6);L.pluma(P,4.5,True)
            for k in np.arange(y+34,y+h-14,30): L.pluma([(X-16,k+9),(X+16,k-9)],4.5,pre=.9)
        for d,e in((-22,0),(-10,h-6)):
            P=rec(x+d,y+e-16,w-2*d,28);L.lava(P,(255,244,215),.5);L.pluma(P,5.5,True)
    cuerpo(500,560,250,250);cuerpo(530,322,190,212)
    t=np.linspace(np.pi,0,30);c=[(625+82*np.cos(a),305-88*np.sin(a)) for a in t];L.lava(c,ORO,.85,.7);L.pluma(c,6,True)
    for q in(-.45,0,.45): L.pluma([(625+82*q*np.cos(a),305-88*np.sin(a)) for a in np.linspace(np.pi/2,0.05,12)],3.5,pre=.7)
    P=rec(601,164,48,56);L.lava(P,CLA,.8);L.pluma(P,5,True);P=[(592,166),(625,124),(658,166)];L.lava(P,ORO,.9);L.pluma(P,5,True);L.pluma([(625,124),(625,62)],7);L.pluma([(604,84),(646,84)],7)
    for x in(520,730): P=[(x-13,300),(x,240),(x+13,300)];L.lava(P,CLA,.8);L.pluma(P,4.5,True)
    # fachada de azulejo con remate curvo
    x0,x1=560,1080;u=np.linspace(0,1,40);cur=lambda v:760-108*np.sin(np.pi*np.clip((v-.16)/.68,0,1))**.8
    F=[(x0,b)]+[(x0+(x1-x0)*v,cur(v)) for v in u]+[(x1,b)];L.lava(F,ORO,1,.30)
    m=L.masc(F);pt=np.zeros((S,S),np.uint8)
    for j,y in enumerate(range(700,b,34)):
        for x in range(x0+18+17*(j%2),x1-8,34): cv2.fillPoly(pt,[np.array([(x,y-8),(x+8,y),(x,y+8),(x-8,y)])],255,cv2.LINE_AA)
    pt=(pt/255.*m*.85)[...,None];L.C=L.C*(1-pt)+np.array([255,245,216.])*pt;L.pluma(F,7,True)
    B=[(x0+(x1-x0)*v,cur(v)-44) for v in u];D=[(x0+(x1-x0)*v,cur(v)) for v in u];L.lava(B+D[::-1],(255,240,205),.55);L.pluma(B,6);L.pluma(D,6)
    for v in np.linspace(.03,.97,22): X=x0+(x1-x0)*v;L.pluma([(X,cur(v)-40),(X,cur(v)-4)],5)
    def cornisa(y,a=0,h=26): P=rec(x0+a,y,x1-x0-2*a,h);L.lava(P,(255,244,215),.55);L.pluma(P,5.5,True)
    cornisa(934,14);cornisa(972,34,16)
    # ventana y nichos
    P=rec(748,790,144,112);L.lava(P,(255,246,222),.4);L.pluma(P,5.5,True);a=arco(820,808,78,88);L.lava(a,OSC,1,.2);L.pluma(a,5,True);L.pluma([(820,808),(820,896)],4)
    for x in(652,988): a=arco(x,800,84,122);L.lava(a,(255,240,205),.7);L.pluma(a,5.5,True);P=[(x-17,914),(x-13,858),(x+13,858),(x+17,914)];L.lava(P,SOM,.9);t=np.linspace(0,6.2,16);c=[(x+12*np.cos(q),846+13*np.sin(q)) for q in t];L.lava(c,SOM,.9)
    # pilastras y puerta
    for x in(612,688,952,1028): P=rec(x-17,1000,34,b-1012);L.lava(P,(255,240,205),.6);L.pluma(P,5,True)
    a=arco(820,1006,208,b-1006);L.lava(a,(255,244,215),.55);L.pluma(a,6,True);a=arco(820,1040,146,b-1040);L.lava(a,OSC,1.0,.15);L.pluma(a,6,True);L.pluma([(820,1044),(820,b)],4,pre=.8)
    # piso y ramas
    L.pluma([(190,b+4),(1420,b+2)],7)
    ramita(L,740,b+140,np.pi+.04,430,9,.55,112);ramita(L,880,b+140,-.04,430,9,-.55,112);flor(L,810,b+130,92);
    return L.fin('misa')
def copas():
    L=Lam()
    def copa(cx,cy,an,sg):
        c,s=np.cos(an),np.sin(an);G=lambda P:[(cx+x*c-y*s,cy+x*s+y*c) for x,y in P]
        v=np.linspace(0,1,40);w=lambda q:94*(np.sin(np.pi*(.10+.52*(1-q)))**.9*np.clip((1-q)*3.4,0,1)**.55)
        per=[(-w(q),-430+430*q) for q in v]+[(w(q),-430+430*q) for q in v[::-1]]
        L.lava(G(per),(250,232,190),.55,.6);nv=.27;vi=[(-w(q)*.90,-430+430*q) for q in v if q>=nv]+[(w(q)*.90,-430+430*q) for q in v[::-1] if q>=nv];L.lava(G(vi),ORO,.95,.55)
        t=np.linspace(0,6.283,40);e=lambda y,k,h:[(k*np.cos(q),y+h*np.sin(q)) for q in t];q0=w(nv)*.90;L.lava(G(e(-430+430*nv,q0,17)),CLA,.8);L.pluma(G(e(-430+430*nv,q0,17)),3.6,True)
        for i in range(26):
            y=R.uniform(-295,-60);k=w(1+y/430)*.62;x=R.uniform(-k,k);r=R.uniform(4,10);o=G([(x+r*np.cos(q),y+r*np.sin(q)) for q in t]);L.lava(o,(255,250,235),.5);L.pluma(o,2.6,True,.8)
        P=G([(-w(q)*.62,-430+430*q) for q in np.linspace(.06,.66,20)]);m=np.zeros((S,S),np.uint8);cv2.polylines(m,[(np.array(P)*16).astype(np.int32)],False,255,15,cv2.LINE_AA,4);m=(cv2.GaussianBlur(m,(0,0),3)/255.*.8)[...,None];L.C=L.C*(1-m)+np.array([255,253,246.])*m
        L.pluma(G(per[:40]),7);L.pluma(G(per[40:]),7);L.pluma(G(e(-430,w(0),19)),6,True)
        ta=[(-8,-4),(-7,250),(7,250),(8,-4)];L.lava(G(ta),CLA,.8);L.pluma(G([(-9,-6),(-7,120),(-10,252)]),5.5);L.pluma(G([(9,-6),(7,120),(10,252)]),5.5)
        n=[(15*np.cos(q),22+15*np.sin(q)) for q in t];L.lava(G(n),ORO,.9);L.pluma(G(n),5,True);p=e(262,104,24);L.lava(G(p),CLA,.75,.6);L.pluma(G(p),6.5,True)
    copa(606,800,.25,1);copa(994,800,-.25,-1)
    # destello del brindis y burbujas que suben
    for a in np.linspace(-2.55,-.6,7): L.pluma([(800+70*np.cos(a),300+70*np.sin(a)),(800+(128 if int(a*9)%2 else 158)*np.cos(a),300+(128 if int(a*9)%2 else 158)*np.sin(a))],6.5)
    for x,y,r in((640,235,15),(700,150,10),(905,190,13),(960,265,9),(800,96,12)): t=np.linspace(0,6.283,30);o=[(x+r*np.cos(q),y+r*np.sin(q)) for q in t];L.lava(o,CLA,.6);L.pluma(o,4,True)
    ramita(L,690,1330,np.pi+.05,420,9,.62,132);ramita(L,910,1330,-.05,420,9,-.62,132);hojita(L,730,1330,-2.35,150);hojita(L,870,1330,-.8,150);flor(L,800,1330,128,7)
    return L.fin('coctel')
W=Image.new('RGB',(1640,1080),'#FFFCF5');x=20
for i,m in enumerate((templo(),copas())): W.paste(m,(i*820,0),m)
for f in('prueba-ic-misa.png','../assets/ic-misa.webp','prueba-ic-coctel.png','../assets/ic-coctel.webp','../assets/ic-recepcion.webp'):
    q=Image.open(f).convert('RGBA');q=q.crop(q.getbbox());q.thumbnail((260,250));W.paste(q,(x,815),q);x+=320
W.save('prueba-ic.jpg',quality=92)
