import sys,shutil; from core import *
J={}
def reg(f): J[f.__name__]=f; return f
def breath(dur,F,seed,pk=.3):
    return voice(dur,100,[(0,0),(pk,1),(1,0)],F,seed,asp=12,jit=.1)
def snapfx(seed,wet=.5):
    r=np.random.default_rng(seed); n=int(.16*SR); y=np.zeros(n)
    for t,g in ((0,1),(.0045+r.uniform(0,.003),.7),(.011,.25)):
        f=np.array([950,1450,2150,2900,3800,5200,6900,8800])*r.uniform(.9,1.1,8)
        add(y,modal(.05,f,.0055*(1200/f)**.45,r.uniform(.4,1,8)*(1500/f)**.25,r,.00015),t,g*.5)
        add(y,nz(bp(noise(200,seed+int(t*1e4)),1500,12000))*np.exp(-np.arange(200)/22),t,g*.55)
    add(y,modal(.08,[165,260,410],[.013,.011,.009],[1,.8,.6],r,.002),.0005,.45)  # jaw/skull body
    for i in range(14): # wet mouth: decaying bubble chirps
        t=.012+r.exponential(.03); m=int(.006*SR); tt=np.arange(m)/SR; f=r.uniform(900,3200)
        add(y,np.sin(2*np.pi*(f*tt+f*30*tt**2))*np.exp(-tt/.0016),t,wet*r.uniform(.03,.13))
    return y
def bark(seed,dur,f0pk,F,space,ch=.12,asp=.5,sub=.1,fall=.62,lo=.55):
    # abrupt onset, f0 arch, jaw opens then closes (F1/F2 sweep), rough attack and offset
    f0=[(0,f0pk*.62),(.10,f0pk*.9),(.28,f0pk),(.55,f0pk*.9),(.8,f0pk*fall),(1,f0pk*lo)]
    amp=[(0,.0),(.02,.6),(.07,1),(.2,.97),(.45,.85),(.7,.35),(.88,.07),(1,0)]
    m=np.array([0,.15,.4,.7,1]); op=np.array([.62,.95,1.06,.92,.7])
    FF=[(list(zip(m,f*(1+(op-1)*w))),b) for (f,b),w in zip(F,(1,.55,.3,.2,.1,.1))]
    y=voice(dur,f0,amp,FF,seed,oq=[(0,.7),(.2,.5),(.6,.55),(1,.8)],ta=[(0,.03),(.15,.008),(.6,.014),(1,.07)],jit=[(0,.05),(.2,.014),(.65,.02),(1,.06)],shim=.09,
      sub=[(0,sub*2),(.25,sub),(1,sub*2.5)],chaos=[(0,ch*4),(.13,ch),(.5,ch*.7),(.75,ch*2),(1,ch*4)],asp=[(0,asp*4),(.12,asp),(.5,asp*.7),(1,asp*5)],space=space,wob=.012)
    o=np.zeros(int((dur+.24)*SR))
    add(o,breath(.024,FF,seed+9,.8),0,.07); add(o,y,.012)
    add(o,breath(.17,[(F[0][0]*.8,200),(F[1][0],250),(F[2][0],300)],seed+3,.2),.03+dur*.78,.05)  # breath release
    c=nz(bp(noise(int(.05*SR),seed),60,260))*env(int(.05*SR),.004,.012); add(o,c,.012,.25)          # chest thump
    return o
MED=[(820,130),(1650,170),(2700,240),(3700,300)]
SM=[(1250,170),(2650,260),(4300,350)]
BIG=[(520,90),(1150,130),(1950,180),(2800,230),(3650,280)]
@reg
def barks():
    save('bark1',bark(11,.17,560,MED,1050),pres=11)
    save('bark2',bark(23,.145,660,[(f*1.06,b) for f,b in MED],1100,ch=.18,sub=.25),pres=11)
    a=bark(37,.19,500,[(f*.95,b) for f,b in MED],1000,ch=.22,asp=.7); b=bark(41,.15,590,MED,1050,ch=.16)
    y=np.zeros(int(.75*SR)); add(y,a,0); add(y,b,.31,.85); save('bark3',y,pres=11)
    save('bark_s1',bark(51,.115,1080,SM,1700,ch=.07,asp=.4,sub=.06),pres=6,pf=3000)
    y=np.zeros(int(.6*SR)); add(y,bark(57,.10,1220,SM,1750,ch=.09,sub=.05),0); add(y,bark(58,.105,1120,SM,1750,ch=.12,sub=.1),.215,.9); save('bark_s2',y,pres=6,pf=3000)
    save('bark_big1',bark(63,.25,330,BIG,800,ch=.24,asp=.7,sub=.3),sat=1.7,pres=12,pf=1200)
