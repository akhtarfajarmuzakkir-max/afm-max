import wave,numpy as np,base64,json,sys
f=wave.open('/tmp/hs/50687_TV.wav');sr=f.getframerate();x=np.frombuffer(f.readframes(f.getnframes()),dtype=np.int16).astype(float);x-=x.mean()
seg=[l.split('\t') for l in open('/tmp/hs/50687_TV.tsv').read().strip().split('\n')];seg=[(float(a),float(b),int(c)) for a,b,c in seg]
def bp(y,lo,hi,sr):
    Y=np.fft.rfft(y);fr=np.fft.rfftfreq(len(y),1/sr)
    g=1/(1+(lo/np.maximum(fr,1e-3))**4)/(1+(fr/hi)**4);return np.fft.irfft(Y*g,len(y))
xf=bp(x,22,700,sr)
def tmpl(lab,pre,L):
    S=[]
    for i,(a,b,c) in enumerate(seg):
        if c!=lab:continue
        s0=int((a-pre)*sr);w=xf[s0:s0+int(L*sr)]
        if len(w)<int(L*sr) or s0<0:continue
        # local SNR vs neighbouring silent segment
        nb=[xf[int(a2*sr):int(b2*sr)] for a2,b2,c2 in seg[max(0,i-2):i+3] if c2 in (2,4)]
        n=np.sqrt(np.mean(np.concatenate(nb)**2)) if nb else 1
        S.append((np.sqrt(np.mean(w**2))/n,w))
    S.sort(key=lambda t:-t[0]);S=[w for _,w in S[:10]]
    ref=S[0];out=[]
    for w in S:
        cc=np.correlate(np.abs(w),np.abs(ref),'full');lag=cc.argmax()-(len(ref)-1);lag=int(np.clip(lag,-40,40))
        out.append(np.roll(w,-lag)*np.sign(np.dot(np.roll(w,-lag),ref) or 1))
    m=np.mean(out,0)
    n=len(m);t=np.arange(n);fade=np.minimum(1,np.minimum(t/(0.02*sr),(n-t)/(0.05*sr)));return m*fade,len(S)
s1,n1=tmpl(1,0.03,0.22);s2,n2=tmpl(3,0.03,0.18)
def up(y,k):  # FFT upsample
    Y=np.fft.rfft(y);Z=np.zeros(len(y)*k//2+1,complex);Z[:len(Y)]=Y;return np.fft.irfft(Z,len(y)*k)*k
SR=8000
def enh(y):
    y=up(y,SR//sr);pk=np.abs(y).max();h=np.tanh(3*y/pk)*pk;h=bp(h-y*0.9,90,450,SR)
    z=y+1.2*h;return z/np.abs(z).max()
s1=enh(s1);s2=enh(s2)
r12=np.sqrt(np.mean(s1**2));
def i16(y,g):return base64.b64encode((np.clip(y*g,-1,1)*32000).astype('<i2').tobytes()).decode()
# keep natural S1 louder than S2 (ratio from data ~1.4)
json.dump({'sr':SR,'s1':i16(s1,1.0),'s2':i16(s2,0.72),'n':[n1,n2]},open('/tmp/hs/hs.json','w'))
import wave as W
for nm,y,g in (('s1',s1,1),('s2',s2,.72)):
    o=W.open(f'/tmp/hs/{nm}.wav','w');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((y*g*32000).astype('<i2').tobytes());o.close()
print(n1,n2,len(s1),len(s2),len(open('/tmp/hs/hs.json').read()))
