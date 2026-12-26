import sys,time; sys.path.insert(0,'/home/claude/mdl')
from sdf import *
P={
'golden':dict(leg=.25,len=1.0,chest=.145,w=.115,neck=.82,hs=1.02,ml=.082,mt=1.05,ear='flop',tail='plume',fur=.030,scale=1.0),
'black': dict(leg=.29,len=.95,chest=.115,w=.085,neck=.85,hs=.95,ml=.088,mt=.88,ear='prick',tail='sickle',fur=.010,scale=.95),
'white': dict(leg=.17,len=.78,chest=.105,w=.092,neck=.8,hs=.86,ml=.048,mt=.88,ear='flop',tail='curl',fur=.036,scale=.82),
'shiba': dict(leg=.235,len=.88,chest=.122,w=.098,neck=.78,hs=1.02,ml=.064,mt=.98,ear='prick',tail='curl',fur=.020,scale=.92),
'tiger': dict(leg=.29,len=.98,chest=.122,w=.09,neck=.85,hs=.98,ml=.088,mt=.95,ear='prick',tail='sickle',fur=.011,scale=1.0)}
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def build(name):
    t0=time.time(); p=P[name]; L=p['len'];lg=p['leg'];ch=p['chest'];w=p['w'];hs=p['hs'];ml=p['ml'];mt=p['mt'];nk=p['neck']
    reset()
    by=lg+ch*.95   # spine centre height
    S=lambda x,y,z=0.:V(x*L,by+y,z)
    J={}
    J['hip']=S(.225,.045); J['sp1']=S(.09,.05); J['sp2']=S(-.06,.05); J['nk1']=S(-.19,.075); 
    J['nk2']=J['nk1']+V(-.075,.085,0)*nk; J['hd']=J['nk2']+V(-.055,.085,0)*nk
    H=J['hd']; h=lambda x,y,z=0.:H+V(x,y,z)*hs
    J['jaw']=h(-.045,-.012); J['nose']=h(-.085-ml/hs-.02,.004)
    lw=w*.72
    G=Grid(V(J['nose'][0]-.05,-.01,-.20),V(.50*L+.10,H[1]+.19*hs,.20),.0036)
    # torso
    G.ell(S(-.085,-.01),(.175*L,ch,w),.04)
    G.ell(S(-.15,-.015),(.085,ch*.86,w*.93),.05)
    G.cone(S(-.02,.0),S(.17,.03),ch*.80,ch*.64,.06,zs=.92)
    G.ell(S(.215,.03),(.095,ch*.70,w*.88),.05)
    G.cone(S(-.14,.075),S(.22,.075),.040,.038,.06,zs=1.1)      # back line
    # neck
    G.cone(S(-.165,.02),J['nk2'],ch*.68,.068*hs,.06,zs=.84)
    G.cone(J['nk2'],h(.0,.005),.076*hs,.060*hs,.04,zs=.9)
    G.ell(S(-.235,-.02),(.05,.07,w*.6),.05)
    if p['fur']>.015: G.ell(J['nk2']+V(-.005,-.045,0),(.06,.075,.066),.05)
    legs={}
    for sd,sg in(('L',1),('R',-1)):
        z=lw*sg
        a=S(-.165,-.02,z*.95); e=V(-.125*L,lg*.90+.012,z*1.12); wr=V(-.150*L,lg*.36,z*1.0); pw=V(-.150*L-.012,.020,z*1.0); 
        legs['f'+sd]=(a,e,wr,pw)
        G.cone(S(-.115,.05,z*.80),a,.045,.055,.04,zs=.62)
        G.cone(a,e,.052,.036,.035,zs=.72); G.cone(e,wr,.030,.0195,.018); G.cone(wr,pw+V(.006,.012,0),.0205,.019,.012)
        hp=S(.215,.01,z*.85); kn=V(.150*L,lg*.93,z*1.12); hk=V(.290*L,lg*.46,z*1.0); hw=V(.268*L,.020,z*1.0)
        legs['h'+sd]=(hp,kn,hk,hw)
        G.cone(hp,kn,.078,.045,.045,zs=.60); G.cone(hp+V(.02,0,0),(kn+hk)/2,.06,.028,.04,zs=.6)
        G.cone(kn,hk,.040,.0185,.025,zs=.8); G.cone(hk,hw+V(.0,.012,0),.0185,.018,.012)
        for q in(pw,hw):
            G.ell(q+V(-.012,.003,0),(.030,.019,.024),.012)
            for i,tz in enumerate((-.0175,-.006,.006,.0175)):
                G.ell(q+V(-.034-(.006 if i in(1,2) else 0),-.004,tz),(.016,.0125,.0075),.005)
    # tail
    T0=S(.30,.065)
    if p['tail']=='curl': tp=[T0,T0+V(.045,.065,0),T0+V(.015,.125,.0),T0+V(-.055,.120,.015),T0+V(-.085,.07,.025)]; tr=[.026,.030,.032,.028,.018]
    elif p['tail']=='plume': tp=[T0,T0+V(.07,-.01,0),T0+V(.13,-.06,0),T0+V(.17,-.13,0),T0+V(.185,-.20,0)]; tr=[.026,.026,.030,.028,.014]
    else: tp=[T0,T0+V(.055,.045,0),T0+V(.105,.11,0),T0+V(.115,.19,0),T0+V(.085,.26,0)]; tr=[.021,.018,.016,.0135,.007]
    if p['tail']=='sickle':
        G2=G
    from scipy.interpolate import CubicSpline
    cs=CubicSpline(range(5),np.array(tp)); cr=CubicSpline(range(5),np.array(tr)*(1.15 if p['tail']=='curl' else 1)); tt=np.linspace(0,4,17)
    for i in range(16): G.cone(cs(tt[i]),cs(tt[i+1]),float(cr(tt[i])),float(cr(tt[i+1])),.022 if i==0 else .008)
    # head
    m1=h(-.078,.010); m2=h(-.078,.001)+V(-ml,0,0)
    G.ell(h(-.030,.034),V(.072,.054,.056)*hs,.03)
    for sg in(1,-1):
        G.ell(h(-.052,.004,.032*sg),V(.046,.036,.028)*hs,.022)
        G.ell(h(-.084,.047,.021*sg),V(.020,.013,.014)*hs,.016)
    G.cone(m1,m2,.037*hs*mt,.0255*hs*mt,.026,zs=.92)
    for sg in(1,-1): G.ell(m2+V(.022,-.008,.013*sg)*hs,V(.032,.0185,.014)*hs*mt,.012)
    ym=H[1]-.0165*hs
    # mouth cut
    sl,X,Y,Z=G.win(V(m2[0]-.06,ym-.05,-.06),V(h(-.066,0)[0],ym+.03,.06))
    cut=np.maximum(Y-(ym-.004*np.cos(np.clip((X-m2[0])/(.10),0,1)*3.1)*1.0),(X-h(-.074,0)[0]))+0*Z
    # only muzzle region (keep throat)
    G.put(sl,cut,.006,'sub')
    for sg in(1,-1):
        G.cone(h(-.076,-.0150,.0300*sg),m2+V(.006,-.0165,.0185*sg)*hs*V(1,1,mt),.0085*hs,.0085*hs,.010)
        G.cone(m2+V(.006,-.0165,.0185*sg)*hs*V(1,1,mt),m2+V(-.0135,-.0145,0)*hs,.0085*hs,.0070*hs,.006)
    NO=m2+V(-.0215*mt,.0125*mt,0)*hs
    G.ell(NO,V(.0125,.0115,.0165)*hs,.006)
    for sg in(1,-1): G.ell(NO+V(-.0105,-.0005,.0072*sg)*hs,V(.0055,.0042,.0036)*hs,.003,'sub')
    eye={}
    for sg in(1,-1):
        c=h(-.0905,.0305,.0305*sg); eye[sg]=c
        G.ell(c+V(-.006,.0015,.006*sg)*hs,V(.0135,.0082,.0125)*hs,.004,'sub')
        G.cone(c+V(.006,.0100,.004*sg)*hs,c+V(-.010,.0085,-.004*sg)*hs,.0052*hs,.0045*hs,.008)
    # ears
    earb={}
    for sd,sg in(('L',1),('R',-1)):
        if p['ear']=='prick':
            b0=h(-.012,.066,.036*sg); tpp=h(-.018,.142,.053*sg); R=frame(tpp-b0,V(-1,0,.55*sg)); c=b0*.62+tpp*.38
            G.cone(b0,b0*.5+tpp*.5,.026*hs,.021*hs,.014,zs=1.0)
            G.ell(c,(.0125,.056*hs,.031*hs),.014,rot=R)
            G.ell(b0*.42+tpp*.58,(.0075,.047*hs,.016*hs),.012,rot=R)
            G.ell(c+(R[0]*.017).astype(np.float32),(.0125,.047*hs,.0215*hs),.007,'sub',rot=R)
            G.ell(b0*.42+tpp*.58+(R[0]*.021).astype(np.float32),(.019,.034*hs,.017*hs),.007,'sub',rot=R)
        else:
            b0=h(-.012,.056,.046*sg); tpp=h(-.022,-.040,.074*sg); R=frame(tpp-b0,V(0,.25,sg)); c=b0*.5+tpp*.5
            G.ell(c+V(0,0,.004*sg),(.0085,.060*hs,.036*hs),.012,rot=R)
            G.cone(b0,b0*.6+tpp*.4,.013*hs,.012*hs,.02)
        earb[sd]=(b0,tpp)
    v,f=G.mesh()
    # drop loose bits
    import scipy.sparse as sp, scipy.sparse.csgraph as cg
    A=sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),)*2); _,lab=cg.connected_components(A,False); big=np.bincount(lab).argmax(); f=f[lab[f[:,0]]==big]; u,inv=np.unique(f,return_inverse=True); v=v[u]; f=inv.reshape(-1,3).astype(int)
    keep=lambda q: np.clip(1-np.linalg.norm(q-h(-.09,.02),axis=1)/.17,0,1)**.6
    body=mkobj('Body',v,f,30000,keep); shb=mkobj('ShellB',v,f,12500,lambda q: .25+.75*keep(q))
    # jaw
    g2=Grid(V(m2[0]-.05,ym-.08,-.06),V(H[0]+.03,ym+.02,.06),.0022)
    j2=V(m2[0]+.010,ym-.0150*hs,0)
    g2.cone(h(-.040,-.030),j2,.024*hs,.0145*hs*mt,.01,zs=.95)
    for sg in(1,-1): g2.cone(h(-.045,-.024,0.022*sg),j2+V(.004,.003,.004*sg),.014*hs,.0105*hs*mt,.014)
    sl,X,Y,Z=g2.win(g2.lo,g2.lo+g2.n*g2.h); g2.put(sl,-(Y-(ym-.0025-.004*np.cos(np.clip((X-m2[0])/(.10),0,1)*3.1)))+0*X*Z,.004,'sub')
    v,f=g2.mesh(); jaw=mkobj('Jaw',v,f,3500); shj=mkobj('ShellJ',v,f,1300)
    # ---------- colours
    C=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
    def paint(q,nr,isjaw):
        n=len(q); x=(q[:,0]-H[0])/hs; y=(q[:,1]-H[1])/hs; z=np.abs(q[:,2])/hs; col=np.zeros((n,3)); mix=lambda a,b,t:a*(1-t[:,None])+b*t[:,None]
        headm=ss(.05,-.02,x); under=ss(.0,-.75,nr[:,1]); low=ss(by-ch*.35,by-ch*.95,q[:,1]); muz=ss(-.075,-.10,x)*headm
        legm=ss(lg*1.0,lg*.5,q[:,1]); no=noise(q,38,3); n2=noise(q,14,5)
        fl=np.full(n,1.0)
        if name=='golden':
            col[:]=C('b98f5c'); col=mix(col,C('dcc096'),np.clip(low*.8+legm*.6+under*.4,0,1)); col=mix(col,C('9a7040'),ss(.2,1,n2)*.5); 
            ear=ss(.045,.06,z)*headm*ss(.075,.05,y); col=mix(col,C('94673a'),ear*.8); col=mix(col,C('dcc09a'),muz*.5)
        elif name=='black':
            col[:]=C('231e1a'); col=mix(col,C('3a2a1e'),ss(.0,1,n2)*.6); chest=ss(.09,.045,np.abs(q[:,2]))*ss(-.17,-.24,q[:,0]/L)*ss(by+.05,by,q[:,1]); col=mix(col,C('d8d2c6'),chest*.9*ss(-.4,.1,no)); col=mix(col,C('cfc8bc'),ss(.05,.03,q[:,1])*.9*(q[:,0]<0))
            col=mix(col,C('3a3530'),muz*.35)
        elif name=='white':
            col[:]=C('ece6da'); col=mix(col,C('cdb48c'),np.clip(ss(.2,.9,n2)*.35+legm*.15,0,1)); ear=ss(.045,.06,z)*headm; col=mix(col,C('d8b98c'),ear*.8)
            tear=np.exp(-(((x+.105)/.012)**2+((y-.012)/.02)**2+((z-.026)/.012)**2)); col=mix(col,C('9a6a44'),np.clip(tear,0,1)*.7)
        elif name=='shiba':
            col[:]=C('b8733a'); col=mix(col,C('8a4d22'),ss(.2,1,n2+nr[:,1]*.5)*.55); uraj=np.clip(low+ss(-.2,-.7,nr[:,1])*.8+legm*.55+ss(-.19,-.25,q[:,0]/L)*ss(by+.10,by+.02,q[:,1])*.9,0,1); col=mix(col,C('ead9bf'),uraj)
            ck=headm*np.clip(ss(.012,-.012,y)+muz*ss(.022,.0,y-.0)*.9+np.exp(-(((x+.088)/.014)**2+((y-.055)/.009)**2+((z-.021)/.011)**2)),0,1); col=mix(col,C('efe2cc'),ck)
            tl=ss(.31,.35,q[:,0]/L)*0; col=mix(col,C('ead9bf'),tl)
        else:
            col[:]=C('7a5430'); s=np.sin(q[:,0]*95/L+4*noise(q,16,8)+q[:,1]*22)+.5*no; col=mix(col,C('1a130d'),ss(-.15,.45,s)*(1-.45*low)); col=mix(col,C('18120e'),muz*.85); col=mix(col,C('8a6844'),low*.3)
        # eye rims + lips + nose
        er=np.minimum(*[np.linalg.norm((q-eye[s]-V(-.005,.001,.005*s)*hs)*V(1,1.25,1),axis=1) for s in(1,-1)])/hs
        rim=ss(.0185,.0145,er); col=mix(col,C('0d0a09'),rim)
        nd=np.linalg.norm((q-NO)/(V(.0125,.0115,.0165)*hs),axis=1); ns=ss(1.30,1.12,nd)*(0 if isjaw else 1)+0*nd; col=mix(col,C('0b0a0b'),ns)
        ln=ss(.0065,.0030,np.abs(q[:,1]-ym+(.0215*hs if not isjaw else .003))/hs)*ss(-.066,-.074,x)*(.85 if not isjaw else 1); inm=(nr[:,1]*(1 if isjaw else -1)>.55)*(np.abs(q[:,1]-ym)/hs<.012)*(x<-.066)
        col=mix(col,C('120c0c'),ln*(1-inm)); inn=ss(.026,.017,z)*inm; col=mix(col,C('8d3f42'),inn)
        # fur length map (metres)
        F=p['fur']; fl=np.full(n,F); fl*=1-.62*headm; fl*=1-.55*legm; 
        if name in('golden','white'): fl*=1+.35*low*(1-headm)
        fl*=1-.75*muz; fl*=1-ss(.028,.013,er); fl*=1-ss(1.9,1.15,nd); fl*=1-np.clip(ln+inm,0,1); 
        fl*=ss(.004,.02,q[:,1])*.8+.2; 
        if p['ear']=='prick':
            for sd,sg in(('L',1),('R',-1)):
                b0,tpp=earb[sd]; R=frame(tpp-b0,V(-1,0,.55*sg)); c=b0*.6+tpp*.4; d=(q-c); fr=d@R[0]; inn=ss(.6,.9,nr@R[0])*ss(.045,.03,np.abs(d@R[1])/hs)*ss(.022,.014,np.abs(d@R[2])/hs)*(fr>-.02)*(fr<.02)
                col=mix(col,C('a8796a')*(.35 if name in('black','tiger') else 1),inn*.75); fl*=1-.55*inn; 
            fl*=1-.35*ss(.08,.10,y)*headm
        return np.clip(col,0,1),np.clip(fl,0,.06)
    rb=lambda a,b,pa,r:(a,b,pa,r)
    B={'hips':rb(J['hip'],J['sp1'],None,ch*.55),'spine':rb(J['sp1'],J['sp2'],'hips',ch*.6),'chest':rb(J['sp2'],J['nk1'],'spine',ch*.7),'neck1':rb(J['nk1'],J['nk2'],'chest',.062),'neck2':rb(J['nk2'],J['hd'],'neck1',.055),'head':rb(J['hd'],J['nose'],'neck2',.045),'jaw':rb(J['jaw'],j2,'head',.001)}
    for sd in'LR':
        B['ear'+sd]=rb(earb[sd][0],earb[sd][1],'head',.012)
        a,e,wr,pw=legs['f'+sd]; B['f1'+sd]=rb(a,e,'chest',.035);B['f2'+sd]=rb(e,wr,'f1'+sd,.026);B['f3'+sd]=rb(wr,pw+V(-.02,-.005,0),'f2'+sd,.02)
        a,e,wr,pw=legs['h'+sd]; B['h1'+sd]=rb(a,e,'hips',.05);B['h2'+sd]=rb(e,wr,'h1'+sd,.03);B['h3'+sd]=rb(wr,pw+V(.004,.012,0),'h2'+sd,.019);B['h4'+sd]=rb(pw+V(.004,.006,0),pw+V(-.045,-.004,0),'h3'+sd,.017)
    for i in range(4): B['tail%d'%(i+1)]=rb(tp[i],tp[i+1],'hips' if i==0 else 'tail%d'%i,tr[i])
    names=list(B); arm=armature(B); ji=names.index('jaw')
    for o,isj in((body,0),(jaw,1),(shb,0),(shj,1)):
        q=verts(o); nr=vnorm(o); c,fl=paint(q,nr,isj); setdata(o,c,fl/.06,'Fur')
        if isj: W=np.zeros((len(q),len(names))); W[:,ji]=1
        else:
            D=np.stack([np.maximum(segd(q,B[n][0],B[n][1])-B[n][3],0)+.006 for n in names],1); W=D**-3.5; W[:,ji]=0
            for k,n in enumerate(names):
                if n[:2] in('f1','f2','f3','h1','h2','h3','h4'): W[:,k]*=(q[:,2]*(1 if n[-1]=='L' else -1)>-.004)
                if n[:3]=='ear': 
                    b0,tpp=earb[n[-1]]; W[:,k]*=ss(-.005,.02,(q-b0)@(tpp-b0)/np.linalg.norm(tpp-b0))*(q[:,2]*(1 if n[-1]=='L' else -1)>0)
                if n[:4]=='tail': W[:,k]*=ss(-.01,.03,(q-T0)@(V(1,.3,0) if p['tail']!='curl' else V(.6,.7,0)))
            hm=ss(.02,-.04,(q[:,0]-H[0])/hs)*ss(-.07,-.03,(q[:,1]-H[1]))
            for k,n in enumerate(names):
                if n not in('head','earL','earR'): W[:,k]*=1-hm*.999
            W/=W.sum(1,keepdims=True); W=smoothw(o,W,5)
        bind(o,arm,W,names)
    # -------- eyes / teeth / tongue / claws
    def rigid(nm,parts,mat):
        vs=[];fs=[];cs=[];ws=[];k=0
        for (vv,ff,cc,bn) in parts: vs.append(vv);fs.append(ff+k);k+=len(vv);cs.append(np.broadcast_to(cc,(len(vv),3)));w_=np.zeros((len(vv),len(names)));w_[:,names.index(bn)]=1;ws.append(w_)
        o=mkobj(nm,np.concatenate(vs),np.concatenate(fs)); setdata(o,np.concatenate(cs),None,mat); bind(o,arm,np.concatenate(ws),names)
    def sph(c,r,nu=20,nv=14):
        th=np.linspace(0,np.pi,nv+1);ph=np.arange(nu)*2*np.pi/nu; u=np.array([[np.cos(t),np.sin(t)*np.cos(a),np.sin(t)*np.sin(a)] for t in th for a in ph])
        ff=[]; 
        for i in range(nv):
            for j in range(nu): a=i*nu+j;b=i*nu+(j+1)%nu;c1=a+nu;d=b+nu; ff+=[[a,b,d],[a,d,c1]]
        return u,np.array(ff)
    pr=[]
    for sg in(1,-1):
        u,ff=sph(0,1,36,30); g=V(-.80,.06,.60*sg); g/=np.linalg.norm(g); R=np.stack([g,np.cross(V(0,1,0),g)/np.linalg.norm(np.cross(V(0,1,0),g)),np.cross(g,np.cross(V(0,1,0),g))/np.linalg.norm(np.cross(V(0,1,0),g))]); q=u@R
        ang=np.degrees(np.arccos(np.clip(u[:,0],-1,1))); ir=C('4a2812') if name not in('white','black') else C('2a1509'); cc=np.where(ang[:,None]<24,C('030303'),np.where(ang[:,None]<47,ir*(.6+.4*ss(24,42,ang))[:,None],np.where(ang[:,None]<54,C('120a06'),C('6a5a50'))))
        pr.append((eye[sg]+V(.0045,0,-.0045*sg)*hs+q*.0128*hs*(1+.05*(ang<40)[:,None]),ff,cc,'head'))
    rigid('Eyes',pr,'Eye')
    pr=[]
    def tooth(b,t,r,bn,c='e9dfc6'):
        u,ff=sph(0,1,8,8); b=np.array(b);t=np.array(t); ax=(t-b); ln=np.linalg.norm(ax); R=frame(ax,V(1,.01,.02)); s=(u[:,0]+1)/2; rad=r*np.sqrt(np.clip(1-s**1.4,0,1))+1e-5; rr=np.linalg.norm(u[:,1:],axis=1)+1e-9
        q=b+np.outer(s,ax)+(u[:,1]/rr*rad*(rr>1e-6))[:,None]*R[0]+(u[:,2]/rr*rad*(rr>1e-6))[:,None]*R[2]; pr.append((q,ff,C(c),bn))
    yu=ym+.001; yl=ym-.004
    for sg in(1,-1):
        zc=.0118*hs*mt
        tooth((m2[0]+.001,yu,zc*sg),(m2[0]-.000,yu-.0125*hs,zc*1.05*sg),.0036*hs,'head'); tooth((m2[0]-.004,yl,zc*.8*sg),(m2[0]-.006,yl+.0095*hs,zc*.9*sg),.0032*hs,'jaw')
        for i in range(3): tooth((m2[0]-.0065+i*.0012,yu,(.0022+.0042*i)*sg*hs),(m2[0]-.0070+i*.0012,yu-.006*hs,(.0022+.0042*i)*sg*hs),.0019*hs,'head'); tooth((m2[0]-.0055+i*.0012,yl,(.002+.0036*i)*sg*hs),(m2[0]-.0060+i*.0012,yl+.0055*hs,(.002+.0036*i)*sg*hs),.0017*hs,'jaw')
        for i in range(4): xx=m2[0]+.012+i*ml*.22; zz=(.0125+.0028*i)*hs*mt; tooth((xx,yu,zz*sg),(xx,yu-(.006+.0016*i)*hs,zz*sg),.0042*hs,'head'); tooth((xx-.005,yl,zz*.88*sg),(xx-.005,yl+(.005+.0014*i)*hs,zz*.88*sg),.0038*hs,'jaw')
    u,ff=sph(0,1,16,24); q=u*np.array([ml*.78,.0042,.0125*hs]); q[:,1]-=.002*np.exp(-(q[:,2]/.003)**2); pr.append((q+V(m2[0]+ml*.55,yl+.003,0),ff,C('b5595c'),'jaw'))
    for k in legs:
        q=legs[k][3]
        for i,tz in enumerate((-.0175,-.006,.006,.0175)): xx=q[0]-.047-(.006 if i in(1,2) else 0); tooth((xx,.0195,q[2]+tz),(xx-.012,.009,q[2]+tz),.0032,k[0]+('3' if k[0]=='f' else '4')+k[1],'2a221e' if name!='white' else '6b5a50')
    rigid('Mouth',pr,'Mouth')
    # nylon muzzle
    fx=p['fur']*.16; g3=Grid(V(m2[0]-.04,H[1]-.14,-.13),V(H[0]+.06,H[1]+.14,.13),.0022)
    A0=h(-.066,-.006); A1=m2+V(-.004,-.0075,0)*hs; ra,rb_=(.0455*hs*mt+fx,.0350*hs*mt+fx*.6)
    g3.cone(A0,A1,ra,rb_,.002,zs=.98); g3.cone(A0+V(.02,0,0),A1-V(.02,0,0),ra-.0048,rb_-.0048,.002,'sub',zs=.98)
    sl,X,Y,Z=g3.win(g3.lo,g3.lo+g3.n*g3.h); g3.put(sl,X-(m2[0]+.004)+0*(Y+Z),.002,'sub'); g3.put(sl,-(X-(H[0]-.077*hs)+.25*(Y-H[1]))+0*Z,.002,'sub')
    tx=(m2[0]+.004-A0[0])/(A1[0]-A0[0]); cy=A0[1]+(A1[1]-A0[1])*tx; rr_=ra+(rb_-ra)*(tx*.7+.3*tx*tx*(3-2*tx))-.0024
    for i in range(28):
        a,b=i*np.pi/14,(i+1)*np.pi/14; g3.cone(V(m2[0]+.005,cy+math.cos(a)*rr_,math.sin(a)*rr_*.98),V(m2[0]+.005,cy+math.cos(b)*rr_,math.sin(b)*rr_*.98),.0036,.0036,.002)
    ring=[h(.012+.02*math.cos(t)*0-.03*max(-math.cos(t),0),.012+math.cos(t)*(.071 if math.cos(t)>0 else .066),math.sin(t)*.066)+V(0,math.cos(t),math.sin(t))*fx for t in np.linspace(0,2*np.pi,33)]
    for i in range(32): g3.cone(ring[i],ring[i+1],.0048,.0048,.003)
    for sg in(1,-1):
        q=h(-.012,-.004,.064*sg)+V(0,0,fx*sg); g3.cone(A0+V(.0,.004,(ra-.002)*sg*.97),q,.0045,.0045,.004); 
    v,f=g3.mesh(); mz=mkobj('Muzzle',v,f,7000); setdata(mz,np.tile([.018,.02,.026],(len(verts(mz)),1)),None,'Muzzle'); W=np.zeros((len(verts(mz)),len(names))); W[:,names.index('head')]=1; bind(mz,arm,W,names)
    arm.scale=(p['scale'],)*3
    import json
    export(f'/home/claude/game/assets/dog_{name}.glb')
    print(name,[len(o.data.polygons) for o in(body,jaw)],round(time.time()-t0,1),flush=True)
    return arm
if __name__=='__main__':
    for n in(sys.argv[1:] or P): build(n)