def growl(dur,f0,F,seed,space,ch=.32,breathin=None):
    r=np.random.default_rng(seed); K=16; t=np.linspace(0,1,K)
    A=np.interp(t,[0,.12,.35,.7,.88,1],[0,.55,.85,1,.6,0])*(1+.22*r.standard_normal(K)); A=np.maximum(A,.04); A[0]=A[-1]=0
    if breathin: A*=1-.93*np.exp(-((t-breathin)/.035)**2)
    fc=f0*np.interp(t,[0,.3,.7,1],[.85,1,1.12,.82])*(1+.06*r.standard_normal(K))
    G=lambda v:list(zip(t,v))
    lift=np.interp(t,[0,.4,.75,1],[.93,1,1.09,.95])  # lip lift raises formants
    FF=[(G(f*(1+(lift-1)*w)),b) for (f,b),w in zip(F,(1,1.3,.8,.6,.4))]
    y=voice(dur,G(fc),G(A),FF,seed,oq=.42,ta=.006,jit=.05,shim=.22,sub=G(np.clip(.35+.3*r.standard_normal(K),0,.9)),chaos=G(np.clip(ch*(1+.7*r.standard_normal(K)),.05,.8)),asp=1.1,space=space,wob=.04)
    y2=voice(dur,G(fc*1.97),G(A),FF,seed+1,oq=.5,ta=.012,jit=.06,shim=.3,chaos=.35,asp=1.6,space=space,wob=.05) # ventricular/second source
    y=y+.33*y2; n=len(y)
    air=bp(noise(n,seed+2),1800,7000)*np.interp(np.arange(n),np.linspace(0,n,K),A)*np.abs(slow(n,SR,60,r)); y=y+.055*nz(air)
    if breathin: add(y,breath(.16,[(600,200),(1500,250),(2600,300)],seed+5,.5),(breathin*dur-.07),.16)
    return y
G1=[(360,70),(920,110),(1820,170),(2800,230)]
@reg
def growls():
    save('growl1',growl(2.1,64,G1,101,1000),sat=1.6,fo=.06,pres=14,pf=1300); shutil.copy(OUT+'growl1.wav',OUT+'growl.wav')
    save('growl2',growl(1.7,88,[(430,80),(1150,130),(2250,190),(3400,260)],117,1250,ch=.42),sat=1.6,fo=.06,pres=12,pf=1500)
    save('growl3',growl(2.4,46,[(300,60),(760,100),(1550,150),(2400,200)],131,820,ch=.26,breathin=.52),sat=1.7,fo=.08,pres=14,pf=1100)
def snarl(seed,dur,f0,sc=1.):
    F=[([(0,480*sc),(.5,780*sc),(1,620*sc)],120),([(0,1300*sc),(.5,1750*sc),(1,1500*sc)],170),(2700*sc,230),(3800*sc,300)]
    A=[(0,0),(.08,.6),(.2,.45),(.35,.95),(.5,.7),(.72,1),(.9,.8),(1,0)]
    kw=dict(oq=.5,jit=.05,shim=.25,space=1050*sc)
    y=voice(dur,[(0,f0*.7),(.4,f0*1.2),(.75,f0*1.5),(1,f0)],A,F,seed,ta=.006,chaos=.55,sub=.5,asp=1.5,wob=.05,**kw)
    y2=voice(dur,[(0,f0*2.6),(.5,f0*3.8),(1,f0*3)],A,F,seed+1,ta=.012,chaos=.4,sub=.3,asp=1.5,wob=.05,**kw)
    n=len(y); rr=np.random.default_rng(seed); am=1+.35*np.tanh(2*slow(n,SR,45,rr)); return (y+.6*y2)*am
@reg
def snarls():
    for i,(sd,f,sc) in enumerate(((201,105,1.),(219,135,1.12))):
        d=.40+.05*i; y=np.zeros(int(.68*SR)); add(y,nz(snarl(sd,d,f,sc)),0,.8); add(y,nz(snapfx(sd)),d-.015,1.); add(y,nz(snarl(sd+7,.12,f*.9,sc)),d+.05,.14)
        save(f'snarl_bite{i+1}',y,sat=1.8,pres=6)
    y=np.zeros(int(.36*SR)); add(y,nz(snapfx(77,.9)),.0,1.); add(y,nz(snarl(78,.13,95)),.05,.07); save('snap',y)
def whinev(dur,f0,amp,seed,asp=.3,**k):
    F=[([(0,820),(.5,980),(1,850)],160),(1900,260),(3100,350),(4600,450)]
    y=voice(dur,f0,amp,F,seed,oq=.72,ta=[(0,.06),(.4,.035),(1,.08)],jit=.013,shim=.08,asp=asp,space=1500,wob=.014,**k)
    b,a=S.iirpeak(1450,1.6,fs=SR); y=y-.55*S.lfilter(b,a,y)   # nasal antiresonance
    n=len(y); t=np.arange(n)/SR; return y*(1+.13*np.sin(2*np.pi*(7.2*t+.25*np.sin(3*t))))
