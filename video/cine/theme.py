"""الهوية الموحّدة: خط ثمانية وحده، مادة واحدة للحروف، وتلوين واحد يمرّ عليه كل إطار."""
from core import *
import sys,core,kit
from PIL import Image,ImageDraw,ImageFont
TF=os.path.join(HERE,'..','assets','fonts','thmanyah')
FN={'a':'thmanyahserifdisplay-Bold','m':'thmanyahseriftext-Medium','n':'thmanyahserifdisplay-Bold','k':'thmanyahserifdisplay-Black'}
@functools.lru_cache(64)
def font(k,s):
    if k=='h': f=ImageFont.truetype(os.path.join(TF,'..','NotoNastaliqUrdu.ttf'),int(s),layout_engine=ImageFont.Layout.RAQM);f.set_variation_by_axes([680]);return f      # نستعليق الافتتاحية وحدها
    return ImageFont.truetype(f'{TF}/{FN[k]}.otf',int(s),layout_engine=ImageFont.Layout.RAQM)
# ---- الكلمات: ثلاث درجات من مادة واحدة. عاج = كلام، ذهب = حياة، أحمر = موت
IV,GO,RE=0,1,2
TXT=dict(tufulatuna=('طفولتنا',GO),murahaqa=('المراهقة',IV),shababuna=('شبابنا',GO),kuhula=('الكهولة',IV),kuhulatuna=('كهولتنا',GO),shaykhukha=('الشيخوخة',IV),matat=('ماتت',RE),mat=('مات',RE),sanamut=('سنموت',RE),almawt=('الموت',RE),bikul=('بكل ما',IV),yamlik=('يملك',GO),yatamannah=('يتمناه',IV),fi=('في',RE),quburihim=('قبورهم',RE),anta=('أنت',IV),tastati=('تستطيع',IV),filah=('فعله',GO),ashtari=('يشتري',IV),hayat=('الحياة',GO),alan=('الآن',GO),ziyada=('زيادة',IV))
VTX=dict(v1='فيا صاحِبَيْ رَحلي',v2='دنا الموتُ فانزِلا',v3='برابيةٍ إنّي مُقيمٌ لَياليا',v4='أَقيما عليَّ اليومَ',v5='أو بعضَ ليلةٍ',v6='ولا تُعجِلاني',v7='قد تَبيَّنَ شانِيا',title='يوم واحد',hook='يومٌ واحد',malik='مالك بن الريب')
FACE=((f32([1.,.955,.86]),f32([.88,.80,.67])),(f32([1.,.80,.47]),f32([.86,.58,.27])),(f32([.90,.17,.115]),f32([.50,.055,.045])))
def _raw(s,k,px=1700):
    f=font(k,400);b=f.getbbox(s,**KW);z=min(560,400*px/(b[2]-b[0]));f=font(k,z);b=f.getbbox(s,**KW);p=70;im=Image.new('L',(b[2]-b[0]+2*p,b[3]-b[1]+2*p),0);ImageDraw.Draw(im).text((p-b[0],p-b[1]),s,font=f,fill=255,**KW);return np.asarray(im,f32)/255,z
