"""النسخة القصيرة (~1:35): كل مشهد فكرة. النص كامل ومقروء دائماً: فوق الرأس، او كلمة على كل جانب، او حلقة تدور حوله."""
from pro import *
X=lambda kind,n,**k:dict(kind=kind,n=n,**k); Hh=lambda p,fr,mv,n,**k:dict(kind='hero',p=p,fr=fr,mv=mv,n=n,**k)
SEC=[]
def sec(b0,b1,shots,**d):
    b=b0
    for s in shots: s=dict(d,**s); s['b']=b; b+=s['n']; SEC.append(s)
    assert b==b1,(b0,b1,b)
two=lambda r,l,wr,wl,y=330,m='slam',d=0,x=430:((r,W-x+15,y,wr,d,m),(l,x-15,y,wl,d+1,m))      # كلمة يميناً ثم كلمة يساراً
# 1) من العدم الى الذهب
sec(0,11,[X('assemble',5,p=9,fr='close'),Hh(4,'low','push',6,tr='flash',w=(('الفاتنة',960,288,680,0,'slam',dict(size=400,ext=70)),),rays=.8,fog=.35,dim=.55)],k=0,en=.5,dust=.9)
# 2) البيت مع الايقاع: ابيض واسود ولمحات لون
sec(11,58,[Hh(8,'med','orbL+',5,tr='zoom',ring='الفاتنة',dark=.35,rays=.6),Hh(3,'med','orbR+',4,tr='whip',w=two('صباح','الخير',560,560),dim=.6),Hh(5,'full','dive',2,tr='zoom',rays=.4),
 X('tri2',4,ps=(2,8,5,6,9),tr='whipR'),Hh(7,'close','vert+',2,tr='glitch',k='sel'),Hh(8,'close','orbL',4,tr='spin',k='sel',w=(('العيون',420,420,640,0,'spin'),),dim=.55),
 Hh(9,'wide','rise+',4,tr='lens',scan=.55,dim=.62,fog=.2),Hh(2,'med','orbR+',2,tr='zoom',echo=1,dim=.5),X('line2',4,tr='flash',w=(('الدنيا',960,270,600,0,'slam'),)),
 Hh(6,'med','vert+',4,tr='zoom',rows=('الفاتنة','red'),k=1),X('slices',2,p=4,fr='med',mv='push',tr='cut'),Hh(1,'full','truckL',4,tr='ink',rays=.7,fog=.4,dim=.6,out=1.8),
 X('multi',3,seq=[(9,'close'),(5,'med'),(2,'close'),(7,'med'),(3,'close'),(8,'close')],tr='glitch'),Hh(6,'close','push',3,tr='zoom',dark=.75,w=(('فزّ',1500,400,480,0,'slam'),('قلبي',415,400,560,1,'slam')))],k=0,en=.8,dust=.6)
# 3) اللازمة: اللون يفيض في عمق المكان
sec(58,130,[Hh(6,'low','push',6,tr='flash',k='flood',kd=.15,ks=1.7,w=(('من خلقها الله',960,240,1240,1,'slam',dict(size=300)),),rays=.35),
 Hh(8,'med','orbL+',4,tr='whip',w=two('كل','الوجود',400,620),dim=.7),Hh(2,'med','orbR+',4,tr='depth',w=two('ملامح','فرحتي',560,560),dim=.75),Hh(9,'close','dive',2,tr='zoom'),Hh(3,'close','orbL',2,tr='cut'),
 X('wall',4,mode='tunnel',tr='zoom'),Hh(8,'med','vert+',3,tr='whip',rows=('الفاتنة','gold')),Hh(9,'med','orbL+',5,tr='letter',ring='دنيتي',dim=.55,rays=.5),
 X('cutout',2,p=5,pal='red',tr='flash',x=720,y=250,s=1.05,txt=('الفاتنة',430,1360,560)),X('cutout',2,p=3,pal='teal',tr='cut',x=1230,s=1.1,txt=('الفاتنة',430,560,560)),
 Hh(4,'low','push',4,tr='zoom',echo=1,w=(('الفاتنة',960,250,860,0,'spin',dict(size=400,ext=70)),),dim=.6,rays=.6),X('line2',4,tr='flash',k=1,w=(('كل الوجود',960,225,1080,0,'rise'),)),Hh(6,'close','dive',2,tr='zoom'),
 Hh(1,'wide','truckR',4,tr='depth',scan=.6,rays=.6),X('mirror',2,p=8,fr='Q',mv='push',tr='glitch'),X('tri2',4,ps=(6,2,8,3,9),tr='whip',wf=(('ملامح فرحتي',960,800,1300,2,'slam'),)),
 Hh(2,'close','orbR',4,tr='zoom',out=9,dim=.65),Hh(7,'med','orbL+',4,tr='lens',ring='الفاتنة',dim=.6,rays=.6),X('strip',3,tr='whipR'),
 X('multi',4,seq=[(5,'med',1),(3,'close',0),(8,'close',1),(2,'close',0),(9,'close',1),(4,'close',0),(7,'close',1),(6,'close',1)],tr='glitch'),
 Hh(6,'low','push',3,tr='flash',out=9,rays=.8,w=(('الفاتنة',960,250,900,0,'slam',dict(size=400,ext=80)),),dim=.75)],k=1,en=1,dust=1,leak=.3)
# 4) يعود غباراً
sec(130,143,[Hh(9,'med','push',6,tr='diss',gone=.9,k=1,dim=.6,rays=.5,rp_=0,en=0),X('end2',7,p=1,tr='diss')],k=0,dust=1)
BARS[:]=[(0,120),(BEATS[11]-.4,64),(BEATS[58]-.35,0),(BEATS[130],120)]
TL=[]
for s in SEC: s['b0']=s['b']; s['t0']=0. if s['b']==0 else float(BEATS[s['b']])-.02; TL.append(s)
for a,b in zip(TL,TL[1:]): a['dur']=b['t0']-a['t0']
TL[-1]['dur']=END-TL[-1]['t0']; NF=int(END*FPS)
if __name__=='__main__': json.dump([s['b'] for s in TL if s.get('tr') in('whip','whipR','zoom','spin','lens','letter','depth')],open(f'{WORK}/whoosh.json','w')); print(len(TL),'مشهد',END,'ث',NF,'اطار')
