import sys; from core import *; from PIL import Image,ImageDraw
names=sys.argv[2:]; fmax=int(sys.argv[1]); W,H=430,300; cols=4; rows=-(-len(names)//cols)
im=Image.new('RGB',(W*cols,H*rows)); dr=ImageDraw.Draw(im)
for i,nm in enumerate(names):
    x=wavfile.read(OUT+nm+'.wav')[1]/32768; N=512 if len(x)<SR*.7 else 1024
    if 'growl' in nm: N=512
    f,t,Z=S.stft(x,SR,nperseg=N,noverlap=N-max(32,len(x)//400),nfft=2048); d=20*np.log10(np.abs(Z)+1e-7); d=d[f<=fmax]; d=np.clip((d-d.max()+70)/70,0,1)[::-1]
    c=np.stack([d**.8,d**2,np.clip(.4-abs(d-.35),0,1)*1.5],-1); p=Image.fromarray(np.uint8(np.clip(c,0,1)*255)).resize((W-8,H-22)); im.paste(p,(i%cols*W,i//cols*H+18)); dr.text((i%cols*W+4,i//cols*H+3),f'{nm} {len(x)/SR:.2f}s 0-{fmax}Hz',fill='white')
    for k in range(1000,fmax,1000): yy=i//cols*H+18+(H-22)*(1-k/fmax); dr.line((i%cols*W,yy,i%cols*W+6,yy),fill='cyan')
im.save('/home/claude/sfx2/spec.png')
