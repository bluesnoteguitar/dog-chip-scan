import bpy,bmesh,math,sys,os
from mathutils import Matrix,Vector,Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
X='/home/claude/env/tex/';S=bpy.context.scene
M={};UV={}
def mat(n,col=(1,1,1),r=.5,m=0,tex=None,rt=None,nt=None,ns=1,scale=1,em=0,alpha=1,ecol=None):
    k=bpy.data.materials.new(n);k.use_nodes=True;t=k.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    def im(f,nc):
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(X+f+'.jpg',check_existing=True)
        if nc:i.image.colorspace_settings.name='Non-Color'
        return i
    if tex:
        i=im(tex,0);t.links.new(i.outputs[0],b.inputs['Base Color'])
        if em:t.links.new(i.outputs[0],b.inputs['Emission Color'])
    if rt:
        i=im(rt,1);s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(i.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness'])
    if nt:
        i=im(nt,1);s=t.nodes.new('ShaderNodeNormalMap');s.inputs[0].default_value=ns;t.links.new(i.outputs[0],s.inputs['Color']);t.links.new(s.outputs[0],b.inputs['Normal'])
    if em:
        b.inputs['Emission Strength'].default_value=em
        if not tex:b.inputs['Emission Color'].default_value=(*(ecol or col),1)
    if alpha<1:b.inputs['Alpha'].default_value=alpha;k.surface_render_method='BLENDED'
    k.use_backface_culling=False;M[n]=k;UV[n]=scale
mat('Floor',tex='floor',rt='floor_r',nt='floor_n',scale=1.2)
mat('Wall',tex='wall',r=.82,nt='wall_n',ns=.8,scale=1.0)
mat('Wainscot',tex='green',r=.45,nt='wall_n',ns=.5,scale=1.0)
mat('Steel',tex='steel',rt='steel_r',nt='steel_n',m=1,scale=.6)
mat('Wood',tex='wood',r=.42,scale=1.0);mat('Mat',tex='mat',rt='mat_r',nt='mat_n',scale=.16)
mat('Laminate',(.80,.81,.79),.35,nt='wall_n',ns=.15);mat('CounterTop',(.30,.32,.33),.28,nt='wall_n',ns=.2)
mat('Alu',(.66,.67,.68),.38,1);mat('Chrome',(.82,.83,.84),.14,1);mat('White',(.85,.85,.83),.42);mat('Ceil',(.88,.88,.86),.9,nt='wall_n',ns=.8)
mat('Grey',(.42,.44,.45),.5);mat('Dark',(.03,.032,.035),.45);mat('Red',(.62,.05,.03),.4);mat('Yellow',(.85,.60,.05),.4)
mat('Blue',(.07,.25,.50),.45);mat('Teal',(.06,.36,.36),.4);mat('Paper',(.88,.87,.82),.85);mat('Cotton',(.93,.93,.92),1)
mat('Glass',(.85,.93,.94),.06,alpha=.28);mat('Liquid',(.45,.68,.88),.1,alpha=.6);mat('Amber',(.35,.13,.02),.12,alpha=.88)
mat('Blind',(.86,.86,.82),.5);mat('LED',(1,.98,.94),.5,em=3.5);mat('Sky',tex='sky',r=.6,em=1.8)
mat('Poster1',tex='poster1',r=.32);mat('Poster2',tex='poster2',r=.32);mat('Clock',tex='clock',r=.3);mat('Screen',tex='screen',r=.2,em=.9)
B={}  # (group,mat)->bmesh
cur=['Room']
def put(bm,m,loc,rot=(0,0,0),uv=True):
    # bm local axes are godot axes already converted; loc godot
    if uv:
        L=bm.loops.layers.uv.verify();s=UV[m]
    e=Euler((rot[0],-rot[2],rot[1]),'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(bm,matrix=Matrix.Translation((loc[0],-loc[2],loc[1]))@e,verts=bm.verts)
    if uv:
        bm.normal_update()
        for f in bm.faces:
            n=f.normal;a=max(range(3),key=lambda i:abs(n[i]))
            for l in f.loops:
                c=l.vert.co;l[L].uv=((c.z,c.y*1.6) if a==0 and m=='Wood' else (c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y));l[L].uv/=s
    me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free()
    B.setdefault((cur[0],m),bmesh.new()).from_mesh(me);bpy.data.meshes.remove(me)
def box(m,c,s,b=.004,rot=(0,0,0),seg=2):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(s[0],s[2],s[1]),verts=bm.verts)
    b=min(b,min(s)*.45)
    if b>0:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
    put(bm,m,c,rot)
def cyl(m,c,r,h,n=20,b=.002,rot=(0,0,0),r2=None):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if b>0:
        ed=[e for e in bm.edges if any(len(f.verts)>4 for f in e.link_faces)];bmesh.ops.bevel(bm,geom=ed,offset=min(b,r*.4,h*.4),segments=2,profile=.5,affect='EDGES')
    put(bm,m,c,rot)
def lathe(m,c,pf,n=24):
    bm=bmesh.new();V=[bm.verts.new((r,0,y)) for r,y in pf];E=[bm.edges.new((V[i],V[i+1])) for i in range(len(V)-1)]
    bmesh.ops.spin(bm,geom=V+E,cent=(0,0,0),axis=(0,0,1),angle=2*math.pi,steps=n)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);put(bm,m,c)