@reg
def whines():
    # whine: rising-falling with register break; vibrato from f0 curve
    def vib(p,dur,rate,dep,seed):
        t=np.linspace(0,1,90); c=crv(p,90); ph=np.cumsum(np.full(90,rate*dur/90)*(1+.25*np.random.default_rng(seed).standard_normal(90)))
        return list(zip(t,c*(1+dep*np.interp(t,[0,.3,1],[.2,.7,1.2])*np.sin(2*np.pi*ph))))
    y=np.zeros(int(1.35*SR))
    add(y,whinev(.95,vib([(0,640),(.12,840),(.4,1130),(.55,1210),(.565,980),(.8,860),(1,610)],.95,7,.018,1),[(0,0),(.08,.5),(.3,.8),(.5,1),(.56,.55),(.65,.8),(.85,.4),(1,0)],301,chaos=[(0,.05),(.52,0),(.56,.3),(.64,0),(.9,.03),(1,.2)]),.03)
    add(y,breath(.28,[(900,250),(1900,300),(3000,350)],302),.96,.05); save('whine',y,fo=.05)
    y=np.zeros(int(1.6*SR))
    for i,(t,d,a,b,c,g) in enumerate(((0,.24,780,1050,890,.6),(.33,.21,850,1190,960,.75),(.65,.62,820,1440,720,1.))):
        add(y,whinev(d,vib([(0,a),(.4,b),(.6,b*.98),(1,c)],d,7.5,.02,i),[(0,0),(.15,.7),(.5,1),(.8,.5),(1,0)],310+i,asp=.38,sub=[(0,0),(.7,0),(.85,.35),(1,.3)]),t,g)
        add(y,breath(.12,[(900,250),(2000,300),(3300,350)],320+i),t+d-.03,.035)
    save('whine2',y,fo=.05)
    y=np.zeros(int(.5*SR))
    add(y,voice(.27,[(0,850),(.12,1500),(.3,1680),(.6,1250),(1,620)],[(0,0),(.05,.8),(.2,1),(.6,.6),(1,0)],[([(0,900),(.25,1500),(1,900)],200),([(0,2100),(.3,2900),(1,2000)],280),(4100,380)],331,oq=.58,ta=.018,jit=.012,shim=.08,chaos=[(0,.3),(.1,.05),(.6,.03),(.85,.2),(1,.4)],sub=[(0,0),(.5,.0),(.7,.3),(1,.4)],asp=.35,space=1500),.01)
    add(y,breath(.15,[(900,250),(2000,300),(3300,350)],335),.24,.05); save('yelp',y,pres=3)
@reg
def airs():
    y=np.zeros(int(1.25*SR))   # nasal sniff bursts
    for i,(t,d,g) in enumerate(((0,.085,.7),(.17,.08,.9),(.33,.075,1.),(.49,.08,.8),(.72,.24,.65))):
        n=int(d*SR); x=noise(n,400+i); e=np.sin(np.pi*np.linspace(0,1,n)**.7)**1.5*(1+.3*slow(n,SR,120,np.random.default_rng(i)))
        z=bp(x,700,2300,1)+.55*bp(x,3000,8500,1)+.5*bp(x,1200,1700,2); z+=.25*bp(x,150,500,1); add(y,z*e,t+.01,g)
    save('sniff',y,lp=7000,sat=1.1,fi=.004)
    n=4*SR; y=np.zeros(n); r=np.random.default_rng(5); N=18
    for i in range(N):
        t=i*4/N+r.normal(0,.004); g=1+.12*r.standard_normal(); s=r.uniform(.96,1.05)
        ex=voice(.115*r.uniform(.94,1.06),[(0,190),(.4,230),(1,170)],[(0,0),(.25,1),(.55,.7),(1,0)],[(720*s,190),(1500*s,240),(2550*s,320),(3700*s,400)],500+i,oq=.85,ta=.1,asp=7+3*r.random(),jit=.06,space=1050)
        inh=voice(.095,120,[(0,0),(.55,1),(1,0)],[(1050*s,300),(2300*s,380),(3600*s,450),(5200*s,600)],600+i,asp=200,oq=.9,ta=.1,space=1500); inh=bp(inh,900,20000,1)
        add(y,ex,t,g,True); add(y,nz(inh),t+.118,.42*g,True)
        for _ in range(r.integers(0,3)): add(y,modal(.012,[r.uniform(1200,3000)],[.0018],[1],r,.0002),t+r.uniform(0,.1),.04,True)
    y=y+.12*reverb_circ(y,.12,3); loop('pant',nz(y),-19)
