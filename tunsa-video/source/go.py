import sys,subprocess; from rend import *
cv2.setNumThreads(1); a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; R=Final()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','5','-pix_fmt','yuv444p','-threads','1',o],stdin=subprocess.PIPE)
for k in range(a,b): f=frame(R,k/30,k); p.stdin.write((f*255+.5).astype(np.uint8).tobytes()); (k-a)%20 or print(k,flush=True)
p.stdin.close(); p.wait(); print('OK',a,b,flush=True)
