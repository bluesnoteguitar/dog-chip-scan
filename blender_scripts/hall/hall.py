import sys
R=open('/home/claude/env/room.py').read()
pre=R.split("# ---- shell")[0].replace("X='/home/claude/env/tex/'","X='/home/claude/env_hall/tex/hall_'")
a,b_=pre.split("mat('Floor'");b_=b_.split("B={}  #")[1];exec(a+"B={}  #"+b_)
import random;random.seed(4)
mat('Floor',tex='floor',rt='floor_r',nt='floor_n',scale=2.0,ns=.6);mat('Wall',tex='wall',r=.8,nt='wall_n',ns=.8);mat('Wainscot',tex='green',r=.38,nt='wall_n',ns=.5)
mat('Steel',tex='steel',rt='steel_r',nt='steel_n',m=1,scale=.6);mat('Wood',tex='wood',r=.4,scale=1.0);mat('Mat',tex='mat',rt='mat_r',nt='mat_n',scale=.16)
mat('Velvet',tex='velvet',r=.92,nt='cloth_n',ns=.4,scale=.8);mat('Cloth',tex='cloth',r=.9,nt='cloth_n',ns=.6,scale=.5);mat('Banner',tex='banner',r=.8)
mat('HDPE',(.50,.52,.53),.5,nt='wall_n',ns=.35,scale=.5);mat('Ceil',(.86,.86,.83),.9,nt='wall_n',ns=.7)
for n,c,r,m in(('Alu',(.66,.67,.68),.36,1),('Chrome',(.80,.81,.82),.16,1),('White',(.84,.84,.81),.42,0),('Grey',(.40,.42,.43),.5,0),('Dark',(.03,.032,.035),.45,0),('Red',(.62,.035,.03),.34,0),('Blue',(.035,.17,.50),.34,0),('Yellow',(.8,.55,.05),.45,0),('Paper',(.88,.87,.82),.85,0),('DarkWood',(.13,.06,.035),.35,0)):mat(n,c,r,m)
mat('Glass',(.85,.93,.94),.06,alpha=.22);mat('Bottle',(.55,.75,.90),.08,alpha=.5);mat('LED',(1,.98,.94),.5,em=3.8)
mat('Out',tex='out',r=.9,em=2.6);mat('Poster1',tex='poster1',r=.32);mat('Poster2',tex='poster2',r=.32);mat('Clock',tex='clock',r=.3);mat('Board',tex='board',r=.85);mat('Form',tex='form',r=.85);mat('Ktv',tex='ktv',r=.2,em=1.0)
def grid(m,fn,nu,nv,uv=None):
    bm=bmesh.new();L=bm.loops.layers.uv.verify();V=[[bm.verts.new((lambda p:(p[0],-p[2],p[1]))(fn(i/nu,j/nv))) for i in range(nu+1)] for j in range(nv+1)]
    for j in range(nv):
        for i in range(nu):
            f=bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i]))
            if uv:
                for l,(p,q) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))):l[L].uv=(p/nu*uv[0],q/nv*uv[1])
    put(bm,m,(0,0,0),uv=not uv)
def flat(m,c,w,d,rot=0):
    bm=bmesh.new();L=bm.loops.layers.uv.verify();v=[bm.verts.new((x*w,y*d,0)) for x,y in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))];f=bm.faces.new(v)
    for l,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[L].uv=q
    put(bm,m,c,(0,rot,0),uv=False)
def curtain(x0,x1,y0,y1,z,wl=.17,am=.055):
    k=int((x1-x0)/wl*8)
    def f(u,v):
        x=x0+(x1-x0)*u;ph=x/wl*2*pi+.8*math.sin(x*3.1);return(x+.012*math.sin(ph*2),y0+(y1-y0)*v,z+am*(1.1-.35*v)*math.sin(ph)+.015*math.sin(x*5+v*2))
    grid('Velvet',f,k,5,((x1-x0)*1.6/.8,(y1-y0)/.8))