@reg
def foley():
    r=np.random.default_rng(700)
    def claw(g=1.,steel=.5):
        n=int(.16*SR); y=np.zeros(n); m=int(.004*SR)
        add(y,nz(bp(noise(m,int(r.integers(1e9))),1800,9000))*np.exp(-np.arange(m)/SR/.0006),0,.5)
        f=r.uniform([1900,3100,4700,6800],[2500,3900,5900,8800]); add(y,modal(.03,f,[.004,.003,.002,.0015],[1,.8,.6,.4],r,.0002),0,.45)
        f=np.sort(r.uniform(260,2600,9)); add(y,modal(.16,f,r.uniform(.006,.022,9)*(500/f)**.4,r.uniform(.3,1,9)*(400/f)**.5,r,.0006),.0002,.25*steel)
        add(y,modal(.05,[r.uniform(105,150)],[.012],[1],r,.004),0,.3); return y*g   # pad thump
    def scrape(d,seed):
        n=int(d*SR); y=np.zeros(n); t=0; q=np.random.default_rng(seed)
        while t<d: # stick-slip micro impacts, rate follows drag velocity
            v=np.sin(np.pi*t/d)**.7+.12; m=60; add(y,noise(m,int(q.integers(1e9)))*np.exp(-np.arange(m)/9),t,v*q.uniform(.2,1)); t+=q.exponential(1/(420*v))
        z=bp(y,1700,8500,1)
        for f in q.uniform(1500,6500,5): b,a=S.iirpeak(f,14,fs=SR); z+=.35*S.lfilter(b,a,y)
        return nz(z)
    y=np.zeros(int(1.1*SR)); t=.01
    for k in range(7):
        for j in range(r.integers(2,5)): add(y,claw(r.uniform(.35,1)),t+abs(r.normal(0,.02)))
        t+=r.uniform(.09,.17)
    save('claws',y,sat=2.5,wet=.2)
    y=np.zeros(int(1.15*SR))
    for i,(t,d,g) in enumerate(((.0,.16,.6),(.21,.13,.75),(.40,.2,.7),(.68,.14,.55))):
        add(y,scrape(d,720+i),t+.012,g*.6)
        for j in range(3): add(y,claw(r.uniform(.4,1),.8),t+abs(r.normal(0,.006)))
    save('claws2',y,sat=1.8,lp=8000,wet=.2)
    # bite on sleeve+flesh
    y=np.zeros(int(.42*SR)); n=len(y); add(y,modal(.2,[72,118,175,260],[.05,.035,.022,.014],[1,.8,.5,.3],r,.006),0,.9)
    add(y,nz(bp(noise(n,731),150,900,1))*env(n,.002,.018),0,.6); e=env(n,.01,.05)*(1+.6*np.tanh(slow(n,SR,150,r))); add(y,nz(bp(noise(n,732),700,5500,1))*e,.004,.5); add(y,snapfx(733),.002,.16); save('bite_hit',y)
    # kibble: 5 chews, clusters of brittle fractures heard through mouth
    y=np.zeros(int(1.75*SR))
    for k,(t,N,g) in enumerate(((.02,38,1.),(.33,32,.9),(.63,26,.75),(.95,20,.6),(1.27,13,.45))):
        for _ in range(N):
            tt=t+r.gamma(1.6,.016); f=r.uniform([700,1500,2800,4800],[1300,2700,4600,8500]); a=r.pareto(1.7)*.25+.08
            add(y,modal(.02,f,r.uniform(.0008,.003,4),r.uniform(.3,1,4),r,.00015),tt,min(a,1.3)*g*.55); add(y,noise(70,int(r.integers(1e9)))*np.exp(-np.arange(70)/14),tt,min(a,1.)*g*.22)
        add(y,modal(.09,[130,240,390],[.018,.014,.01],[1,.7,.5],r,.003),t+.01,.35*g)
        m=int(.12*SR); add(y,nz(bp(noise(m,750+k),500,2500,1))*env(m,.02,.03),t+.12,.10*g)
    save('treat',y,sat=3.,lp=9000,wet=.12)
    # licks: tongue slap + wet drag + release bubbles
    y=np.zeros(int(1.2*SR))
    for k in range(4):
        t=.01+k*.285+r.uniform(-.012,.012); m=int(.13*SR); x=noise(m,770+k); e=np.sin(np.pi*np.linspace(0,1,m)**.6)**2*(1+.7*np.tanh(slow(m,SR,140,r)))
        add(y,nz(bp(x,900,3800,1)+.5*bp(x,4000,9000,1))*e,t,.33); add(y,modal(.04,[310,620,1150],[.008,.006,.004],[1,.7,.5],r,.001),t,.35)
        for _ in range(16):
            mm=int(.008*SR); q=np.arange(mm)/SR; f=r.uniform(700,2800); add(y,np.sin(2*np.pi*(f*q+f*45*q*q))*np.exp(-q/.0018),t+.03+r.gamma(2,.022),r.uniform(.04,.2))
    save('lick',y,lp=5500,sat=1.8,wet=.1)
