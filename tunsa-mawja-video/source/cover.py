import film8 as f,cv2,numpy as np
f.J8=(99,)*6; F=f.Film(); a=F.voice(31.10); a=np.roll(a,130,0); a[:130]=a[130:131]*.98
for w,k,x,y,g in (('تُنسى',330,540,455,.95),('كأنّك لم تكن',165,540,670,.88)):
    m=f.txt(w,'mirza',k,x=x,y=y); m=f.bl(m,.6); a=a*(1-m[...,None])+(m*g)[...,None]*f.A3(1.,.99,.96)
cv2.imwrite('cover8.jpg',(F.finish(a,0)*255+.5).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,95]); cv2.imwrite('st/c.png',cv2.resize(cv2.imread('cover8.jpg'),(540,960),interpolation=3))
