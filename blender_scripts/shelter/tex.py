import re
s=open('/home/claude/env/tex.py').read().split('# floor: 1.2m')[0].replace("O='/home/claude/env/tex/'","O='/home/claude/env_shelter/tex/shelter_'")
exec(s)
src=open('/home/claude/env/tex.py').read()
exec(src[src.index('def dog('):src.index("im=Image.new('RGB',(700,1000),(247")])
F=lambda z,b=1:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'%('Bold' if b else 'Regular'),z,index=3)
def ct(d,x,y,s,z,f):d.text((x,y),s,font=F(z),fill=f,anchor='mm')
import shutil
for f in('steel','steel_r','steel_n','mat','mat_r','mat_n','wood','sky'):shutil.copy('/home/claude/env/tex/'+f+'.jpg',O+f+'.jpg')
up=lambda a,n:np.asarray(Image.fromarray(a.astype(np.float32)).resize((n,n),Image.BICUBIC))
def big(s,n=2048):return up(nz(s/4,512),n)
def L(c,m,a):a=a[...,None];return c*(1-a)+np.array(m)*a
# concrete floor 4 m
n=2048;lo=big(90);mi=big(24);fi=nz(1.2,n);c=np.ones((n,n,3))*np.array([.47,.465,.445]);c*=(1+.055*lo+.05*mi+.035*fi)[...,None]
for q,t,k in((1.6,2.3,.62),(2.4,2.5,1.25)):c*=(1+(k-1)*np.clip((nz(q,n)-t)*3,0,1))[...,None]
st=np.clip((big(50)-1.1)*1.2,0,1);c=L(c,(.36,.31,.25),st*.3)
wet=np.clip((big(70)+.35*big(14)-.95)*5,0,1);c*=(1-.40*wet)[...,None]
cr=np.abs(big(40)+.25*mi+.06*big(5));ck=np.clip(1-cr/.012,0,1)*np.clip(big(120)-.2,0,1);c*=(1-.45*ck)[...,None]
sv('floor',c,84);sv('floor_r',np.clip((.72+.05*mi+.05*fi)*(1-wet)+.10*wet,.08,.95)[::2,::2],85);nm('floor_n',((.5*fi+.6*nz(4,n))*(1-.92*wet)-3*ck)[::2,::2],.12)
# wall 3x3 m floor->ceiling
yy=np.linspace(3,0,n)[:,None]*np.ones((1,n));up_=np.array([.80,.79,.735]);gr=np.array([.36,.50,.47])
e=np.clip((1.22-yy)*300+.8*big(6),0,1);c=np.ones((n,n,3))*up_;c=L(c,gr,e);ln=np.clip(1-np.abs(yy-1.235)/.018,0,1)>.1;c=L(c,(.20,.30,.29),ln*.9)
c*=(1+.022*lo+.018*mi+.01*fi)[...,None]
x=G(r.standard_normal((512,512)),(70,1.3),mode='wrap');x=up(x/x.std(),n);dr=np.clip(x-.9,0,1.5)*np.clip((yy-1.0)/2+.25*np.roll(lo,300),0,1);c=L(c,(.42,.36,.26),np.clip(dr*.28,0,.4))
gz=np.clip(1-yy/.45,0,1)**1.6*np.clip(.75+.4*mi,0,1.4);c=L(c,(.24,.225,.19),np.clip(gz*.75,0,.8))
pe=np.clip((big(20)+.7*big(5)+1.1*np.clip(1-yy/.9,0,1)-3.05)*8,0,1);c=L(c,(.58,.565,.53),pe*.9);ed=np.clip(np.roll(pe,3,0)-pe,0,1);c*=(1-.3*ed)[...,None]
sc=np.clip(G((r.random((n,n))>.99995).astype(float),(1,14))*60,0,1)*(yy<1.25);c=L(c,(.2,.2,.19),sc*.5)
sv('wall',c,84);sv('wall_r',np.clip(.62-.2*e+.3*pe+.2*gz+.04*mi,.2,.95)[::2,::2],80);nm('wall_n',(nz(5,n)*.5+nz(2,n)*.3-6*pe)[::2,::2],.09)
# painted block 1.2 m, blocks .4x.2
m=1024;Y,X=np.mgrid[:m,:m];bh=m/6;bw=m/3;row=(Y//bh).astype(int);xs=(X+(row%2)*bw/2)%bw;ys=Y%bh
d=np.minimum(np.minimum(xs,bw-xs),np.minimum(ys,bh-ys));g=np.clip(1-(d-3)/4,0,1);b=nz(1.8);p=np.clip(-nz(2.5)-1.5,0,1)
c=np.ones((m,m,3))*np.array([.63,.655,.63]);c*=(1+.03*nz(60)+.02*b-.18*g-.25*p)[...,None];c=L(c,(.40,.35,.27),np.clip(nz(35)-.9,0,1)*.3);sv('block',c);nm('block_n',-3.2*g+.4*b-3*p,.16)
# corrugated / galvanised
s=nz(16)+.6*nz(6);gq=np.round(s*2)/2;c=col((.60,.62,.63),1+.05*gq+.02*nz(2));c=L(c,(.36,.24,.15),np.clip(nz(30)+.4*nz(5)-1.9,0,1)*.7);sv('galv',c);sv('galv_r',np.clip(.46+.05*gq+.1*nz(30)*.4,.25,.8))
# fabric
Y,X=np.mgrid[:512,:512];w=np.sin(X*np.pi/4)*np.sin(Y*np.pi/4);nm('cloth_n',w*.6+.5*nz(2,512),.35);k=1+.06*nz(20,512)+.05*w
ck=((X//64)%2)*.5+((Y//64)%2)*.5;c=np.array([.50,.17,.13])*(1-ck[...,None])+np.array([.80,.74,.62])*ck[...,None];sv('blanket',c*k[...,None])
sv('tarp',col((.10,.20,.33),k))
def grime(im,a=.06):
    x=np.asarray(im.filter(ImageFilter.GaussianBlur(.5))).astype(float)/255;h,w=x.shape[:2];q=np.asarray(Image.fromarray(nz(40,512).astype(np.float32)).resize((w,h),Image.BICUBIC));return x*(1-a*np.clip(q+.6,0,2.2))[...,None]*np.array([1,.985,.95])
def sv2(nme,im,a=.06):Image.fromarray((np.clip(grime(im,a),0,1)*255).astype(np.uint8)).save(O+nme+'.jpg',quality=88)
im=Image.new('RGB',(700,1000),(252,243,222));d=ImageDraw.Draw(im);d.ellipse((70,250,630,790),fill=(246,190,96));dog(d,335,560,1.65,(120,78,46));d.polygon([(560,300),(525,262),(490,300),(560,372),(630,300),(595,262)],fill=(214,62,54))
ct(d,350,95,'領養代替購買',104,(150,54,36));ct(d,350,190,'給牠一個家',56,(90,66,50));d.rectangle((0,840,700,1000),fill=(150,54,36));ct(d,350,890,'先了解 再領養 不棄養',52,'white');ct(d,350,958,'歡迎洽詢現場工作人員',34,(255,226,190));sv2('poster1',im)
im=Image.new('RGB',(700,1000),(240,247,246));d=ImageDraw.Draw(im);d.rectangle((0,0,700,240),fill=(22,92,96));ct(d,350,120,'入所必掃晶片',104,(255,232,120));dog(d,330,490,1.55,(60,62,66))
for q in(26,48,70):d.ellipse((395-q,410-q,395+q,410+q),outline=(224,60,40),width=7)
for i,t in enumerate(('① 肩頸 → 背部 → 兩側前肢','② 慢速 S 形，來回掃描兩次','③ 沒掃到？換角度再掃一次')):d.rounded_rectangle((40,690+i*98,660,772+i*98),14,fill=(212,232,230));d.text((62,731+i*98),t,font=F(42),fill=(20,60,64),anchor='lm')
sv2('poster2',im)
# whiteboard hand-written
W,H=1500,1000;im=Image.new('RGB',(W,H),(243,245,244));d=ImageDraw.Draw(im);R=np.random.default_rng(8)
for i in range(26):
    x,y=R.integers(0,W),R.integers(100,H);d.line((x,y,x+R.integers(80,300),y+R.integers(-30,30)),fill=(232,236,238),width=int(R.integers(14,40)))
im=im.filter(ImageFilter.GaussianBlur(9));d=ImageDraw.Draw(im)
def hand(x,y,s,z,f):
    for ch in s:
        t=Image.new('L',(z*2,z*2));ImageDraw.Draw(t).text((z,z),ch,font=F(z,0),fill=255,anchor='mm');t=t.transform(t.size,Image.AFFINE,(1,R.uniform(.05,.2),-z*.12,R.uniform(-.08,.02),1,0),Image.BICUBIC).rotate(R.uniform(-6,6))
        im.paste(f,(int(x-z),int(y-z+R.uniform(-4,4))),t);x+=(z*1.0 if ord(ch)>255 else z*.6)*R.uniform(.95,1.06)
bl=(28,42,120);re_=(190,34,34);bk=(36,36,40);gn=(20,110,64)
hand(420,70,'今日犬舍狀況',84,bl);hand(1130,82,'在養 5 隻',50,re_)
cx=[40,200,470,690,930,1460];ry=[150+i*102 for i in range(8)]
for y in ry:d.line([(40+k*142,y+R.uniform(-3,3)) for k in range(11)],fill=bl,width=5)
for x in cx:d.line([(x+R.uniform(-3,3),150+k*102) for k in range(8)],fill=bl,width=5)
rows=[('籠號','特徵','性別','晶片','備註'),('A1','黑色 米克斯','公','有','等主人領回'),('A2','黃色 短毛','母','無','明早植入晶片'),('A3','虎斑 中型','公','？','會咬人 小心!'),('B1','白色 長毛','母','有','已通知飼主'),('B2','柴犬','公','待掃','今日入所'),('B3','空','','','已消毒 OK')]
for i,rw in enumerate(rows):
    for j,t in enumerate(rw):hand(cx[j]+38,ry[i]+52,t,44 if j in(1,4) else 50,bl if i==0 else re_ if ('咬' in t or t in('無','？')) else gn if t in('有','已消毒 OK') else bk)
hand(70,920,'※ 餵食 08:00 / 16:30　清洗後記得鎖門',46,re_);sv2('board',im,.02)
# plates atlas + sack
im=Image.new('RGB',(768,128),(236,234,222));d=ImageDraw.Draw(im)
for i,t in enumerate(('A1','A2','A3','B1','B2','B3')):d.rectangle((i*128+5,5,i*128+122,122),outline=(20,70,72),width=5);ct(d,i*128+64,60,t,66,(20,70,72))
sv2('plates',im)
im=Image.new('RGB',(1024,700),(214,196,150));d=ImageDraw.Draw(im)
for o in(0,512):
    d.rectangle((o,0,o+512,150),fill=(166,48,36));d.rectangle((o,560,o+512,700),fill=(166,48,36));ct(d,o+256,205,'汪汪飽',104,(120,34,26));dog(d,o+250,370,.8,(110,74,44));ct(d,o+256,500,'成犬乾糧  20 公斤',44,(70,50,36))
sv2('sack',im,.05)