@reg
def cloths():
    r=np.random.default_rng(800)
    def cl(d,strokes,seed,lo=350,hi=5200):
        n=int(d*SR); v=np.zeros(n)+.02; T=np.arange(n)/SR
        for t,w,g in strokes: v+=g*np.exp(-((T-t)/w)**2)
        x=noise(n,seed); soft=bp(x,lo*.5,1100,1); hiS=bp(x,lo,hi,1); gm=np.maximum(0,1+.9*slow(n,SR,110,r))
        y=.7*soft*v+hiS*v**1.5*gm
        for _ in range(int(140*d)): # fold crackles
            t=r.uniform(0,d-.02); a=np.interp(t,T,v); m=int(r.uniform(.002,.007)*SR); add(y,bp(noise(m,int(r.integers(1e9))),600,6500,1)*np.hanning(m),t,2.5*a**1.4*r.uniform(.2,1))
        return y
    save('cloth',lp=4800,x=cl(.75,((.12,.06,1),(.3,.09,.7),(.52,.06,.45)),801),wet=.1,sat=1.1,fi=.01,fo=.08); save('cloth2',lp=3800,x=cl(1.1,((.1,.05,.7),(.3,.12,.9),(.62,.07,1.),(.85,.08,.5)),802,250,3800),wet=.1,sat=1.1,fi=.01,fo=.08)
    # nitrile glove: stretch squeaks then snap
    y=np.zeros(int(.75*SR)); n=int(.4*SR); T=np.arange(n)/SR
    f=300+500*T/.4+60*slow(n,SR,30,r); ph=np.cumsum(f)/SR; sq=S.sawtooth(2*np.pi*ph)*np.maximum(0,slow(n,SR,25,r)); 
    add(y,nz(bp(sq,700,4500,1))*np.hanning(n),0,.09); add(y,cl(.4,((.12,.06,.8),(.28,.06,1)),811,900,7000),0,.10)
    m=int(.1*SR); add(y,nz(bp(noise(m,812),500,9000,1))*env(m,.0002,.006),.42,1.); add(y,modal(.1,[210,480,930,1700,2600],[.016,.012,.009,.006,.004],[.8,1,.9,.6,.4],r,.0003),.42,.38); add(y,nz(bp(noise(m,813),800,6000,1))*env(m,.0004,.004),.438,.3); save('glove',y,lp=8500,sat=1.6)
    # muzzle: nylon strap ratchet through slider, then side-release buckle (2 clicks)
    y=np.zeros(int(1.25*SR)); add(y,cl(.8,((.15,.09,.8),(.5,.12,1)),821,700,8000),0,.22)
    for t in np.cumsum(r.uniform(.006,.013,42))+.32: add(y,modal(.01,r.uniform(1800,6000,3),[.0015]*3,[1,.7,.5],r,.0001),t,.07*np.sin(np.pi*min(1,max(0,(t-.32)/.42)))+.01)
    for t,g in ((.9,.45),(.922,1.),(.931,.5)):
        fr=np.array([720,1330,2150,3240,4600,6400])*r.uniform(.94,1.06,6); add(y,modal(.07,fr,[.009,.008,.006,.004,.003,.002],[.5,.8,1,.8,.6,.4],r,.0001),t,g*.33); m=300; add(y,noise(m,int(t*1e4))*np.exp(-np.arange(m)/25),t,g*.16)
    save('muzzle',y,lp=9000)
    y=np.zeros(int(.8*SR)) # body settling on rubber mat over steel table
    for t,g,sc in ((.01,.65,1.15),(.12,1,1.),(.2,.35,1.3)):
        add(y,modal(.35,np.array([58,87,131,190,287,410])*sc,[.07,.06,.045,.03,.02,.014],[.6,.8,1,.9,.7,.45],r,.005),t,g); m=int(.1*SR); add(y,nz(bp(noise(m,int(t*999)),90,700,1))*env(m,.004,.02),t,.6*g)
    add(y,cl(.6,((.14,.05,1),(.33,.09,.5)),831,300,3500),0,.16); save('table_thud',y,fo=.06)
    # shake: ears slap skull twice per 4.6Hz roll + loose skin/fur swish + collar tag
    y=np.zeros(int(1.15*SR)); t=.03; k=0
    while t<.98:
        g=np.interp(t,[0,.15,.7,1],[.45,1,.95,.3])*r.uniform(.8,1.1); m=int(.07*SR); x=noise(m,840+k)
        add(y,nz(bp(x,250,1800,1))*env(m,.0008,.009),t,.75*g); add(y,nz(bp(x,1800,7000,1))*env(m,.0006,.005),t+.001,.35*g); add(y,modal(.07,[140,235,390],[.014,.011,.008],[1,.8,.5],r,.002),t,.45*g)
        add(y,nz(bp(noise(m,870+k),500,4500,1))*np.hanning(m),t+.018,.22*g)
        if k%2==0: add(y,modal(.12,[3350,5120,7480,9900],[.03,.022,.014,.009],[1,.8,.5,.3],r,.0001),t+r.uniform(0,.02),.05*g)
        t+=(.092 if k%2 else .102)*r.uniform(.93,1.07)*np.interp(t,[0,.7,1],[1,1,1.25]); k+=1
    save('shake',y,wet=.12,fo=.06)
