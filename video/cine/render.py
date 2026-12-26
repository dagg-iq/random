"""النسخة السينمائية. python3 render.py <مواد> <خرج> [من إلى] — يحتاج cache/ و hb.npy (من sound.py) و film/"""
import sys,os,subprocess,multiprocessing as mp
import kit,core,ages as A0,intro2 as intro,ages3 as ages,eye3 as eye,desert2 as desert,now3 as now,theme
theme.install()
S,OUT=sys.argv[1:3]
kit.init(S);A0.init(S);intro.init(S);now.init(S)
CUT=[(3.30,intro),(21.35,ages),(29.6,eye),(55.65,desert),(99,now)]
def frame(i):
    t=i/30+1e-4;m=next(m for e,m in CUT if t<e);a,k=m.scene(t);return core.finish(a,i,**k)
def work(q):
    a,b,p=q;pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-threads','1','-pix_fmt','yuv420p',p],stdin=subprocess.PIPE)
    for i in range(a,b): pr.stdin.write((frame(i)*255+.5).astype('uint8').tobytes())
    pr.stdin.close();return pr.wait()
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);a,b=(int(float(x)*30) for x in(sys.argv[3:5] or (0,67)));q=[(i,min(i-i%30+30,b),f'{OUT}/s{i:05d}.mp4') for i in range(a,b,30)]
    with mp.Pool(4) as P: r=P.map(work,q,chunksize=1)
    print('bad',sum(map(bool,r)))