def tube(m,pts,r,n=8):
    P=[Vector((x,-z,y)) for x,y,z in pts];bm=bmesh.new();rings=[]
    up=None
    for i,p in enumerate(P):
        t=((P[min(i+1,len(P)-1)]-p).normalized()+(p-P[max(i-1,0)]).normalized()).normalized()
        if up is None:up=t.orthogonal()
        a=(up-t*up.dot(t)).normalized();up=a;b=t.cross(a)
        rings.append([bm.verts.new(p+(a*math.cos(k*2*math.pi/n)+b*math.sin(k*2*math.pi/n))*r) for k in range(n)])
    for A,C in zip(rings,rings[1:]):
        for k in range(n):bm.faces.new((A[k],A[(k+1)%n],C[(k+1)%n],C[k]))
    put(bm,m,(0,0,0))
def quad(m,c,w,h,face,uv01=True):
    # face: '+z','+x','-x' godot direction it looks at
    u={'+z':(1,0,0),'+x':(0,0,-1),'-x':(0,0,1),'-z':(-1,0,0)}[face];bm=bmesh.new();L=bm.loops.layers.uv.verify();vs=[]
    for a,b in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
        x,y,z=c[0]+u[0]*a*w,c[1]+b*h,c[2]+u[2]*a*w;vs.append(bm.verts.new((x,-z,y)))
    f=bm.faces.new(vs)
    for l,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[L].uv=q
    put(bm,m,(0,0,0),uv=False)
def arc(c,r,a0,a1,n,pl='xy'):
    o=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n;u,v=r*math.cos(a),r*math.sin(a);o.append((c[0]+u,c[1]+v,c[2]) if pl=='xy' else (c[0],c[1]+v,c[2]+u))
    return o