# ---- shell
H=4.0;W=1.1
box('Floor',(0,-.05,-2.25),(10.3,.1,9.8),0);box('Ceil',(0,H+.05,-2.25),(10.3,.1,9.8),0)
for z in(-3.4,-.9,1.5):box('Ceil',(0,H-.17,z),(10,.34,.28),.01)
def side(s,ops):
    x=s*5.075
    def seg(z0,z1,y0,y1):
        for a,b,m in((y0,min(y1,W),'Wainscot'),(max(y0,W),y1,'Wall')):
            if b-a>.001 and z1-z0>.001:box(m,(x,(a+b)/2,(z0+z1)/2),(.15,b-a,z1-z0),0)
    z=-7.1
    for z0,z1,y0,y1 in sorted(ops):
        seg(z,z0,0,H);seg(z0,z1,y1,H);seg(z0,z1,0,y0);z=z1
        box('White',(s*4.985,W,(z0+z)/2),(.0,.0,.0),0) if 0 else None
    seg(z,2.6,0,H)
def window(s,z0,z1,y0,y1):
    x=s*5.07;cz=(z0+z1)/2;w=z1-z0;h=y1-y0;cy=(y0+y1)/2
    quad('Out',(s*5.16,cy,cz),w,h,'+x' if s<0 else '-x')
    for y in(y0+.025,y1-.025,y1-.45):box('Alu',(x,y,cz),(.09,.05,w),.004)
    for z in(z0+.025,z1-.025):box('Alu',(x,cy,z),(.09,h,.05),.004)
    for z in(z0+w/3,z0+2*w/3):box('Alu',(x-s*.02,cy,z),(.04,h-.05,.042),.004)
    box('White',(s*4.985,y0-.015,cz),(.13,.03,w+.12),.006)
    box('Dark',(x-s*.045,cy-.2,z0+w/3),(.012,.08,.02),.003)
LW=[(-5.0,-3.0),(-2.4,-.5),(.2,2.0)];side(-1,[(a,b,1.12,2.75) for a,b in LW]);side(1,[(-5.0,-3.4,1.12,2.75),(-1.9,-.1,0,2.35),(.6,2.1,1.12,2.75)])
for a,b in LW:window(-1,a,b,1.12,2.75)
window(1,-5.0,-3.4,1.12,2.75);window(1,.6,2.1,1.12,2.75)
box('Wainscot',(0,W/2,2.575),(10.3,W,.15),0);box('Wall',(0,(W+H)/2,2.575),(10.3,H-W,.15),0);box('Wall',(0,H/2,-7.075),(10.3,H,.15),0)
# dado + skirting
for s,segs in((-1,[(-5.4,2.5)]),(1,[(-5.4,-1.96),(-.04,2.5)])):
    for a,b in segs:box('Grey',(s*4.99,.06,(a+b)/2),(.02,.12,b-a),.004)
box('Grey',(0,.06,2.49),(10,.12,.02),.004)
# glass double door (right wall)
quad('Out',(5.17,1.17,-1.0),1.8,2.35,'-x')
for z in(-1.93,-.07):box('Alu',(5.04,1.19,z),(.16,2.38,.07),.005)
box('Alu',(5.04,2.37,-1.0),(.16,.08,1.93),.005)
for zc in(-1.44,-.56):
    for z in(-.39,.39):box('Alu',(5.05,1.16,zc+z),(.05,2.28,.07),.005)
    for y,h in((.09,.14),(2.26,.08)):box('Alu',(5.05,y,zc),(.05,h,.72),.005)
    box('Glass',(5.05,1.19,zc),(.008,2.06,.72),0)
    z=zc+(.33 if zc<-1 else -.33);tube('Chrome',[(5.02,.85,z),(4.965,.85,z),(4.965,1.35,z),(5.02,1.35,z)],.013,12)
