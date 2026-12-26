import numpy as np, ctypes, os
from scipy import signal as S
from scipy.io import wavfile
SR=44100; OS=2; CT=32
D=os.path.dirname(os.path.abspath(__file__)); OUT='/home/claude/game/assets/sfx/'
L=ctypes.CDLL(D+'/voice.so')
P=np.ctypeslib.ndpointer(np.float64,flags='C')
L.voice.argtypes=[ctypes.c_int,ctypes.c_double]+[P]*9+[ctypes.c_int,P,P,ctypes.c_uint64,P]; L.voice.restype=None
def crv(pts,n,smooth=True):
    """breakpoint curve [(t0..1,v)...]; scalar ok"""
    if np.isscalar(pts): return np.full(n,float(pts))
    p=np.array(pts,float); x=np.linspace(0,1,n)
    if smooth and len(p)>2:
        from scipy.interpolate import PchipInterpolator
        return PchipInterpolator(p[:,0],p[:,1])(x)
    return np.interp(x,p[:,0],p[:,1])
def slow(n,sr,fc,rng):
    m=int(n/sr*fc*2)+6; return np.interp(np.linspace(0,m-1,n),np.arange(m),S.savgol_filter(rng.standard_normal(m),5,2))
def voice(dur,f0,amp,F,seed=1,oq=.6,ta=.02,jit=.012,shim=.05,sub=0.,chaos=0.,asp=.08,space=1050,bw=1.,wob=.01):
    """F: list of formants, each (curve, bandwidth); upper formants auto-filled at tube spacing up to 19k"""
    sr=SR*OS; n=int(dur*sr); rng=np.random.default_rng(seed)
    a=[crv(v,n) for v in (f0,amp,oq,ta,jit,shim,sub,chaos,asp)]
    a[0]=a[0]*(1+wob*slow(n,sr,9,rng)); 
    k=n//CT+1; Fs=[];Bs=[]
    for f,b in F: Fs.append(crv(f,k)*(1+.012*slow(k,sr/CT,12,rng)));Bs.append(crv(b,k)*bw)
    top=Fs[-1].copy(); 
    while top.mean()+space<19000 and len(Fs)<22:
        top=top+space*(1+.06*rng.standard_normal()); Fs.append(top.copy()); Bs.append(np.full(k,90+.055*top.mean())*bw)
    Fm=np.ascontiguousarray(np.array(Fs).T); Bm=np.ascontiguousarray(np.array(Bs).T); o=np.zeros(n)
    L.voice(n,float(sr),*[np.ascontiguousarray(np.maximum(v,1e-5)) for v in a],len(Fs),Fm,Bm,seed,o)
    o=S.resample_poly(o,1,OS); return o/(np.abs(o).max()+1e-9)
def bp(x,lo,hi,o=2):
    if lo<=20: return S.sosfilt(S.butter(o,min(hi,21500),fs=SR,output='sos'),x)
    if hi>=20000: return S.sosfilt(S.butter(o,lo,'high',fs=SR,output='sos'),x)
    return S.sosfilt(S.butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def noise(n,seed): return np.random.default_rng(seed).standard_normal(n)
def nz(x): return x/(np.abs(x).max()+1e-9)
def add(y,x,t,g=1.,wrap=False):
    i=int(t*SR)
    if wrap: np.add.at(y,(i+np.arange(len(x)))%len(y),x*g); return
    if i<0: x=x[-i:]; i=0
    m=min(len(x),len(y)-i)
    if m>0: y[i:i+m]+=x[:m]*g
def env(n,atk,dec):
    t=np.arange(n)/SR; return (1-np.exp(-t/atk))*np.exp(-t/dec)
def modal(dur,f,d,a,rng,hit=.0004):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for ff,dd,aa in zip(f,d,a):
        if ff<20000: y+=aa*np.exp(-t/dd)*np.sin(2*np.pi*ff*t+rng.uniform(0,.5))
    if hit: k=max(3,int(hit*SR*2)); y=S.fftconvolve(y,np.hanning(k+2)/k)[:n]
    return y
def psd_noise(n,shape,seed):
    """perfectly periodic noise with magnitude shape(f)"""
    rng=np.random.default_rng(seed); f=np.fft.rfftfreq(n,1/SR)
    X=(rng.standard_normal(len(f))+1j*rng.standard_normal(len(f)))*shape(np.maximum(f,1)); X[0]=0
    y=np.fft.irfft(X,n); return y/y.std()
def room(x,seed=5,g=.16,tail=.10):
    rng=np.random.default_rng(seed); n=int(.13*SR); h=np.zeros(n); h[0]=1
    for i in range(11):
        t=rng.uniform(.0025,.024); h[int(t*SR)]+=g*rng.choice([1,-1],p=[.7,.3])*np.exp(-t/.014)*rng.uniform(.6,1.2)
    w=noise(n,seed+1)*np.exp(-np.arange(n)/SR/.03)*g*.035*(np.arange(n)>.006*SR); w=bp(w,200,6000)
    hh=bp(h-np.eye(1,n)[0],20,7000)+w; hh[0]+=1
    return S.fftconvolve(x,hh)
def reverb_circ(x,rt,seed,lp=4000,pre=.01):
    n=len(x); m=int(min(rt*1.3,n/SR)*SR); t=np.arange(m)/SR; h=np.zeros(n)
    w=noise(m,seed); h[:m]=bp(w,120,lp,1)*10**(-3*t/rt)*(t>pre)+.4*bp(w,120,900,1)*10**(-3*t/(rt*1.4)); h/=np.sqrt((h**2).sum())
    return np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(h),n)
def save(name,x,wet=.16,sat=1.3,fi=.001,fo=.02,pk=-3,trim=True,hp=40,pres=0,pf=1800,lp=0):
    if lp: x=S.sosfilt(S.butter(2,lp,fs=SR,output='sos'),x)
    if pres: x=x+(10**(pres/20)-1)*S.sosfilt(S.butter(1,[pf,9000],'band',fs=SR,output='sos'),x)
    if wet: x=room(x,sum(map(ord,name)),wet)
    x=S.sosfilt(S.butter(2,hp,'high',fs=SR,output='sos'),x); x=nz(x); x=np.tanh(x*sat)/np.tanh(sat)
    if trim:
        e=np.where(np.abs(x)>.0025)[0]; x=x[max(0,e[0]-20):e[-1]+200]
    a=int(fi*SR);b=min(int(fo*SR),len(x)//3); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.hanning(2*b)[b:]
    x=x/np.abs(x).max()*10**(pk/20); wr(name,x)
def wr(name,x): wavfile.write(OUT+name+'.wav',SR,np.int16(np.clip(x,-1,1)*32767))
def loop(name,x,rms):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/np.sqrt(1+(40/np.maximum(f,.1))**4); x=np.fft.irfft(X,len(x))
    x=x/x.std()*10**(rms/20); c=.7; x=np.where(np.abs(x)>.35,np.sign(x)*(.35+(c-.35)*np.tanh((np.abs(x)-.35)/(c-.35))),x); wr(name,x)
