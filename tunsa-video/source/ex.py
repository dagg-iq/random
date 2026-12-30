import OpenEXR,numpy as np
def rd(p):
    with OpenEXR.File(p) as f:
        c=f.channels(); k=list(c); 
        if len(k)==1: return np.asarray(c[k[0]].pixels,np.float32)[...,:3]
        return np.stack([np.asarray(c[x].pixels,np.float32) for x in 'RGB'],-1)
