src=open('/home/claude/env/room.py').read()
exec(src[:src.index("mat('Floor'")].replace('/home/claude/env/tex/','/home/claude/env_shelter/tex/shelter_'))
exec(src[src.index("B={}  #"):src.index("# ---- shell")])
import random,numpy as np;random.seed(4)
mat('Floor',tex='floor',rt='floor_r',nt='floor_n',ns=1,scale=4);mat('Wall',tex='wall',rt='wall_r',nt='wall_n',scale=3)
mat('Block',tex='block',r=.55,nt='block_n',scale=1.2);mat('Galv',tex='galv',rt='galv_r',m=.85,scale=.8);mat('GalvWire',(.55,.57,.58),.42,.9)
mat('Steel',tex='steel',rt='steel_r',nt='steel_n',m=1,scale=.6);mat('Mat',tex='mat',rt='mat_r',nt='mat_n',scale=.16);mat('Wood',tex='wood',r=.6,scale=1)
mat('Grey',(.38,.40,.40),.55);mat('Dark',(.03,.032,.035),.5);mat('White',(.80,.79,.74),.5);mat('Beam',(.30,.36,.35),.5,.1);mat('Rust',(.24,.13,.07),.8,.3)
mat('Red',(.52,.06,.04),.45);mat('Blue',(.06,.20,.42),.42);mat('Yellow',(.78,.52,.05),.45);mat('Green',(.06,.26,.13),.45);mat('Paper',(.86,.85,.80),.85)
mat('Hose',(.10,.33,.17),.38);mat('Tarp',tex='tarp',r=.75,nt='cloth_n',scale=.3);mat('Blanket',tex='blanket',r=.95,nt='cloth_n',scale=.4);mat('Rope',(.55,.47,.33),.95);mat('Leather',(.20,.09,.04),.55)
mat('Water',(.16,.19,.19),.03);mat('Tube',(1,.985,.95),.5,em=4);mat('Sky',tex='sky',r=.6,em=1.7);mat('Skylight',(.86,.92,.92),.6,em=1.6,ecol=(.80,.90,.95))
for n in('poster1','poster2','board','plates','sack'):mat(n.capitalize(),tex=n,r=.8 if n=='sack' else .4)
rad=math.radians
def grid(m,fn,nu,nv,uv=None):   # fn(u,v)->godot xyz, up-facing when u=+x v=+z
    bm=bmesh.new();V=[[None]*(nv+1) for _ in range(nu+1)];K={}
    for i in range(nu+1):
        for j in range(nv+1):
            x,y,z=fn(i/nu,j/nv);v=bm.verts.new((x,-z,y));V[i][j]=v;K[v]=(i/nu,j/nv)
    for i in range(nu):
        for j in range(nv):bm.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j]))
    if uv:
        L=bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops:l[L].uv=uv(*K[l.vert])
    put(bm,m,(0,0,0),uv=not uv)
def quv(m,c,w,h,face,r):
    quad(m,c,w,h,face);bm=B[(cur[0],m)];bm.faces.ensure_lookup_table();L=bm.loops.layers.uv.active
    for l in bm.faces[-1].loops:u=l[L].uv;l[L].uv=(r[0]+u[0]*(r[2]-r[0]),r[1]+u[1]*(r[3]-r[1]))
def rod(m,a,b,r,n=8):tube(m,[a,b],r,n)
# ---- floor, sloped into L drain channel
def sl(x,z):
    d=min(abs(z+1.82),abs(x+1.95)) if x>-1.95 and z>-1.82 else 0
    return -.022*max(0,1-d/.55)
