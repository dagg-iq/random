import OpenEXR,numpy as np
def load(p):
    f=OpenEXR.File(p,separate_channels=True); c={}
    for q in f.parts:
        for k,v in q.channels.items(): c[k]=v.pixels
    rgb=np.stack([[v for k,v in c.items() if '.Combined.' in k and k.endswith(e)][0] for e in ('.R','.G','.B')],-1).astype('f')
    z=[v for k,v in c.items() if '.Depth.' in k]; return rgb,(z[0].astype('f') if z else None)
def view(rgb,ex=1.): 
    x=np.maximum(rgb*ex,0); x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return (np.clip(x,0,1)**(1/2.2)*255).astype('u1')
if __name__=='__main__':
    import sys,glob; from PIL import Image
    fs=sorted(glob.glob(sys.argv[1])); n=int(sys.argv[3]) if len(sys.argv)>3 else 5; ex=float(sys.argv[4]) if len(sys.argv)>4 else 1
    ims=[Image.fromarray(view(load(f)[0],ex)) for f in fs]; w,h=ims[0].size; W=Image.new('RGB',(n*(w+6),((len(ims)+n-1)//n)*(h+6)))
    for i,m in enumerate(ims): W.paste(m,(i%n*(w+6),i//n*(h+6)))
    W.save(sys.argv[2])
