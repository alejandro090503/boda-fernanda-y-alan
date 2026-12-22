"""Papel gofrado por código: flores modeladas como mapa de altura + una sola luz (arriba a la izquierda).
python _src/relieve.py papel|marino|sobre [escala] -> _src/prueba-<pieza>.png"""
import numpy as np, cv2, sys
from PIL import Image
R=np.random.default_rng
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ruido(h,w,s,rng):
    n=rng.normal(0,1,(max(2,int(h/s)+3),max(2,int(w/s)+3))).astype(np.float32)
    return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
class Hoja:
    def __init__(s,W,H,k=1.):
        s.k=k; s.W=int(W*k); s.H=int(H*k); s.Z=np.zeros((s.H,s.W),np.float32); s.O=np.zeros_like(s.Z)
    def parche(s,x,y,r):
        k=s.k; x0,x1=max(0,int((x-r)*k)),min(s.W,int((x+r)*k)+1); y0,y1=max(0,int((y-r)*k)),min(s.H,int((y+r)*k)+1)
        if x1<=x0 or y1<=y0: return None
        Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32); return (slice(y0,y1),slice(x0,x1)),X/k-x,Y/k-y
    def pon(s,sl,m,h):
        s.Z[sl]=s.Z[sl]*(1-m)+h*m; s.O[sl]=np.maximum(s.O[sl],m)

def petalo(h,cx,cy,ang,largo,ancho,base,alto,rng,rizo=.05,ini=0.,estria=1.,punta=0.):
    """pétalo con borde levantado y nervaduras finas; nace en (cx,cy) y apunta a ang; punta>0 lo afila"""
    p=h.parche(cx,cy,(largo+ini)*1.22)
    if p is None: return
    sl,X,Y=p; c,s=np.cos(ang),np.sin(ang); u=X*c+Y*s-ini; v=-X*s+Y*c
    w=u/largo; v=v+largo*(rng.uniform(-.10,.10)*np.sin(w*3)+.018*np.sin(w*9+rng.uniform(0,6)))
    cl=np.clip(w,0,1); per=np.where((w>0)&(w<1),(np.sin(np.pi*cl**(1.45-.35*punta))**(.62+.45*punta))*(.30+.70*ss(0,.5,cl)),0)
    borde=1+rizo*(.35*np.sin(w*17+rng.uniform(0,6))+.9*np.sin(w*8+rng.uniform(0,6)))
    lado=v/(ancho*.5); f=rng.uniform(0,6.28,4)
    fest=rizo*largo*(.62*np.sin(lado*4.5+f[0])+.22*np.sin(lado*10+f[1])+.07*np.sin(lado*23+f[2])-.9*np.exp(-(lado/.13)**2)*(1-punta))   # orilla ondulada con muesca
    w2=np.clip((u-fest*ss(.5,1,cl))/largo,-.1,1.2); c2=np.clip(w2,0,1)
    per=np.where((w2>0)&(w2<1),(np.sin(np.pi*c2**(1.75-.6*punta))**(.55+.5*punta))*(.28+.72*ss(0,.5,c2)),0)
    q=np.abs(lado)/(per*borde+1e-4); px=1.5/(ancho*.5)/h.k
    m=(1-ss(1-px*2,1+px,q))*ss(-.01,.02,w2)*(1-ss(.975,1.,w2))
    r=np.maximum(np.clip(q,0,1.1)**2.2,ss(.55,.97,c2))                     # cerca de la orilla
    abre=lado/(per*borde+.12); fase=abre*rng.uniform(34,44)+f[3]+.9*np.sin(w*5+f[0])
    fan=(np.abs(np.sin(fase))**.6-.55)*ss(.04,.25,c2)*(1-.75*ss(.80,1,c2))*(.6+.4*np.sin(fase*.37+f[1]))
    z=alto*(.18+.62*r+.20*np.sin(np.pi*c2))*(1-.45*ss(.9,1.,np.maximum(q,ss(.6,1,c2)*c2)))
    h.pon(sl,m,base+z+estria*fan*min(1.05,.35+largo*.004))

