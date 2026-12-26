"""قص الاطار الابيض: src/p1..p9.jpg -> work/c1..c9.png"""
import cv2
for i in range(1,10):
    im=cv2.imread(f'src/p{i}.jpg'); a=round(40*im.shape[1]/2000); cv2.imwrite(f'work/c{i}.png',im[a:im.shape[0]-a,a:im.shape[1]-a])