FX=(-1.95,3.2);FZ=(-1.82,2.0)
grid('Floor',lambda u,v:(FX[0]+u*5.15,sl(FX[0]+u*5.15,FZ[0]+v*3.82),FZ[0]+v*3.82),46,35)
def ks(d):return -.022+.03*d
grid('Floor',lambda u,v:(-2.09+u*5.29,ks((1-v)*1.24),-3.2+v*1.24),1,6)
grid('Floor',lambda u,v:(-3.2+u*1.11,ks((1-u)*1.11),-3.2+v*5.2),6,1)
box('Dark',(.6,-.10,-1.89),(5.3,.01,.16),0);box('Dark',(-2.02,-.10,.0),(.16,.01,4),0)
for z in(-1.965,-1.815):box('Floor',(.56,-.065,z),(5.28,.08,.012),0);box('Galv',(.56,-.026,z+(.008 if z<-1.9 else -.008)),(5.28,.012,.014),0)
for x in(-2.095,-1.945):box('Floor',(x,-.065,.09),(.012,.08,3.82),0);box('Galv',(x+(.008 if x<-2 else -.008),-.026,.02),(.014,.012,3.96),0)
for i in range(176):box('Galv',(-2.07+i*.03,-.027,-1.89),(.007,.016,.135),0)
for i in range(126):box('Galv',(-2.02,-.027,-1.8+i*.03),(.135,.016,.007),0)
# ---- walls
wx0,wx1,wy0,wy1=-2.05,1.15,2.12,2.72
def wall(cx,cz,sx,sz,y0,y1):box('Wall',(cx,(y0+y1)/2,cz),(sx,y1-y0,sz),0)
wall(0,-3.25,6.6,.1,-.05,wy0);wall(0,-3.25,6.6,.1,wy1,3.1);wall((-3.3+wx0)/2,-3.25,wx0+3.3,.1,wy0,wy1);wall((3.3+wx1)/2,-3.25,3.3-wx1,.1,wy0,wy1)
wall(-3.25,-.6,.1,5.2,-.05,3.1);wall(3.25,-.6,.1,5.2,-.05,3.1);wall(0,2.05,6.6,.1,-.05,3.1)
quad('Sky',((wx0+wx1)/2,(wy0+wy1)/2,-3.29),wx1-wx0,wy1-wy0,'+z')
for y in(wy0+.02,wy1-.02):box('Beam',(-.45,y,-3.235),(3.2,.045,.06),.004)
for i in range(5):box('Beam',(wx0+.02+i*(3.16/4),(wy0+wy1)/2,-3.235),(.04,.6,.055),.004)
for i in range(1,14):box('GalvWire',(wx0+i*3.2/14,2.42,-3.20),(.010,.6,.010),.002)
box('Block',(-.45,wy0-.015,-3.19),(3.3,.035,.09),.006)
# ---- corrugated roof, beams, skylight
P=[(0,0),(.028,0),(.042,.03),(.082,.03),(.096,0)]
def roof(m,x0,x1,y):
    pts=[];x=x0
    while x<x1-1e-6:
        pts+=[(x+a*1.5625,y+b) for a,b in P[:-1]];x+=.15
    pts.append((x1,y));N=len(pts)-1
    def f(u,v):p=pts[round(u*N)];return(p[0],p[1],2.1-v*5.4)
    grid(m,f,N,1)
roof('Galv',-3.3,.75,3.0);roof('Skylight',.75,1.65,3.0);roof('Galv',1.65,3.3,3.0)
def hbeam(c,L,ax):
    for dy,w,h in((.055,.10,.010),(-.055,.10,.010),(0,.008,.11)):
        box('Beam',(c[0],c[1]+dy,c[2]),(L,h,w) if ax=='x' else(w,h,L),.002)
for z in(-2.35,-.55,1.25):hbeam((0,2.925,z),6.4,'x')
# tubes
for lx,lz in((-.95,-.55),(1.05,.15),(-.2,-2.0)):
    box('White',(lx,2.70,lz),(1.26,.045,.13),.008)
    for d in(-.04,.04):cyl('Tube',(lx,2.660,lz+d),.0135,1.16,12,.002,rot=(0,0,pi/2))
    for s in(-1,1):
        box('White',(lx+s*.6,2.662,lz),(.03,.045,.12),.006);rod('GalvWire',(lx+s*.45,2.72,lz),(lx+s*.45,3.0,lz),.003,5)
