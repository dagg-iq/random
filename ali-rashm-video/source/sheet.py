import sys;from PIL import Image
fs=sys.argv[3].split(','); n=int(sys.argv[2]); w=int(sys.argv[4]) if len(sys.argv)>4 else 400; h=w*16//9; W=Image.new('RGB',(n*(w+4),((len(fs)+n-1)//n)*(h+4)))
for i,f in enumerate(fs): W.paste(Image.open(f'{sys.argv[1]}/{int(f):04d}.png').resize((w,h),3),(i%n*(w+4),i//n*(h+4)))
W.save('../r/a.png')