pi=math.pi
# ---- shell
box('Floor',(0,-.05,-.05),(4.8,.1,4.1),0);box('Ceil',(0,2.75,-.05),(4.8,.1,4.1),0)
W=1.05
def wall(cx,cz,sx,sz,y0,y1,m):box(m,(cx,(y0+y1)/2,cz),(sx,y1-y0,sz),0)
wx0,wx1,wy0,wy1=-.62,.74,1.18,2.12
wall(0,-2.05,4.8,.1,0,W,'Wainscot');wall(0,-2.05,4.8,.1,W,wy0,'Wall');wall(0,-2.05,4.8,.1,wy1,2.7,'Wall')
wall((-2.4+wx0)/2,-2.05,wx0+2.4,.1,wy0,wy1,'Wall');wall((2.4+wx1)/2,-2.05,2.4-wx1,.1,wy0,wy1,'Wall')
for sx in(-2.35,2.35):wall(sx,-.05,.1,3.9,0,W,'Wainscot');wall(sx,-.05,.1,3.9,W,2.7,'Wall')
wall(0,1.95,4.8,.1,0,W,'Wainscot');wall(0,1.95,4.8,.1,W,2.7,'Wall')
for c,s in(((0,W,-1.992),(4.6,.035,.016)),((-2.292,W,-.05),(.016,.035,3.9)),((2.292,W,-.05),(.016,.035,3.9)),((0,W,1.892),(4.6,.035,.016))):box('White',c,s,.004)
for c,s in(((0,.05,-1.99),(4.6,.1,.02)),((-2.29,.05,-.05),(.02,.1,3.9)),((2.29,.05,-.62),(.02,.1,2.7)),((2.29,.05,1.6),(.02,.1,.6)),((0,.05,1.89),(4.6,.1,.02))):box('Grey',c,s,.005)
for i in range(-3,5):box('White',(i*.6-.3,2.696,-.05),(.024,.012,3.9),.002)
for i in range(-3,4):box('White',(0,2.695,i*.6-.05),(4.6,.012,.024),.002)
for lx,lz in((-.7,0),(.9,-.2)):
    box('LED',(lx,2.682,lz),(1.16,.012,.26),.002)
    for d in(-.145,.145):box('Alu',(lx,2.68,lz+d),(1.22,.026,.03),.004)
    for d in(-.595,.595):box('Alu',(lx+d,2.68,lz),(.03,.026,.3),.004)
# ---- window
quad('Sky',((wx0+wx1)/2,(wy0+wy1)/2,-2.07),wx1-wx0,wy1-wy0,'+z')
ww=wx1-wx0;cx=(wx0+wx1)/2;cy=(wy0+wy1)/2
for y in(wy0+.02,wy1-.02):box('Alu',(cx,y,-2.02),(ww,.045,.07),.004)
for x in(wx0+.02,cx,wx1-.02):box('Alu',(x,cy,-2.02),(.045,wy1-wy0,.06),.004)
box('White',(cx,wy0-.015,-1.975),(ww+.1,.03,.09),.006)
box('Blind',(cx,wy1-.02,-1.955),(ww+.04,.05,.05),.006)
n=26
for i in range(n):box('Blind',(cx,wy1-.065-i*.031,-1.955),(ww+.02,.0016,.026),0,rot=(math.radians(48),0,0))
box('Blind',(cx,wy1-.065-n*.031,-1.955),(ww+.02,.016,.028),.004)
for x in(-.4,.06,.52):box('White',(x,wy1-.46,-1.941),(.002,.84,.002),0)
tube('White',[(wx1-.06,wy1-.03,-1.925),(wx1-.055,1.75,-1.922),(wx1-.06,1.45,-1.925)],.004,6)
# ---- counter x -1.5..2.28
x0,x1=-1.5,2.28;cw=x1-x0;ccx=(x0+x1)/2
box('Dark',(ccx,.05,-1.76),(cw-.02,.1,.44),.003);box('Laminate',(ccx,.46,-1.735),(cw,.72,.50),.004)
sx=-.98;top=.86
# top with sink hole (0.5 x 0.34 at sx)
hx0,hx1,hz0,hz1=sx-.25,sx+.25,-1.86,-1.52
box('CounterTop',((x0-.01+hx0)/2,top,-1.725),(hx0-x0+.01,.04,.55),.006);box('CounterTop',((hx1+x1)/2,top,-1.725),(x1-hx1,.04,.55),.006)
box('CounterTop',(sx,top,(-2.0+hz0)/2),(.5,.04,hz0+2.0),.004);box('CounterTop',(sx,top,(hz1-1.45)/2),(.5,.04,-1.45-hz1),.004)
box('CounterTop',(ccx,.92,-1.99),(cw,.08,.018),.004)
for c,s in(((sx,.70,-1.69),(.5,.008,.34)),((hx0+.004,.79,-1.69),(.008,.18,.34)),((hx1-.004,.79,-1.69),(.008,.18,.34)),((sx,.79,hz0+.004),(.5,.18,.008)),((sx,.79,hz1-.004),(.5,.18,.008))):box('Steel',c,s,.002)
for c,s in(((sx,.883,hz0-.008),(.55,.007,.03)),((sx,.883,hz1+.008),(.55,.007,.03)),((hx0-.01,.883,-1.69),(.03,.007,.36)),((hx1+.01,.883,-1.69),(.03,.007,.36))):box('Steel',c,s,.003)
cyl('Chrome',(sx,.706,-1.69),.035,.006)
cyl('Chrome',(sx,.895,-1.92),.026,.03);tube('Chrome',[(sx,.9,-1.92),(sx,1.1,-1.92)]+arc((sx,1.1,-1.84),.08,pi,0,10,'yz')+[(sx,1.05,-1.76)],.011,12);tube('Chrome',[(sx+.02,.93,-1.92),(sx+.06,.95,-1.91),(sx+.10,.985,-1.90)],.007)
nd=7;dw=cw/nd
for i in range(nd):
    X0=x0+dw*(i+.5)
    if i in(3,6):
        for y,h in((.72,.19),(.505,.21),(.25,.27)):
            box('Laminate',(X0,y,-1.478),(dw-.008,h-.006,.018),.003);tube('Chrome',[(X0-.06,y+.03,-1.469),(X0-.06,y+.03,-1.445),(X0+.06,y+.03,-1.445),(X0+.06,y+.03,-1.469)],.005)
    else:
        box('Laminate',(X0,.465,-1.478),(dw-.008,.70,.018),.003);sg=1 if i%2==0 else -1;X=X0+sg*(dw/2-.05)
        tube('Chrome',[(X,.76,-1.469),(X,.76,-1.445),(X,.62,-1.445),(X,.62,-1.469)],.005)
