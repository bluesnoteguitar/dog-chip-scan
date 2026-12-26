# 台灣國語發音規則 + Kokoro 聲學模型（直接餵注音音素）
import sys; sys.path.insert(0,'/home/claude/tts')
from eng import *; import onnxruntime as ort,jieba,collections,hashlib,os,difflib,soundfile as sf,scipy.signal as sg
from pypinyin import pinyin,Style,lazy_pinyin
TK={}
for l in open(D+'tokens.txt',encoding='utf8'):
    l=l.rstrip('\n'); k,i=l.rsplit(' ',1); TK[k if k else ' ']=int(i)
def py1(c): return pinyin(c,style=Style.TONE3,neutral_tone_with_five=True)[0][0]
vote=collections.defaultdict(collections.Counter)
for l in open(D+'lexicon-zh.txt',encoding='utf8'):
    p=l.split()
    if len(p)>2 and len(p[0])==1 and '\u4e00'<=p[0]<='\u9fff':
        y=py1(p[0]); 
        if y[-1:].isdigit() and y[-1]==p[-1]: vote[y[:-1]][' '.join(p[1:-1])]+=1
SY={k:v.most_common(1)[0][0].split() for k,v in vote.items()}
# 台灣讀音（字, 前後文 -> 拼音）
WORD={'垃圾':'le4 se4','和':'han4','期':'qi2','危':'wei2','擊':'ji2','击':'ji2','究':'jiu4','質':'zhi2','质':'zhi2','暫':'zhan4','微':'wei2','攜':'xi1','液':'yi4','企':'qi4','髮':'fa3','俱':'ju4','癌':'ai2','誰':'shei2','播':'bo4','突':'tu2','識':'shi4','识':'shi4','息':'xi2','惜':'xi2','夕':'xi4','跌':'die2','崖':'yai2','懸':'xuan2','攻擊':'gong1 ji2','認識':'ren4 shi4',
 '摸':'mo1','不專業':'bu4 zhuan1 ye4','欸':'ei4','诶':'ei4','齁':'hou2','吼':'hou2','喔':'o1','哦':'o1','嘛':'ma1','啦':'la1','喂':'wei2','唉唷':'ai1 yo1','哎哟':'ai1 yo1','哎':'ai1','哟':'yo1','得癌症':'de2 ai2 zheng4','還':'hai2','晶片':'jing1 pian4','長輩':'zhang3 bei4','給':'gei3','著':'zhe5','項圈':'xiang4 quan1','血':'xie3','抓':'zhua1','行':'xing2','為什麼':'wei4 she2 me5','什麼':'she2 me5','沒有':'mei2 you3','那麼':'na4 me5','怎麼':'zen3 me5','這樣':'zhe4 yang4','乖':'guai1','嫌':'xian2','的':'de5','了':'le5','嗎':'ma5','吧':'ba5','呢':'ne5','啊':'a5'}
WORD={cc.convert(k):v for k,v in WORD.items()}
KEEP5=set('的了吗吧呢着么啊')
def syl(text):
    """-> list of [char, pinyin+tone] / punctuation，含詞界"""
    out=[]
    for w in jieba.cut(text):
        if not re.search('[\u4e00-\u9fff]',w):
            out.append((w,None)); continue
        ys=[x[0] for x in pinyin(w,style=Style.TONE3,neutral_tone_with_five=True)]
        cs=list(w)
        if len(ys)!=len(cs): ys=[py1(c) for c in cs]
        i=0
        while i<len(cs):
            hit=False
            for n in (3,2,1):
                k=w[i:i+n]
                if len(k)==n and k in WORD:
                    for j,y in enumerate(WORD[k].split()): ys[i+j]=y
                    i+=n; hit=True; break
            if not hit:
                if ys[i][-1]=='5' and cs[i] not in KEEP5: ys[i]=py1(cs[i])   # 台灣少輕聲
                i+=1
        out.append((w,ys))
    # 變調：不、一、連續三聲
    flat=[(a,b) for a in range(len(out)) if out[a][1] for b in range(len(out[a][1]))]
    ch=lambda q:out[q[0]][0][q[1]]; get=lambda q:out[q[0]][1][q[1]]
    def st(q,v): out[q[0]][1][q[1]]=v
    for n,q in enumerate(flat[:-1]):
        r=flat[n+1]
        if any(out[z][1] is None for z in range(q[0],r[0])): continue
        t=get(r)[-1]
        if ch(q)=='不' and t=='4': st(q,'bu2')
        if ch(q)=='一' and out[q[0]][0] not in('一',) : st(q,'yi2' if t=='4' else 'yi4')
        if get(q)[-1]=='3' and t=='3' and (q[0]==r[0] or len(out[q[0]][0])==1): st(q,get(q)[:-1]+'2')
    return out