box('Dark',(4.55,.008,-1.0),(.75,.016,1.5),.005)
# ---- stage
cur[0]='Stage';Z=-5.4
for s in(-1,1):box('Wainscot',(s*4.3,W/2,Z-.1),(1.5,W,.2),.0);box('Wall',(s*4.3,(W+H)/2,Z-.1),(1.5,H-W,.2),0);box('DarkWood',(s*3.56,1.85,Z-.09),(.09,2.35,.25),.008);box('Grey',(s*4.3,.06,Z+.01),(1.4,.12,.02),.004)
box('Wall',(0,3.5,Z-.1),(7.1,1.0,.2),0);box('DarkWood',(0,3.03,Z-.09),(7.2,.09,.25),.008)
box('Wood',(0,.68,-6.18),(7.1,.05,1.66),.006);box('DarkWood',(0,.675,-5.355),(7.1,.08,.03),.008);box('Wood',(0,.32,-5.40),(7.02,.64,.03),0)
for i in range(-5,6):box('DarkWood',(i*.64,.32,-5.38),(.035,.62,.02),.004)
box('DarkWood',(0,.05,-5.375),(7.05,.1,.03),.004)
for k in range(3):box('Wood',(-2.5,.0875+.175*k,-4.70-.0-.25*k+.0),(1.2,.175,.26),.008);box('DarkWood',(-2.5,.17+.175*k,-4.565-.25*k),(1.21,.02,.02),.004)
box('Wood',(-2.5,.32,-5.33),(1.2,.6,.1),.004)
curtain(-3.5,3.5,.71,3.3,-6.85);curtain(-3.48,-2.35,.72,3.1,-5.72,.13,.06);curtain(2.35,3.48,.72,3.1,-5.72,.13,.06)
grid('Velvet',lambda u,v:(-3.5+7*u,2.68+.42*v+.05*(1-v)*abs(math.sin(u*pi*7)),-5.62+.03*math.sin(u*260)*(1.2-v*.5)),340,3,(12,.5))
grid('Banner',lambda u,v:(-3+6*u,2.42+.62*v-.03*math.sin(pi*u),-5.27+.012*math.sin(u*23+v)+.008*math.sin(u*51)),80,4,(1,1))
for s in(-1,1):
    tube('White',[(s*3,3.03,-5.27),(s*3.25,3.2,-5.29),(s*3.5,3.3,-5.38)],.004,6);tube('White',[(s*3,2.43,-5.27),(s*3.5,2.3,-5.39)],.004,6)
def speaker(x,y,z,w=.42,h=.68,d=.36,rot=0):
    box('Dark',(x,y+h/2,z),(w,h,d),.014,seg=3);
    for yy,r in((.30,.155),(.76,.075)):
        c=(x,y+h*yy,z+d/2+.002);cyl('Grey',c,r*w/.42,.012,28,.004,rot=(pi/2,0,0));cyl('Dark',(c[0],c[1],c[2]+.006),r*.86*w/.42,.012,28,.004,rot=(pi/2,0,0));cyl('Grey',(c[0],c[1],c[2]+.012),r*.35*w/.42,.012,20,.005,rot=(pi/2,0,0))