# wall cabinets
a0,a1=.98,2.28;box('Laminate',((a0+a1)/2,1.93,-1.84),(a1-a0,.66,.32),.004)
for i in range(3):
    w=(a1-a0)/3;X=a0+w*(i+.5);box('Laminate',(X,1.93,-1.672),(w-.008,.645,.018),.003);X+=(w/2-.045)*(1 if i%2==0 else -1);tube('Chrome',[(X,1.75,-1.663),(X,1.75,-1.64),(X,1.63,-1.64),(X,1.63,-1.663)],.005)
box('Wood',((a0+a1)/2,1.588,-1.84),(a1-a0+.01,.022,.33),.003)
for i,X in enumerate((1.1,1.34,1.6)):box(('Paper','Blue','White')[i],(X,2.32,-1.83),(.22,.12+.03*i,.24),.004,rot=(0,.08*(i-1),0))
# ---- counter items
T=.88
def spray(x,z,liq,cap,h=.17):
    lathe(liq,(x,T,z),[(0,.002),(.031,.002),(.034,.008),(.034,h*.68),(.030,h*.8),(.015,h*.92),(.013,h)]);cyl(cap,(x,T+h+.012,z),.016,.026)
    box(cap,(x,T+h+.04,z+.012),(.022,.03,.06),.006);box(cap,(x,T+h+.018,z+.035),(.012,.045,.008),.003,rot=(-.35,0,0));box('Paper',(x,T+h*.36,z+.0335),(.042,.07,.003),.001)
spray(-.52,-1.72,'Liquid','White');spray(-.42,-1.78,'White','Red',.19);spray(-.60,-1.83,'White','Teal',.18)
def jar(x,z,fill):
    lathe('Glass',(x,T,z),[(0,.002),(.05,.002),(.054,.01),(.054,.13),(.05,.14)]);cyl('Steel',(x,T+.149,z),.055,.02,28,.005);lathe('Steel',(x,T+.158,z),[(.006,0),(.006,.01),(.013,.018),(.010,.028),(0,.03)],14)
    import random;random.seed(int(x*100))
    for k in range(16):
        r=.031*math.sqrt(random.random());a=random.random()*6.28;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.0165)
        for v in bm.verts:v.co*=random.uniform(.93,1.07)
        put(bm,fill,(x+r*math.cos(a),T+.02+.0062*k,z+r*math.sin(a)))
