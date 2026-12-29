"""folha de referência -> recortes r-<nome>.png na pasta atual. uso: recorte.py folha.png"""
import sys,numpy as np,cv2
im=cv2.imread(sys.argv[1])
B={'m-magro':(60,50,235,552),'m':(265,30,445,550),'m-robusto':(445,30,680,550),'f-magra':(755,55,915,552),'f':(935,50,1110,552),'f-robusta':(1115,25,1310,552)}
Z=[]
for n,(x0,y0,x1,y1) in B.items():
    c=cv2.resize(im[y0:y1,x0:x1],None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4);h,w=c.shape[:2]
    # fundo: gradiente suave ajustado nas bordas (robusto), depois GrabCut
    L=cv2.cvtColor(c,cv2.COLOR_BGR2LAB).astype(float);yy,xx=np.mgrid[0:h,0:w];b=np.zeros((h,w),bool);b[:14]=1;b[:,:10]=1;b[:,-10:]=1
    X=np.stack([np.ones_like(xx),xx/w,yy/h,(yy/h)**2,(yy/h)**3,(xx/w)**2],-1).reshape(-1,6).astype(float);bb=b.reshape(-1);D=0
    for k in range(3):
        ok=bb.copy()
        for _ in range(5):co=np.linalg.lstsq(X[ok],L[...,k].reshape(-1)[ok],rcond=None)[0];r=np.abs(X@co-L[...,k].reshape(-1));ok=bb&(r<2.2*np.median(r[bb])+1)
        D=D+((X@co).reshape(h,w)-L[...,k])**2*(1 if k else .6)
    D=np.sqrt(D);m=np.full((h,w),cv2.GC_PR_BGD,np.uint8);m[D>11]=cv2.GC_PR_FGD;m[cv2.erode((D>20).astype(np.uint8),np.ones((5,5)))>0]=cv2.GC_FGD;m[D<4]=cv2.GC_PR_BGD;m[b&(D<14)]=cv2.GC_BGD
    cv2.grabCut(c,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    a=((m==1)|(m==3)).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3)));k,lb,st,_=cv2.connectedComponentsWithStats(a);a=(lb==1+st[1:,4].argmax()).astype(np.uint8)
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.1);cv2.imwrite(f'r-{n}.png',np.dstack([c,(a*255).astype(np.uint8)]));Z.append((c*a[...,None]+255*(1-a[...,None])).astype(np.uint8))
H=max(z.shape[0] for z in Z);cv2.imwrite('r.png',np.hstack([cv2.copyMakeBorder(z,0,H-z.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,)*3) for z in Z]))
