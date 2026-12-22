"""python3 shots.py <name>: stills on black, transparent PNG. python3 shots.py film <k> <of>: frames for the light sweep."""
import sys
from metal import *
n=sys.argv[1];O='../png';os.makedirs(O,exist_ok=True)
if n=='film':
    os.makedirs(f'{TMP}/f',exist_ok=True);N_=100;e=lambda t:t*t*(3-2*t)
    for i in range(int(sys.argv[2]),N_,int(sys.argv[3])):
        t=i/25;w=e(min(t/1.5,1))*3.4-1.7;rv=lambda X,Y:np.clip((w-(X-.35*Y))/.12,0,1);ph=.55*math.sin(2*math.pi*(t-1.2)/2.8) if t>1.2 else 0.
        save(render('hand',1080,1080,.80,ph,rv),f'{TMP}/f/{i:03d}.png')
elif n=='icon':
    save(big('icon',1080,1080,fill=.66),f'{O}/profile-1080.png')
else:
    save(big(n,1600,1000),f'{TMP}/{n}.jpg',quality=93);save(big(n,1600,1000),f'{O}/{n}-black.png') if n in('hand','ingot','pillar') else None
    save(big(n,1600,1000,fill=.9,clear=True),f'{O}/{n}-transparent.png')
