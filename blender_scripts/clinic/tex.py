import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as G
O='/home/claude/env/tex/';r=np.random.default_rng(3)
def nz(s,n=1024):
    x=G(r.standard_normal((n,n)),s,mode='wrap');return x/x.std()
def sv(n,a,q=88):Image.fromarray(np.clip(a*255,0,255).astype(np.uint8)).convert('RGB').save(O+n+'.jpg',quality=q)
def nm(n,h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
    v=np.dstack([-dx,dy,np.ones_like(h)]);v/=np.linalg.norm(v,axis=2,keepdims=True);sv(n,v*.5+.5,90)
def col(c,m):return np.array(c)[None,None]*m[...,None]
# floor: 1.2m, 2x2 terrazzo tiles
n=2048;c=np.ones((n,n,3))*np.array([.70,.69,.655])
for s,th,cc in((3,1.5,(.47,.46,.44)),(4,1.7,(.86,.85,.82)),(2.2,1.9,(.36,.31,.27)),(5,2.0,(.60,.53,.45))):
    m=np.clip((nz(s,n)-th)*6,0,1)[...,None];c=c*(1-m)+np.array(cc)*m
t=n//2;tone=np.array([[1,.965],[.975,1.01]]);c*=np.kron(tone,np.ones((t,t)))[...,None]
low=nz(130,n);c*=(1+.025*low+.012*nz(25,n))[...,None]
yy,xx=np.mgrid[:n,:n];d=np.minimum(np.minimum(xx%t,t-xx%t),np.minimum(yy%t,t-yy%t)).astype(float)
g=np.clip(1-(d-2.5)/1.5,0,1);edge=np.exp(-d/26)*.10
c*=(1-edge)[...,None];c=c*(1-g[...,None])+np.array([.40,.385,.36])*g[...,None]
sv('floor',c,86);ro=.30+.05*low+.05*np.clip(nz(9,n),0,2)+.5*g+edge
ro=np.clip(ro,.18,.9);Image.fromarray((ro*255).astype(np.uint8)).resize((1024,1024)).convert('RGB').save(O+'floor_r.jpg',quality=85)
nm('floor_n',G(1-g,1.5,mode='wrap')[::2,::2]+.01*low[::2,::2],1.2)
h=nz(5)*.5+nz(2.2)*.35+nz(14)*.6;w=1+.012*nz(120)+.008*nz(3);sv('wall',col((.86,.85,.81),w));nm('wall_n',h,.10)
sv('green',col((.56,.68,.60),w*(1-.03*np.clip(nz(60),0,3))));
def streak(s=1.0):
    x=G(r.standard_normal((1024,1024)),(.6,90),mode='wrap');return x/x.std()
s=streak()*.7+G(r.standard_normal((1024,1024)),(.5,12),mode='wrap')*2
sm=nz(50);sv('steel',col((.72,.73,.74),1+.035*s+.02*sm));sv('steel_r',np.clip(.33+.05*s+.05*sm+.05*np.clip(nz(12)-1,0,2),.15,.8));nm('steel_n',s,.035)
q=nz(6)*0;yy,xx=np.mgrid[:1024,:1024]/1024
warp=yy*9+.35*np.sin(2*np.pi*xx)+.22*G(r.standard_normal((1024,1024)),(30,150),mode='wrap')*60
ring=.5+.5*np.sin(2*np.pi*warp);f=G(r.standard_normal((1024,1024)),(.8,30),mode='wrap');f/=f.std()
m=1+.05*(ring-.5)+.045*f;sv('wood',np.dstack([.69*m,.545*m**1.2,.39*m**1.5]))
x=np.arange(512);p=(x%16)/16;rib=np.clip(np.sin(np.pi*p)*1.6,0,1);rib=np.tile(rib,(512,1));b=nz(1,1024)[:512,:512]
nm('mat_n',rib*1.0+.03*b,.9);a=.045+.04*rib+.008*nz(40,512);sv('mat',np.dstack([a,a*1.02,a*1.05]));sv('mat_r',.62+.1*nz(50,512)*.4+.1*(1-rib))
F=lambda z:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',z,index=3)
def ct(d,x,y,s,z,f):d.text((x,y),s,font=F(z),fill=f,anchor='mm')
def dog(d,ox,oy,k,c):
    P=lambda a:[(ox+x*k,oy+y*k) for x,y in a]
    d.polygon(P([(-95,-40),(40,-48),(75,-95),(80,-125),(100,-108),(122,-100),(150,-78),(146,-62),(112,-56),(92,-10),(86,100),(66,100),(62,30),(-60,30),(-72,100),(-92,100),(-96,20),(-110,-10),(-150,-70),(-140,-78)]),fill=c)
im=Image.new('RGB',(700,1000),(247,250,250));d=ImageDraw.Draw(im)
d.rectangle((0,0,700,235),fill=(16,104,120));ct(d,350,80,'寵物晶片',96,'white');ct(d,350,180,'終身身分證',72,(255,222,110))
dog(d,330,500,1.7,(168,112,66));cx,cy=395,425
for q in(26,48,70):d.ellipse((cx-q,cy-q,cx+q,cy+q),outline=(220,50,40),width=6)
d.rounded_rectangle((cx-14,cy-6,cx+14,cy+6),6,fill=(220,50,40))
d.rounded_rectangle((365,262,530,318),24,fill=(60,70,80));d.rounded_rectangle((385,274,455,306),6,fill=(150,220,170));d.line((430,320,402,360),fill=(220,50,40),width=5)
for i,s in enumerate(('① 掃描肩頸與背部，慢慢移動','② 聽到嗶聲，核對15碼號碼','③ 完成登記，走失也能回家')):
    d.rounded_rectangle((45,705+i*88,655,778+i*88),14,fill=(222,238,238));d.text((66,742+i*88),s,font=F(38),fill=(20,60,70),anchor='lm')
im.filter(ImageFilter.GaussianBlur(.5)).save(O+'poster1.jpg',quality=90)
im=Image.new('RGB',(700,1000),(253,246,228));d=ImageDraw.Draw(im)
d.rectangle((0,0,700,250),fill=(196,56,40));ct(d,350,78,'每年一次',84,(255,230,130));ct(d,350,180,'狂犬病疫苗',100,'white')
d.ellipse((90,290,610,770),fill=(250,216,140));dog(d,335,560,1.5,(70,60,56))
d.rounded_rectangle((430,320,600,365),8,fill=(235,245,250),outline=(80,110,130),width=5);d.rectangle((500,325,560,360),fill=(110,190,220));d.line((430,342,360,342),fill=(90,100,110),width=5);d.line((600,342,640,342),fill=(80,110,130),width=8);d.line((640,315,640,370),fill=(80,110,130),width=8)
ct(d,350,830,'犬貓滿三個月齡即應接種',46,(90,40,30));ct(d,350,900,'保護牠・也保護您的家人',46,(196,56,40));ct(d,350,960,'接種後請掛上頸牌',32,(110,90,80))
im.filter(ImageFilter.GaussianBlur(.5)).save(O+'poster2.jpg',quality=90)
im=Image.new('RGB',(512,512),(246,246,242));d=ImageDraw.Draw(im)
for i in range(60):
    a=i*np.pi/30;l=205 if i%5==0 else 222;d.line((256+l*np.sin(a),256-l*np.cos(a),256+235*np.sin(a),256-235*np.cos(a)),fill=(30,30,30),width=7 if i%5==0 else 2)
for i in range(1,13):a=i*np.pi/6;ct(d,256+172*np.sin(a),256-172*np.cos(a),str(i),46,(25,25,25))
for a,l,w in((10.17*np.pi/6,105,13),(10*np.pi/30,160,8)):d.line((256,256,256+l*np.sin(a),256-l*np.cos(a)),fill=(15,15,15),width=w)
d.line((256,256,256+170*np.sin(4),256-170*np.cos(4)),fill=(200,30,30),width=3);d.ellipse((244,244,268,268),fill=(15,15,15));im.save(O+'clock.jpg',quality=88)
im=Image.new('RGB',(960,540),(228,236,240));d=ImageDraw.Draw(im);d.rectangle((0,0,960,64),fill=(20,96,120));d.text((24,32),'寵物登記查詢',font=F(34),fill='white',anchor='lm')
d.rounded_rectangle((30,90,330,400),10,fill='white');dog(d,180,260,.85,(150,120,90))
for i,s in enumerate(('晶片號碼  ---------------','寵物名  －','品種  －','疫苗日期  －','狀態  等待掃描…')):
    d.rounded_rectangle((360,90+i*66,930,144+i*66),8,fill='white');d.text((380,117+i*66),s,font=F(26),fill=(40,60,70),anchor='lm')
d.rounded_rectangle((30,440,250,500),10,fill=(30,140,110));ct(d,140,470,'開始掃描',28,'white');im.save(O+'screen.jpg',quality=88)
yy,xx=np.mgrid[:512,:512]/512;v=(1-.35*yy)*(1+.05*nz(40,512)+.02*nz(2,512));gr=np.clip(nz(60,512)*.5+(yy-.55)*2.2,0,1)
sv('sky',np.dstack([v*(.93-.33*gr),v*(.97-.17*gr),v*(1-.42*gr)]))
