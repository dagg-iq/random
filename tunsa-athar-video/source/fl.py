import cv2,numpy as np,onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False
S=ort.InferenceSession('../v2/mdl/lama.onnx',so); N=[i.name for i in S.get_inputs()]
I=lambda n:cv2.imread(f'pl/{n}.png')
def lama(im,m,box):
    x0,y0,x1,y1=box; c=im[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]; a=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA); b=(cv2.resize(mm.astype('f4'),(512,512))>.05).astype('f4')
    r=S.run(None,{N[0]:(a[...,::-1]/255.).transpose(2,0,1)[None].astype('f4'),N[1]:b[None,None]})[0][0].transpose(1,2,0); r=r*(255 if r.max()<=2 else 1); r=cv2.resize(r[...,::-1].astype('f4'),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC)
    s=np.maximum(cv2.GaussianBlur(mm.astype('f4'),(0,0),4.),mm)[...,None]; o=im.astype('f4').copy(); o[y0:y1,x0:x1]=c*(1-s)+r*s; return o
def tex(o,m,src,sig=6.):
    """give the filled part the real grain of a clean piece of the same picture (src=x,y,w,h), mirrored tiles"""
    x,y,w,h=src; p=o[y:y+h,x:x+w]; hp=p-cv2.GaussianBlur(p,(0,0),sig); t=np.concatenate([hp,hp[:,::-1]],1); t=np.concatenate([t,t[::-1]],0); H,W=o.shape[:2]; t=np.tile(t,(H//t.shape[0]+1,W//t.shape[1]+1,1))[:H,:W]; s=cv2.GaussianBlur(m.astype('f4'),(0,0),4)[...,None]; b=cv2.GaussianBlur(o,(0,0),1.2); return o*(1-s)+(b+t)*s
sv=lambda n,o:cv2.imwrite(f'pl/{n}_b.png',np.clip(o,0,255).astype('u1'))
dl=lambda m,k:cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
import sys
W=sys.argv[1:]
if 'room' in W:
    a=I('room'); m=dl((cv2.imread('pl/room_m.png',-1)/65535.>.12).astype('u1'),23); cv2.fillPoly(m,[np.int32([(690,1900),(1100,1850),(1370,1950),(1330,2010),(1130,2000),(900,1960)])],1); o=lama(a,m,(380,1050,1500,2170)); sv('room',o)
if 'church' in W:
    a=I('church'); m=np.zeros(a.shape[:2],'u1'); m[1728:1860,742:806]=1; sv('church',lama(a,m,(600,1620,950,1970)))
if 'road' in W:
    a=I('road'); m=np.zeros(a.shape[:2],'u1'); m[1070:1158,946:992]=1; sv('road',lama(a,m,(830,980,1100,1250)))
if 'feather' in W:
    a=I('feather'); m=dl((cv2.imread('pl/feather_m.png',-1)/65535.>.06).astype('u1'),41); cv2.fillPoly(m,[np.int32([(930,700),(1120,720),(1120,1240),(1190,1500),(1210,1900),(1120,1930),(980,1850),(860,1960),(800,1960),(640,1800),(600,1560),(640,1200)])],1); o=lama(a,m,(180,380,1580,2300)); sv('feather',tex(o,m,(1130,120,500,520),9)); cv2.imwrite('pl/feather_k.png',m*255)
if 'snow' in W:
    a=I('snow'); m=np.zeros(a.shape[:2],'u1'); cv2.fillPoly(m,[np.int32([(0,860),(180,870),(350,950),(290,1130),(340,1240),(560,1290),(780,1255),(1110,1270),(1110,1350),(1190,1470),(1250,1690),(1100,1880),(1100,2060),(960,2170),(860,2340),(740,2432),(380,2432),(430,2230),(600,2160),(640,1980),(880,1890),(900,1740),(980,1640),(1000,1480),(960,1440),(700,1440),(330,1420),(0,1470)])],1)
    o=lama(a,m,(0,800,1632,2432)); o=lama(np.clip(o,0,255).astype('u1'),cv2.erode(m,np.ones((15,15),'u1')),(0,800,1632,2432)); sv('snow',tex(o,m,(1180,1700,440,440),7)); cv2.imwrite('pl/snow_k.png',m*255)
