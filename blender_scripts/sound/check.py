from core import *; import glob
print('name dur peak rms | dB re max band: <300 .3-1k 1-2k 2-4k 4-8k 8k+ | f0med f0max HNR | seam')
for p in sorted(glob.glob(OUT+'*.wav')):
    nm=os.path.basename(p)[:-4]; sr,x=wavfile.read(p); x=x/32768; X=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/sr)
    B=[10*np.log10(X[(f>=a)&(f<b)].sum()+1e-12) for a,b in ((0,300),(300,1000),(1000,2000),(2000,4000),(4000,8000),(8000,22050))]; B=[round(b-max(B)) for b in B]
    fs=[];hn=[]; w=1400
    for i in range(0,len(x)-w,441):
        s=x[i:i+w]
        if s.std()<.05: continue
        s=(s-s.mean())*np.hanning(w); a=np.fft.irfft(np.abs(np.fft.rfft(s,8192))**2); h=np.hanning(w); b=np.fft.irfft(np.abs(np.fft.rfft(h,8192))**2); a=a[:800]/a[0]/(b[:800]/b[0]); 
        pk=[k for k in range(25,790) if a[k]>a[k-1] and a[k]>=a[k+1]]
        if not pk: continue
        mx=max(a[k] for k in pk); k=next(k for k in pk if a[k]>=mx-.12*abs(mx))
        if mx>.35: fs.append(sr/k); hn.append(10*np.log10(min(mx,.9999)/(1-min(mx,.9999))))
    v=f'{np.median(fs):.0f} {np.percentile(fs,95):.0f} {np.median(hn):.1f}' if fs else '-'
    seam=''
    if nm.startswith(('amb','pant','hum')): dd=np.abs(np.diff(x)); seam=f'jump {abs(x[0]-x[-1]):.4f} vs p99 {np.percentile(dd,99):.4f}'
    print(f'{nm:12s}{len(x)/sr:6.2f} {20*np.log10(np.abs(x).max()):.1f} {20*np.log10(x.std()):.1f} | {B} | {v} | {seam}')
