"""يقص المقاطع المطلوبة من الأفلام ويحفظها جاهزة. python3 clips.py <مجلد الأفلام> <مجلد الكاش>"""
import cv2,numpy as np,sys,os
SEG=dict(valve=('heart',186.95,2.6),baby=('heart',35.2,2.5),young=('heart',25.6,2),old=('heart',46.3,1.65),
 heartd=('heart',142.95,3.2),street=('life',293,6),walk=('life',308.2,3),smoke=('life',276.0,2.0),legs=('life',206.55,2.2),
 eye=('life',99.2,7),tower=('life',260.1,3.8),girl=('life',264,2.9),babe=('life',267,3.8),flame=('life',780.9,3),pale=('life',847.1,2.8),
 face=('life',148.6,2),think=('clock',399.1,1.3),desk=('clock',400.3,1.1),hand12=('clock',60.0,1.9),cal=('clock',450.3,3.1),photo=('clock',377.7,1.9),
 big=('clock',501.7,1.0),ray=('clock',504.6,1.8),earth=('clock',507.2,2.6),sky=('clock',513.9,1.9),
 macro=('watch',220,4),wheel=('watch',695,5),wheel2=('watch',396.8,2),gears=('watch',610,6),dial=('watch',793,5.5),jewel=('watch',946,5),hub=('watch',984.3,3),
 loupe=('watch',1042.9,1.4),palm=('watch',176,2.1),cash=('watch',158,4))
if __name__=='__main__':
    src,dst=sys.argv[1:3];os.makedirs(dst,exist_ok=True)
    for k,(f,t,d) in SEG.items():
        c=cv2.VideoCapture(f'{src}/{f}.mp4');c.set(0,t*1000);r=[]
        for _ in range(int(d*29.97)):
            ok,im=c.read()
            if not ok: break
            h,w=im.shape[:2];r.append(im[int(h*.035):int(h*.945),int(w*.03):int(w*.97),::-1])
        np.save(f'{dst}/{k}.npy',np.stack(r))
