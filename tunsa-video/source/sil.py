import numpy as np, cv2
SUN=np.array([0.52,1.0,-0.21])
X0,X1,Z0,Z1=-1.05,1.15,0.0,3.0   # wall window in metres
def proj(P):
    P=np.asarray(P,float); t=-P[...,1]; return np.stack([P[...,0]+SUN[0]*t,P[...,2]+SUN[2]*t],-1)
def raster(P2,tris,ppm=1000,ss=8,box=(X0,X1,Z0,Z1)):
    """union of projected triangles -> AA coverage float32 (row0 = top)"""
    x0,x1,z0,z1=box; w,h=int(round((x1-x0)*ppm)),int(round((z1-z0)*ppm)); im=np.zeros((h*2,w*2),np.uint8)
    q=np.empty_like(P2); q[:,0]=(P2[:,0]-x0)*ppm*2-.5; q[:,1]=(z1-P2[:,1])*ppm*2-.5
    qi=np.round(q*16).astype(np.int32); 
    for t in tris: cv2.fillConvexPoly(im,qi[t],255,cv2.LINE_8,4)
    return cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