speaker(-2.0,.705,-5.72);speaker(2.0,.705,-5.72)
# lectern on stage
box('Wood',(.9,1.22,-6.0),(.6,1.02,.42),.012);box('DarkWood',(.9,1.75,-5.98),(.68,.04,.5),.01,rot=(.18,0,0));tube('Dark',[(.9,1.78,-6.05),(.9,1.92,-6.03),(.9,2.0,-5.95)],.006);cyl('Dark',(.9,2.02,-5.93),.018,.05,14,.006,rot=(.9,0,0))
# clock
cyl('Dark',(0,3.55,Z+.018),.20,.036,48,.008,rot=(pi/2,0,0));bm=bmesh.new();L=bm.loops.layers.uv.verify();f=bm.faces.new([bm.verts.new((.185*math.cos(i*pi/24),-Z-.0375,3.55+.185*math.sin(i*pi/24))) for i in range(48)])
for l in f.loops:l[L].uv=(l.vert.co.x/.37*.98+.5,(l.vert.co.z-3.55)/.37*.98+.5)
put(bm,'Clock',(0,0,0),uv=False)
for m,x in(('Poster1',-4.55),('Poster2',4.62)):box('White',(x,2.0,Z+.004),(.56,.795,.006),.001);quad(m,(x,2.0,Z+.0085),.55,.785,'+z')
# AC on left proscenium panel
box('White',(-4.25,3.2,Z+.11),(1.0,.30,.22),.03,seg=3);box('Grey',(-4.25,3.075,Z+.2),(.9,.02,.05),.004);box('Alu',(-4.25,3.2,Z+.2215),(.92,.004,.004),0);tube('White',[(-3.78,3.15,Z+.05),(-3.7,3.15,Z+.05),(-3.7,3.95,Z+.05)],.03,12)
# ---- ceiling items
cur[0]='Fix';TB=[(x,z) for x in(-2.4,2.4) for z in(-4.6,-2.15,.3)]
for x,z in TB:
    box('White',(x,3.62,z),(1.28,.05,.20),.008);
    for d in(-.055,.055):cyl('LED',(x,3.577,z+d),.014,1.18,12,.002,rot=(0,0,pi/2))
    for e in(-.61,.61):box('White',(x+e,3.58,z),(.03,.05,.18),.005)
    for e in(-.45,.45):tube('Alu',[(x+e,3.64,z),(x+e,4,z)],.005,6)
def cfan(x,z,a0):
    tube('White',[(x,4,z),(x,3.52,z)],.014,10);lathe('White',(x,3.32,z),[(0,0),(.07,.005),(.12,.04),(.12,.10),(.07,.15),(.03,.2),(0,.2)]);cyl('White',(x,3.96,z),.06,.08,20,.01)
    for k in range(3):
        a=a0+k*2*pi/3;box('Alu',(x+.18*math.cos(a),3.375,z-.18*math.sin(a)),(.2,.008,.04),.002,rot=(0,a,0));box('White',(x+.47*math.cos(a),3.375,z-.47*math.sin(a)),(.5,.008,.13),.003,rot=(.2,a,0))
cfan(0,-4.6,.3);cfan(0,-2.15,1.1);cfan(0,.3,.7)
def wfan(s,z,y=3.12):
    X=s*4.62;box('White',(s*4.97,y-.12,z),(.06,.2,.12),.012);tube('White',[(s*4.95,y-.12,z),(s*4.8,y-.12,z),(s*4.76,y,z)],.016,10);cyl('White',(s*4.74,y,z),.07,.16,24,.02,rot=(0,0,pi/2))
    for r_,dx in((.22,.0),(.225,.03*s),(.22,.06*s),(.15,-.025*s),(.08,-.03*s),(.15,.075*s)):tube('Chrome',[(X+dx,y+r_*math.cos(i*pi/14),z+r_*math.sin(i*pi/14)) for i in range(29)],.0025 if r_<.2 else .004,5)
    for i in range(30):
        c,q=math.cos(i*pi/15),math.sin(i*pi/15);tube('Chrome',[(X-.03*s,y+.05*c,z+.05*q),(X-.025*s,y+.15*c,z+.15*q),(X,y+.22*c,z+.22*q),(X+.06*s,y+.22*c,z+.22*q),(X+.08*s,y+.1*c,z+.1*q)],.0014,4)
    cyl('Blue',(X-.03*s,y,z),.05,.012,24,.004,rot=(0,0,pi/2))
    for k in range(3):a=k*2*pi/3+.5;box('Blue',(X+.03*s,y+.115*math.cos(a),z+.115*math.sin(a)),(.008,.17,.11),.004,rot=(a,.0,0))
