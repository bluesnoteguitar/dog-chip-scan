import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src=open('/home/claude/env/tex.py').read().split('# floor: 1.2m')[0].replace("'/home/claude/env/tex/'","'/home/claude/env_hall/tex/hall_'")
exec(src)
F=lambda z:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',z,index=3)
FS=lambda z:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',z,index=3)
# terrazzo 2 m, 1 m panels with brass strips
n=2048;c=np.ones((n,n,3))*np.array([.69,.67,.61])
for s,th,cc in((3.5,1.0,(.74,.72,.66)),(4,1.75,(.42,.41,.38)),(3,1.6,(.84,.82,.76)),(5,1.8,(.50,.36,.26)),(2.2,1.9,(.34,.34,.32))):
    m=np.clip((nz(s,n)-th)*7,0,1)[...,None];c=c*(1-m)+np.array(cc)*m
low=nz(150,n);t=n//2;c*=np.kron(np.array([[1,.96],[.97,1.015]]),np.ones((t,t)))[...,None]*(1+.03*low+.012*nz(30,n))[...,None]
yy,xx=np.mgrid[:n,:n];d=np.minimum(np.minimum(xx%t,t-xx%t),np.minimum(yy%t,t-yy%t)).astype(float)
g=np.clip(5.5-d,0,1);e=np.exp(-d/20)*.10;c*=(1-e)[...,None];c=c*(1-g[...,None])+np.array([.62,.47,.20])*g[...,None]
sv('floor',c,84)
sc=np.clip(nz(1.2,n)*0+nz(14,n)-1,0,2);ro=np.clip(.15+.03*low+.04*sc+e*.5+.06*g,.09,.6);Image.fromarray((ro*255).astype(np.uint8)).resize((1024,1024)).convert('RGB').save(O+'floor_r.jpg',quality=85)
nm('floor_n',G(g,1.2,mode='wrap')[::2,::2]*.5,.8)
w=1+.015*nz(120)+.008*nz(3)-.02*np.clip(nz(35)-1.2,0,2);sv('green',col((.60,.74,.62),w))
s=G(r.standard_normal((1024,1024)),(60,1.2),mode='wrap');s/=s.std();sv('velvet',col((.30,.018,.024),1+.13*s+.10*nz(1.2)+.08*nz(60)))
a=np.arange(1024);wv=np.sin(a*np.pi/4)[None]*np.sin(a*np.pi/4)[:,None];nm('cloth_n',wv+.4*nz(1.5)+1.5*nz(40),.25)
sv('cloth',col((.12,.30,.36),1+.05*wv+.04*nz(2)+.03*nz(70)))
# banner
W,H=2048,212;im=Image.new('RGB',(W,H),(176,16,22));d=ImageDraw.Draw(im);d.rectangle((14,12,W-15,H-13),outline=(240,196,80),width=4)
T='狂犬病預防注射暨寵物晶片巡迴服務'
for i,ch in enumerate(T):d.text((W/2+(i-(len(T)-1)/2)*119,H/2-4),ch,font=FS(108),fill=(255,240,196),anchor='mm')
a=np.asarray(im)/255.;q=G(r.standard_normal((H,W)),(40,14));q/=q.std();sv('banner',a*(1+.035*q)[...,None],92)
# notice board
im=Image.new('RGB',(1024,820),(150,112,70));p=np.asarray(im)/255.*(1+.09*nz(1.5)[:820]+.04*nz(9)[:820])[...,None];im=Image.fromarray(np.clip(p*255,0,255).astype(np.uint8))
def sheet(x,y,w,h,bg,t,hc,rot=0,L=9):
    s=Image.new('RGBA',(w,h),bg+(255,));d=ImageDraw.Draw(s);d.rectangle((0,0,w,int(h*.2)),fill=hc);d.text((w/2,h*.1),t,font=F(int(min(h*.12,w*.9/len(t)))),fill='white',anchor='mm')
    for i in range(L):
        yy=h*(.28+.07*i);d.line((w*.1,yy,w*(.9-.25*((i*7)%3==0)),yy),fill=(95,95,100),width=3)
    s=s.rotate(rot,expand=True,resample=3);sh=Image.new('RGBA',s.size,(0,0,0,90));im.paste(sh,(x+5,y+6),s.split()[3].point(lambda v:v*.35));im.paste(s,(x,y),s)
    ImageDraw.Draw(im).ellipse((x+s.width//2-8,y+4,x+s.width//2+8,y+20),fill=(200,40,40))
sheet(45,40,250,340,(250,250,244),'活動公告',(30,100,140),1);sheet(330,60,230,310,(252,240,200),'課程表',(190,90,30),-2);sheet(610,35,350,250,(236,248,236),'疫苗注射須知',(30,130,80),1,8)
sheet(60,430,330,240,(250,236,236),'環境清潔日',(180,50,60),-1,8);sheet(430,410,240,330,(248,248,250),'場地使用規則',(80,80,110),1);sheet(710,340,250,350,(255,252,236),'寵物登記說明',(20,120,130),-2)
im.convert('RGB').save(O+'board.jpg',quality=88)
# form
im=Image.new('RGB',(512,724),(247,247,242));d=ImageDraw.Draw(im);d.text((256,45),'寵物晶片登記表',font=F(34),fill=(20,20,20),anchor='mm')
for i,s in enumerate(('飼主姓名','聯絡電話','寵物名','品種','性別','毛色','晶片號碼','疫苗批號','簽名')):
    d.rectangle((30,85+i*66,482,151+i*66),outline=(40,40,40),width=2);d.text((45,118+i*66),s,font=F(22),fill=(40,40,40),anchor='lm')
d.line((160,85,160,679),fill=(40,40,40),width=2);im.save(O+'form.jpg',quality=85)
# outdoors
n=1024;yy,xx=np.mgrid[:n,:n]/n;c=np.dstack([.80+.15*yy,.90+.06*yy,.99-.02*yy])
def layer(c,h,colr,var):
    m=np.clip((yy-h[None,:])*70,0,1)[...,None];return c*(1-m)+col(colr,1+var)*m
l1=G(r.standard_normal(n),60,mode='wrap');l1/=l1.std();l2=G(r.standard_normal(n),14,mode='wrap');l2/=l2.std()
c=layer(c,.44+.03*l1,(.60,.72,.74),.02*nz(20));c=layer(c,.56+.03*l2,(.36,.50,.26),.20*nz(10)+.12*nz(4));c=layer(c,.80+0*l1,(.74,.72,.67),.03*nz(12))
sv('out',G(c,(2.5,2.5,0)),86)
im=Image.new('RGB',(960,540),(20,50,110));p=np.asarray(im).astype(float);yy,xx=np.mgrid[:540,:960];p+=np.dstack([yy*.22,yy*.14+20,60-yy*.06]);im=Image.fromarray(np.clip(p,0,255).astype(np.uint8));d=ImageDraw.Draw(im)
d.text((480,200),'歡迎點歌',font=F(120),fill='white',anchor='mm',stroke_width=6,stroke_fill=(200,60,90));d.text((480,400),'請輸入歌曲編號  _ _ _ _ _',font=F(44),fill=(255,230,120),anchor='mm');im.save(O+'ktv.jpg',quality=86)