jar(-.24,-1.77,'Cotton');jar(-.10,-1.81,'Cotton')
for i,(X,c) in enumerate(((.10,'Amber'),(.17,'Amber'),(.235,'White'))):
    lathe(c,(X,T,-1.84),[(0,.002),(.024,.002),(.027,.006),(.027,.075),(.014,.092),(.013,.10)]);cyl('White' if c=='Amber' else 'Blue',(X,T+.108,-1.84),.016,.022);box('Paper',(X,T+.042,-1.8135),(.034,.042,.002),.0005)
box('Steel',(.17,T+.012,-1.62),(.30,.018,.19),.008);box('Dark',(.17,T+.0215,-1.62),(.26,.002,.15),.0005)
for i in range(3):cyl('White',(.12+.035*i,T+.029,-1.61),.006,.10,12,.001,rot=(pi/2,0,0));cyl('Blue',(.12+.035*i,T+.029,-1.55),.004,.025,10,.001,rot=(pi/2,0,0))
# monitor + keyboard
mx=.66
box('Dark',(mx,T+.007,-1.75),(.22,.014,.17),.006);box('Dark',(mx,T+.09,-1.80),(.05,.17,.025),.006);box('Dark',(mx,T+.255,-1.765),(.52,.31,.032),.007);quad('Screen',(mx,T+.26,-1.7483),.495,.278,'+z')
box('Dark',(mx,T+.010,-1.56),(.42,.016,.13),.005)
for r_ in range(4):
    for k in range(13):box('Grey',(mx-.186+k*.031,T+.021,-1.603+r_*.029),(.026,.007,.024),0)
box('Dark',(mx+.28,T+.014,-1.55),(.058,.026,.095),.012,seg=3)
# files
fy=T
for i,(h,c) in enumerate(((.022,'Blue'),(.012,'Paper'),(.018,'Yellow'),(.010,'Paper'),(.026,'Teal'),(.008,'Paper'))):box(c,(1.17,fy+h/2,-1.72),(.22,h,.30),.0015,rot=(0,(.05,-.07,.02,.10,-.04,.06)[i],0));fy+=h
for i,c in enumerate(('Blue','Red','Blue','Teal','Yellow','Blue')):
    box(c,(1.44+i*.052,T+.15,-1.84),(.046,.30,.25),.003);box('Paper',(1.44+i*.052,T+.2,-1.7145),(.03,.1,.002),.0005)
# printer / microscope-ish box
box('White',(2.03,T+.11,-1.76),(.36,.2,.34),.018,seg=3);box('Dark',(2.03,T+.09,-1.588),(.28,.03,.012),.003);box('Paper',(2.03,T+.082,-1.54),(.21,.002,.13),0)
# glove boxes wall rack
for i,c in enumerate(('Blue','Teal','White')):
    y=1.25+i*.13;box(c,(.875,y,-1.955),(.24,.12,.085),.003);cyl('Dark',(.875,y,-1.9125),.04,.003,24,.0005,rot=(pi/2,0,0));box('Cotton',(.88,y,-1.905),(.045,.03,.02),.008,rot=(.4,.2,.5))
# sharps box + soap
box('Yellow',(-1.36,T+.10,-1.80),(.15,.20,.13),.012,seg=3);box('Red',(-1.36,T+.213,-1.80),(.155,.03,.135),.008);box('Dark',(-1.36,T+.2295,-1.80),(.07,.003,.03),.001);box('Paper',(-1.36,T+.1,-1.734),(.09,.08,.002),.0005)
box('White',(-.80,1.20,-1.955),(.10,.19,.085),.015,seg=3);box('Grey',(-.80,1.10,-1.93),(.05,.02,.05),.005)
# ---- posters & clock
for m,X in(('Poster1',-1.02),('Poster2',-1.68)):
    box('White',(X,1.76,-1.996),(.56,.795,.006),.001);quad(m,(X,1.76,-1.9922),.55,.785,'+z')
    for a in(-.26,.26):
        for b in(-.375,.375):cyl('Chrome',(X+a,1.76+b,-1.991),.006,.004,10,.001,rot=(pi/2,0,0))
