from film4 import *
F=Film(); L=lambda *a,**k: lay(F.T,*a,**k)
F.TX=[L('تُنسى',[0.],7.12,8.5,.16,.395,.32,30,1),L('كأنّك لم تكن',[0.,0.,0.],7.12,8.5,.0,.21,.66,30,1,gap=.26)]
cv2.imwrite('cover.png',F.frame(7.12,40))