def abierta(h,x,y,r,base,rng):
    """peonía abierta con estambres"""
    g=rng.uniform(0,6)
    for q,n,w in ((1.,7,.80),(.82,6,.74),(.60,5,.62)):
        g+=.5
        for j in rng.permutation(n): petalo(h,x,y,g+j*2*np.pi/n+rng.uniform(-.13,.13),r*q*rng.uniform(.88,1.1),r*w*rng.uniform(.9,1.15),base+r*.030*(1-q)*3+rng.uniform(0,1.2),r*.055,rng,.05)
    for i in range(int(70)):
        d=r*.25*np.sqrt(rng.uniform(0,1)); a=rng.uniform(0,6.28); t=r*rng.uniform(.018,.032); X0,Y0=x+d*np.cos(a),y+d*np.sin(a)
        p=h.parche(X0,Y0,t*2)
        if p: sl,X,Y=p; e=np.hypot(X,Y)/t; h.Z[sl]=np.maximum(h.Z[sl],(base+r*.10+t*.9*np.sqrt(np.clip(1-e*e,0,1)))*(e<1))

def perfil(h,x,y,ang,L,base,rng,n=7,ab=1.):
    """flor de lado, tipo magnolia: abanico de pétalos afilados"""
    an=np.linspace(-1,1,n); 
    for i in sorted(range(n),key=lambda i:-abs(an[i])): petalo(h,x,y,ang+an[i]*.92*ab+rng.uniform(-.07,.07),L*(1-.16*an[i]**2)*rng.uniform(.9,1.1),L*.44,base+L*.022*(1-abs(an[i]))*2,L*.05,rng,.035,punta=.75)
    for d,l,o in ((-.42,.72,.46),(.36,.70,.46),(-.02,.62,.44)): petalo(h,x,y,ang+d*ab,L*l,L*o,base+L*.055,L*.05,rng,.03,punta=.55)
    for d in (-1.5,-.6,.25,1.1): hoja(h,x-np.cos(ang)*L*.03,y-np.sin(ang)*L*.03,ang+d*.8,L*.27,L*.10,base+L*.09,rng)

def rosa(h,x,y,r,base,rng):
    g=rng.uniform(0,6)
    for q,n,w,o in ((1.,5,1.05,0),(.80,5,.92,.06),(.60,4,.80,.10),(.43,3,.68,.12)):
        g+=.65
        ox,oy=x+r*o*np.cos(g),y+r*o*np.sin(g)
        for j in rng.permutation(n): petalo(h,ox,oy,g+j*2*np.pi/n+rng.uniform(-.2,.2),r*q*rng.uniform(.88,1.1),r*w*rng.uniform(.9,1.12),base+r*.05*(1-q)*2+rng.uniform(0,1.5),r*.07,rng,.04,estria=.8)
    for a,l in ((g,.30),(g+2.2,.27),(g+4.1,.24)): petalo(h,x-r*.10*np.cos(a),y-r*.10*np.sin(a),a,r*l,r*.36,base+r*.125,r*.055,rng,.03,estria=.5)

