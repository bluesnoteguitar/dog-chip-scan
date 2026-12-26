import sherpa_onnx as so,numpy as np,opencc,re,glob
D='/home/claude/tts/kokoro-multi-lang-v1_1/'; A='/home/claude/tts/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17/'
def tts(th=2): return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=D+'model.onnx',voices=D+'voices.bin',tokens=D+'tokens.txt',data_dir=D+'espeak-ng-data',dict_dir=D+'dict',lexicon=D+'lexicon-us-en.txt,'+D+'lexicon-zh.txt'),num_threads=th),rule_fsts=D+'number-zh.fst'))
def asr(): return so.OfflineRecognizer.from_sense_voice(model=A+'model.int8.onnx',tokens=A+'tokens.txt',language='zh',use_itn=False,num_threads=2)
cc=opencc.OpenCC('t2s')
R=[('齁','吼'),('欸','诶'),('唉唷','哎哟'),('ㄟ','诶'),('～','，'),('……','，'),('GPS','G P S'),('！！','！'),('徬','旁'),('爽一次','爽一次')]
def norm(t):
    for a,b in R: t=t.replace(a,b)
    return cc.convert(t)
def f0(x,sr):
    out=[]
    for i in range(0,len(x)-2048,1200):
        s=x[i:i+2048]; 
        if np.sqrt((s**2).mean())<.03: continue
        s=s-s.mean(); a=np.correlate(s,s,'full')[2047:]; lo,hi=int(sr/420),int(sr/70); k=lo+a[lo:hi].argmax()
        if a[k]>.45*a[0]: out.append(sr/k)
    return (np.median(out),np.std(out)) if out else (0,0)