for s,z in((-1,-2.7),(-1,-.15),(1,-2.65),(1,.25)):wfan(s,z)
# conduit
for s in(-1,1):tube('White',[(s*4.98,3.45,-5.38),(s*4.98,3.45,2.48)],.012,8)
for s,z in((-1,-2.7),(1,-2.65),(1,.25)):tube('White',[(s*4.98,3.45,z+.1),(s*4.98,1.3,z+.1)],.010,8);box('White',(s*4.985,1.27,z+.1),(.03,.12,.08),.004);box('Grey',(s*4.968,1.27,z+.1),(.008,.05,.03),.002)
# ---- notice board
quad('Board',(4.972,1.70,-2.62),1.0,.8,'-x');box('Wood',(4.987,1.70,-2.62),(.024,.8,1.0),0)
for y in(-.41,.41):box('Alu',(4.98,1.70+y,-2.62),(.04,.03,1.05),.004)
for z in(-.51,.51):box('Alu',(4.98,1.70,-2.62+z),(.04,.82,.03),.004)
# ---- stools
cur[0]='Stools'
def stool(x,z,m,rot=0,y=0):
    c,s=math.cos(rot),math.sin(rot);P=lambda a,b:(x+a*c+b*s,z-a*s+b*c)
    box(m,(x,y+.442,z),(.30,.022,.30),.010,rot=(0,rot,0));cyl('Dark',(x,y+.4535,z),.017,.001,12,0)
    for a,b,w,d in((0,.139,.28,.012),(0,-.139,.28,.012),(.139,0,.012,.28),(-.139,0,.012,.28)):p=P(a,b);box(m,(p[0],y+.405,p[1]),(w,.07,d),.003,rot=(0,rot,0),seg=1);p=P(a*1.13,b*1.13);box(m,(p[0],y+.19,p[1]),(w if w>.1 else .008,.03,d if d>.1 else .008),.002,rot=(0,rot,0),seg=1)
    for a in(-1,1):
        for b in(-1,1):
            p=P(a*.147,b*.147);q=P(a*.128,b*.128);t=P(a*.168,b*.168)
            bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
            for v in bm.verts:
                k=v.co.z+.5;w=.028+.024*k;v.co=((a*(.165-.032*k)+v.co.x*w),-(b*(.165-.032*k))+v.co.y*w,.43*k)
            bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.005,segments=1,affect='EDGES');put(bm,m,(x,y,z),(0,rot,0))
for r_ in range(3):
    for k in range(5):
        if (r_,k) in((2,4),):continue
        for sd in((-1,1) if k<4 else (-1,)):
            stool(sd*(1.25+.52*k if sd<0 else 1.15+.52*k)+random.uniform(-.05,.05),-4.25+.68*r_+random.uniform(-.05,.05) if sd<0 else -4.45+.6*r_+random.uniform(-.04,.04),'Red' if (r_+k)%2 else 'Blue',random.uniform(-.25,.25)) if not(sd>0 and r_==2) else None
for i in range(7):stool(-4.55,.95,'Red' if i<4 else 'Blue',.05*(i%3),.055*i)
for i in range(5):stool(-4.15,1.0,'Blue',.04*(i%3),.055*i)
stool(3.0,-2.95,'Blue',.1)
# ---- registration table (2.9,-2.2)
cur[0]='Reg';tx,tz=2.9,-2.15;tw,td=1.6,.6;TT=.752
box('Cloth',(tx,.745,tz),(tw+.012,.014,td+.012),.006)
per=[];N=220;PL=2*(tw+td)
def drop(u,v):
    s=u*PL;hw,hd=tw/2+.005,td/2+.005
    if s<tw:p=(-hw+s*2*hw/tw,hd);n=(0,1)
    elif s<tw+td:p=(hw,hd-(s-tw)*2*hd/td);n=(1,0)
    elif s<2*tw+td:p=(hw-(s-tw-td)*2*hw/tw,-hd);n=(0,-1)
    else:p=(-hw,-hd+(s-2*tw-td)*2*hd/td);n=(-1,0)
    n=[(1 if q>0 else -1)*max(0,(abs(q)-(h-.05))/.05) for q,h in zip(p,(hw,hd))];ln=math.hypot(*n) or 1;n=[q/ln for q in n]
    o=(1-v)*(.022+.022*math.sin(u*2*pi*21+1.2*math.sin(u*40)));return(tx+p[0]+n[0]*o,.10+.642*v,tz+p[1]+n[1]*o)
