"""القصة: ابيض واسود -> انفجار اللون مع اللازمة -> لون انتقائي -> ذروة ذهبية -> عودة للابيض والاسود."""
from scenes import *
X=lambda kind,n,**k:dict(kind=kind,n=n,**k)
P=lambda p,fr,mv,n,**k:dict(kind='shot',p=p,fr=fr,mv=mv,n=n,**k)
SEC=[]
def sec(b0,b1,shots,**d):
    b=b0
    for s in shots:
        if b>=b1: break
        s=dict(d,**s); s['n']=min(s['n'],b1-b); s['b']=b; b+=s['n']; SEC.append(s)
    assert b==b1,(b0,b1,b)
# 1) افتتاحية
SEC.append(dict(kind='opening',b=0,n=8,p=3))
# 2) مقدمة موسيقية + العنوان
sec(8,32,[P(4,'low','push',6,tr='ink',txt=('الفاتنة',300,960,275),rays=.55,fog=.45,dim=.62,p_=0),P(9,'left','truckL',4,tr='diss',fog=.3),P(1,'wide','truckR',5,tr='diss',rays=.5,fog=.25),
 P(8,'med','orbL',5,tr='ink',blur=5,rays=.4),P(2,'close','push',4,tr='diss',dark=.5,out=1)],dust=.7,k=0)
# 3) المقطع الاول
sec(32,84,[P(9,'med','orbR',6,tr='sil',rack=1,ftxt=('الفاتنة',230,480,600)),P(3,'R3','orbL',6,tr='ink',fog=.35,rays=.5,rp=(.2,-.1),ftxt=('صباح الخير',150,1400,600)),P(7,'close','push',6,tr='diss',dark=.35,out=1),
 P(4,'face','still',4,tr='diss',blur=6,rays=.4),P(5,'full','truckL',6,tr='ink',fog=.3),P(8,'L3','orbR',6,tr='diss',rays=.45,ftxt=('ذيك العيون',165,480,560)),
 P(1,'med','truckR',6,tr='ink',dark=.6,fog=.5,rays=.6),X('dbl',6,p=1,q=9,tr='diss',x=1080,y=560,s=3.4),P(6,'med','pull',6,tr='diss',out=1,blur=4)],dust=.7,k=0)
# 4) دخول الايقاع
sec(84,130,[P(8,'close','vertigo',4,tr='flash',txt=('الفاتنة',560,960,360),dim=.55),P(9,'med','truckL',2,tr='whip',k='split'),P(2,'full','fast',2,tr='zoom'),
 X('tri',4,ps=(2,8,5),fr='med',mv='push',tr='whipR',k='alt'),P(3,'med','orbR',4,tr='zoom',echo=1,dim=.6),P(7,'hands','push',2,tr='glitch',k='beat'),P(7,'face','still',2,tr='cut',k='beat'),
 P(4,'med','orbL',4,tr='spin',out=1,rays=.5,dim=.7),X('slices',4,p=5,fr='med',mv='push',tr='cut'),P(6,'close','push',2,tr='whip'),P(6,'face','vertigo',2,tr='cut',k=1),
 P(1,'full','truckL',4,tr='whip',echo=1,fog=.2),X('mirror',2,p=8,fr='Q',mv='push',tr='glitch'),P(9,'face','push',2,tr='zoom',k='sel'),
 X('multi',4,seq=[(8,'close'),(5,'med'),(2,'face'),(7,'hands'),(4,'close'),(3,'face'),(9,'close'),(6,'face')],tr='glitch'),P(8,'face','vertigo',2,tr='zoom')],k=0,en=.65,dust=.4)
