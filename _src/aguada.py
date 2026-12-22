import cv2,numpy as np
def ramp(l,st):
  xs=[s[0] for s in st];return np.dstack([np.interp(l,xs,[s[1][c] for s in st]) for c in (2,1,0)])
hx=lambda h:tuple(int(h[i:i+2],16) for i in (1,3,5))
G=[(0,hx('#7a5518')),(.22,hx('#b58a2c')),(.45,hx('#dcbb62')),(.68,hx('#f4dfae')),(.86,hx('#fdf4e0')),(1,hx('#fffdf8'))]
def aguada(p,w,lift=.75,keep=0,sig=40,st=G):
  i=cv2.imread(p);i=cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA)
  s=cv2.edgePreservingFilter(i,flags=1,sigma_s=sig,sigma_r=.32)
  l=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY);l=cv2.createCLAHE(3,(6,8)).apply(l).astype(np.float32)/255
  lo,hi=np.percentile(l,[2,98]);l=np.clip((l-lo)/(hi-lo),0,1)**lift
  o=ramp(l,st)
  if keep: o=o*(1-keep)+s*keep
  g=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,l.shape).astype(np.float32),(0,0),1.1)*7
  return np.clip(o+g[...,None],0,255).astype(np.uint8)
if __name__=='__main__':
  R=[]
  for k,kp in [('c29',0),('c34',0),('c30',0),('c31',0),('c20',.0),('c20',.35)]:
    a=aguada(f'src/{k}.jpg',420,keep=kp);R.append(a[:630] if a.shape[0]>=630 else cv2.copyMakeBorder(a,0,630-a.shape[0],0,0,0))
  cv2.imwrite('gr.jpg',np.hstack([cv2.resize(r,(330,495)) for r in R]))