def hoja(h,x,y,ang,L,an,base,rng,curva=None):
    p=h.parche(x+np.cos(ang)*L/2,y+np.sin(ang)*L/2,L*.72)
    if p is None: return
    sl,X,Y=p; X=X+np.cos(ang)*L/2; Y=Y+np.sin(ang)*L/2; c,s=np.cos(ang),np.sin(ang)
    k=rng.uniform(-.45,.45) if curva is None else curva
    u=(X*c+Y*s)/L; v=(-X*s+Y*c)/L-k*u*(1-u)*1.3
    perf=np.where((u>0)&(u<1),np.sin(np.pi*np.clip(u,0,1)**.78)**.9*(1-.18*u),0)*an/L*.5+1e-5
    dien=1+.10*((u*10.5+.25*np.sin(u*13))%1-.5); q=np.abs(v)/(perf*dien)
    px=1.2/(an*.5)/h.k; m=(1-ss(1-px*2,1+px,q))*ss(0,.015,u)*(1-ss(.985,1,u)); A=min(an*.085,5.)
    fv=rng.uniform(0,6); ven=np.sin((u-np.abs(v)*1.25+.02*np.sin(u*9+fv))*np.pi*17+np.where(v>0,1.2,0)); fin=np.sin(v/an*L*46+3*np.sin(u*7+fv))
    z=A*(.25+.75*np.sqrt(np.clip(1-(q*.93)**2,0,1)))+A*.30*np.exp(-(v*L/(an*.03))**2)*(1-u)-A*.30*np.exp(-((np.abs(v)*L-an*.06)/(an*.04))**2)+A*.17*ss(.6,1,ven)*ss(.05,.3,q)*(1-ss(.75,1,q))+.10*fin*(1-ss(.8,1,q))
    h.pon(sl,m,base+z)

def tallo(h,pts,g0,g1,base):
    P=np.array(pts,np.float32); t=np.linspace(0,1,90)[:,None]
    if len(P)==3: C=(1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]
    else: C=(1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]
    k=h.k; g=(max(g0,g1)+8); x0,y0=np.maximum(((C.min(0)-g)*k).astype(int),0); x1=min(h.W,int((C[:,0].max()+g)*k)); y1=min(h.H,int((C[:,1].max()+g)*k))
    if x1-x0<3 or y1-y0<3: return C
    m0=np.zeros((y1-y0,x1-x0),np.uint8); D=C*k-np.array([x0,y0])
    for i in range(89): cv2.line(m0,tuple(int(v*16) for v in D[i]),tuple(int(v*16) for v in D[i+1]),255,max(1,int(round((g0+(g1-g0)*i/89)*k))),cv2.LINE_AA,4)
    a=cv2.GaussianBlur(m0.astype(np.float32)/255,(0,0),1.1*k); d=cv2.distanceTransform((m0>127).astype(np.uint8),cv2.DIST_L2,5)/k; sl=(slice(y0,y1),slice(x0,x1))
    h.Z[sl]=np.maximum(h.Z[sl],np.where(a>.02,base*a+np.sqrt(np.maximum(d,0)*g0*.55)*.9,0)); h.O[sl]=np.maximum(h.O[sl],a); return C

def boton(h,x,y,ang,L,base,rng):
    for d in (-.55,.55,0): petalo(h,x,y,ang+d*.62,L*(1 if d==0 else .9),L*.62,base+L*.05*(d==0),L*.10,rng,.02)
    for d in (-.75,.75,-.2): hoja(h,x-np.cos(ang)*L*.06,y-np.sin(ang)*L*.06,ang+d,L*.55,L*.17,base+L*.12,rng)

def florecita(h,x,y,r,base,rng):
    g=rng.uniform(0,6)
    for j in range(5): petalo(h,x,y,g+j*1.2566,r,r*.95,base+.02*r*j,r*.14,rng,.04,estria=1)
    p=h.parche(x,y,r*.3)
    if p: sl,X,Y=p; d=np.hypot(X,Y)/(r*.22); h.pon(sl,1-ss(.8,1.05,d),base+r*.30-r*.10*d*d+r*.03*np.sin(X*3/r*9)*np.sin(Y*27/r))