cyl('Dark',(cx,2.40,-1.985),.145,.03,48,.006,rot=(pi/2,0,0))
# round clock face: disc
bm=bmesh.new();L=bm.loops.layers.uv.verify();vs=[bm.verts.new((cx+.134*math.cos(i*pi/24),1.969,2.40+.134*math.sin(i*pi/24))) for i in range(48)];f=bm.faces.new(vs)
for l in f.loops:l[L].uv=((l.vert.co.x-cx)/.268*.98+.5,(l.vert.co.z-2.40)/.268*.98+.5)
put(bm,'Clock',(0,0,0),uv=False)
# ---- cage bank left wall x -2.28..-1.68, z -1.42..0.28
cur[0]='Cages'
cx0,cx1=-2.28,-1.68;cz0,cz1=-1.40,.36;nz=2
for y in(.12,.74,1.36):box('Steel',((cx0+cx1)/2,y,(cz0+cz1)/2),(.60,.02,cz1-cz0),.004)
for k in range(nz+1):box('Steel',((cx0+cx1)/2,.74,cz0+(cz1-cz0)*k/nz),(.60,1.26,.02),.004)
box('Steel',(cx0+.006,.74,(cz0+cz1)/2),(.012,1.24,cz1-cz0),.002)
cd=(cz1-cz0)/nz
for r_ in range(2):
    for k in range(nz):
        zc=cz0+cd*(k+.5);yc=.43+.62*r_;hw=cd/2-.022;hh=.285
        for y in(yc-hh,yc+hh):tube('Chrome',[(cx1+.006,y,zc-hw),(cx1+.006,y,zc+hw)],.006,8)
        for z in(zc-hw,zc+hw):tube('Chrome',[(cx1+.006,yc-hh,z),(cx1+.006,yc+hh,z)],.006,8)
        for i in range(1,24):z=zc-hw+2*hw*i/24;tube('Chrome',[(cx1+.006,yc-hh,z),(cx1+.006,yc+hh,z)],.0028,5)
        for y in(yc-.1,yc+.1):tube('Chrome',[(cx1+.011,y,zc-hw),(cx1+.011,y,zc+hw)],.004,6)
        box('Steel',(cx1+.02,yc,zc+hw-.03),(.018,.09,.045),.004);cyl('Dark',(cx1+.036,yc,zc+hw-.03),.011,.016,14,.002,rot=(0,0,pi/2))
        box('Paper',(cx1+.018,yc+.19,zc-.12),(.003,.09,.13),.0005)
        lathe('Steel',(cx1-.16,yc-.30,zc+.12),[(.055,0),(.085,.002),(.072,.05),(.078,.052),(.07,.052),(.058,.008),(0,.006)])
box('Blue',(-2.0,.77,-.1),(.42,.035,.5),.015,seg=3);box('Teal',(-2.0,1.41,-.9),(.42,.08,.36),.03,seg=3);box('Cotton',(-2.0,1.47,-.9),(.38,.05,.33),.022,seg=3)
box('Wood',(-2.02,1.46,-.2),(.4,.18,.42),.004)
for z in(cz0+.05,cz1-.05):
    for x in(cx0+.05,cx1-.05):cyl('Dark',(x,.055,z),.035,.09,14,.004,rot=(pi/2,0,0))
