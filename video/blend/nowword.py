"""«الآن» (60.36–60.83): ذهب وجهه نافذة على الشارع، والكاميرا تدخل من ساق اللام. python nowword.py <مواد> <خرج> [نسبة] [spp]"""
from bl import *
from clock import street_word,frame_img,io,out
S,O=sys.argv[1:3];sc=float(sys.argv[3]) if len(sys.argv)>3 else 1;os.makedirs(O,exist_ok=True)
s=reset(int(1920*sc),int(1080*sc),int(sys.argv[4]) if len(sys.argv)>4 else 40);studio(.5);w=street_word('الآن',S,(0,0,0),2.5);area((0,-3,4),(0,0,0),4,700,(1,.88,.7),1.);area((4,2,-1),(0,0,0),3,500,(1,.55,.25));area((-4,2,1),(0,0,0),3,300,(.4,.55,1))
tx,tz=.28*w[0]['w'],.22;c=cam((0,-9,0),(0,0,0),30)
for i in range(round(60.36*30),round(60.86*30)):
    t=i/30;frame_img((w[2],),S,i);u=out(t,60.33,60.60);v=min(1,max(0,(t-60.50)/.32));y=-5.2-1.6*(1-u)+4.72*v**2.2;k=io(v,0,.55);c.location=(tx*k,y,tz*k);aim(c,(tx*k,5,tz*k));w[0].rotation_euler=(math.pi/2,0,.35*(1-u));shoot(f'{O}/{i:05d}.png')