def rama(h,x,y,ang,L,rng,n=5,tam=None,punta='boton',c=None):
    """rama curva con hojas sueltas y remate"""
    c=rng.choice([-1,1])*rng.uniform(.35,.75) if c is None else c; ex,ey=x+np.cos(ang+c*.45)*L,y+np.sin(ang+c*.45)*L
    tam=tam or L*.3; f=min(1,tam/120)
    C=tallo(h,[(x,y),(x+np.cos(ang-c*.9)*L*.38,y+np.sin(ang-c*.9)*L*.38),(x+np.cos(ang-c*.1)*L*.8,y+np.sin(ang-c*.1)*L*.8),(ex,ey)],7*f+1.5,3.2*f+1,1.6)
    for i in range(n):
        j=int((.16+.66*(i+rng.uniform(-.2,.2))/max(1,n-1))*89); j=min(max(j,2),86); d=C[j+1]-C[j]; a=np.arctan2(d[1],d[0]); l=tam*rng.uniform(.62,1.05)*(1-.25*i/n)
        a2=a+(1 if i%2 else -1)*rng.uniform(.7,1.15); q=C[j]+np.array([np.cos(a2),np.sin(a2)])*l*.13
        tallo(h,[C[j],(C[j]+q)/2,q+(q-C[j])*.35],4*f+1.2,3*f+1,1.8); hoja(h,*q,a2+rng.uniform(-.2,.2),l,l*rng.uniform(.42,.55),1.2,rng)
    d=C[-1]-C[-5]; a=np.arctan2(d[1],d[0])
    if punta=='boton': perfil(h,*C[-1],a,tam*.66,1.5,rng,5,.42)
    elif punta=='perfil': perfil(h,*C[-1],a,tam*1.15,1.5,rng)
    elif punta=='hoja': hoja(h,*C[-1],a,tam*.7,tam*.3,1.2,rng)
    elif punta=='racimo':
        for i in range(11):
            t=(i/10)**.9; p0=C[-1]+np.array([np.cos(a),np.sin(a)])*tam*1.1*t; o=(1 if i%2 else -1)*tam*.24*(1-.75*t); p1=p0+np.array([-np.sin(a),np.cos(a)])*o
            tallo(h,[p0-np.array([np.cos(a),np.sin(a)])*tam*.12,p0,p1],2,1.4,1.2); florecita(h,*p1,tam*.13*(1-.35*t),1.5,rng)
    return C

def ilumina(h,base,luz,sombra,rng,plata=0,fuerza=1.,trama=.35,dif=1.,blando=.9,grano=1.):
    k=h.k; Z=cv2.GaussianBlur(h.Z,(0,0),blando*k)/1.; H,W=Z.shape
    gr=ruido(H,W,1.6*k,rng)*.06+ruido(H,W,3*k,rng)*.05+ruido(H,W,60*k,rng)*.35        # fibra de algodón
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)/k
    gr+=trama*.045*(np.sin(xx*2.1+.5*np.sin(yy*.05))+np.sin(yy*2.1+.5*np.sin(xx*.05)))
    Zt=Z+gr*grano; gy,gx=np.gradient(Zt,1/k); gx*=1.5*fuerza; gy*=1.5*fuerza; n=1/np.sqrt(gx*gx+gy*gy+1)
    L=np.array([-.52,-.62,.60]); L/=np.linalg.norm(L); lam=(-gx*L[0]-gy*L[1]+L[2])*n; d=(lam-L[2])*dif
    d=np.where(d>0,d*1.05,d*.92)
    # sombra proyectada corta y oclusión
    som=np.zeros_like(Z)
    for q in (2,4,7,11): 
        M=np.float32([[1,0,q*.72*k],[0,1,q*.86*k]]); som=np.maximum(som,np.clip((cv2.warpAffine(Z,M,(W,H),borderMode=cv2.BORDER_REPLICATE)-Z-q*.62)/9,0,1)*(1-q/22))
    som=cv2.GaussianBlur(som,(0,0),2.2*k); ao=np.clip((cv2.GaussianBlur(Z,(0,0),7*k)-Z)/14,0,1)+.6*np.clip((cv2.GaussianBlur(Z,(0,0),3*k)-Z)/6,0,1)
    osc=np.clip(np.clip(-d,0,1)*1.0+som*.40*fuerza+ao*.36*fuerza,0,1)[...,None]; cl=np.clip(d,0,1)[...,None]
    C=base*(1-osc)+sombra*osc; C=C+(luz-C)*np.clip(cl*1.5,0,1)
    if plata:
        hx,hy,hz=L[0],L[1],L[2]+1; q=np.sqrt(hx*hx+hy*hy+hz*hz); sp=np.clip((-gx*hx-gy*hy+hz)*n/q,0,1)**26; C=C+np.array([174,184,208])*(sp*plata*h.O*np.clip(np.hypot(gx,gy)*1.3,0,1))[...,None]
    return C
