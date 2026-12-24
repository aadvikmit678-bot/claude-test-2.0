"""a person cut out of a still: the segmentation model for the shape, the picture itself for the edge"""
import cv2,numpy as np,onnxruntime as ort,os
O=ort.SessionOptions(); O.intra_op_num_threads=2; N=None
def seg(x):
    global N
    if N is None: N=ort.InferenceSession(os.path.expanduser('~/.cache/hyperframes/background-removal/models/u2net_human_seg.onnx'),O,providers=['CPUExecutionProvider'])
    y=cv2.resize(x,(320,320),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32); y/=max(y.max(),1); y=(y-[.485,.456,.406])/[.229,.224,.225]; o=N.run(None,{N.get_inputs()[0].name:y.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; o=(o-o.min())/(o.max()-o.min()); return cv2.resize(o,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
def guided(I,p,r,e):
    b=lambda a:cv2.boxFilter(a,-1,(r,r)); mI,mp=b(I),b(p); c=b(I*p)-mI*mp; v=b(I*I)-mI*mI; a=c/(v+e); d=mp-a*mI; return b(a)*I+b(d)
def cutout(x,band=26,shrink=1.2):
    """x: 8 bit BGR. returns the coverage 0-1"""
    m=seg(x); h,w=m.shape; k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1)); f=(m>.5).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(f); 
    if n>1: f=(l==1+int(np.argmax(st[1:,4]))).astype(np.uint8)
    ff=cv2.copyMakeBorder(f,0,band*2,0,0,cv2.BORDER_REPLICATE); sure=cv2.erode(ff,k(band))[:h]; far=cv2.dilate(ff,k(band))[:h]
    s=2; g=np.where(far>0,np.where(sure>0,cv2.GC_FGD,np.where(f>0,cv2.GC_PR_FGD,cv2.GC_PR_BGD)),cv2.GC_BGD).astype(np.uint8); X=cv2.resize(x,(w//s,h//s),interpolation=cv2.INTER_AREA); G=cv2.resize(g,(w//s,h//s),interpolation=cv2.INTER_NEAREST); cv2.grabCut(X,G,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    q=((G==1)|(G==3)).astype(np.uint8); q=cv2.morphologyEx(cv2.morphologyEx(q,cv2.MORPH_OPEN,k(2)),cv2.MORPH_CLOSE,k(3)); n,l,st,_=cv2.connectedComponentsWithStats(q); q=(l==1+int(np.argmax(st[1:,4]))).astype(np.uint8); inv=1-q; n,l,st,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n):
        if st[i,4]<900: q[l==i]=1
    q=cv2.resize(q.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1); q=cv2.GaussianBlur(q,(0,0),2.2); I=cv2.cvtColor(x,6).astype(np.float32)/255; a=guided(I,q,13,2e-3); a=cv2.GaussianBlur(a,(0,0),.8); return np.clip((a-.5)*2.4+.5-(shrink-1)*.9,0,1)
