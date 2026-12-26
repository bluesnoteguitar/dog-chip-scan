import sys; sys.path.insert(0,'/home/claude/mdl')
from sdf import *
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def finger(G,pts,r,k=.004):
    for i in range(len(pts)-1): G.cone(pts[i],pts[i+1],r[i],r[i+1],k)
def hand(G,W,fwd,up,side,s=1.,rm=1.):
    """解剖比例的手：掌骨、掌肌、指節、指甲。回傳 5 指關節點（0-3 食指..小指, 4 拇指）與指甲資料"""
    F,U,S=[np.array(a,np.float32)/np.linalg.norm(a) for a in(fwd,up,side)]; P=lambda f,u,t:W+(F*f+U*u+S*t)*s
    base=[(.088,.003,.0305),(.092,.005,.0100),(.087,.003,-.0105),(.078,-.001,-.0300)]; ln=[(.043,.026,.021),(.047,.030,.022),(.043,.028,.022),(.034,.021,.019)]; rr=[.0096,.0099,.0094,.0083]
    # palm: 掌骨 + 大小魚際
    for (f,u,t),r in zip(base,rr): G.cone(P(.004,.001,t*.52),P(f-.004,u-.002,t),.0138*s*rm,(r+.0016)*s*rm,.010)
    G.cone(P(.020,-.0045,.0),P(.068,-.0045,.0),.0150*s*rm,.0125*s*rm,.012); G.cone(P(.012,-.009,-.019),P(.060,-.007,-.024),.0125*s*rm,.0100*s*rm,.010)
    G.cone(P(.010,-.008,.017),P(.044,-.013,.034),.0145*s*rm,.0135*s*rm,.010)
    J=[];N=[]
    for i in range(4):
        fan=(.075,.012,-.045,-.115)[i]; p=P(*base[i]); pts=[p]; a=.10; 
        for q in range(3):
            d=F*math.cos(a)-U*math.sin(a); d=d*math.cos(fan)+S*math.sin(fan); p=p+d*ln[i][q]*s; pts.append(p); a+=(.16,.12,0)[q]
        r=rr[i]*s*rm; sub=Grid(np.min(pts,0)-.025,np.max(pts,0)+.025,G.h)
        sub.cone(pts[0]-F*.012*s,pts[1],r*1.06,r*.93,.004); sub.cone(pts[1],pts[2],r*.93,r*.84,.003); sub.cone(pts[2],pts[3]-(pts[3]-pts[2])*.18,r*.84,r*.70,.003)
        for q,k in((pts[1],1.),(pts[2],.8)): sub.ell(q+U*r*.22,(r*.80,r*.80,r*.86),.006)          # 指節
        dt=(pts[3]-pts[2])/np.linalg.norm(pts[3]-pts[2]); nr=U-dt*(U@dt); nr/=np.linalg.norm(nr); sd=np.cross(dt,nr); c=pts[2]+(pts[3]-pts[2])*.70+nr*r*.66
        sub.ell(c,(r*.95,r*.30,r*.64),.0012,rot=np.array([dt,nr,sd])); N.append((c+nr*r*.12,dt,nr,sd,r))
        J.append(pts); blend(G,sub,.0022,U,P(*base[i]),F)
    pts=[P(.018,-.010,.026),P(.050,-.019,.050),P(.076,-.024,.066),P(.099,-.028,.074)]; r=.0100*s*rm
    G.cone(pts[0],pts[1],.0150*s*rm,.0112*s*rm,.012); sub=Grid(np.min(pts,0)-.025,np.max(pts,0)+.025,G.h); sub.cone(pts[1]-(pts[1]-pts[0])*.2,pts[1],r*1.08,r*1.10,.003); sub.cone(pts[1],pts[2],r*1.08,r*.98,.003); sub.cone(pts[2],pts[3]-(pts[3]-pts[2])*.15,r*.98,r*.80,.003)
    dt=(pts[3]-pts[2])/np.linalg.norm(pts[3]-pts[2]); nr=U*.75+S*.55-F*.2; nr-=dt*(nr@dt); nr/=np.linalg.norm(nr); sd=np.cross(dt,nr); c=pts[2]+(pts[3]-pts[2])*.66+nr*r*.68
    sub.ell(pts[2]+nr*r*.35,(r*.65,)*3,.004); sub.ell(c,(r*.98,r*.30,r*.70),.0012,rot=np.array([dt,nr,sd])); N.append((c+nr*r*.12,dt,nr,sd,r)); J.append(pts); blend(G,sub,.006,U,pts[0],F)
    for f,u,t in base: G.cone(P(.025,.0092,t*.45),P(f-.012,u+.0062,t),.0024*s,.0028*s,.008); G.ell(P(f-.002,u+.0030,t),(.0078*s*rm,)*3,.009)   # 肌腱、掌指關節
    return J,N