def reduce_(C,W,H): return cv2.resize(C.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
def guarda(C,p,rng): 
    C=C+rng.normal(0,.7,C.shape[:2])[...,None]; Image.fromarray(np.clip(C,0,255).astype(np.uint8)).save(p); print(p)
def ramo(h,x,y,ang,e,rng,lado=1):
    """ramo que crece desde una esquina: ramas largas, hojas y tres flores distintas"""
    for d,l,p,c in ((-.98,.95,'boton',.5),(-.52,1.30,'perfil',-.5),(-.02,1.55,'racimo',.55),(.45,1.28,'boton',-.45),(.92,1.05,'perfil',.5)):
        rama(h,x,y,ang+d*lado,e*l,rng,5,e*.27,p,c*lado)
    c,s=np.cos(ang),np.sin(ang)
    P=lambda u,v:(x+c*e*u-s*e*v*lado,y+s*e*u+c*e*v*lado)
    for (u,v),(a,l) in zip(((.30,-.22),(.42,.02),(.34,.40),(.62,.22),(.12,.52),(.10,-.40)),((-.9,.36),(-.25,.40),(1.0,.36),(.35,.36),(1.5,.32),(-1.5,.32))): hoja(h,*P(u,v),ang+a*lado,e*l,e*l*.52,2,rng)
    rosa(h,*P(.50,.27),e*.22,2.5,rng); abierta(h,*P(.20,-.02),e*.34,3,rng)

PAPEL=np.array([241,243,248.]); CL=np.array([255,255,255.]); SO=np.array([146,152,174.])
MAR=np.array([20,33,86.]); MCL=np.array([72,98,186.]); MSO=np.array([5,9,34.])
def campo(h,rng,cx=330,cy=360,e=1.,x0=0,y0=0,salta=lambda x,y:False):
    """tapiz: flores alternadas y ramas que llenan los huecos"""
    P=[]; W,H=h.W/h.k,h.H/h.k; f=0
    for j in range(-1,int(H/cy)+2):
        for i in range(-1,int(W/cx)+2):
            x=x0+(i+.5*(j%2))*cx+rng.uniform(-28,28); y=y0+j*cy+rng.uniform(-30,30); P.append((x,y,(i*2+j*3)%4))
    for x,y,t in P:
        a=rng.uniform(0,6.28)
        for d,p in ((0,'boton'),(2.1,'racimo'),(4.2,'hoja')): rama(h,x,y,a+d+rng.uniform(-.25,.25),e*rng.uniform(225,275),rng,4,e*108,p)
    for x,y,t in P:
        a=rng.uniform(0,6.28)
        for d in np.arange(5)*1.2566: hoja(h,x+np.cos(a+d)*e*38,y+np.sin(a+d)*e*38,a+d+rng.uniform(-.2,.2),e*rng.uniform(118,150),e*68,2,rng)
        if t in(0,2): abierta(h,x,y,e*(118 if t==0 else 100),3,rng)
        elif t==1: rosa(h,x,y,e*104,3,rng)
        else: perfil(h,x-np.cos(a)*e*60,y-np.sin(a)*e*60,a,e*150,3,rng)
def sobre(k,rng):
    W,H=1080,1920; tr=lambda C:cv2.resize(C.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    b=Hoja(W,H,k); campo(b,rng,470,505,1.42,x0=150,y0=250); B=tr(ilumina(b,PAPEL*.985,CL,SO*.93,rng,blando=1.9,fuerza=1.25,trama=1.))
    s=Hoja(W,H,k); campo(s,R(29),470,505,1.42,x0=300,y0=120); S=tr(ilumina(s,PAPEL*1.004,CL,SO*.93,rng,blando=1.9,fuerza=1.25,trama=1.))
    # solapa: triángulo con punta redondeada
    q=4; m=Image.new('L',(W,H),0); m=np.zeros((H*1,W*1),np.uint8); cv2.fillPoly(m,[np.array([[-60,-60],[W+60,-60],[W+60,300],[540,1010],[-60,300]])*16],255,cv2.LINE_AA,4)
    m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),17); m=ss(.46,.54,m)
    dist=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); fuera=cv2.distanceTransform((m<=.5).astype(np.uint8),cv2.DIST_L2,5)
    som=np.zeros((H,W))
    for d,o,a in ((5,4,.34),(16,14,.24),(38,34,.17)): som=np.maximum(som*1.0,0)+a*cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,d*.55],[0,1,d]]),(W,H),borderValue=1),(0,0),o)
    som=np.clip(som,0,.62)[...,None]; B=B*(1-som)+np.array([104,114,148.])*som
    S=S+(6*np.exp(-(dist/60)**2))[...,None]                                   # leve curva de la solapa
    fil=np.exp(-((dist-4)/2.0)**2)*(dist>0); yy,xx=np.mgrid[0:H,0:W]; t=.5+.5*np.sin((xx*.8+yy*.55)/95); pl=np.stack([np.interp(t,[0,.5,1],v) for v in((128,184,246),(136,193,248),(160,210,253))],2)
    S=S*(1-fil[...,None]*.92)+pl*fil[...,None]*.92
    S=S-(13*np.exp(-((dist-8)/2.2)**2)*(dist>0))[...,None]+(8*np.exp(-(dist/2.2)**2))[...,None]
    C=B*(1-m[...,None])+S*m[...,None]
    # luz de ventana, muy leve
    # luz de ventana: franja diagonal cálida y sombras de follaje fuera de foco
    n=cv2.GaussianBlur(ruido(H,W,150,R(5)),(0,0),26)+.6*cv2.GaussianBlur(ruido(H,W,75,R(6)),(0,0),16); n=(n-n.mean())/n.std()
    diag=(xx*.62+yy)/H; v=ss(-.6,1.1,n+1.5*np.cos((diag-.62)*3.4)); v=cv2.GaussianBlur(v.astype(np.float32),(0,0),14)[...,None]
    C=C*(np.array([.875,.895,.945])*(1-v)+np.array([1.03,1.022,1.0])*v)
    # lacre
    d=384; se=np.array(Image.open('assets/sello.webp').convert('RGBA').resize((d,d),Image.LANCZOS)).astype(np.float32); cx,cy=540,962; x0,y0=cx-d//2,cy-d//2
    A=np.zeros((H,W),np.float32); A[y0:y0+d,x0:x0+d]=se[...,3]/255
    for o,g,a in ((4,3,.45),(12,11,.34),(26,26,.22)): z=(cv2.GaussianBlur(cv2.warpAffine(A,np.float32([[1,0,o*.6],[0,1,o]]),(W,H)),(0,0),g)*a)[...,None]; C=C*(1-z)+np.array([58,68,104.])*z
    C[y0:y0+d,x0:x0+d]=C[y0:y0+d,x0:x0+d]*(1-se[...,3:]/255)+se[...,:3]*se[...,3:]/255
    return C
if __name__=='__main__':
    q=sys.argv[1]; k=float(sys.argv[2]) if len(sys.argv)>2 else 1.; W,H=1080,1920; rng=R(11)
    if q=='sobre': guarda(sobre(k,rng),'_src/prueba-sobre.png',rng)
    if q in('papel','marino'):
        h=Hoja(W,H,k)
        ramo(h,1000,110,2.25,520,rng); ramo(h,80,1810,-.88,540,rng,-1)
        if q=='marino': ramo(h,30,60,.8,330,rng,-1); ramo(h,1060,1860,-2.3,340,rng)
        C=ilumina(h,PAPEL,CL,SO,rng) if q=='papel' else ilumina(h,MAR,MCL,MSO,rng,plata=.55)
        guarda(reduce_(C,W,H),f'_src/prueba-{q}.png',rng)
