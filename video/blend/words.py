"""لوحات الكلمات المجسّمة: كل كلمة 8 وضعيات ضوء. python words.py <خرج> [اسم...]"""
from bl import *
import time
W=[('tufulatuna','طفولتنا','G'),('murahaqa','المراهقة','G'),('shababuna','شبابنا','G'),('kuhula','الكهولة','G'),('kuhulatuna','كهولتنا','G'),('shaykhukha','الشيخوخة','G'),('matat','ماتت','R'),('mat','مات','R'),('sanamut','سنموت','R'),('almawt','الموت','R'),
 ('bikul','بكل ما','G'),('yamlik','يملك','G'),('yatamannah','يتمناه','B'),('fi','في','R'),('quburihim','قبورهم','R'),('anta','أنت','B'),('tastati','تستطيع','B'),('filah','فعله','G'),('ashtari','يشتري','G'),('hayat','الحياة','G'),('alan','الآن','G')]
def go(out,names=None,n=8,spp=24):
    for nm,tx,c in W:
        if names and nm not in names: continue
        t0=time.time();RS=int(os.environ.get('RES','1600'));s=reset(RS,900,spp,True);m={'G':GOLD,'R':RED,'B':BONE}[c]();o=text(tx,m,'k' if c!='B' else 'a',depth=.10,bevel=.011);w,h=o['w'],o['h'];r=max(w*1.10,h*1.16*16/9);s.render.resolution_y=int(RS*max(.30,(h*1.22+.06)/r));studio(1.0 if c=='G' else .35)
        d=r*2.2;cam((0,-d,-.75*h),(0,0,-.03*h),36*2.2*.98);q=h*h
        area((0,-.42*h,1.05*h),(0,.05,.10*h),w*1.05,(40 if c=='G' else 46 if c=='R' else 20)*w*h,(1,.90,.76),.12*h)      # من فوق وقريب: ينزل ظل على الوجه
        area((w*.62,.9*h,.4*h),(0,0,0),h*.8,40*w*h,(1,.55,.25) if c!='R' else (1,.25,.15));area((-w*.62,.9*h,-.2*h),(0,0,0),h*.8,24*w*h,(.35,.5,1.))
        k=area((0,-h,0),(0,0,0),h*.16,(9 if c=='G' else 5 if c=='R' else 3)*w*h,(1,.95,.86),h*2.2)
        for i in range(n): x=(i/(n-1)*2-1)*w*.80;k.location=(x,-h*1.1,h*.5);aim(k,(x*.72,0,0));shoot(f'{out}/{nm}_{i}.png')
        print(nm,tx,round(time.time()-t0,1),flush=True)
if __name__=='__main__': os.makedirs(sys.argv[1],exist_ok=True);go(sys.argv[1],sys.argv[2:] if len(sys.argv)>2 else None,int(os.environ.get('N','8')))