grid('Cloth',drop,N,5,(PL/.5,1.3))
for i,(x,z,r_) in enumerate(((-.12,.12,.05),(.14,.13,-.08),(.17,.12,.1))):flat('Form',(tx+x,TT+.001+.001*i,tz+z),.21,.297,r_)
box('Paper',(tx+.42,TT+.018,tz+.08),(.21,.036,.297),.001,rot=(0,.06,0));flat('Form',(tx+.42,TT+.0372,tz+.08),.205,.29,.06)
for x,z,r_,m in((-.1,.02,.6,'Blue'),(.13,.16,1.1,'Dark'),(.2,.02,-.4,'Red')):cyl(m,(tx+x,TT+.009,tz+z),.0045,.14,10,.001,rot=(0,r_,pi/2))
cyl('Grey',(tx+.18,TT+.05,tz-.17),.036,.10,20,.004)
for i in range(4):cyl(('Blue','Red','Dark','Yellow')[i],(tx+.18+.012*(i-1.5),TT+.11,tz-.17+.008*(i%2)),.0045,.14,8,.001,rot=(.12*(i%2),0,.1*(i-1.5)))
# vaccine cooler
bx=tx-.52;box('Blue',(bx,TT+.135,tz),(.42,.27,.30),.025,seg=3);box('White',(bx,TT+.295,tz),(.44,.055,.32),.018,seg=3);box('White',(bx,TT+.13,tz+.152),(.2,.09,.004),.002);box('Blue',(bx,TT+.15,tz+.155),(.16,.012,.003),0);box('Grey',(bx,TT+.118,tz+.155),(.13,.006,.003),0)
tube('White',[(bx-.225,TT+.2,tz),(bx-.23,TT+.36,tz),(bx-.19,TT+.385,tz),(bx+.19,TT+.385,tz),(bx+.23,TT+.36,tz),(bx+.225,TT+.2,tz)],.009,10)
# ink pad, bottle, calc
box('White',(tx+.66,TT+.09,tz-.1),(.09,.18,.09),.02,seg=3);cyl('Blue',(tx+.66,TT+.195,tz-.1),.014,.03);box('Dark',(tx+.66,TT+.01,tz+.12),(.10,.018,.15),.005)
# ---- folded tables + folding chairs along left wall
cur[0]='Stack'
for i in range(4):
    a=.13;x=-4.80+.062*i;box('HDPE',(x,.39,-1.55),(.035,.76,1.8),.010,rot=(0,0,a),seg=3)
    for z in(-2.2,-.9):tube('Steel',[(x+.028+.33*a,.08,z),(x+.028-.27*a,.68,z)],.012,8)
def fchair(z):
    y0=.12
    for s in(-1,1):tube('Alu',[(-4.62+s*.21,y0,z+.02),(-4.62+s*.21,y0+.82,z-.02)],.011,8);tube('Alu',[(-4.62+s*.185,y0+.03,z-.012),(-4.62+s*.185,y0+.62,z+.012)],.010,8)
    tube('Alu',[(-4.83,y0+.82,z-.02),(-4.80,y0+.86,z-.02),(-4.44,y0+.86,z-.02),(-4.41,y0+.82,z-.02)],.011,8);tube('Alu',[(-4.83,y0+.05,z+.02),(-4.41,y0+.05,z+.02)],.009,6)
    box('Grey',(-4.62,y0+.73,z-.018),(.40,.2,.012),.005);box('Grey',(-4.62,y0+.36,z),(.36,.38,.018),.008)
