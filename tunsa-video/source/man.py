import bpy,math,sys,numpy as np
from scene import *
from mathutils import Matrix as M, Quaternion as Q
SEAT=.462*1.0; HX=CH[0]+.02; HY=CH[1]
class Man:
    def __init__(s):
        s.sc=reset(); s.root,ms,new=load('92a3eff136824eb2ab6882dbf2215151','man'); s.arm=[o for o in new if o.type=='ARMATURE'][0]
        s.arm.animation_data_clear()
        for o in new: o.animation_data_clear()
        s.pb={b.name.split(':')[-1].rsplit('_',1)[0]:b for b in s.arm.pose.bones}
        for b in s.arm.pose.bones: b.matrix_basis=M(); b.rotation_mode='QUATERNION'
        s.ms=[m for m in ms if m.find_armature() is not None]
        for o in s.ms:
            md=o.modifiers.new('ss','SUBSURF'); md.levels=2; md.render_levels=2
        bpy.context.view_layer.update()
        # orient: up=+z, facing=+x
        up=(s.h('Head')-s.h('Hips')).normalized(); fw=(s.h('LeftToeBase')-s.h('LeftFoot')); fw=(fw-up*fw.dot(up)).normalized(); lf=up.cross(fw)
        F=M((fw,lf,up)).to_4x4()   # rows -> maps fw->x, left->y, up->z
        s.root.matrix_world=F@s.root.matrix_world; bpy.context.view_layer.update()
        a,b=bbox(s.ms); k=1.74/(b.z-a.z); s.root.matrix_world=M.Scale(k,4)@s.root.matrix_world; bpy.context.view_layer.update()
        a,b=bbox(s.ms); s.root.matrix_world=M.Translation((-(s.h('Hips').x),-(s.h('Hips').y),-a.z))@s.root.matrix_world; bpy.context.view_layer.update()
        s.rest={n:b.matrix_basis.copy() for n,b in s.pb.items()}
    def h(s,n): return s.arm.matrix_world@s.pb[n].head
    def rot(s,n,q):
        """rotate bone n (and children) about its head by world quaternion q"""
        b=s.pb[n]; W=s.arm.matrix_world; m=W@b.matrix; p=m.translation.copy()
        m2=M.Translation(p)@q.to_matrix().to_4x4()@M.Translation(-p)@m; b.matrix=W.inverted()@m2; bpy.context.view_layer.update()
    def aim(s,n,c,d,w=1):
        v=(s.h(c)-s.h(n)).normalized(); q=v.rotation_difference(V(d).normalized())
        s.rot(n,Q().slerp(q,w))
    def ik(s,a,b,c,tgt,pole):
        """two-bone IK a-b-c -> tgt, elbow towards pole"""
        A=s.h(a); l1=(s.h(b)-A).length; l2=(s.h(c)-s.h(b)).length; d=V(tgt)-A; L=min(d.length,(l1+l2)*.999); u=d.normalized()
        x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-x*x,0)); p=V(pole); p=(p-u*p.dot(u)).normalized(); e=A+u*x+p*h
        s.aim(a,b,e-A); s.aim(b,c,A+u*L-s.h(b))
    def pose(s,P):
        for n,b in s.pb.items(): b.matrix_basis=s.rest[n].copy()
        bpy.context.view_layer.update()
        X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1)); ry=lambda a:Q(Y,math.radians(a)); rz=lambda a:Q(Z,math.radians(a)); rx=lambda a:Q(X,math.radians(a))
        # seat
        s.root.location+=V((HX,HY,SEAT+.085))-s.h('Hips'); bpy.context.view_layer.update()
        s.rot('Hips',ry(-4))
        s.rot('Spine',ry(P['lean']*.45)); s.rot('Spine1',ry(P['lean']*.35+P['breath']*.7)); s.rot('Spine2',ry(P['lean']*.2-P['breath']))
        s.rot('Neck',ry(P['neck'])); s.rot('Head',ry(P['head'])@rz(P['turn']) if False else rz(P['turn'])@ry(P['head']))
        for S,sy,fx in(('Left',1,.43),('Right',-1,.40)):
            s.aim(S+'UpLeg',S+'Leg',(1,.16*sy,-.03)); ank=V((s.h(S+'Leg').x+(-.02 if S=='Left' else .05),s.h(S+'Leg').y,.10)); s.aim(S+'Leg',S+'Foot',ank-s.h(S+'Leg')); s.aim(S+'Foot',S+'ToeBase',(1,.12*sy,-.42))
        # left hand rests on the thigh
        s.ik('LeftArm','LeftForeArm','LeftHand',s.h('LeftUpLeg').lerp(s.h('LeftLeg'),.62)+V((0,-.01,.095)),(-1,.5,-.3)); s.aim('LeftHand','LeftHandMiddle1',(1,-.15,-.35))
        # right hand carries the glass
        s.ik('RightArm','RightForeArm','RightHand',P['hand'],(-.35,-.55,-1)); s.aim('RightHand','RightHandMiddle1',P['hdir']); s.rot('RightHand',Q((s.h('RightHandMiddle1')-s.h('RightHand')).normalized(),math.radians(P.get('roll',0))))
        for f in('Index','Middle','Ring','Pinky'):
            c=P['curl']*(1 if f!='Pinky' else .8)
            for k,g in((1,.75),(2,1.),(3,.7)):
                b=s.pb.get(f'RightHand{f}{k}')
                if b is None: continue
                b.matrix_basis=b.matrix_basis@Q(V((1,0,0)),math.radians(c*g)).to_matrix().to_4x4()
        bpy.context.view_layer.update()
    def verts(s):
        dg=bpy.context.evaluated_depsgraph_get(); VV=[];T=[];o0=0
        for o in s.ms:
            ev=o.evaluated_get(dg); me=ev.to_mesh(); n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); mw=np.array(ev.matrix_world); VV.append(c@mw[:3,:3].T+mw[:3,3])
            me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); T.append(t.reshape(-1,3)+o0); o0+=n; ev.to_mesh_clear()
        return np.concatenate(VV),np.concatenate(T)
    def gripc(s): return (s.h('RightHandThumb4')+s.h('RightHandIndex4')*.6+s.h('RightHandMiddle4')*.4)/2 if 'RightHandMiddle4' in s.pb else (s.h('RightHandThumb4')+s.h('RightHandIndex4'))/2
    def lips(s):
        v,_=s.verts(); c=s.h('Head'); q=v[(abs(v[:,1]-HY)<.03)&(v[:,2]>c.z-.03)&(v[:,2]<c.z+.17)]
        zs=np.linspace(c.z-.03,c.z+.17,60); xs=[q[abs(q[:,2]-z)<.006][:,0].max() if (abs(q[:,2]-z)<.006).any() else 0 for z in zs]; return zs,np.array(xs)
    def solve(s,P,n=3):
        """pose so that the finger tips meet P['grip'] (3d)"""
        P=dict(P); h=V(P['grip'])-V((.12,0,0))
        for _ in range(n):
            P['hand']=h; s.pose(P); h=h+(V(P['grip'])-s.gripc())
        return P
BASE=dict(lean=9,breath=0,neck=6,head=4,turn=0,hdir=(1,.25,.10),curl=34)
if __name__=='__main__':
    import cv2; from sil import *
    m=Man(); m.pose(dict(BASE,hand=(0,-.7,.9))); zs,xs=m.lips(); print(np.round(np.c_[zs,xs][::4],3).tolist()); ims=[]
    A=(.135,-.66,.70+.075)
    for P in(dict(BASE,grip=A),dict(BASE,grip=(.02,-.68,.92),hdir=(1,.25,.3)),dict(BASE,grip=(-.20,-.68,1.13),hdir=(.55,.35,.75),head=-10,neck=0,lean=6),dict(BASE,grip=A,hdir=(1,.2,-.1),lean=12,head=12)):
        m.solve(P); vv,tt=m.verts(); g=m.gripc(); im=1-raster(proj(vv),tt,500); q=proj(np.array(g)); im=(im*255).astype(np.uint8).copy(); cv2.circle(im,(int((q[0]-X0)*500),int((Z1-q[1])*500)),5,120,-1); ims.append(im[600:1300,150:900])
    cv2.imwrite('man.png',np.hstack(ims))
