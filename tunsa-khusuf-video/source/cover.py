from film import *
F=Film(); t=1.95
for x in F.TX:
    if x['w']=='A' and x['txt']=='تُنسى': x['times']=[.33]; x['sy']=.17; x['wf']=.50; x['sx']=.0
    elif x['w']=='A': x['times']=[.4,.4,.4]; x['sy']=-.52
cv2.imwrite('cover.png',F.frame(t,40)); c=cv2.imread('cover.png'); cv2.imwrite('st/cv.png',np.hstack([cv2.resize(c,(540,960)),cv2.copyMakeBorder(cv2.resize(c[240:1680],(540,720)),0,240,0,0,cv2.BORDER_CONSTANT)]))