for i in range(11):fchair(-3.95+.06*i)
box('Dark',(-4.62,.09,-3.65),(.50,.03,.85),.006)
for x in(-4.82,-4.42):
    for z in(-4.0,-3.3):cyl('Dark',(x,.037,z),.037,.03,16,.005,rot=(0,0,pi/2))
for z in(-4.05,-3.25):tube('Steel',[(-4.85,.1,z),(-4.85,1.05,z),(-4.39,1.05,z),(-4.39,.1,z)],.014,10)
# ---- water dispenser
cur[0]='Props';wx,wz=-4.05,-5.12
box('White',(wx,.5,wz),(.32,1.0,.33),.02,seg=3);box('Grey',(wx,.80,wz+.166),(.24,.22,.006),.004);box('Dark',(wx,.70,wz+.19),(.22,.015,.06),.004)
for d,m in((-.05,'Red'),(.05,'Blue')):box(m,(wx+d,.86,wz+.185),(.03,.045,.04),.006)
lathe('Bottle',(wx,1.0,wz),[(.03,0),(.05,.02),(.13,.07),(.135,.1),(.13,.16),(.135,.2),(.135,.34),(.12,.38),(0,.39)],28)
# karaoke cabinet
kx,kz=4.2,-5.05
box('DarkWood',(kx,.75,kz),(.78,1.5,.5),.015,seg=3);box('Dark',(kx,1.13,kz+.25),(.70,.46,.02),.008);quad('Ktv',(kx,1.13,kz+.2612),.62,.38,'+z')
box('Alu',(kx,.80,kz+.27),(.70,.12,.05),.008,rot=(-.3,0,0))
for i in range(8):cyl(('Red','White','White','Yellow')[i%4],(kx-.26+.074*i,.815,kz+.298),.014,.012,12,.003,rot=(pi/2-.3,0,0))
for d in(-.18,.18):cyl('Dark',(kx+d,.42,kz+.252),.14,.012,28,.004,rot=(pi/2,0,0));cyl('Grey',(kx+d,.42,kz+.258),.05,.012,20,.005,rot=(pi/2,0,0))
for d in(-.1,.1):cyl('Dark',(kx+d,1.52,kz+.1),.012,.16,12,.003,rot=(pi/2,.3,0));bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.024);put(bm,'Chrome',(kx+d,1.526,kz+.19))
# extinguisher right wall just past the door
def ext(x,z):
    lathe('Red',(x,.03,z),[(0,0),(.07,0),(.075,.01),(.075,.36),(.06,.41),(.025,.44),(.025,.46),(0,.46)],28);cyl('Dark',(x,.50,z),.02,.05);box('Dark',(x-.02,.54,z),(.13,.014,.022),.004,rot=(0,0,.25));box('Chrome',(x-.02,.515,z),(.11,.01,.02),.003)
    tube('Dark',[(x+.02,.49,z),(x+.03,.5,z+.05),(x+.02,.4,z+.10),(x+.01,.2,z+.095)],.010,8);cyl('Dark',(x+.01,.17,z+.094),.018,.09,14,.003,r2=.011);box('Paper',(x-.0735,.23,z),(.004,.15,.08),.001);cyl('Dark',(x,.015,z),.09,.03,28,.004)
