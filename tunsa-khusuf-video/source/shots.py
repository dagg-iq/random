from film5 import *
# word times (new cut of his own voice)
def rt(t):
    """time runs back while he says: as if you had never been"""
    if not 13.0<=t<16.25: return t
    return min(12.999,rt_(t))
def rt_(t):
    return K(t,(13.0,13.0),(13.12,12.7),(13.42,10.9),(13.50,10.46)) if t<13.50 else K(t,(13.50,10.44),(13.66,9.7),(13.90,8.62),(14.35,7.2),(14.80,6.15),(15.12,5.42),(15.28,5.24),(16.3,5.24))
def shot(t):
    for a in 'JHGFEDCBA':
        if t>=CUT[a]: return a
def world(t):
    s=shot(t)
    if s=='F': s=shot(rt(t)); s='C' if s in 'BC' else s
    return s
def gl(q):
    """slow motion after the blow"""
    q=max(q,0.); return .55*(1-math.exp(-q*3.2))+.20*q
# ---------------------------------------------------------------- cameras : (eye, look-at, fov, focus, aperture, roll)
def cam(t):
    w=world(t); T=t; t=rt(t); sh=.012*math.sin(t*.9)+.008*math.sin(t*1.7+1)
    if w=='A':
        k=float(eo(t,-.10,1.35,4)); d=1.75+5.3*k+.42*max(t-.9,0); dv=float(s3(t,2.12,2.85))**1.4
        fo=58-15*float(s3(t,.55,2.45)); d=d if t<.55 else d*math.tan(math.radians(29))/math.tan(math.radians(fo/2)); e=V3(-d+2.6*dv,-.30*(1-k)+.10*t+sh-.55*float(s3(t,.5,2.6)),2.02-.92*k+.06*t-2.6*dv); q=V3(0,-.30*(1-k),1.46+.42*k-3.4*dv); return e,q,math.radians((50+8*k) if t<.55 else fo-(8*(1-k))),d-.15,.045-.035*float(s3(t,.2,.9)),.05*(1-k)-.25*dv
    if w=='B':
        b=bird(t)[0]; a=t-2.8; d=K(a,(0,3.9),(.5,2.5),(1.2,2.7),(2.1,2.3),(2.45,1.5)); e=b+V3(-d*.93,.35-.5*a*.4,K(a,(0,-.6),(.55,.35),(1.6,1.0),(2.45,1.2))); q=b+V3(.6,.05,K(a,(0,.55),(.6,.50),(2.45,.30))); return e,q,math.radians(K(a,(0,62),(.6,54),(2.45,62))),d,.019,K(a,(0,-.30),(.55,-.05),(1.6,.22),(2.45,.55))
    if w=='C':
        q=t-IMP; k=float(s5(q,-.05,2.05)); k2=float(eo(q,0,.8,3)); pu=float(s3(q,1.5,3.7)); e=V3(3.7-.7*k2-10.6*k+1.5*pu,.10-1.05*float(s3(q,.9,2.0))+2.0*pu,-2.2-10.35*k+.02*q); look=V3(8.6,.0,-2.2-7.6*float(s5(q,.10,2.0)))
        if T>=13: look=look+V3(0,0,.0)
        sk=.10*math.exp(-max(q,0)*5)*math.sin(q*60)*(1 if q>0 else 0); return e+V3(0,sk,sk*.7),look,math.radians(K(q,(0,58),(2.0,64),(3.4,60))),K(q,(0,4.6),(.8,4.0),(1.9,9.2),(3.4,9.6)),K(q,(0,.02),(1.,.045),(2.,.04)),.03*math.sin(q)
    if w=='D':
        q=t-8.62; e0,l0,f0,_,_,_=cam(8.619) if T<13 else cam(8.6199); k=float(s3(q,0,1.83)); d=e0[0]+(HX-3.3-e0[0])*k; e=V3(d,e0[1]+.35*math.sin(q*1.8),e0[2]+.55*k); return e,l0+(V3(HX+4,.0,-11.6)-l0)*k,f0+(math.radians(46)-f0)*k,K(q,(0,9.),(.35,1.4),(1.8,1.3)),.017,.10*math.sin(q*1.7)
    if w=='E':
        q=t-10.45; k=float(eo(q,0,1.25,4)); z_=float(s3(q,.9,2.6)); fo=44+8*k-15*z_; d=(.30+1.18*k)*math.tan(math.radians((44+8*k)/2))/math.tan(math.radians(fo/2)); e=V3(-d,-.05-.20*k+.09*q,.74-.20*k); return e,V3(0.4*k,-.0-.10*k,.665+.10*k+.02*q),math.radians(fo),d+.05,.007+.004*k,-.10*(1-k)
    if w=='G':
        q=t-CUT['G']; d=4.6-.55*q+.9*float(s3(q,1.9,3.4)); return V3(-d,-.52+.22*q*.6,1.80+.03*q),V3(0,-.36,1.84),math.radians(46),d-.25,.016,.04*math.sin(q*.8)
    if w=='H':
        q=t-CUT['H']; k=float(s5(q,2.75,3.75)); e=V3(-1.75+.86*min(q,2.9)+.35*max(q-2.9,0)-.9*k,.04+.05*math.sin(q),1.75-.13*q-.55*k); ang=math.radians(-57+67.2*k); return e,e+V3(math.cos(ang),.0,math.sin(ang)),math.radians(58+4*k),K(q,(0,2.0),(2.7,1.7),(3.7,9.)),.014,.05*math.sin(q*.7)
    q=t-CUT['J']; b=t-28.86; o=float(eo(b,0,1.5,4)) if b>0 else 0; p=float(s3(b,1.2,6.8)); d=8.6-.55*float(s3(q,0,2.9))+1.7*o-2.3*p; sk=.09*math.exp(-max(b,0)*4)*math.sin(b*50) if b>0 else 0
    return V3(-d,.05*math.sin(q*.8)+.35*p,1.55-.05*q+.15*o+sk),V3(0,0.0+.10*p,2.12+.50*o-.10*p),math.radians(50+5*o-3*p),d-.2,.028,sk*.4
