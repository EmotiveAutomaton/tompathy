"""Research HUD. Causal acoustic measurements and transparent, unvalidated cue counts."""
import json
import math
from collections import Counter, deque

import numpy as np
from scipy.linalg import solve_toeplitz

NAMES=("pitchHz","pitchSpread","pitchSlope","voiced","f1","f2","f3","spacing","lowPower","midPower","highPower","warmth","centroid","entropy","rolloff","flatness","level","levelSpread","peak","crossings","quiet","tailQuiet","um","uh","pace","load")
CUES={
 "SEEKING":"look find why try learn",
 "PLAY":"joke laugh funny play",
 "CARE":"care help support okay sure",
 "LUST":"desire want longing",
 "RAGE":"angry furious unfair wrong",
 "SADNESS":"sad lost lonely miss",
 "SHAME":"ashamed sorry embarrassed",
 "DISGUST":"disgust awful horrible",
 "PRIDE":"proud won succeed",
 "FEAR":"afraid worry scared danger"
}
NEEDS={"Competence":("can able know","fail cannot stuck"),"Status":("respect heard credit","ignore disrespect unfair"),"Belonging":("together include welcome","exclude alone reject"),"Meaning":("purpose important matters","empty pointless meaningless")}

def acoustics(x,rate,words,load):
    # 40 ms frames. Lag search and LPC are strictly inside the current 250 ms chunk.
    a=x[:rate*240//1000].reshape(6,-1)
    a=a-a.mean(1,keepdims=True)
    power=(a*a).mean(1)
    rms=np.sqrt(power)
    y=a*np.hanning(a.shape[1])
    size=1<<(2*a.shape[1]-1).bit_length()
    spec=abs(np.fft.rfft(y,n=size))**2
    ac=np.fft.irfft(spec,n=size)
    freq=np.fft.rfftfreq(size,1/rate)
    s=spec.sum(0)
    s/=max(s.sum(),1e-12)
    lo,hi=rate//450,rate//65
    peaks=ac[:,lo:hi].argmax(1)+lo
    voice=(ac[np.arange(6),peaks]>.3*ac[:,0])&(rms>1e-4)
    hz=rate/peaks[voice]
    formants=[]
    if voice.any():
        c=ac[voice,:17].mean(0)
        c[0]+=1e-7
        coef=solve_toeplitz(c[:-1],c[1:])
        poles=np.roots(np.r_[1.,-coef])
        f=np.angle(poles)*rate/(2*np.pi)
        formants=sorted(f[(f>160)&(f<4400)&(abs(poles)>.7)])[:3]
    formants+=[0.]*(3-len(formants))
    quiet=rms<.003
    tail=np.cumprod(quiet[::-1]).sum()*.04
    low,mid,high=s[freq<500].sum(),s[(freq>=500)&(freq<2500)].sum(),s[freq>=2500].sum()
    summary=[hz.mean() if hz.size else 0,hz.std() if hz.size else 0,hz[-1]-hz[0] if hz.size else 0,voice.mean(),*formants,formants[1]-formants[0] if formants[1] else 0,low,mid,high,low-high,s@freq,-s@np.log(s+1e-12),freq[min(len(s)-1,np.searchsorted(s.cumsum(),.85))] if s.any() else 0,np.exp(np.mean(np.log(s+1e-12)))*len(s) if s.any() else 0,rms.mean(),rms.std(),abs(x).max(),np.mean(np.signbit(a[:,1:])!=np.signbit(a[:,:-1])),quiet.mean(),tail,words.count("um"),words.count("uh"),4*len(words),load]
    assert len(summary)==26 and np.isfinite(summary).all()
    return {k:round(float(v),6) for k,v in zip(NAMES,summary)}

def affinity(c,words):return sum(c[w] for w in words.split())

class Stream:
    def __init__(self):
        self.prefix=deque(maxlen=80)
        self.previous=None
        self.cursor=0
        self.last=None

    def step(self,x,rate,words):
        if rate not in (8000,16000,24000,48000) or x.shape!=(rate//4,) or not np.isfinite(x).all() or np.max(abs(x))>1:
            raise ValueError("Expected 250 ms of normalized mono samples")
        if len(words)>24 or any(not isinstance(w,str) or len(w)>64 for w in words):
            raise ValueError("Bad token frame")
        tokens=[s.lower().strip(".,!? ") for s in words]
        c=Counter(self.prefix)
        surprise=sum(math.log((len(self.prefix)+128)/(c[t]+1)) for t in tokens)/max(len(tokens),1)
        self.prefix.extend(tokens)
        z=acoustics(x.astype(float),rate,tokens,surprise)
        c=Counter(tokens)
        act={k:affinity(c,v) for k,v in CUES.items()}
        need={k:affinity(c,a)-affinity(c,b) for k,(a,b) in NEEDS.items()}
        pleasant=affinity(c,"sure yes yeah nice good thanks")
        gap=pleasant-z["warmth"] if z["voiced"] else None
        lead=max(act,key=act.get) if any(act.values()) else None
        prompt="Ask what constraint the other person faces. Offer a reversible next step."
        if lead=="CARE":prompt="Ask which form of help would preserve their choice."
        if lead=="RAGE":prompt="Name the cost on each side. Offer a trial both can end."
        self.cursor+=250
        level=z["level"]
        out=dict(endMs=self.cursor,voice26=z,channels=act,needs=need,channel=lead,previous=self.previous,levelJump=level-self.last if self.last is not None else 0,discrepancy=gap,flag=bool(gap is not None and pleasant and z["pitchSlope"]<0 and gap>1),planningLoad=(z["um"]+z["uh"]+z["quiet"])/(1+surprise),countermove=prompt,kind="research cues only")
        self.previous,self.last=lead,level
        return b"event: hud-frame\ndata: "+json.dumps(out,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b"\n\n"