# conduits
tube('White',[(3.17,.0,-1.18),(3.17,2.60,-1.18),(3.16,2.66,-1.2),(3.16,2.70,-1.26),(3.16,2.70,-3.12),(3.1,2.70,-3.16),(1.35,2.70,-3.17)],.013,8)
tube('White',[(3.17,1.25,-1.26),(3.17,2.5,-1.26)],.010,8)
box('White',(3.165,1.25,-1.22),(.05,.14,.16),.008);
for d in(-.03,.03):box('Paper',(3.137,1.25,-1.22+d),(.008,.05,.035),.003)
for y in(.5,1.8):box('GalvWire',(3.18,y,-1.18),(.02,.016,.05),.003)
box('Grey',(3.13,2.70,-2.2),(.10,.10,.12),.01)
# ---- kennels
cur[0]='Kennels'
H=1.92
def tr(ax,s,y,d=0):  # s along run, d outward
    return (s,y,-2.1+d) if ax=='b' else (-2.15+d,y,s)
def bar(m,ax,s0,y0,s1,y1,r,d=0,n=8):rod(m,tr(ax,s0,y0,d),tr(ax,s1,y1,d),r,n)
def bx(m,ax,s,y,d,w,h,t,b=.003):p=tr(ax,s,y,d);box(m,p,(w,h,t) if ax=='b' else(t,h,w),b)
def chain(ax,s0,s1,y0,y1):
    p=.058;n=int((s1-s0)/p);k=int((y1-y0)/(p/1.0));q=(s1-s0)/n
    for i in range(n):
        sg=1 if 1 else -1;pts=[]
        for j in range(k+1):
            a=(j%2);pts.append(tr(ax,s0+(i+a)*q,y0+(y1-y0)*j/k,.003 if j%2 else -.003))
        tube('GalvWire',pts,.0017,3)
        pts=[tr(ax,s0+(i+1-(j%2))*q,y0+(y1-y0)*j/k,-.002) for j in range(k+1)]
        if i%1==0:tube('GalvWire',pts,.0017,3)
def front(ax,a,b,idx,mesh):
    w=b-a;d0=a+.05;d1=b-.05
    for s in(a,b):bar('Galv',ax,s,-.02,s,H,.024,0,12)
    bar('Galv',ax,a,H,b,H,.021,0,12)
    y0,y1=.06,H-.06;D=.0
    for s in(d0,d1):bar('Galv',ax,s,y0,s,y1,.015,D,10)
    for y in(y0,y1,.86):bar('Galv',ax,d0,y,d1,y,.015 if y!=.86 else .012,D,10)
    if mesh:chain(ax,d0+.012,d1-.012,y0+.012,y1-.012)
    else:
        n=int((d1-d0)/.062)
        for i in range(1,n):s=d0+(d1-d0)*i/n;bar('GalvWire',ax,s,y0,s,y1,.0052,D,7)
    for y in(.35,1.55):bx('Galv',ax,a+.028,y,.0,.05,.06,.045,.005)
    # latch
    bx('Galv',ax,d1-.02,1.02,.022,.07,.10,.012);bar('GalvWire',ax,d1-.12,1.02,b+.03,1.02,.008,.036,8);bar('GalvWire',ax,d1-.08,1.02,d1-.08,.95,.006,.036,8)
    # card holder + plate
    m=(a+b)/2;bx('Grey',ax,m-.12,1.36,.022,.19,.26,.006);bx('Paper',ax,m-.12,1.365,.027,.165,.225,.003,.0005);bx('Dark',ax,m-.12,1.25,.030,.19,.02,.008)
    for k in range(4):bx('Grey',ax,m-.12,1.43-k*.04,.0288,.13,.0025,.0006,0)
    p=tr(ax,m+.12,1.44,.027);bx('White',ax,m+.12,1.44,.022,.115,.115,.006,.001);quv('Plates',p,.105,.105,'+z' if ax=='b' else '+x',(idx/6,0,(idx+1)/6,1))
