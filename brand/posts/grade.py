"""Grade the photos: backgrounds pulled into the brand greens, the subject kept natural. Usage: python3 grade.py <dir with pN.jpg and cN.png>"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, median_filter
src=Path(sys.argv[1]); out=Path(__file__).parent/'photos'
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
deep,beige=rgb('#2E2B1C'),rgb('#F4E9DA')
hair={3:(395,404)}          # rows above the hair where a building edge was picked up
for i in range(1,10):
    a=np.asarray(Image.open(src/f'p{i}.jpg').convert('RGB'),float); L=(a@[.299,.587,.114])[...,None]/255
    duo=deep+(beige-deep)*np.clip(L*1.04,0,1)**1.05
    bg=duo*.74+(L*255+(a-L*255)*.7)*.26
    Image.fromarray(bg.clip(0,255).astype(np.uint8)).save(out/f'bg{i}.jpg',quality=95)
    m=np.asarray(Image.open(src/f'c{i}.png').convert('RGBA'),float)[...,3]/255
    m=np.clip((m-.35)/.5,0,1)
    if i in hair: m[:hair[i][0]+8]=0
    if i==5:                             # pale wall picked up just above the hair
        m[:520][median_filter((L[:520,:,0]>.40).astype(np.uint8),5)>0]=0; m[:484]=0
        m=np.minimum(m,gaussian_filter(m,1.0)*1.15).clip(0,1)
    if i==5:                             # keep the table out of the cut-out so it stays inside its own tower
        yy,xx=np.mgrid[:m.shape[0],:m.shape[1]]
        m[(xx<474)|(((xx-355)/322)**2+((yy-910)/84)**2<1)|((yy>905)&(xx<560))]=0
    if i!=4:                             # sky blue spilling into the hair and shoulder edges
        band=(m>0)&(distance_transform_edt(m>.5)<18)&(a[...,2]>a[...,0])&(median_filter(L[...,0],7)<.5)
        if i==7:
            yy,xx=np.mgrid[:m.shape[0],:m.shape[1]]; band&=~((xx<625)&(yy>262)&(yy<390)); band&=yy<520
        if i in (5,6,8): band[560 if i!=6 else 610:]=False
        k=gaussian_filter(band.astype(float),1.2)[...,None]
        a=a*(1-k)+(np.minimum(a,a[...,:1])@[.4,.45,.15])[...,None]*np.array([1.0,.93,.85])*.85*k; L=(a@[.299,.587,.114])[...,None]/255
    g=L*255; fg=(g+(a-g)*.9)*np.array([1.01,1.0,.97])
    Image.fromarray(np.dstack([fg.clip(0,255),m*255]).astype(np.uint8)).save(out/f'fg{i}.png')