VW=dict(a=(760,1250,2550,3500,4400),i=(300,2200,2950,3600,4500),o=(480,850,2450,3400,4300),e=(530,1800,2500,3450,4400),u=(330,750,2300,3300,4300),x=(500,1450,2450,3450,4400),n=(270,1100,2300,3200,4300))
def tract(seq,sc):
    return [([(t,VW[v][k]*sc) for t,v in seq] if len(seq)>1 else VW[seq[0][1]][k]*sc,(85,105,150,210,270)[k]*sc) for k in range(5)]
@reg
def humans():
    for s,sc,f in (('m',1.,1.),('f',1.17,1.78)):
        # "aa!" - glottal-stop onset, pressed voice, small break
        F=tract([(0,'x'),(.12,'a'),(.7,'a'),(1,'x')],sc)
        a=voice(.40,[(0,165*f),(.13,240*f),(.3,262*f),(.6,215*f),(1,135*f)],[(0,0),(.025,.75),(.12,1),(.45,.8),(.75,.35),(1,0)],F,900+len(s)+int(sc*10),oq=[(0,.42),(.3,.48),(.7,.6),(1,.8)],ta=[(0,.01),(.4,.012),(1,.07)],jit=[(0,.03),(.2,.011),(.7,.014),(1,.04)],shim=.07,sub=[(0,.3),(.12,.03),(.7,.05),(.9,.4),(1,.5)],chaos=[(0,.2),(.1,.08),(.4,.05),(1,.12)],asp=[(0,.4),(.15,.16),(.6,.2),(1,1.5)],space=1000*sc)
        y=np.zeros(int(.65*SR)); add(y,a,.02); add(y,breath(.2,tract([(0,'x')],sc),911,.25),.36,.045); save('ow_'+s,y,sat=1.6,pres=13,pf=2300)
        # "ai-yo!"
        F=tract([(0,'a'),(.17,'a'),(.33,'e'),(.42,'i'),(.52,'e'),(.62,'o'),(.9,'o'),(1,'x')],sc)
        a=voice(.66,[(0,180*f),(.1,235*f),(.25,255*f),(.42,232*f),(.55,238*f),(.75,185*f),(1,122*f)],[(0,0),(.02,.7),(.09,1),(.28,.9),(.42,.45),(.55,.85),(.75,.6),(.9,.22),(1,0)],F,920+int(sc*10),oq=[(0,.42),(.3,.5),(1,.72)],ta=[(0,.01),(.5,.016),(1,.06)],jit=[(0,.03),(.12,.01),(.8,.014),(1,.05)],shim=.07,sub=[(0,.25),(.08,.02),(.85,.04),(1,.5)],chaos=[(0,.15),(.08,.05),(1,.08)],asp=[(0,.4),(.1,.13),(.7,.2),(1,1.6)],space=1000*sc)
        y=np.zeros(int(.9*SR)); add(y,a,.02); add(y,breath(.2,tract([(0,'x')],sc),931,.25),.62,.04); save('ouch_'+s,y,sat=1.5,pres=13,pf=2300)
        # sigh: nasal inhale, then breathy falling "haa"
        y=np.zeros(int(1.75*SR)); inh=bp(breath(.42,[(500*sc,300),(1500*sc,350),(2600*sc,400)],941,.65),500,20000,1); add(y,nz(inh),.01,.22)
        F=tract([(0,'x'),(.3,'a'),(1,'x')],sc); d=1.02
        a=voice(d,[(0,150*f),(.2,158*f),(.6,118*f),(1,88*f)],[(0,0),(.16,1),(.4,.75),(.75,.25),(1,0)],F,942+int(sc*10),oq=.82,ta=.085,jit=.016,shim=.08,sub=[(0,0),(.7,.05),(1,.4)],asp=[(0,14),(.13,3.),(.3,.8),(.6,1.5),(1,9)],space=1000*sc)
        add(y,a,.52,.8); save('sigh_'+s,y,sat=1.1,fi=.01,fo=.12)
    r=np.random.default_rng(950); y=np.zeros(int(.5*SR))
    for t,g in ((.005,1.),(.24,.75)): # dental click: suction release, front-cavity resonances, inward air
        m=int(.05*SR); add(y,nz(bp(noise(m,int(t*1e3)),2300,9500,1))*env(m,.0003,.0045),t,.8*g); add(y,modal(.05,[1250,2750,4100,6200],[.004,.0035,.003,.002],[.5,1,.8,.5],r,.0002),t,.5*g); add(y,nz(bp(noise(m,int(t*2e3)),3000,8000,1))*np.hanning(m),t+.004,.12*g)
    save('tsk',y,sat=2.,lp=9000)