bk=[-2.15,-1.06,.03,1.12];sd=[1.55,.33,-.89,-2.1]
for i in range(3):front('b',bk[i],bk[i+1],i,False)
for i in range(3):front('s',sd[i+1],sd[i],3+i,True)
def part(ax,s):
    ln=1.10 if ax=='b' else 1.05
    if ax=='b':
        c=(s,.52,-2.65);box('Block',c,(.10,1.10,ln-.02),.012);box('Grey',(s,1.075,-2.65),(.12,.03,ln),.008);A=lambda t,y:(s,y,-2.12-t*(ln-.03))
    else:
        c=(-2.68,.52,s);box('Block',c,(ln-.02,1.10,.10),.012);box('Grey',(-2.68,1.075,s),(ln,.03,.12),.008);A=lambda t,y:(-2.17-t*(ln-.05),y,s)
    rod('Galv',A(0,H),A(1,H),.018,10)
    for i in range(1,17):rod('GalvWire',A(i/17,1.08),A(i/17,H),.005,6)
for s in bk[1:]:part('b',s)
for s in(1.55,.33,-.89):part('s',s)
box('Block',(-2.70,.98,-2.12),(1.06,2.0,.10),.012);box('Block',(-2.17,.98,-2.68),(.10,2.0,1.0),.012)
def bed(x,z,w,l,bl):
    y=.17
    for a in(-1,1):
        rod('Grey',(x+a*w/2,y,z-l/2),(x+a*w/2,y,z+l/2),.014);rod('Grey',(x-w/2,y,z+a*l/2),(x+w/2,y,z+a*l/2),.014)
        for b in(-1,1):rod('Grey',(x+a*w/2,.0,z+b*l/2),(x+a*w/2,y+.03,z+b*l/2),.016)
    grid('Tarp',lambda u,v:(x+(u-.5)*w,y+.012-.03*math.sin(pi*u)*math.sin(pi*v),z+(v-.5)*l),8,8)
    if bl:
        R=random.random()*9
        def f(u,v):
            q=(u-.5)*w*.75;t=(v-.5)*l*.8;e=min(u,1-u,v,1-v);h=.022*math.sin(9*u+R+3*math.sin(5*v+R))+.018*math.sin(11*v+4*u+R)+.012*math.sin(23*u-7*v)
            return(x+q+.02*math.sin(8*v+R),y+.028+max(0,h+.02)*min(1,e*6)-.012*(e<.01),z+t+.025*math.sin(7*u+R))
        grid('Blanket',f,26,26)
def bowl(x,z,y=.0,w=1):
    lathe('Steel',(x,y,z),[(.115,0),(.120,.004),(.095,.065),(.098,.070),(.088,.068),(.075,.012),(0,.010)],28)
    if w:cyl('Water',(x,y+.045,z),.083,.002,28,0)
for i in range(3):
    x=(bk[i]+bk[i+1])/2;bed(x-.15,-2.82,.72,.5,i!=1);bowl(x+.33,-2.32,-.012);bowl(x+.05,-2.30,-.013,0)
for i in range(3):
    z=(sd[i]+sd[i+1])/2;bed(-2.86,z-.12,.5,.72,i!=2);bowl(-2.36,z+.36,-.012)
