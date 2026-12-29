import math,numpy as np
def ss(a,b,x): x=min(max((x-a)/(b-a),0),1); return x*x*(3-2*x)
def sunpos(t):
    """time passes over the graves: two days sweep by between 19.45 and 21.35, then a frozen dusk"""
    u=ss(19.35,21.45,t); ph=.62+2.0*u     # day phase; 0..1 sunrise->sunset is first half
    p=ph%1.0; day=math.sin(p*2*math.pi) ; dv=max(day,0)**.6
    el=.12+.62*max(day,0); az=-1.9+ (p*2)*3.0
    rest=.42*(1-ss(19.3,19.6,t))+.42*ss(21.2,21.6,t)
    if rest>0: dv=max(dv,rest)*1.0; 
    k=max(1-ss(19.3,19.6,t),ss(21.2,21.6,t)); el=el*(1-k)+.20*k; az=az*(1-k)+(-1.15)*k
    return dv,el,az
def ember(t):
    b=.34+.10*math.sin(t*2.3); a=b*ss(19.0,19.6,t)*.75+.55*ss(22.2,23.2,t)*(1+.12*math.sin(t*7)); a*=1-.93*ss(23.55,24.25,t)   # the grave holds its breath
    return a+4.2*ss(24.50,24.66,t)