@reg
def elec():
    def piezo(d,f,seed):
        n=int(d*SR); t=np.arange(4*n)/(4*SR); r=np.random.default_rng(seed); ff=f*(1+.004*np.exp(-t/.01)); ph=np.cumsum(ff)/(4*SR); x=np.sign(np.sin(2*np.pi*ph)+.06)
        x=S.resample_poly(x,1,4)[:n]; x[-int(.0015*SR):]*=np.linspace(1,0,int(.0015*SR)); x=np.pad(x,(0,int(.02*SR))); y=.08*x
        for fr,q,g in ((2730,11,1),(4050,14,.5),(6900,10,.22),(9800,8,.16),(1250,5,.10)): b,a=S.iirpeak(fr,q,fs=SR); y+=g*S.lfilter(b,a,x)
        return y
    save('beep_start',piezo(.09,2700,1),wet=.12,sat=.8)
    y=np.zeros(int(.36*SR)); add(y,piezo(.10,2730,2),0); add(y,piezo(.13,2730,3),.16); save('beep_ok',y,wet=.12,sat=.8)
    y=np.zeros(int(.62*SR)); [add(y,piezo(d,f,4),t) for t,d,f in ((0,.16,2050),(.22,.30,1380))]; save('beep_fail',y,wet=.12,sat=.8)
    # phone: ERM motor spins up to 172Hz, damped by palm; case rattle at each rev
    n=int(1.05*SR); T=np.arange(n)/SR; r=np.random.default_rng(960); f=172*(1-np.exp(-T/.045))*np.where(T>.85,np.exp(-(T-.85)/.08),1)*(1+.01*slow(n,SR,12,r)); ph=np.cumsum(f)/SR
    a=(f/172)**2; x=sum(g*np.sin(2*np.pi*k*ph+k) for k,g in ((1,1),(2,.45),(3,.3),(4,.16),(5,.12),(7,.07)))*a
    p=ph%1; rat=np.exp(-p*9)*bp(noise(n,961),900,5000,1)*a*(1+.4*slow(n,SR,40,r)); hous=np.zeros(n)
    for fr in (410,860,1520,2300): b,c=S.iirpeak(fr,9,fs=SR); hous+=S.lfilter(b,c,(p<.12)*a*(1+.2*slow(n,SR,60,r)))
    save('phone',nz(x)*.6+.18*nz(rat)+.35*nz(hous-hous.mean()),wet=.08,sat=1.1,fo=.05)
def peaks(n,sec,L_): # snap freqs to loop periodicity
    t=np.arange(n)/SR; return sum(g*np.sin(2*np.pi*round(f*sec)/sec*t+f)*(1+.12*np.sin(2*np.pi*round(m*sec)/sec*t)) for f,g,m in L_)
def dogvar(k):
    c=k%5
    if c==0: return bark(1000+k,.17,540+9*k%90,MED,1050,ch=.15)
    if c==1: return bark(1000+k,.12,1050+13*k%150,SM,1700,ch=.08)
    if c==2: return bark(1000+k,.24,340,BIG,800,ch=.22,sub=.3)
    if c==3: return bark(1000+k,.15,660,MED,1100,ch=.2,sub=.2)
    return nz(whinev(.7,[(0,700),(.4,1150),(1,680)],[(0,0),(.3,1),(1,0)],1000+k))
