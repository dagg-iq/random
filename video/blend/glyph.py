"""نص عربي مشكّل (HarfBuzz) ← منحنيات Blender موحّدة بلا تداخل."""
import uharfbuzz as hb,pathops,os
F={'a':('Alexandria.ttf',{'wght':800}),'k':('Alexandria.ttf',{'wght':900}),'n':('NotoNastaliqUrdu.ttf',{'wght':650}),'t':('thmanyah/thmanyahserifdisplay-Black.otf',{})}
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','fonts')
def path(txt,k='a'):
    fn,v=F[k];face=hb.Face(hb.Blob.from_file_path(os.path.join(D,fn)));f=hb.Font(face);v and f.set_variations(v);b=hb.Buffer();b.add_str(txt);b.guess_segment_properties();hb.shape(f,b);u=face.upem;x=0;P=pathops.Path();pen=P.getPen()
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        ox,oy=(x+p.x_offset)/u,p.y_offset/u;q=lambda X,Y:(X/u+ox,Y/u+oy);fs=hb.DrawFuncs()
        fs.set_move_to_func(lambda X,Y,c:pen.moveTo(q(X,Y)));fs.set_line_to_func(lambda X,Y,c:pen.lineTo(q(X,Y)));fs.set_quadratic_to_func(lambda a,b_,X,Y,c:pen.qCurveTo(q(a,b_),q(X,Y)));fs.set_cubic_to_func(lambda a,b_,c1,d,X,Y,c:pen.curveTo(q(a,b_),q(c1,d),q(X,Y)));fs.set_close_path_func(lambda c:pen.closePath());f.draw_glyph(i.codepoint,fs,None);x+=p.x_advance
    P.simplify(fix_winding=True);return P
def contours(P):                                         # كل كفاف: نقاط بمقابض مكعبة
    out=[];cur=None;L=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    for vb,pts in P:
        op=vb.name
        if op=='MOVE': cur=[[pts[0],None,None]]
        elif op=='LINE': a=cur[-1][0];cur[-1][2]=L(a,pts[0],1/3);cur.append([pts[0],L(a,pts[0],2/3),None])
        elif op=='CUBIC': cur[-1][2]=pts[0];cur.append([pts[2],pts[1],None])
        elif op=='QUAD': c,e=pts;a=cur[-1][0];cur[-1][2]=L(a,c,2/3);cur.append([e,L(e,c,2/3),None])
        elif op=='CLOSE':
            a,b=cur[-1][0],cur[0][0]
            if abs(a[0]-b[0])+abs(a[1]-b[1])<1e-5 and len(cur)>1: cur[0][1]=cur[-1][1];cur.pop()
            else: cur[-1][2]=L(a,b,1/3);cur[0][1]=L(a,b,2/3)
            out.append(cur)
    return [c for c in out if len(c)>1]
