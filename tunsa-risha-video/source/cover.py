import film7 as f,cv2,numpy as np
f.W3['j']=(99,)*6; F=f.Film(); a=F.voice(31.12); a=np.roll(a,150,0); a[:150]=a[150:151]*0
for w,k,x,y,g in (('تُنسى',330,540,475,.95),('كأنّك لم تكن',165,540,690,.86)):
    m=f.txt(w,'mirza',k,x=x,y=y); m=f.bl(m,.6); a=a*(1-m[...,None])+(m*g)[...,None]*f.A3(1.,.99,.96)
cv2.imwrite('cover.jpg',(F.finish(a,0)*255+.5).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,95]); cv2.imwrite('st/c.png',cv2.resize(cv2.imread('cover.jpg'),(540,960),interpolation=3))
