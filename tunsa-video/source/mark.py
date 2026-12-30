import sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
def mark(font='jost',wt=400,px=25,track=.40,al=.38,y=1618,W=1080,H=1920,S=4,txt='dagg_iq'):
    ft=ImageFont.truetype(f'../fontsw/{font}.ttf',px*S); ft.set_variation_by_axes([wt]); tr=track*px*S
    ws=[ft.getlength(c)*(1 if c!='_' else .9) for c in txt]; tot=sum(ws)+tr*(len(txt)-1); m=Image.new('L',(W*S,160*S)); d=ImageDraw.Draw(m); x=(W*S-tot)/2
    for c,w in zip(txt,ws): d.text((x,80*S),c,font=ft,fill=255,anchor='ls'); x+=w+tr
    a=cv2.resize(np.asarray(m,'f4')/255,(W,160),interpolation=cv2.INTER_AREA); A=np.zeros((H,W),'f4'); A[y-80:y+80]=a
    sh=np.clip(cv2.GaussianBlur(A,(0,0),5)*1.6,0,1)*.30; a=A*al; o=a+sh*(1-a); rgb=np.where(o>1e-4,a*245/np.maximum(o,1e-4),0)   # pale letters over a breath of shadow, so it holds on fog as well
    return np.dstack([rgb,rgb,rgb,o*255]).clip(0,255).astype('u1')
if __name__=='__main__':
    cv2.imwrite('mark.png',mark())