def accent(y,lv):
    """lv 1=年輕人口音（平翹舌合併）2=長輩台灣國語（再加前後鼻音合併、ㄖ→ㄌ）"""
    b,t=y[:-1],y[-1]
    if b in('zhi','chi','shi'): b=b[0]+'i'
    elif b[:2] in('zh','ch','sh'): b=b[0]+b[2:]
    if b=='zua': b='zhua'
    if b in('zuang','cuang','suang','zuai','cuai','suai'): b=b[0]+'h'+b[1:]      # 模型沒有對應音節，保留
    if re.fullmatch('[bpmf]eng',b): b=b[0]+'ong'
    if lv==2:
        if b.endswith('ing'): b=b[:-1]
        elif b.endswith('eng') : b=b[:-1]
        if b[0]=='r': b={'ri':'li','ren':'len','reng':'leng','rang':'lang','re':'le','ru':'lu','rou':'lou','ruo':'luo','rong':'long','ran':'lan','rao':'lao'}.get(b,b)
    return b,t
PONG={k+'ong':[SY[k+'eng'][0],SY['dong'][1]] for k in 'bpmf'}
def toks(b,t):
    s=SY.get(b) or PONG.get(b) or {'zhua':SY.get('zhua')}.get(b)
    if s is None and b=='ei': s=['ㄟ']
    if s is None and b=='o': s=['ㄛ']
    if s is None and b=='sei': s=['ㄙ','ㄟ']
    if s is None and b=='yo': s=['ㄧ','ㄛ']
    if s is None and b.endswith('in'): s=[SY[b[0]+'a'][0] if b[0]+'a' in SY else SY[b[0]+'i'][0],'阴']
    if s is None and b.endswith('en'): s=[SY[b[0]+'a'][0],'ㄣ']
    if s is None and b[0] in 'zcs' and b[0]+'h'+b[1:] in SY: s=[{'z':'ㄗ','c':'ㄘ','s':'ㄙ'}[b[0]]]+SY[b[0]+'h'+b[1:]][1:]
    if s is None: raise KeyError(b)
    return s+[t]
def phon(text,lv):
    t=norm(text).replace('G P S','鸡屁艾斯'); o=[]; prev=False
    for w,ys in syl(t):
        if ys is None:
            for c in w:
                c={'，':',','。':'.','？':'?','！':'!','、':',','：':','}.get(c,c)
                if c in TK: o.append(c)
            prev=False; continue
        if prev: o.append('/')
        for y in ys: o+=toks(*accent(y,lv))
        prev=True
    return o
S=None; VO=np.fromfile(D+'voices.bin',np.float32).reshape(103,510,256)
def say(text,sid,speed,lv,th=1):
    global S
    if S is None: so_=ort.SessionOptions(); so_.intra_op_num_threads=th; S=ort.InferenceSession(D+'model.onnx',so_,providers=['CPUExecutionProvider'])
    p=phon(text,lv); ids=[0]+[TK[x] for x in p]+[0]
    return S.run(None,{'tokens':np.array([ids],np.int64),'style':VO[sid][len(p)][None],'speed':np.array([speed],np.float32)})[0].ravel(),p
