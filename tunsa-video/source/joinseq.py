import numpy as np,sys
b=int(sys.argv[1]); R=[np.load(f'ms{a}.npz') for a in range(b)]; n=sum(len(r['c']) for r in R); c=np.zeros((n,*R[0]['c'].shape[1:]),np.uint8); g=np.zeros((n,3))
for a,r in enumerate(R): c[a::b]=r['c']; g[a::b]=r['g']
h=np.load('hand2.npz')['h']; np.savez('man_seq.npz',c=c,g=g,o=R[0]['o'],h=h,ho=(0,0)); print(c.shape)
