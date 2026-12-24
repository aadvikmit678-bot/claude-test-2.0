"""takes the documentary's regular print-dot screen out of a frame: the grid is a handful of sharp peaks in the spectrum; only those are closed"""
import cv2,numpy as np
def peaks(l):
    h,w=l.shape; n=512; A=np.zeros((n,n)); win=np.outer(np.hanning(n),np.hanning(n)); k=0
    for y in range(0,h-n+1,128):
        for x in range(0,w-n+1,128):
            t=l[y:y+n,x:x+n]
            if t.std()<18: continue
            A+=np.log1p(np.abs(np.fft.fft2((t-t.mean())*win))); k+=1
    A/=max(k,1); f=np.fft.fftfreq(n); fy,fx=np.meshgrid(f,f,indexing='ij'); r=np.hypot(fx,fy); B=A-cv2.blur(np.fft.fftshift(A).astype(np.float32),(25,25))[np.ix_((np.arange(n)+n//2)%n,(np.arange(n)+n//2)%n)]
    c=[]; B2=np.where((r>.06),B,0)
    for _ in range(60):
        i=np.unravel_index(np.argmax(B2),B2.shape); v=B2[i]
        if v<1.1: break
        c.append((fy[i],fx[i],round(float(v),2))); B2[np.hypot(fx-fx[i],fy-fy[i])<.012]=0
    return c
def descreen(x,c,rad=.010):
    h,w=x.shape[:2]; p=64; y=cv2.copyMakeBorder(x,p,p,p,p,cv2.BORDER_REFLECT_101).astype(np.float32); H,W=y.shape[:2]; fy=np.fft.fftfreq(H)[:,None]; fx=np.fft.rfftfreq(W)[None]; g=np.ones((H,W//2+1),np.float32)
    for a,b,v in c:
        for s in (1,-1): g*=1-np.exp(-((fy-s*a)**2+(fx-s*b)**2)/(2*(rad/1.6)**2))
    return np.clip(np.dstack([np.fft.irfft2(np.fft.rfft2(y[...,i])*g,(H,W)) for i in range(3)])[p:p+h,p:p+w],0,255)