# 5) اللازمة الاولى: اللون ينفجر
sec(130,202,[P(6,'low','vertigo',6,tr='flash',k='in',txt=('الفاتنة',500,960,270),kd=.1,ks=1.5,rays=.4),P(8,'L3','orbL',4,tr='whip',ftxt=('كل الوجود',200,470,560)),P(9,'close','orbR',4,tr='zoom',blur=4),
 P(5,'full','fast',4,tr='whipR',rays=.5),P(2,'R3','orbL',4,tr='zoom',ftxt=('ملامح فرحتي',165,1440,560)),P(6,'face','push',2,tr='cut'),P(3,'med','truckL',4,tr='spin',echo='gold',dim=.75),
 X('tri',4,ps=(9,6,3,8),fr='med',mv='pull',tr='whip',k='alt',st=.5),P(7,'med','orbR',4,tr='zoom',out=9),
 P(1,'wide','truckR',4,tr='ink',k='in',ks=1.0,rays=.5),X('lineup',8,tr='flash',txt=('الفاتنة',520,960,230)),P(9,'L3','vertigo',4,tr='zoom',ftxt=('دنيتي',260,470,540)),P(8,'face','orbL',2,tr='whip'),P(9,'hands','push',2,tr='cut',k=0),
 X('slices',4,p=6,fr='med',mv='push',tr='cut'),P(2,'close','orbR',4,tr='zoom',echo='gold',dim=.8),P(5,'med','fast',4,tr='whip',k='out',kd=.6),
 X('multi',4,seq=[(6,'face'),(3,'close'),(9,'face'),(8,'close'),(2,'face'),(7,'close'),(4,'face'),(5,'close')],tr='glitch')],k=1,en=.8,dust=.8,leak=.3)
# 6) الفاصل الموسيقي: كولاج وبوب
sec(202,256,[X('wall',8,tr='flash',mode='tunnel'),X('cutout',2,p=8,pal='gold',tr='zoom',x=1200,s=1.05,txt=('الفاتنة',430,560,560)),X('cutout',2,p=5,pal='red',tr='cut',x=720,y=250,s=1.05,k=1,txt=('الفاتنة',430,1360,560)),X('cutout',2,p=2,pal='cream',tr='cut',x=1240,s=1.1,txt=('الفاتنة',430,600,560)),X('cutout',2,p=3,pal='teal',tr='cut',x=700,s=1.1,k=1,txt=('الفاتنة',430,1340,560)),
 X('strip',6,tr='whip'),P(3,'close','vertigo',2,tr='zoom',k=1),X('mirror',2,p=9,fr='Q',mv='push',tr='glitch',k='beat'),X('tri',4,ps=(1,4,7,2,9),fr='med',mv='push',tr='whip',k='alt',st=.5),
 X('dbl',4,p=8,q=4,tr='flash',light=0,x=960,y=430,s=2.5,k=1),X('lineup',6,tr='zoom',k=0),X('multi',4,seq=[(1,'med'),(5,'full'),(6,'med'),(2,'med'),(8,'med'),(9,'med'),(3,'med'),(4,'med')],tr='glitch'),
 X('cutout',2,p=7,pal='ink',tr='cut',x=960,s=1.15,k=1),X('cutout',2,p=9,pal='gold',tr='cut',x=960,s=1.15),X('wall',6,mode='flat',tr='spin',hero=6)],k=0,en=1,dust=.3)
# 7) المقطع الثاني: هو بالالوان والعالم ابيض واسود
sec(256,306,[P(7,'L3','orbL',6,tr='ink',ftxt=('يا مسا هالليل',150,470,560),fog=.35,rays=.5),P(8,'close','push',5,tr='diss',dark=.3,rays=.5),P(3,'R3','orbR',5,tr='ink',ftxt=('يا عطر',240,1430,560),fog=.25),
 P(6,'med','orbL',5,tr='sil',out=1,blur=4),P(9,'right','truckR',5,tr='diss',k='rsel',fog=.2),X('dbl',6,p=3,q=8,tr='ink',x=1130,y=470,s=2.7,k=1,ftxt=('الحنين',260,430,540)),
 P(2,'med','vertigo',6,tr='diss',rays=.5,fog=.3),P(1,'full','truckL',6,tr='ink',fog=.3,rays=.4),P(4,'close','push',6,tr='diss',k='in',kd=1.5,ks=2.2)],k='sel',dust=.8,en=.15)
