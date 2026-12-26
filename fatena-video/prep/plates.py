import sys; sys.path.insert(0,'prep'); from prep import *
(depth if sys.argv[1]=='d' else color)('b',range(1,10),2)