@functools.lru_cache(40)
def body(s,k,c):                                          # وجه + ميل ضوء على الحافة + سماكة رفيعة داكنة
    m,z=_raw(s,k);h,w=m.shape;hi,lo=FACE[c];y=np.linspace(0,1,h,dtype=f32)[:,None];g=y*y*(3-2*y);face=hi*(1-g[...,None])+lo*g[...,None];face=np.broadcast_to(face,(h,w,3)).copy()
    d=cv2.GaussianBlur(m,(0,0),z*.012);dy=cv2.Sobel(d,cv2.CV_32F,0,1,ksize=3);dx=cv2.Sobel(d,cv2.CV_32F,1,0,ksize=3);e=(dy*.9+dx*.35)*z*.012*1.1;face=face*(1+.40*cl(e)[...,None]*.8-.24*cl(-e)[...,None])+(cl(e)**2*.16)[...,None]*hi
    n=fractal(h,w,90,5,5)[...,None];face=face*(.93+.12*n)
    ex=int(max(2,z*.013));T=m.copy()
    for j in range(1,ex+1): T=np.maximum(T,np.roll(m,(j,-j//3),(0,1)))
    side=lo*.13;a=side*(T-m)[...,None]*1.+face*m[...,None];return a.astype(f32),T,m
@functools.lru_cache(96)
def _lit(s,k,c,i):                                        # شريط ضوء مائل يعبر الوجه
    a,T,m=body(s,k,c);h,w=m.shape;Y,X=np.mgrid[0:h,0:w].astype(f32);u=X/w+.30*Y/h;b=np.exp(-((u-(-.15+1.6*i/8))/.13)**2);o=a*(1+(.05+.42*b)[...,None]*m[...,None]);ys=np.where(m.max(1)>.3)[0];xs=np.where(m.max(0)>.3)[0]
    return np.dstack([cl(o),T]).astype(f32),(xs[0],ys[0],xs[-1]+1,ys[-1]+1)
def lit(n,l):
    s,c=TXT[n];x=(1-min(max(l,0),1))*8;i=min(int(x),7);q=x-i;a,b=_lit(s,'k',c,i);return (a if q<.02 else a*f32(1-q)+_lit(s,'k',c,i+1)[0]*f32(q)),b
_plate=kit.plate
def plate(p):
    if p[:2]!='v/': return _plate(p)
    n=p[2:];return _lit(VTX[n],'h' if n=='hook' else 'k' if n=='title' else 'n',GO,4)
# ---- اللقطات: نصف التفاصيل المرفوعة ونصف حبيبات الفيلم الأصلية، حتى لا تبدو الوجوه مرسومة
@functools.lru_cache(16)
def fr(n,i):
    a=kit.up(n)[i];p=f'{kit.P}/cache/{n}_g.npy'
    if not os.path.exists(p): return a
    o=_org(n)[i];o=cv2.resize(o.astype(f32),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC);b=cv2.bilateralFilter(a,0,18,6).astype(f32);return cl((.30*b+.70*o)/255)*255
@functools.lru_cache(8)
def _org(n): return np.load(f'{kit.P}/cache/{n}_g.npy',mmap_mode='r')
def slowf(n,x):
    m=kit.up(n);x=min(max(x,0),len(m)-1);i=int(x);k=x-i
    if k<.03 or i+1>=len(m): return fr(n,i).astype(f32)/255
    u,v=kit.flow(n,i);X,Y=kit.grid(*m.shape[1:]);w=lambda g,f,q:cv2.remap(g,X-f[...,0]*q,Y-f[...,1]*q,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(f32);return (w(fr(n,i),u,f32(k))*f32(1-k)+w(fr(n,i+1),v,f32(1-k))*f32(k))/255
# ---- التلوين الموحّد
_x=np.linspace(0,1,1024)
def _l(*p): return np.stack([np.interp(_x,[q[0] for q in p],[q[1][c] for q in p]) for c in range(3)],1).astype(f32)
INK=(.020,.019,.021)                                       # سواد واحد للفيلم كله
LIFE=_l((0,INK),(.18,(.150,.108,.080)),(.45,(.500,.375,.262)),(.75,(.860,.725,.545)),(1,(1.,.965,.885)))
DEATH=_l((0,INK),(.18,(.108,.114,.120)),(.45,(.375,.392,.400)),(.75,(.730,.735,.715)),(1,(1.,.965,.885)))
def look(a,k=.62):                                         # كل لون ينجذب إلى أحد خطّين: حياة دافئة أو موت رمادي. الأحمر وحده يبقى
    a=np.maximum(a,0);a=a/(1+.18*np.maximum(a.max(2,keepdims=True)-.8,0));L=cl(a@f32([.32,.56,.12]));mx=a.max(2)+1e-4;w=ss_((a[...,0]-a[...,2])/mx,-.22,.30)[...,None];red=(ss_((a[...,0]-a[...,1])/mx,.62,.80)*ss_(mx,.10,.30))[...,None]
    i=(L*1023).astype(np.int32);t=DEATH[i]*(1-w)+LIFE[i]*w;s=L[...,None]+(a-L[...,None])*(.55+.30*w);o=t*k+s*(1-k);o=o*(1-red)+a*red
    return o*(1-f32(INK))+f32(INK)*.8
def ss_(x,a,b): u=cl((x-a)/(b-a));return u*u*(3-2*u)
def install():
    for m in [core,kit]+[sys.modules[n] for n in list(sys.modules) if n in('ages','ages2','ages3','eye2','eye3','desert','desert2','now','now2','now3','intro2','eye','intro')]:
        for n,f in(('font',font),('lit',lit),('plate',plate),('slowf',slowf)):
            if hasattr(m,n): setattr(m,n,f)
    core.word.cache_clear();fi=core.finish
    if not hasattr(core,'_fin'):
        core._fin=fi;core.finish=lambda a,i,**k:core._fin(look(a),i,**{**k,'grain':k.get('grain',.034) and .038,'ab':min(k.get('ab',0),7),'bloom':.30})