def bird(t):
    """height, spin and life of the falling bird"""
    a=t-2.8; h=max(a-.50,0); z=.4*min(a,.5)*2-1.1*h-1.55*h*h; x=.9*a; return V3(x,.25*math.sin(a*1.4),z),a,h
# ---------------------------------------------------------------- light of each world
def light(t):
    w=world(t); T=t; t=rt(t); U=dict(tm=t,SUN=SUN,uSun=0.,cSun=V3(1,1,1),uAmb=0.,cAmb=V3(1,1,1),uKey=0.,cKey=V3(1,1,1),uFog=0.,cFog=V3(0,0,0),uBack=0.,cBack=V3(1,1,1),winOn=(1.,)*4,colr=.85,fgk=0.); g=dict(ex=1.,sat=1.,warm=0.,bl=1.)
    if w=='A': U.update(Ld=nrm((-.80,.34,.50)),Lc=V3(.80,.92,1.15)*1.0,Rd=nrm((.35,-.35,.87)),Rc=V3(.75,.9,1.25)*1.0,Ac=V3(.020,.034,.062),Fg=V3(.010,.018,.042),fgk=.006,uBack=1.6,cBack=V3(.7,.85,1.2))
    if w=='B': U.update(Ld=nrm((.86,-.30,.22)),Lc=V3(1.6,.66,.26)*1.0,Rd=nrm((-.3,.5,.8)),Rc=V3(.42,.38,.75)*.6,Ac=V3(.085,.055,.085),Fg=V3(.15,.06,.055),fgk=.004,uBack=2.2,cBack=V3(1.3,.75,.45))
    if w in 'CD':
        q=t-IMP; fl=math.exp(-max(q,0)*3.)*(.25 if T>=13 else .5) if q>0 else 0; cl=float(s3(T,14.75,15.5)) if T>=13 else 0; off=float(s3(T,15.62,16.15)) if T>=13 else 0; on=(.25+.75*float(s3(q,.2,1.6)))*(1-.55*cl)*(1-off); r=float(s3(t,9.2,10.3)) if w=='D' else 0
        U.update(uSun=.42*on,cSun=V3(1.1,.98,.9),uAmb=.085*(1-off*.9),cAmb=V3(.42,.58,.95),uKey=.55*on,cKey=V3(1.,.9,.78),uFog=.024,cFog=V3(.018,.022,.040)*(1-off),uBack=(.55+.6*fl)*(1-.35*cl)*(1-off),cBack=V3(1.35,.86,.52)*(1-cl)+V3(.42,.62,1.1)*cl,Ld=nrm((-.55,.55,.62)),Lc=V3(1.05,.92,.78)*(.55+1.05*on)*(1-off),Rd=nrm((.75,-.05,.62)),Rc=V3(1.7,.90,.42)*(.65+1.5*fl)*(1-off)*(1-.5*cl),Ac=V3(.030,.036,.060)*(1-off),Fg=V3(.02,.02,.035),fgk=.012)
        U['Lc']=U['Lc']*(1-r)+V3(1.1,.30,.22)*r; g['q']=q; g['cl']=cl
    if w=='E': U.update(Ld=nrm((.80,.22,.45)),Lc=V3(.70,.86,1.20)*1.15,Rd=nrm((-.45,.55,.55)),Rc=V3(1.,.80,.66)*.80,Ac=V3(.035,.055,.105),Fg=V3(.016,.030,.070),fgk=.055,uBack=1.9,cBack=V3(.75,.9,1.2))
    if w=='G':
        q=t-CUT['G']; o=float(s3(q,0,.55)); U.update(Ld=nrm((-.72,.52,.46)),Lc=V3(.98,.98,1.08)*1.15*o*(1-.55*float(s3(q,1.1,2.4))),Rd=nrm((.4,-.75,.4)),Rc=V3(.25,.55,1.2)*1.5*o,Ac=V3(.010,.016,.030)*o,Fg=V3(.004,.008,.018),fgk=.0,uAmb=.22*o,cAmb=V3(.8,.95,1.3),uBack=2.2*o,cBack=V3(1.,1.,1.1),uFog=0.)
    if w=='H':
        q=t-23.30; ec=float(s3(q,0,1.25)); bk=float(s3(q,1.25,2.35)); red=ec*(1-bk); c=V3(.72,.88,1.18)*(1-ec)+V3(1.0,.13,.035)*.55*red; U.update(Ld=nrm((.86,-.20,.36)),Lc=c*2.3*(1-bk),Rd=nrm((-.5,.5,.5)),Rc=c*.5,Ac=V3(.030,.052,.105)*(1-.85*ec)+V3(.03,.004,.002)*red,Fg=V3(.018,.032,.070)*(1-ec)+V3(.028,.004,.002)*red,fgk=.045,uBack=1.6*(1-ec)+.5*red,cBack=V3(.8,.95,1.25)*(1-ec)+V3(1.4,.25,.10)*ec); g.update(ec=ec,bk=bk,red=red)
    if w=='J':
        b=t-28.86; o=float(s3(b,0,.10)); go=float(s3(b,.02,.6)); fl=math.exp(-max(b,0)*2.2)*o; up=float(s3(t,26.1,28.6)); end=1-float(s3(t,34.45,35.45)); g.update(o=o,go=go,fl=fl,up=up,end=end)
        U.update(Ld=nrm((-.66,.45,.60)),Lc=(V3(.35,.5,.85)*.16*up*(1-o)+V3(1.25,1.0,.76)*.46*o)*end,Rd=nrm((.62,-.05,.78)),Rc=(V3(.6,.8,1.3)*.55*up*(1-o)+V3(1.9,1.0,.40)*(.62+1.2*fl)*o)*end,Ac=(V3(.004,.007,.014)*up*(1-o)+V3(.055,.038,.036)*o)*end,Fg=(V3(.004,.007,.014)*(1-o)+V3(.20,.075,.028)*o)*end,fgk=.010,uAmb=(.16*up*(1-o)+.35*o)*end,cAmb=V3(.75,.9,1.3)*(1-o)+V3(1.2,.9,.6)*o,uBack=(2.0*up*(1-o)+(.9+1.5*fl)*o)*end,cBack=V3(.85,.95,1.2)*(1-go)+V3(1.35,.92,.5)*go)
    return U,g