def blend(G,sub,k,U,b,F):
    i0=np.round((sub.lo-G.lo)/G.h).astype(int)
    X=[sub.lo[i]+0*G.h for i in range(3)]
    # 對齊格點後做 smooth-min
    from scipy.ndimage import shift
    off=(sub.lo-G.lo)/G.h-i0; e=shift(sub.d,off,order=1,mode='nearest'); a=np.maximum(i0,0); z=np.minimum(i0+sub.n,G.n); e=e[tuple(slice(a[i]-i0[i],z[i]-i0[i]) for i in range(3))]
    G.put(tuple(slice(a[i],z[i]) for i in range(3)),e,k,'add')

from scipy.ndimage import map_coordinates
def samp(g,q): return map_coordinates(g.d,((q-g.lo)/g.h).T,order=1,mode='nearest')
OW={'m1':dict(f=0,sh=.185,belly=0,short=0,hat='cap'),'m2':dict(f=0,sh=.190,belly=.055,short=1,hat='short'),'f1':dict(f=1,sh=.162,belly=0,short=1,hat='bob'),'f2':dict(f=1,sh=.170,belly=.03,short=0,hat='pony')}
def owner(name):
    P=OW[name]; F=P['f']; bl=P['belly']; sx=P['sh']
    reset(); G=Grid((-.42,.45,-.27),(.42,1.80,.52),.0055)
    if F:
        G.ell((0,1.27,-.01),(.140,.17,.095),.05); G.ell((0,1.08,.005+bl*.5),(.122+bl*.6,.16,.092+bl),.07); G.ell((0,.92,-.005),(.168+bl*.3,.15,.125+bl*.4),.07)
        for s in(1,-1): G.ell((.066*s,1.262,.082),(.062,.058,.052),.035)
    else:
        G.ell((0,1.22,0),(.170,.25,.115),.05); G.ell((0,1.04,.01+bl*.8),(.150+bl*.7,.17,.115+bl),.08); G.ell((0,.93,.005),(.160+bl*.3,.17,.122),.07)
    r0=.058 if not F else .049
    G.cone((-sx+.03,1.385,-.01),(sx-.03,1.385,-.01),r0,r0,.07); G.cone((-.085,.85,0),(-.09,.45,0),.095,.075,.04);G.cone((.085,.85,0),(.09,.45,0),.095,.075,.04)
    nr=.056 if not F else .046
    G.cone((0,1.38,-.015),(0,1.52,.005),nr,nr*.93,.03)
    J={}; am=1. if not F else .84
    for n,s in(('R',-1),('L',1)):
        sh=V(sx*s,1.378,-.005); el=V((sx+.045)*s,1.098,.045); wr=V((sx+.0)*s,1.072,.325); J[n]=(sh,el,wr)
        if P['short']:
            m=sh*.42+el*.58; G.cone(sh,m,.057*am,.056*am,.03); G.cone(m,m+(el-m)*.06,.056*am,.056*am,.01); G.cone(m+(el-m)*.02,m+(el-m)*.6,.048*am,.050*am,.003,'sub')
        else: G.cone(sh,el,.056*am,.046*am,.03); G.cone(el,wr-V(0,0,.030),.046*am,.0355*am,.015); G.cone(wr-V(0,0,.045),wr+V(0,0,.03),.0300*am,.0310*am,.003,'sub')
    def skinw(q):
        rad=np.hypot(q[:,0],q[:,2]+.012); k=ss(1.448,1.456,q[:,1])*ss(nr+.030,nr+.024,rad)
        return k
    X=np.meshgrid(*G.ax,indexing='ij'); pts=np.stack(X,-1).reshape(-1,3); nz=np.nonzero(np.abs(G.d.ravel())<.03)[0]; f=np.zeros(len(pts),np.float32); q=pts[nz]
    fv=(noise(q*np.array([1,1.6,1]),28,2+len(name))*.0050+noise(q,60,4)*.0018)*(q[:,1]<1.42)
    for n in J: d=np.linalg.norm(q-J[n][1],axis=1); fv+=np.sin(q[:,1]*120+q[:,2]*90)*.0030*np.exp(-(d/.07)**2)
    f[nz]=fv*(1-skinw(q)); G.d+=f.reshape(G.d.shape)
    v,fc=G.mesh(); cl=mkobj('Cloth',v,fc,28000)
    # head
    fs=.945 if F else 1.; c=V(0,1.625 if not F else 1.612,.015); lo,hi=(-.15,1.30,-.24),(.15,1.80,.22); h_=.0034; g=Grid(lo,hi,h_); K=lambda x,y,z:c+V(x,y,z)*fs
    g.ell(K(0,.035,-.015),V(.076,.092,.096)*fs,.02); g.ell(K(0,-.035,.022),V(.056 if F else .060,.073,.066)*fs,.03); g.cone((0,1.42,-.01),K(0,-.04,-.02),nr*.97,nr*.95,.03)
    g.ell(K(0,-.092,.052),V(.019 if F else .026,.016,.022),.03)
    for s in(1,-1):
        g.ell(K(.036*s,-.022,.058),(.024,.020,.020),.02); g.ell(K(.032*s,.016,.086),(.021,.0135,.018),.012,'sub'); g.cone(K(.014*s,.0275,.089),K(.052*s,.0265,.076),.0062,.0056,.006); g.cone(K(.016*s,.0065,.087),K(.050*s,.0065,.075),.0050,.0050,.006); g.ell(K(.031*s,.036,.080),(.026,.006 if F else .009,.012),.012)
        g.ell(K(.078*s,-.002,-.008),(.011,.031,.020),.008); g.ell(K(.087*s,.0,-.002),(.006,.02,.010),.005,'sub')
    g.cone(K(0,.020,.082),K(0,-.024,.103),.0080,.0125 if not F else .0110,.012)
    mk=Grid(lo,hi,h_); mk.ell(K(0,-.046,.040),V(.068,.056,.076)*fs,.006); mk.cone(K(0,-.012,.104),K(0,-.075,.098),.010,.014,.03)
    for i in range(3): mk.cone(K(-.05,-.034-.013*i,.098),K(.05,-.034-.013*i,.098),.0030,.0030,.004,'sub')
    for s in(1,-1):
        mk.cone(K(.060*s,-.022,.055),K(.084*s,.022,-.012),.0018,.0018,.002); mk.cone(K(.056*s,-.072,.045),K(.080*s,-.030,-.014),.0018,.0018,.002)
    cp=Grid(lo,hi,h_); hr=Grid(lo,hi,h_)
    if P['hat']=='cap':
        cp.ell(K(0,.058,-.012),(.086,.080,.104),.004); cp.ell(K(0,.062,.118),(.066,.0055,.066),.006); hr.ell(K(0,.0,-.045),(.080,.075,.066),.008)
    elif P['hat']=='short':
        hr.ell(K(0,.052,-.026),(.085,.086,.098),.01); hr.ell(K(0,.0,-.050),(.079,.080,.062),.012); hr.ell(K(0,.098,.030),(.062,.030,.050),.02)
    elif P['hat']=='bob':
        hr.ell(K(0,.046,-.022),(.092,.094,.104),.01); hr.ell(K(0,-.03,-.055),(.088,.105,.062),.02); hr.ell(K(0,.070,.046),(.074,.040,.050),.02)
        for s in(1,-1): hr.cone(K(.080*s,.03,.012),K(.083*s,-.115,.012),.024,.017,.02)
    else:
        hr.ell(K(0,.046,-.020),(.087,.090,.102),.01); hr.ell(K(0,.0,-.045),(.080,.080,.066),.012); hr.ell(K(0,.080,.036),(.068,.030,.046),.02)
        pt=[K(0,.05,-.120),K(0,.03,-.165),K(0,-.06,-.178),K(0,-.16,-.165),K(0,-.23,-.150)]; rr=[.016,.028,.030,.024,.008]
        for i in range(4): hr.cone(pt[i],pt[i+1],rr[i],rr[i+1],.01)
    # strands
    X=np.meshgrid(*hr.ax,indexing='ij'); pts=np.stack(X,-1).reshape(-1,3); nz=np.nonzero(np.abs(hr.d.ravel())<.02)[0]; f=np.zeros(len(pts),np.float32); q=pts[nz]-c; an=np.arctan2(q[:,0],-q[:,2]+.02); f[nz]=np.sin(an*34+noise(q,30,3)*4)*.0014+noise(q*np.array([1,.3,1]),90,5)*.0014; hr.d+=f.reshape(hr.d.shape)
    skin=g.d.copy()
    for e in(hr,cp,mk): g.d=np.minimum(g.d,e.d)
    v,fc=g.mesh(); hd=mkobj('Head',v,fc,24000)
    hs=[]; FJ={}; NL={}
    for n,sg_ in(('R',-1),('L',1)):
        sh,e,w=J[n]; h0=.0021; lo_=np.minimum(np.minimum(sh*.45+e*.55,e),w)-V(.10,.085,.075); hi_=np.maximum(np.maximum(sh*.45+e*.55,e),w)+V(.10,.075,.225); 
        g=Grid(lo_,hi_,h0); st=sh*.45+e*.55 if P['short'] else e*.45+w*.55
        if P['short']:
            g.cone(st,e,.0435*am,.0370*am,.02); g.cone(e,e*.70+w*.30,.0385*am,.0410*am,.02); g.cone(e*.70+w*.30,w-V(0,0,.030),.0410*am,.0262*am,.02,ys=.92); g.ell(e+V(0,-.008,-.022),V(.020,.020,.016)*am,.02)
        else: g.cone(st,w-V(0,0,.030),.0300*am,.0258*am,.01,ys=.90)
        g.cone(w-V(0,0,.035),w,.0258*am,.0235*am,.014,ys=.80); g.ell(w+V(.017*sg_,.010,-.022)*am,V(.009,.008,.010)*am,.010)
        FJ[n],NL[n]=hand(g,w,(0,-.02,1),(0,1,.02),(-sg_,0,0),.90 if F else 1.,.86 if F else 1.)
        v,fc=g.mesh(); kp=lambda q,w=w: .5+.5*ss(-.02,.05,q[:,2]-w[2])
        hs.append(mkobj('Hand'+n,v,fc,30000 if P['short'] else 24000,kp))
    B={'hips':((0,.95,0),(0,1.10,0),None,.12),'spine':((0,1.10,0),(0,1.40,0),'hips',.12),'neck':((0,1.44,0),(0,1.54,0),'spine',.05),'head':((0,1.54,0),(0,1.70,0),'neck',.09)}
    for n in J: a,e,w=J[n]; B['ua'+n]=(a,e,'spine',.05);B['fa'+n]=(e,w,'ua'+n,.04);B['el'+n]=(e,e+V(0,0,-.05),'ua'+n,.03);B['ft'+n]=(e*.5+w*.5,w,'fa'+n,.03);B['ha'+n]=(w,w+V(0,-.002,.085),'ft'+n,.03)
    for n in J:
        for i in range(5):
            for j in range(3): B[f'k{n}{i}{j}']=(FJ[n][i][j],FJ[n][i][j+1],('ha'+n) if j==0 else f'k{n}{i}{j-1}',.008)
    names=list(B); arm=armature(B); ix=names.index
    q=verts(cl); D=np.stack([np.maximum(segd(q,B[n][0],B[n][1])-B[n][3],0)+.008 for n in names],1); W=D**-3.; W[:,[k for k,n in enumerate(names) if n=='head' or n[:2] in('ha','ft','el') or n[0]=='k']]=0
    for n,s in(('R',-1),('L',1)):
        for b in('ua','fa'): W[:,ix(b+n)]*=ss(sx-.05,sx+.012,q[:,0]*s)*ss(.100,.066,np.minimum(segd(q,J[n][0],J[n][1]),segd(q,J[n][1],J[n][2])))
        far=ss(.035,.06,q[:,2])*(q[:,0]*s>sx-.055)*(segd(q,J[n][1],J[n][2])<.07); W=W*(1-far[:,None]); W[:,ix('fa'+n)]+=far
    W/=W.sum(1,keepdims=True)
    for n,s in(('R',-1),('L',1)):
        sh_,e_,w_=J[n]; bi=np.array((w_-e_)/np.linalg.norm(w_-e_)+(e_-sh_)/np.linalg.norm(e_-sh_)); bi/=np.linalg.norm(bi); sd_=(q-e_)@bi; c_=np.exp(-(sd_/.022)**2)*(np.linalg.norm(q-e_,axis=1)<.085)*ss(.55,.85,W[:,ix('ua'+n)]+W[:,ix('fa'+n)]); W=W*(1-c_[:,None]); W[:,ix('el'+n)]+=c_
    W=smoothw(cl,W,6)
    sk=skinw(q); col=np.zeros((len(q),4)); col[:,0]=1-sk; pt=ss(.93,.92,q[:,1])*(np.abs(q[:,0])<.23); col[:,1]=pt
    setdata(cl,col,None,'Person'); bind(cl,arm,W,names)
    q=verts(hd); W=np.zeros((len(q),len(names))); t=ss(1.47,1.54,q[:,1]); W[:,ix('head')]=t; W[:,ix('neck')]=1-t; r=q-c
    if P['hat'] in('bob','pony'): long=(samp(hr,q)<.003); W[long]=0; W[long,ix('head')]=1
    ds=[np.abs(samp(x,q)) for x in(hr,cp,mk)]; dk=np.abs(map_coordinates(skin,((q-g_lo(lo))/h_).T,order=1,mode='nearest')); best=np.argmin(np.stack([dk-.0004]+ds,1),1)
    br=np.max([np.exp(-(((r[:,0]/fs-.032*s)/.017)**2+((r[:,1]/fs-.036)/(.0024 if F else .0034))**2)) for s in(1,-1)],0)*(r[:,2]>.05)
    lash=np.max([np.exp(-(((r[:,0]/fs-.033*s)/.017)**2+((r[:,1]/fs-.0235)/.0016)**2)) for s in(1,-1)],0)*(r[:,2]>.05)*(.9 if F else .35)
    col=np.zeros((len(q),4)); col[:,2]=np.maximum(br*.85,lash); col[best==1]=(0,0,1,0); col[best==2]=(1,0,1,0); col[best==3]=(0,1,1,0)
    col[:,3]=0; A=smoothw(hd,col.copy(),1); setdata(hd,A,None,'Person'); bind(hd,arm,W,names)
    for o,n in zip(hs,'RL'):
        q=verts(o); W=np.zeros((len(q),len(names))); sh,e,w=J[n]; z=q[:,2]-w[2]
        tf=(q-e)@(w-e)/((w-e)@(w-e)); near_u=(segd(q,sh,e)<segd(q,e,w)); tu=ss(-.10,.14,tf+(e[1]-q[:,1])*0)
        h_w=ss(-.016,.012,z)                      # 手腕平滑過渡
        tw=ss(.30,.92,tf)*(1-h_w); bi=np.array((w-e)/np.linalg.norm(w-e)+(e-sh)/np.linalg.norm(e-sh)); bi/=np.linalg.norm(bi); sd_=(q-e)@bi; lo_w=ss(.036,-.004,sd_); hi_w=ss(-.036,.004,sd_); nearE=np.linalg.norm(q-e,axis=1)<.30; ua_=np.clip(ss(.0,-.040,sd_),0,1); fa_=np.clip(ss(.0,.040,sd_),0,1); W[:,ix('ua'+n)]=ua_; W[:,ix('el'+n)]=np.clip(1-ua_-fa_,0,1); rest_=fa_*(1-h_w); W[:,ix('ft'+n)]=rest_*ss(.30,.92,tf); W[:,ix('fa'+n)]=rest_*(1-ss(.30,.92,tf)); W[:,ix('ha'+n)]=h_w
        D_=np.stack([segd(q,np.array(FJ[n][i][j]),np.array(FJ[n][i][j+1])) for i in range(5) for j in range(3)],1).reshape(len(q),5,3)
        own=D_.min(2).argmin(1)
        for i in range(5):
            P_=np.array(FJ[n][i],np.float64); d=[(P_[j+1]-P_[j])/np.linalg.norm(P_[j+1]-P_[j]) for j in range(3)]; me=(own==i)*(z>.0)
            b0=(-.012,.008) if i<4 else (-.006,.022); a0=ss(b0[0],b0[1],(q-P_[0])@d[0])*(D_[:,i].min(1)<(.021 if i<4 else .024)); 
            m1=(d[0]+d[1]);m1/=np.linalg.norm(m1);m2=(d[1]+d[2]);m2/=np.linalg.norm(m2)
            a1=ss(-.0050,.0050,(q-P_[1])@m1); a2=ss(-.0042,.0042,(q-P_[2])@m2); k=me*a0
            seg=[k*(1-a1),k*a1*(1-a2),k*a1*a2]; W*=(1-k)[:,None]
            for j in range(3): W[:,ix(f'k{n}{i}{j}')]+=seg[j]
        W=smoothw(o,W,2); col=np.zeros((len(q),4))
        for c_,dt,nr,sd,r_ in NL[n]:
            qq=q-c_; col[:,3]=np.maximum(col[:,3],ss(1.12,.96,np.sqrt((qq@dt/(r_*.90))**2+(qq@sd/(r_*.60))**2))*(np.abs(qq@nr)<r_*.45))
        setdata(o,col,None,'Person'); bind(o,arm,W,names)
    vs=[];fs_=[];cs=[];k=0
    for s in(1,-1):
        nu,nv=24,20; th=np.linspace(0,np.pi,nv+1);ph=np.arange(nu)*2*np.pi/nu; u=np.array([[np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),np.cos(t)] for t in th for a in ph]); ff=[]
        for i in range(nv):
            for j in range(nu): a=i*nu+j;b=i*nu+(j+1)%nu; ff+=[[a,b+nu,b],[a,a+nu,b+nu]]
        ang=np.repeat(np.degrees(th),nu); vs.append(u*.0125*fs+K(.032*s,.0165,.0735));fs_.append(np.array(ff)+k);k+=len(u); cs.append(np.where(ang[:,None]<14,.004,np.where(ang[:,None]<35,np.array([.035,.017,.009]),np.array([.36,.32,.30]))))
    e=mkobj('Eyes',np.concatenate(vs),np.concatenate(fs_)); setdata(e,np.concatenate(cs),None,'Eye'); W=np.zeros((k,len(names)));W[:,ix('head')]=1;bind(e,arm,W,names)
    export(f'/home/claude/game/assets/owner_{name}.glb'); print('owner',name,len(cl.data.polygons),len(hd.data.polygons),flush=True)