@reg
def ambs():
    r=np.random.default_rng(1100)
    n=12*SR; ac=psd_noise(n,lambda f:(1/(1+(f/170)**1.15))*(1+1.3*np.exp(-((f-310)/90)**2)+.8*np.exp(-((f-880)/220)**2))/(1+(f/6500)**3)*(f/(f+45)),1)
    t=np.arange(n)/SR; ac*=1+.05*np.sin(2*np.pi*t/6)+.03*np.sin(2*np.pi*t/2.4+1)
    y=ac+.09*peaks(n,12,((120,1,.25),(240,.55,.33),(360,.3,.17),(59,.5,.25),(480,.15,.5),(1187,.05,.4)))
    ev=np.zeros(n)
    for tt,g in ((2.3,.5),(2.42,.35),(6.9,.6),(9.4,.3)): f=r.uniform(500,3500,6); add(ev,modal(.12,f,r.uniform(.004,.02,6),r.uniform(.3,1,6),r,.0005),tt,g,True)
    y+=2.6*nz(reverb_circ(ev,.5,2,3500)); loop('amb_clinic',y,-26); shutil.copy(OUT+'amb_clinic.wav',OUT+'hum.wav')
    n=16*SR; t=np.arange(n)/SR
    fan=psd_noise(n,lambda f:1/(1+(f/230)**1.2)*(1+1.2*np.exp(-((f-520)/160)**2))/(1+(f/5000)**3)*(f/(f+50)),7)*(1+.10*np.sin(2*np.pi*11.5*t)+.05*np.sin(2*np.pi*t/8)); fan+=.12*peaks(n,16,((92,1,.25),(184,.6,.5),(276,.3,.25)))
    y=.42*fan
    for k,(tt,reps,gap,g,lp) in enumerate(((.8,3,.42,.8,2600),(3.4,4,.27,.45,3600),(5.6,2,.6,1.,1700),(7.5,5,.36,.35,2000),(10.2,3,.3,.55,3000),(9.,1,.5,.2,2200),(12.4,2,.75,.75,1500),(14.1,4,.33,.6,2400),(15.3,2,.4,.28,1800))):
        ev=np.zeros(n)
        for j in range(reps): add(ev,nz(dogvar(5*(j+3*k)+(k if k!=5 else 4)%5)),tt+j*gap*r.uniform(.85,1.2),r.uniform(.7,1),True)
        w=reverb_circ(ev,1.25,20+k,lp,.004+.003*k); d=np.fft.irfft(np.fft.rfft(ev)/(1+(np.fft.rfftfreq(n,1/SR)/lp)**2),n)
        y+=g*(4.6*w/np.abs(w).max()+1.7*d/np.abs(d).max())
    dr=np.zeros(n)
    for i in range(11): # drips: bubble chirp
        m=int(.05*SR); q=np.arange(m)/SR; f=r.uniform(900,1700); add(dr,np.sin(2*np.pi*(f*q+f*5*q*q))*np.exp(-q/.011),i*16/11+r.uniform(-.12,.12),r.uniform(.5,1),True); add(dr,noise(60,i)*np.exp(-np.arange(60)/10),i*16/11,.05,True)
    y+=1.1*nz(dr)+.9*nz(reverb_circ(dr,1.1,40)); loop('amb_shelter',y,-24)
    bab=np.zeros(n)
    for v in range(14):
        fem=v%2; sc=1.17 if fem else r.uniform(.95,1.04); base=r.uniform(175,235) if fem else r.uniform(95,135); st=np.zeros(n); T=r.uniform(0,2.); g=r.uniform(.35,1)
        while T<15.4: # phrases of continuous syllables
            N=int(r.integers(4,12)); ts=np.cumsum(r.uniform(.12,.25,N)); d=ts[-1]+.1; seq=[(0,'x')];A=[(0,0)];f0=[(0,base*1.1)];p=0; asp=[(0,.3)]
            for q in ts:
                a0,b0=p/d,q/d; mid=(a0+b0)/2; seq+=[(a0+(b0-a0)*.12+1e-4,r.choice(list('xnie'))),(mid,r.choice(list('aaieoxu')))]; A+=[(a0+(b0-a0)*.1+1e-4,r.uniform(.03,.3)),(mid,r.uniform(.6,1))]
                asp+=[(a0+(b0-a0)*.1+1e-4,r.choice([.3,3.,.2])),(mid,.15)]; f0.append((mid,base*(1.15-.3*mid)*r.uniform(.86,1.2))); p=q
            seq.append((1,'x'));A.append((1,0));f0.append((1,base*.75));asp.append((1,1.))
            add(st,voice(d,f0,A,tract(seq,sc),int(r.integers(1e9)),oq=.6,ta=.025,jit=.012,asp=asp,space=1000*sc,wob=.02),T,g*r.uniform(.7,1),True); T+=d+r.exponential(.9)+.15
        f=np.fft.rfftfreq(n,1/SR); lp=r.uniform(1300,2800); w=reverb_circ(st,1.6,60+v,lp,.012); d=np.fft.irfft(np.fft.rfft(st)/(1+(f/lp)**2),n); bab+=w/w.std()*g*.65+d/d.std()*g*.6
    fan=psd_noise(n,lambda f:1/(1+(f/150)**1.3)/(1+(f/3500)**2)*(f/(f+45)),70)*(1+.16*np.sin(2*np.pi*3.25*t)+.06*np.sin(2*np.pi*9.75*t))
    y=bab/bab.std()+.34*fan
    ch=np.zeros(n)
    for tt,d in ((4.6,.5),(11.7,.32)): # chair legs: stick-slip relaxation oscillation exciting frame modes
        m=int(d*SR); q=np.arange(m)/SR; f=(210+90*np.sin(np.pi*q/d))*(1+.06*slow(m,SR,30,r)); p=np.cumsum(f)/SR; s=S.sawtooth(2*np.pi*p)+.5*noise(m,3); z=np.zeros(m)
        for fr in (430,910,1480,2350,3300): b,c=S.iirpeak(fr,12,fs=SR); z+=S.lfilter(b,c,s)
        add(ch,nz(z)*np.sin(np.pi*q/d)**.5,tt,1,True)
    y+=1.3*nz(reverb_circ(ch,1.6,80,3000)); loop('amb_hall',y,-24)
if __name__=='__main__':
    import time
    for k in (sys.argv[1:] or J): t=time.time(); J[k](); print(k,round(time.time()-t,1))