sec(306,352,[P(5,'R3','orbL',4,tr='flash',ftxt=('يا غرام',230,1420,540)),P(8,'med','truckL',4,tr='whip',echo=1,dim=.65),P(9,'face','orbR',2,tr='zoom'),P(9,'left','truckR',2,tr='cut',k=1),X('tri',4,ps=(7,3,6),fr='close',mv='push',tr='whipR',k='alt'),
 P(2,'close','orbL',4,tr='zoom',out=9,dim=.6),P(6,'wide','push',4,tr='ink',k='in',ks=1),X('slices',4,p=3,fr='med',mv='push',tr='cut'),P(7,'close','vertigo',4,tr='spin'),P(1,'med','truckL',4,tr='whip',echo='gold',dim=.6),P(4,'med','orbR',4,tr='zoom',k='split'),
 X('multi',4,seq=[(9,'close'),(6,'close'),(5,'close'),(8,'face'),(3,'med'),(2,'med'),(7,'face'),(6,'face')],tr='glitch'),P(6,'face','vertigo',2,tr='zoom',k=1)],k='sel',en=.75,dust=.6)
# 8) اللازمة الاخيرة: الذروة الذهبية
sec(352,416,[P(8,'med','vertigo',4,tr='flash',txt=('الفاتنة',640,960,280),rays=.7,out=9),P(6,'med','orbL',4,tr='whip',echo='gold',rays=.5),P(2,'med','fast',2,tr='zoom'),P(3,'close','orbR',2,tr='cut'),
 X('lineup',6,tr='flash',txt=('كل الوجود',430,960,215)),P(5,'full','orbL',4,tr='whipR',rays=.8,rp=(.25,-.1)),X('wall',6,mode='tunnel',tr='zoom'),P(9,'R3','orbR',4,tr='whip',ftxt=('فرحتي',300,1440,560)),
 X('tri',4,ps=(6,8,2,3,9),fr='med',mv='push',tr='blinds',k=1,st=.4),P(4,'close','vertigo',2,tr='zoom'),P(7,'close','push',2,tr='cut'),P(1,'wide','truckL',4,tr='circle',rays=.8,fog=.2),X('slices',4,p=8,fr='close',mv='push',tr='cut'),
 X('cutout',2,p=6,pal='gold',tr='flash',x=960,s=1.35,y=420,k=1),X('cutout',2,p=8,pal='red',tr='cut',x=960,s=1.2,y=330),
 X('multi',4,seq=[(5,'med',1),(3,'face',1),(8,'face',1),(2,'close',1),(9,'face',1),(4,'face',1),(7,'close',1),(6,'face',1)],tr='glitch'),
 X('dbl',4,p=2,q=6,light=0,tr='flash',x=960,y=440,s=2.4,k=1),P(6,'close','push',4,tr='zoom',rays=.8,out=9,k='out',kd=1.2,ks=1.3)],k=1,en=1,dust=1.5,leak=.4)
# 9) الخاتمة
sec(416,428,[P(3,'med','orbL',6,tr='diss',fog=.4,rays=.5),P(9,'wide','pull',6,tr='ink',fog=.35,blur=3)],k=0,dust=1)
SEC.append(dict(kind='endcard',b=428,n=24,p=1,tr='diss'))
TL=[]
for s in SEC:
    s['b0']=s['b']; s['t0']=0. if s['b']==0 else float(BEATS[s['b']])-.02; TL.append(s)
for a,b in zip(TL,TL[1:]): a['dur']=b['t0']-a['t0']
TL[-1]['dur']=END-TL[-1]['t0']; NF=int(END*FPS)