# ---- right wall: door, switch, sockets, scale, iv, stool
cur[0]='Props'
dz=.78
box('Wood',(2.285,1.03,dz),(.03,2.06,.84),.004)
for z in(dz-.45,dz+.45):box('Alu',(2.28,1.05,z),(.05,2.1,.06),.005)
box('Alu',(2.28,2.09,dz),(.05,.06,.96),.005);box('Glass',(2.268,1.52,dz),(.006,.6,.2),.001);box('Steel',(2.268,.16,dz),(.004,.26,.80),.001)
cyl('Chrome',(2.255,1.0,dz-.36),.025,.02,20,.003,rot=(0,0,pi/2));tube('Chrome',[(2.26,1.0,dz-.36),(2.215,1.0,dz-.36),(2.21,1.0,dz-.34),(2.21,1.0,dz-.24)],.009,10)
def plate(c,ax,sw):
    s=(.008,.12,.075) if ax=='x' else (.075,.12,.008);box('White',c,s,.003);o=-.006 if ax=='x' else 0;oz=0 if ax=='x' else .006
    for d in(-.026,.026):
        if sw:box('White',(c[0]+o,c[1]+d,c[2]+oz),(.006,.045,.05) if ax=='x' else(.05,.045,.006),.002)
        else:
            for e in(-.007,.007):box('Dark',(c[0]+o*.75,c[1]+d,c[2]+e+oz*.75) if ax=='x' else(c[0]+e,c[1]+d,c[2]+oz*.75),(.001,.012,.003) if ax=='x' else(.003,.012,.001),0)
plate((2.295,1.2,.18),'x',1);plate((2.295,.35,-.6),'x',0);plate((-.62,1.0,-1.985),'z',0) ;plate((1.36,1.27,-1.995),'z',0)
# floor scale (right side)
box('Steel',(1.72,.06,-.75),(.56,.045,.85),.012,seg=3);box('Mat',(1.72,.086,-.75),(.50,.008,.79),.003)
for a in(-.22,.22):
    for b in(-.36,.36):cyl('Dark',(1.72+a,.02,-.75+b),.025,.04,14)
tube('Alu',[(2.05,.05,-1.1),(2.05,1.02,-1.1)],.016,14);box('White',(2.04,1.08,-1.1),(.06,.14,.22),.012,rot=(0,0,-.25),seg=3);box('Dark',(2.0,1.095,-1.1),(.008,.05,.15),.002,rot=(0,0,-.25))
# IV stand
ix,iz=1.36,-1.2
for i in range(5):
    a=i*2*pi/5+.3;tube('Chrome',[(ix,.10,iz),(ix+.13*math.cos(a),.09,iz+.13*math.sin(a)),(ix+.24*math.cos(a),.065,iz+.24*math.sin(a))],.011,8);cyl('Dark',(ix+.24*math.cos(a),.028,iz+.24*math.sin(a)),.027,.022,16,.004,rot=(pi/2,a,0))
tube('Chrome',[(ix,.09,iz),(ix,1.95,iz)],.011,12);cyl('Dark',(ix,1.12,iz),.02,.05)
for s in(-1,1):tube('Chrome',[(ix,1.94,iz),(ix+s*.09,1.95,iz),(ix+s*.10,1.92,iz),(ix+s*.12,1.93,iz)],.005)
box('Liquid',(ix+.105,1.80,iz),(.10,.19,.035),.016,seg=3);box('Paper',(ix+.105,1.80,iz+.019),(.06,.08,.001),0);tube('White',[(ix+.105,1.71,iz),(ix+.10,1.5,iz+.01),(ix+.06,1.2,iz+.02),(ix+.03,1.05,iz+.02),(ix+.02,1.25,iz+.015)],.0025,6)
# stool
sx_,sz_=-1.22,.62
cyl('Dark',(sx_,.52,sz_),.175,.07,36,.022);cyl('Chrome',(sx_,.475,sz_),.16,.02,36,.004);cyl('Chrome',(sx_,.29,sz_),.022,.36)
for i in range(5):
    a=i*2*pi/5;tube('Chrome',[(sx_,.13,sz_),(sx_+.23*math.cos(a),.07,sz_+.23*math.sin(a))],.014,10);cyl('Dark',(sx_+.23*math.cos(a),.03,sz_+.23*math.sin(a)),.029,.024,16,.004,rot=(pi/2,a,0))