ext(4.82,-2.12)
box('White',(4.99,1.25,-2.0+3.0*0-.0),(.0011,.0011,.0011),0)
# trash/cable: extension reel on floor by stage
tube('Dark',[(2.0,.72,-5.5),(2.05,.71,-5.34),(2.05,.02,-5.3),(2.6,.012,-5.15),(3.4,.012,-5.2),(3.85,.012,-5.1)],.006,6)
# ---- work table
cur[0]='ExamTable'
box('HDPE',(0,.7925,0),(1.35,.035,.65),.012,seg=4);box('Mat',(0,.815,0),(1.29,.010,.59),.003)
for z in(-.27,.27):box('Steel',(0,.762,z),(1.14,.028,.022),.004)
for s in(-1,1):
    X=s*.50;tube('Steel',[(X,.765,-.25),(X,.765,.25)],.013,12)
    for z in(-.25,.25):tube('Steel',[(X,.765,z),(X+s*.02,.02,z)],.0135,14);cyl('Dark',(X+s*.02,.0175,z),.019,.035,16,.004)
    for y in(.17,):tube('Steel',[(X+s*.0165,y,-.25),(X+s*.0165,y,.25)],.011,10)
    tube('Steel',[(X+s*.008,.45,-.03),(s*.16,.755,-.03)],.008,8);tube('Steel',[(X+s*.008,.45,.03),(s*.16,.755,.03)],.008,8);tube('Steel',[(X+s*.008,.45,-.25),(X+s*.008,.45,.25)],.010,10);box('Steel',(s*.16,.758,0),(.05,.03,.12),.004)
box('Steel',(0,.768,0),(.4,.014,.09),.003)
bd=R.split("# ---- build")[1].split("# ---- render check")[0].replace('assets/room.glb','assets/room_hall.glb').replace('export_tangents=True','export_tangents=False').replace("'Screen','Sky'","'Ktv','Out','Board','Form','Banner'")
bd=bd.replace("p.use_smooth=True","p.use_smooth=not(m in('Wall','Wainscot','Floor') or (m=='Ceil'))").replace("if not m.startswith((","if not m.startswith(('Wall','Wainscot','Floor','Ceil',")
exec(bd)
S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.max_bounces=4
S.cycles.use_denoising=True;S.view_settings.view_transform='AgX';S.render.resolution_x=640;S.render.resolution_y=360
def al(p,sx,sy,e,d,c=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=c;o=bpy.data.objects.new('l',l);o.location=(p[0],-p[2],p[1]);o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;S.collection.objects.link(o)
for x,z in TB:al((x,3.54,z),1.1,.15,45,(0,0,-1))
for a,b in LW:al((-4.95,1.93,(a+b)/2),1.8,1.5,60,(1,0,-.35),(.95,.98,1))
al((4.95,1.93,-4.2),1.5,1.5,45,(-1,0,-.35));al((4.9,1.2,-1),1.7,2.1,60,(-1,0,-.2))
cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);S.collection.objects.link(c);S.camera=c;cd.clip_start=.01
dg=bpy.context.evaluated_depsgraph_get()
for X_ in(0,.3):
    for Y_ in(3.35,3.4):print('FAN',S.ray_cast(dg,Vector((X_,2.5,Y_)),Vector((0,1,0)))[0:5])
for X_ in(0,):
    for Z_ in(-2.2,-2.4,-2.6):print('RAY',X_,Z_,[ (h[4].name,tuple(round(q,3) for q in h[1])) for h in [S.ray_cast(dg,Vector((X_,-Z_,1.5)),Vector((0,0,-1)))] if h[0]])
for n,p,t,fv in(('close',(.6,1.7,-1.6),(0,3.3,-4.6),60),('main',(0,1.68,.8),(0,1.15,-2),95),('left',(1.2,1.68,.8),(-4.5,1.3,-3),85),('right',(-1.2,1.68,.8),(4.5,1.4,-3),85)):
    if len(sys.argv)>1 and n not in sys.argv[1:]:continue
    cd.angle=math.radians(fv);c.location=(p[0],-p[2],p[1]);c.rotation_euler=(Vector((t[0],-t[2],t[1]))-c.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/home/claude/env_hall/{n}.png';bpy.ops.render.render(write_still=True)
