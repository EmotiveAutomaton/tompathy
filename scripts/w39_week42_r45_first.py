"""TP202 and TP205 dispatch on the host with the original event forecasts."""
from w39_week42_r44_ranking import load as panel45, rotations_for, KIND
from w39_week42_r44_strength import operator as operator45
from w39_cards import CHANNELS


def later45(w,root,check,name):
    start=time.monotonic()
    op,pin=operator45(w,'spark')
    f,who,y,l,x,ww,ten,labels,bias=panel45(w)
    if name=='TP205-build':
        return build45(w,f,who,y,check)
    if name.startswith('TP205-'):
        return trials45(w,root,check,name,f,who,y,l,x.astype(float),op)
    return first45(name,check,op,pin,start,f,who,y,l,x,ww,ten,labels,bias)