# ---- props
cur[0]='Props'
# whiteboard + posters on back-right wall
box('Paper',(2.12,1.62,-3.185),(1.14,.78,.018),.002);quad('Board',(2.12,1.62,-3.1745),1.11,.74,'+z')
for y in(1.235,2.005):box('Galv',(2.12,y,-3.18),(1.18,.025,.032),.004)
for x in(1.54,2.70):box('Galv',(x,1.62,-3.18),(.025,.79,.032),.004)
box('Galv',(2.12,1.215,-3.145),(.6,.012,.08),.003)
for i,c in enumerate(('Blue','Red','Dark')):cyl(c,(1.95+i*.15,1.230,-3.14),.008,.12,10,.002,rot=(0,.2*i,pi/2))
box('Blue',(2.34,1.238,-3.14),(.11,.03,.045),.006)
def poster(m,c,w,h,face):
    s=(w+.02,h+.02,.004) if face=='+z' else(.004,h+.02,w+.02);box('Paper',c,s,.0005);n=.0032
    quad(m,(c[0]-(n if face=='-x' else 0),c[1],c[2]+(n if face=='+z' else 0)),w,h,face)
poster('Poster1',(2.955,1.66,-3.195),.42,.60,'+z');poster('Poster2',(3.195,1.62,-2.45),.63,.90,'-x')
# sacks
def sack(x,y,z,ry,lay=0,w=.46,h=.68,t=.17):
    def f(u,v):
        a=(u)*2*pi;k=max(0,1-abs(2*v-1)**3.2);T=t*(.06+.94*k**.6)/2;W=w/2*(1-.05*k)
        cx,cz=math.cos(a),math.sin(a);px=W*math.copysign(abs(cx)**.75,cx);pz=-T*math.copysign(abs(cz)**.75,cz)
        wr=.006*math.sin(13*u*6.28+9*v)*k+.007*math.sin(17*v+5*math.cos(a)+x*9)*k
        py=(v)*h;pz+=wr
        if lay:px,py,pz=px,pz+t/2,-(py-h/2)
        c,s=math.cos(ry),math.sin(ry);return(x+px*c+pz*s,y+py,z-px*s+pz*c)
    grid('Sack',f,40,18,uv=lambda u,v:((u*2)%2/2 if u<1 else 1,v))
sack(1.78,.02,-2.88,.0,1);sack(1.80,.17,-2.89,.12,1);sack(1.77,.32,-2.87,-.08,1);sack(2.30,.015,-2.98,.10)
# pallet
for i in range(5):box('Wood',(2.03,.005,-3.12+i*.125),(1.15,.02,.09),.003)
# transport crate at right wall
kx,kz=2.80,-2.10
def shell(m,y,h,g):box(m,(kx,y,kz),(.58,h,.80),.05,seg=4)
shell('Grey',.165,.30,0);shell('White',.43,.26,0);box('Dark',(kx,.302,kz),(.61,.022,.83),.008)
for i in range(5):
    for s in(-1,1):box('Dark',(kx+s*.289,.43,kz-.24+i*.12),(.006,.10,.05),.002)
box('Dark',(kx-.0,.30,kz+.399),(.38,.38,.008),.004)
for i in range(9):rod('GalvWire',(kx-.18+i*.045,.115,kz+.41),(kx-.18+i*.045,.485,kz+.41),.003,6)
for i in range(5):rod('GalvWire',(kx-.19,.12+i*.09,kz+.414),(kx+.19,.12+i*.09,kz+.414),.003,6)
box('Yellow',(kx+.16,.30,kz+.42),(.05,.07,.015),.004);tube('Dark',[(kx,.555,kz-.10),(kx,.60,kz-.08),(kx,.60,kz+.08),(kx,.555,kz+.10)],.012,8)
box('Blanket',(kx,.585,kz-.25),(.38,.06,.24),.025,seg=3)
# hooks board: leads, muzzles  (right wall z -1.0..0)
box('Wood',(3.185,1.78,-.45),(.022,.10,1.10),.004)
def rope(m,z,L,r,w):
    x=3.125;pts=[(x,1.765,z)]+[(x-.012*math.sin(pi*t/12),1.765-L*(1-math.cos(pi*t/12))/2,z-w*math.sin(pi*t/12)) for t in range(1,12)]
    pts+=[(x-.015,1.765-L,z)]+[(x-.012*math.sin(pi*t/12)-.01,1.765-L*(1+math.cos(pi*t/12))/2,z+w*math.sin(pi*t/12)) for t in range(1,12)]+[(x,1.765,z)]
    tube(m,pts,r,8)