def g_lo(lo): return np.array(lo,np.float32)
def gloves():
    # right hand gripping scanner handle along z
    reset(); g=Grid((-.07,-.075,.06),(.14,.085,.62),.0026)
    for i,z in enumerate((.122,.142,.162,.180)):
        k=(1,1.04,1,.86)[i]; finger(g,[V(.036,.004,z+.004),V(.026,-.030*k,z),V(-.010,-.0375,z-.002),V(-.0300*k,-.018,z-.003),V(-.0275*k,.004,z-.003)],[.0118,.0108,.0098,.0090,.0078],.003)
        g.cone(V(.052,.010,.235),V(.037,.006,z+.004),.020,.0125,.012)
    finger(g,[V(.046,.016,.222),V(.030,.030,.190),V(.012,.0315,.160),V(-.001,.0285,.137)],[.0165,.0125,.0112,.0088],.010)
    g.cone(V(.050,.010,.23),V(.062,.010,.290),.026,.0265,.02,ys=.85)
    g.cone(V(.062,.010,.285),V(.066,.009,.315),.0285,.0290,.008)
    X=np.meshgrid(*g.ax,indexing='ij'); P=np.stack(X,-1).reshape(-1,3); nz=np.abs(g.d.ravel())<.012; f=np.zeros(len(P),np.float32); f[nz]=noise(P[nz],170,7)*.0007+np.sin(P[nz][:,2]*330+noise(P[nz],60,1)*3)*.0009*ss(.24,.28,P[nz][:,2]); g.d+=f.reshape(g.d.shape)
    v,fc=g.mesh(); o=mkobj('GloveR',v,fc,16000); setdata(o,np.tile([1.,1,1,1],(len(verts(o)),1)),None,'Glove')
    s=Grid((-.02,-.08,.27),(.22,.09,.75),.005); s.cone((.066,.009,.306),(.120,-.005,.70),.050,.064,.01)
    X=np.meshgrid(*s.ax,indexing='ij'); P=np.stack(X,-1).reshape(-1,3); s.d+=(noise(P,45,3)*.0030*ss(.30,.36,P[:,2])).reshape(s.d.shape).astype(np.float32); s.cone((.064,.009,.29),(.068,.009,.335),.037,.037,.004,'sub')
    v,fc=s.mesh(); o=mkobj('SleeveR',v,fc,5000); setdata(o,np.ones((len(verts(o)),4)),None,'Sleeve'); export('/home/claude/game/assets/hand_r.glb',False)
    reset(); g=Grid((-.09,-.09,-.21),(.09,.06,.18),.0026); hand(g,V(0,0,0),(0,0,-1),(0,1,0),(1,0,0),.22,1.0,1.06); g.cone((0,0,0),(0,.002,.06),.026,.027,.02,ys=.85); g.cone((0,.002,.055),(0,.002,.085),.0285,.0290,.008)
    v,fc=g.mesh(); o=mkobj('GloveL',v,fc,13000); setdata(o,np.ones((len(verts(o)),4)),None,'Glove')
    s=Grid((-.13,-.09,.04),(.08,.10,.52),.005); s.cone((0,.003,.076),(-.05,.01,.48),.050,.064,.01); X=np.meshgrid(*s.ax,indexing='ij'); P=np.stack(X,-1).reshape(-1,3); s.d+=(noise(P,45,5)*.0030*ss(.07,.13,P[:,2])).reshape(s.d.shape).astype(np.float32); s.cone((0,.003,.06),(-.002,.003,.105),.037,.037,.004,'sub')
    v,fc=s.mesh(); o=mkobj('SleeveL',v,fc,5000); setdata(o,np.ones((len(verts(o)),4)),None,'Sleeve'); export('/home/claude/game/assets/hand_l.glb',False); print('gloves')