# pedal bin
cyl('Steel',(2.05,.24,-.05),.14,.46,36,.006);cyl('Dark',(2.05,.485,-.05),.142,.035,36,.012);box('Dark',(1.9,.03,-.05),(.05,.015,.07),.004)
# ---- exam table
cur[0]='ExamTable'
box('Steel',(0,.797,0),(1.35,.026,.65),.012,seg=4)      # plate, top .81
bm_l=.010
for z in(-.316,.316):box('Steel',(0,.808,z),(1.35,.022,.018),.008,seg=4)
for x in(-.666,.666):box('Steel',(x,.808,0),(.018,.022,.65),.008,seg=4)
box('Mat',(0,.814,0),(1.29,.012,.59),.003)
box('Steel',(0,.765,0),(1.0,.04,.42),.008);box('Grey',(0,.73,0),(.62,.035,.32),.008)
box('Steel',(0,.55,0),(.17,.36,.17),.012,seg=3);box('Grey',(0,.26,0),(.215,.40,.215),.014,seg=3);box('Dark',(0,.462,0),(.225,.012,.225),.004)
box('Steel',(0,.062,0),(.92,.05,.50),.018,seg=3)
for x in(-.40,.40):
    for z in(-.19,.19):cyl('Dark',(x,.019,z),.032,.038,18,.004)
box('Dark',(.22,.05,.33),(.16,.05,.11),.014,seg=3);tube('Dark',[(.22,.05,.28),(.2,.03,.25),(.15,.09,.2)],.005)
# ---- build
tris=0
for (g,m),bm in B.items():
    me=bpy.data.meshes.new(f'{g}_{m}');bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    me.materials.append(M[m]);o=bpy.data.objects.new(me.name,me);S.collection.objects.link(o)
    if not m.startswith(('Poster','Clock','Screen','Sky')):
        w=o.modifiers.new('w','WEIGHTED_NORMAL');w.weight=80;w.keep_sharp=False
for o in S.objects:o.modifiers.new('t','TRIANGULATE')
def join(names,new):
    obs=[bpy.data.objects[n] for n in names];bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True);bpy.context.view_layer.objects.active=o
        for md in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=md.name)
    if len(obs)>1:bpy.ops.object.join()
    bpy.context.view_layer.objects.active.name=new
for g,n in(('ExamTable','ExamTable'),):join([o.name for o in S.objects if o.name.startswith(g+'_')],n)
for o in S.objects:
    o.data.calc_loop_triangles() if not o.modifiers else None;tris+=sum(len(p.vertices)-2 for p in o.data.polygons)
print('objs',len(S.objects),'tris',tris)
et=bpy.data.objects['ExamTable'];print('table top',max(v.co.z for v in et.data.vertices))
bpy.ops.export_scene.gltf(filepath='/home/claude/game/assets/room.glb',export_format='GLB',export_yup=True,export_apply=True,export_tangents=True,export_image_format='AUTO',export_jpeg_quality=85)
print('MB',os.path.getsize('/home/claude/game/assets/room.glb')/1e6)
# ---- render check
cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);S.collection.objects.link(c);S.camera=c;cd.sensor_width=36
cd.angle=math.radians(95);c.location=(0,-.8 if len(sys.argv)<2 else -1.6,1.68);d=Vector((0,1.45,-.55 if len(sys.argv)<2 else -.25)) ;
if len(sys.argv)>1:c.location=(-1.2 if sys.argv[1]=='r' else 1.4,-1.5,1.7);d=Vector((1 if sys.argv[1]=='r' else -1,.62,-.3))
c.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cd.clip_start=.01
for lx,lz in((-.7,0),(.9,-.2)):
    l=bpy.data.lights.new('l','AREA');l.shape='RECTANGLE';l.size=1.16;l.size_y=.26;l.energy=28;o=bpy.data.objects.new('l',l);o.location=(lx,-lz,2.66);S.collection.objects.link(o)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True
S.render.engine='CYCLES';S.cycles.samples=14;S.cycles.max_bounces=5
try:S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
except Exception as e:print(e);S.cycles.use_denoising=False
S.view_settings.view_transform='AgX';S.render.resolution_x=640;S.render.resolution_y=360;S.render.filepath='/home/claude/env/shot_%s.png'%(sys.argv[1] if len(sys.argv)>1 else '');bpy.ops.render.render(write_still=True)