for i in range(7):
    z=-.93+i*.16;tube('GalvWire',[(3.175,1.79,z),(3.13,1.785,z),(3.108,1.765,z),(3.10,1.79,z)],.005,7)
for z,m,L,w in((-.93,'Rope',.62,.055),(-.77,'Blue',.70,.045),(-.61,'Red',.55,.06),(-.45,'Rope',.72,.05)):
    rope(m,z,L,.0065,w);rope(m,z+.012,L*.8,.0065,w*.8);cyl('GalvWire',(3.108,1.765-L-.02,z),.018,.006,16,.002,rot=(0,0,pi/2));box('Leather',(3.11,1.66,z+w*.55),(.018,.05,.018),.004)
for z in(-.27,-.09):
    y=1.52
    for k,(q,rr) in enumerate(((0,.062),(.045,.058),(.09,.048),(.12,.028))):tube('GalvWire',[(3.10+rr*math.cos(a)*.8,y-q,z+rr*math.sin(a)) for a in[j*2*pi/18 for j in range(19)]],.003,6)
    for j in range(8):
        a=j*pi/4;tube('GalvWire',[(3.10+rr*math.cos(a)*.8,y-q,z+rr*math.sin(a)) for q,rr in((0,.062),(.045,.058),(.09,.048),(.12,.028),(.128,0))],.0025,6)
    tube('Leather',[(3.10,y,z-.06),(3.105,1.68,z-.03),(3.105,1.77,z),(3.105,1.68,z+.03),(3.10,y,z+.06)],.007,6)
# hose reel
hz,hy=.42,1.15
box('Red',(3.18,hy,hz),(.03,.34,.12),.005);cyl('Red',(3.10,hy,hz),.05,.16,20,.003,rot=(0,0,pi/2))
for x in(3.155,2.985):
    tube('Red',[(x,hy+.25*math.sin(a),hz+.25*math.cos(a)) for a in[j*pi/20 for j in range(41)]],.010,8)
    for j in range(6):a=j*pi/3;rod('Red',(x,hy,hz),(x,hy+.25*math.sin(a),hz+.25*math.cos(a)),.007,6)
for k in range(4):
    for l in range(6):tube('Hose',[(3.015+l*.0235,hy+(.13+k*.024)*math.sin(a),hz+(.13+k*.024)*math.cos(a)) for a in[j*pi/14 for j in range(29)]],.0115,7)
tube('Hose',[(3.02,hy-.05,hz-.202),(3.0,.8,hz-.215),(2.985,.35,hz-.2),(2.95,.06,hz-.12),(2.85,.014,hz+.05)]+[(2.68+(.2-.012*j/3)*math.cos(j*pi/8),.013+.0011*j,hz+.12+(.2-.012*j/3)*math.sin(j*pi/8)) for j in range(0,40)],.0115,8)
# buckets
def bucket(m,x,z,w=0):
    lathe(m,(x,0,z),[(0,.003),(.105,.003),(.110,.010),(.142,.27),(.152,.272),(.152,.285),(.138,.285),(.105,.02),(0,.015)],32)
    tube('GalvWire',[(x+.15*math.cos(a),.262-.10*math.sin(a),z+.158*math.sin(a)+.0) for a in[j*pi/14 for j in range(15)]],.003,6)
    if w:cyl('Water',(x,.17,z),.124,.002,32,0)
