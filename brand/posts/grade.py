"""Grade the photos: backgrounds pulled into the brand greens, the subject kept natural. Usage: python3 grade.py <dir with pN.jpg and cN.png>"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter, median_filter
src=Path(sys.argv[1]); out=Path(__file__).parent/'photos'
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
deep,beige=rgb('#2E2B1C'),rgb('#F4E9DA')
hair={}                                 # rows above the hair where a building edge was picked up
lens={9:((590,410),[(68,230),(85,190),(130,165),(200,185),(300,230),(300,440),(190,440),(150,410),(115,370),(85,310)]),
      1:((550,415),[(90,250),(95,200),(130,180),(190,180),(250,220),(250,400),(190,400),(150,385),(110,345)])}
for i in range(1,10):
    a=np.asarray(Image.open(src/f'p{i}.jpg').convert('RGB'),float); L=(a@[.299,.587,.114])[...,None]/255
    duo=deep+(beige-deep)*np.clip(L*1.04,0,1)**1.05
    bg=duo*.74+(L*255+(a-L*255)*.7)*.26
    Image.fromarray(bg.clip(0,255).astype(np.uint8)).save(out/f'bg{i}.jpg',quality=95)
    m=np.asarray(Image.open(src/f'c{i}.png').convert('RGBA'),float)[...,3]/255
    m=np.clip((m-.35)/.5,0,1)
    if i in hair: m[:hair[i][0]+8]=0
    if i in lens:                        # far lens of the glasses was taken for background: put it back (10x crop)
        (x0,y0),pts=lens[i]; k=Image.new('L',(600,600),0); ImageDraw.Draw(k).polygon(pts,fill=255)
        k=np.asarray(k.filter(ImageFilter.GaussianBlur(4)).resize((60,60),Image.BOX),float)/255
        m[y0:y0+60,x0:x0+60]=np.maximum(m[y0:y0+60,x0:x0+60],k)
    if i==3:                             # a tower stands right behind the hair: follow the hairline by hand (5x crop at 725,385)
        pts=[(0,380),(143,380),(143,290),(160,225),(195,175),(245,128),(300,97),(380,82),(445,87),(495,108),(530,143),(556,175),(585,205),(598,250),(602,380),(750,380),(750,750),(0,750)]
        hl=Image.new('L',(750,750),0); ImageDraw.Draw(hl).polygon(pts,fill=255)
        hl=np.asarray(hl.filter(ImageFilter.GaussianBlur(3)).resize((150,150),Image.LANCZOS),float)/255
        m[:385]=0; m[385:460,725:875]=np.minimum(np.maximum(m[385:460,725:875],(hl[:75]>.5)*(np.mgrid[:75,:150][0]<22)*hl[:75]),hl[:75])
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
    if i==4:                             # second cut-out without the car, traced by hand (3x crop at 600,480)
        q=Image.new('L',(1086*3,1448*3),255); d=ImageDraw.Draw(q); at=lambda P,dy=0:[(1800+x,1440+dy+y) for x,y in P]
        edge=at([(170,0),(170,200),(182,240),(167,290),(150,350),(132,470),(117,580),(104,640),(112,700),(124,780),(142,860),(167,960),(187,1000),(202,1030),(212,1100),(227,1200),(241,1275)])+at([(262,75),(292,225),(327,375),(337,450),(321,490),(335,560),(335,680),(342,830),(342,1000)],1275)
        d.polygon([(0,1440)]+edge+[(0,edge[-1][1])],fill=0)
        d.polygon(at([(281,578),(291,640),(296,700),(284,745),(264,832),(260,790),(257,700),(264,640)]),fill=0)
        d.polygon(at([(537,48),(528,375),(521,540),(513,690),(497,830),(720,830),(678,640),(661,540),(618,375)],1275),fill=0)
        q=np.asarray(q.filter(ImageFilter.GaussianBlur(2.2)).resize((1086,1448),Image.BOX),float)/255
        Image.fromarray(np.dstack([fg.clip(0,255),np.minimum(m,q)*255]).astype(np.uint8)).save(out/'fg4p.png')