def scanner():
    reset()
    def mat(n,c,r,m=0,e=None):
        M=bpy.data.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
        if e: b.inputs['Emission Color'].default_value=(*e,1);b.inputs['Emission Strength'].default_value=1.5
        return M
    white=mat('ScanBody',(.80,.81,.80),.38);dark=mat('ScanRubber',(.025,.028,.032),.62);teal=mat('ScanAccent',(.0,.22,.25),.35);btn=mat('ScanButton',(.75,.18,.03),.4);lcd=mat('LCD',(.02,.03,.02),.12)
    def box(n,c,s,bev,M,rotx=0,seg=5,taper=1):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object;o.name=n;o.scale=(s[0],s[2],s[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        if taper!=1:
            for v in o.data.vertices:
                if v.co.y<0: v.co.x*=taper
        m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=seg;m.limit_method='NONE'; o.rotation_euler=(rotx,0,0); o.location=g2b(c).tolist(); o.data.materials.append(M); bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); o.data.shade_smooth(); return o
    box('head',(0,.0,-.002),(.088,.030,.118),.0135,white); box('sole',(0,-.0135,-.002),(.074,.008,.104),.003,dark); box('trim',(0,.0,-.002),(.0895,.0045,.1195),.0022,teal)
    box('neck',(0,-.001,.078),(.050,.027,.07),.011,white,0,5,.8); box('handle',(0,-.002,.150),(.037,.032,.150),.0135,white); box('grip',(0,-.0055,.158),(.039,.027,.112),.012,dark)
    box('bezel',(0,.0148,.004),(.066,.004,.060),.0018,dark); box('button',(0,.0145,.108),(.018,.006,.020),.0028,btn); box('btnring',(0,.0130,.108),(.024,.005,.026),.0024,dark)
    me=bpy.data.meshes.new('LCD'); w,d=.029,.0235; me.from_pydata([g2b(np.array(p)).tolist() for p in((-w,.01695,.004+d),(w,.01695,.004+d),(w,.01695,.004-d),(-w,.01695,.004-d))],[],[(0,1,2,3)]); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); me.materials.append(lcd); o=bpy.data.objects.new('LCD',me); bpy.context.scene.collection.objects.link(o)
    bpy.ops.export_scene.gltf(filepath='/home/claude/game/assets/scanner.glb',export_format='GLB',export_yup=True,export_apply=True); print('scanner')
if __name__=='__main__':
    for n in OW: owner(n)