bucket('Blue',2.72,-1.02,1);bucket('Red',2.95,-.72)
# squeegee + mop, leaning on right wall
def lean(z,xf,m):rod(m,(xf,.06,z),(3.175,1.42,z+.03),.012,10)
lean(-1.42,2.86,'Blue');box('Galv',(2.86,.045,-1.42),(.035,.03,.46),.005);box('Dark',(2.86,.018,-1.42),(.008,.045,.46),.001)
lean(-1.02,3.02,'Yellow')
for i in range(26):
    a=i*2.4;q=.02+.085*(i/26)**.5;tube('Rope',[(3.02,.13,-1.02),(3.02+q*.5*math.cos(a),.09,-1.02+q*.6*math.sin(a)),(3.02+q*math.cos(a),.012,-1.02+q*1.2*math.sin(a))],.010,5)
# wall fan
fc=(2.78,2.30,-2.72);dr=Vector((-.62,-.22,.75)).normalized()
fg=lambda p:(fc[0]+p.x,fc[1]+p.y,fc[2]+p.z)
u_=Vector((0,1,0)).cross(dr).normalized();v_=dr.cross(u_)
C=lambda R,a,d:fg(u_*R*math.cos(a)+v_*R*math.sin(a)+dr*d)
A=[j*pi/20 for j in range(41)]
for R,d,t in((.28,.0,.007),(.285,.06,.005),(.27,.10,.004),(.20,.125,.0025),(.12,.135,.0025),(.28,-.05,.006)):tube('Dark',[C(R,a,d) for a in A],t,6)
for j in range(30):a=j*pi/15;tube('Dark',[C(.03,a,.14),C(.14,a,.133),C(.24,a,.115),C(.285,a,.06),C(.28,a,-.05),C(.10,a,-.09)],.0018,4)
rod('Dark',C(0,0,-.24),C(0,0,-.06),.075,20);rod('Grey',C(0,0,-.03),C(0,0,.05),.04,18);rod('Dark',C(0,0,-.241),C(0,0,-.24),.074,20)
for b in range(3):
    def f(u,v,b=b):
        a=b*2*pi/3+(v-.5)*(.9-.2*u);return C(.03+u*.22,a,(v-.5)*(-.075)*(1-.3*u)+.01)
    grid('Blue',f,6,6)
rod('Dark',C(0,0,-.2),(3.0,2.27,-3.17),.018,10);box('Dark',(3.0,2.27,-3.19),(.12,.18,.02),.004)
# steel door behind the player, bin
box('Beam',(1.6,1.03,1.985),(.92,2.08,.035),.005);
for x in(1.12,2.08):box('Grey',(x,1.06,1.98),(.05,2.14,.05),.005)
box('Grey',(1.6,2.12,1.98),(1.0,.05,.05),.005);cyl('Steel',(1.25,1.0,1.94),.028,.06,16,.004,rot=(pi/2,0,0))
cyl('Green',(2.85,.30,1.45),.21,.60,32,.012,r2=.24);cyl('Green',(2.85,.62,1.45),.25,.05,32,.015)
# ---- exam table (same code as clinic)
exec(src[src.index("# ---- exam table"):src.index("# ---- build")].replace("bm_l=.010",""))
bd=src[src.index("# ---- build"):].replace('room.glb','room_shelter.glb').replace("'Poster','Clock','Screen','Sky'","'Poster','Board','Plates','Sky','Sack','Blanket','Tarp'")
bd=bd.replace("w.keep_sharp=False","w.keep_sharp=False").replace("export_jpeg_quality=85","export_jpeg_quality=82")
a,b=bd.split('# ---- render check')
exec(a)
ex=bpy.data.objects['ExamTable'];print('ET bbox',[tuple(round(f(v.co[i] for v in ex.data.vertices),3) for f in(min,max)) for i in range(3)])
b=b.replace('/home/claude/env/shot','/home/claude/env_shelter/shot').replace("((-.7,0),(.9,-.2))","((-.95,-.55),(1.05,.15),(-.2,-2.0))").replace('S.cycles.samples=14','S.cycles.samples=22').replace('cd.angle=math.radians(95)','cd.angle=math.radians(95)').replace('2.66)','2.62)')
b=b.replace("l.energy=28","l.energy=24")
exec(b)
