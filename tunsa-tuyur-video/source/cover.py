import film9 as f,cv2,numpy as np
F=f.Film(); F.c['flock']=f.Flock(F.palm,(('تُنسى',420,545,455),('كأنّك لم تكن',170,350,655))); t=32.13; a=F.voice(t)
cv2.imwrite('cover9.jpg',(F.finish(a,0)*255+.5).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,95]); cv2.imwrite('st/c.png',cv2.resize(cv2.imread('cover9.jpg'),(810,1440),interpolation=3))
