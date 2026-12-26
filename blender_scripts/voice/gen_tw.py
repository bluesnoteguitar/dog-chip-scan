from tw import *
src=open('/home/claude/game/lines.gd').read(); g=open('/home/claude/game/main.gd').read(); i=src.index('const REFUSE')
L=re.findall(r'\["([^"]*)","[^"]*"\]',src[:i])+re.findall(r'"([^"]+)"',src[i:])
L+=["牠幹嘛這樣看我？","我又沒在抓，你跟我說幹嘛？","等一下，先讓我抱住牠啦！","好，站起來站起來。","坐下！欸，坐下啦！","要放倒喔？你幫我扶一下腳。","好險！差一點咬到我！","你手腳滿快的嘛。"]+[x+"。" for x in re.findall(r'"note":"([^"]+)"',g)]
L=list(dict.fromkeys(L)); hot=set(re.findall(r'"([^"]+)"',re.search(r'const BITTEN.*',src).group()))
V={'m1':(95,1.06,1),'m2':(100,.96,2),'f1':(48,1.08,1),'f2':(8,.98,2)}; O='/home/claude/game/assets/voice/'; os.makedirs(O,exist_ok=True)
A_=asr(); hp=sg.butter(2,90,'hp',fs=24000,output='sos')
key=lambda t:[accent(y,2)[0] if y[-1:].isdigit() else y for y in lazy_pinyin(re.sub(r'[^\u4e00-\u9fff]','',cc.convert(t)),style=Style.TONE3,neutral_tone_with_five=True)]
if __name__=='__main__':
    for w in sys.argv[1:]:
        sid,sp,lv=V[w]; R=[]
        for t in L:
            fn_=O+w+'_'+hashlib.md5(t.encode()).hexdigest()[:10]+'.ogg'
            if os.path.exists(fn_): continue
            best=None
            for k in (1,.9,1.1):
                x,p=say(t,sid,sp*k*(1.1 if t in hot else 1),lv); x=x.astype(np.float64); s=A_.create_stream(); s.accept_waveform(24000,x.astype(np.float32)); A_.decode_stream(s); r=difflib.SequenceMatcher(None,key(t),key(s.result.text)).ratio()
                if best is None or r>best[0]+.03: best=(r,x,s.result.text)
                if r>.85: break
            r,x,h=best; R.append(r); x=sg.sosfilt(hp,x); e=np.sqrt(np.maximum(sg.lfilter([.004],[1,-.996],x**2),0))+1e-4; x=x*np.maximum(e,.02)**-.45; ac=e>e.max()*.2; x*=.24/np.sqrt((x[ac]**2).mean()); x=np.tanh(x*1.1)/1.02
            nz=np.nonzero(np.abs(x)>.012)[0]; x=x[max(0,nz[0]-480):nz[-1]+1800]; x[-600:]*=np.linspace(1,0,600); sf.write(O+w+'_'+hashlib.md5(t.encode()).hexdigest()[:10]+'.ogg',x*.94,24000,format='OGG',subtype='VORBIS')
            if r<.7: print('LOW',w,t,'|',h,round(r,2),flush=True)
        print('done',w,len(L),'mean %.3f'%np.mean(R or [1]),flush=True)
