from common import *
def wood(name,rot=0.,dark=1.,tint=(1,.93,.86)):
    m=M(name); co=m.add('TexCoord').outputs['Object']; oi=m.add('ObjectInfo').outputs['Random']
    off=m.add('CombineXYZ',i_0=m.math('MULTIPLY',oi,7.3),i_1=m.math('MULTIPLY',oi,3.7),i_2=0.)
    mp=m.add('Mapping',i_0=co,i_1=off.outputs[0],i_2=(0,0,math.pi/2),i_3=(1.45,2.4,2.2)).outputs[0]
    d=m.img('rough_wood_diff_1k.jpg',mp,proj='BOX'); h=m.img('rough_wood_disp_1k.png',mp,True,proj='BOX'); r=m.img('rough_wood_rough_1k.jpg',mp,True,proj='BOX')
    d=m.mix(1.,d,(tint[0]*dark,tint[1]*dark,tint[2]*dark,1),'MULTIPLY'); vary=m.math('MULTIPLY_ADD',oi,.5,.72)
    d=m.mix(1.,d,m.add('CombineColor',i_0=vary,i_1=vary,i_2=vary).outputs[0],'MULTIPLY')
    b=m.add('Bump',i_Strength=.9,i_Distance=.006,i_Height=h); return m,co,d,r,b
def plank(s,name,x0,x1,y0,y1,z,th,mat,seed=0,nx=26,ny=120):
    """solid plank with worn, wavy, chipped edges"""
    rng=np.random.default_rng(seed); u=np.linspace(0,1,nx); v=np.linspace(0,1,ny)
    def wob(a): 
        q=np.cumsum(rng.standard_normal(ny)); q-=np.linspace(q[0],q[-1],ny); k=np.hanning(7); return a*np.convolve(q,k/k.sum(),'same')/(np.abs(q).max()+1e-6)
    l=x0+wob(.0022); r=x1+wob(.0022); warp=wob(.0015)
    prof=np.minimum(u,1-u)*(x1-x0); ed=np.clip(prof/.006,0,1); ed=np.sqrt(1-(1-ed)**2)
    X=l[:,None]+(r-l)[:,None]*u; Y=np.broadcast_to((y0+(y1-y0)*v)[:,None],X.shape); Zt=z+warp[:,None]-(1-ed)*.005+.0012*np.sin(u*np.pi)
    top=np.stack([X,Y,Zt],-1).reshape(-1,3); bot=np.stack([X,Y,np.full_like(X,z-th)+warp[:,None]+(1-ed)*.004],-1).reshape(-1,3)
    f=grid(ny,nx)[:,::-1]; n=len(top); fs=[f,f[:,::-1]+n]
    I=np.arange(n).reshape(ny,nx)
    for e,fl in ((I[:,0],0),(I[:,-1],1),(I[0],1),(I[-1],0)):
        q=np.stack([e[:-1],e[1:],e[1:]+n,e[:-1]+n],-1); fs.append(q[:,::-1] if fl else q)
    o=mesh(s,name,np.concatenate([top,bot]),np.concatenate(fs),mat); m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=.9; return o
