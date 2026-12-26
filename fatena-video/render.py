"""python render.py still 12.3 45 ...   |   python render.py chunk START END out.mp4 (رقم الاطار)"""
import sys, subprocess
import os, importlib
from engine import *
_m=importlib.import_module(os.environ.get('FATENA_TL','timeline')); TL,NF,frame=_m.TL,_m.NF,_m.frame
if sys.argv[1]=='still':
    for a in sys.argv[3:]: cv2.imwrite(f'{sys.argv[2]}/s{float(a):07.2f}.jpg',cv2.resize(frame(TL,int(float(a)*FPS)),(960,540),interpolation=cv2.INTER_AREA))
else:
    a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','20','-maxrate','14M','-bufsize','20M','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60',out],stdin=subprocess.PIPE)
    for n in range(a,min(b,NF)): p.stdin.write(frame(TL,n).tobytes())
    p.stdin.close(); sys.exit(p.wait())
