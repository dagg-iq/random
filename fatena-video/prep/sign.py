# ترميم لافتة الجامعة في خلفيات 4 و6 من الصورة 5 (نفس اللافتة كاملة)
import cv2,numpy as np
src=cv2.imread('work/c5.png',0).astype(np.float32); f=lambda x,y:((x-40)*1.288,(y-40)*1.288)
A=np.float32([f(1323,185),f(1641,185),f(1641,224),f(1323,224)]); B=np.float32([f(796,312),f(1184,312),f(1184,354),f(796,354)])
M=cv2.getPerspectiveTransform(A,B)
for i in(4,6):
    b=cv2.imread(f'work/b{i}.png' if not __import__('os').path.exists(f'work/b{i}_o.png') else f'work/b{i}_o.png'); cv2.imwrite(f'work/b{i}_o.png',b); h,w=b.shape[:2]
    p=cv2.warpPerspective(src,M,(w,h),flags=cv2.INTER_CUBIC); p=p+1.6*(p-cv2.GaussianBlur(p,(0,0),5))
    g=b[:,:,0].astype(np.float32); m=cv2.imread(f'work/m{i}.png',0); k=cv2.dilate((m>12).astype(np.uint8),np.ones((45,45),np.uint8)); r=np.zeros_like(k); x0,y0=map(int,f(796,300)); x1,y1=map(int,f(1186,357)); r[y0:y1,x0:x1]=1
    ref=(r==1)&(k==0); lo,hi=np.percentile(g[ref],[5,95]); pl,ph=np.percentile(p[r==1],[5,95]); p=(p-pl)/(ph-pl)*(hi-lo)+lo
    a=cv2.GaussianBlur((r&k).astype(np.float32),(0,0),3); o=(g*(1-a)+p*a).clip(0,255).astype(np.uint8); cv2.imwrite(f'work/b{i}.png',cv2.merge([o]*3)); cv2.imwrite(f'work/sg{i}.jpg',o[230:480,850:1600])
