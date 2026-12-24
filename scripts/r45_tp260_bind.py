"""Test the two permitted in-memory waveform transports with no real subjects."""
import io
import numpy as np
from scipy.io import wavfile
from r45_tp259_bind import decode
HOST="W"
NEEDS=()

def run(w,root,check):
    import fastapi
    checked=[]
    x=np.sin(2*np.pi*220*np.arange(12000)/48000)*.5
    for dtype in ("float32","int16"):
        for stereo in (True,False):
            check()
            b=io.BytesIO()
            z=(x*(32768 if dtype=="int16" else 1)).astype(dtype)
            wavfile.write(b,48000,np.stack([z,z],axis=1) if stereo else z)
            hz,y,fmt=decode(b.getvalue())
            assert hz==48000 and y.shape==x.shape and np.max(abs(x-y))<=1/32768
            checked.append(fmt)
    return dict(eligible=True,formats=checked,stepMilliseconds=250,fastapi=fastapi.__version__,observations="fixture transport only")
