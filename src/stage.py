"""Stereo room. Read the local Space Designer response without redistributing it."""
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy import signal
import soundfile as sf

ROOM = Path('/Library/Audio/Impulse Responses/Apple/01 Large Spaces/02 Halls/3.7s_Concert Hall B.SDIR')

@lru_cache
def reflections(rate):
    x,sr=sf.read(ROOM,always_2d=True)
    t=np.arange(len(x))/sr
    # Keep the instrument itself in the direct channel. Exclude the recorded
    # direct arrival, then shorten the late reverberation for a chamber group.
    x*= (np.clip((t-.012)/.011,0,1)*np.exp(-1.22*t))[:,None]
    x=signal.resample_poly(x,rate,sr,axis=0)[:round(2.4*rate)]
    x=signal.sosfilt(signal.butter(2,[100,8800],fs=rate,btype='bandpass',output='sos'),x,axis=0)
    x[-rate//5:]*=np.linspace(1,0,rate//5)[:,None]
    x/=np.linalg.norm(x,axis=0)
    return x.T.astype('f')

def place(mono,pan,rate,depth,fallback):
    result=np.empty((len(mono),2),dtype='f')
    local=ROOM.is_file()
    impulse=reflections(rate) if local else fallback()
    for side,ir in enumerate(impulse):
        pos=pan*(2*side-1)
        direct=np.sqrt(1+pos)
        dry=mono*direct
        # Interaural delay and the two closest side-wall reflections.
        delay=round(max(0,-pos)*.00057*rate)
        if delay:
            dry[delay:]=dry[:-delay]
            dry[:delay]=0
        for base,amount in [(.014,.115),(.026,.078)]:
            lag=round((base-pos*.005+side*.0018)*rate)
            dry[lag:]+=mono[:-lag]*amount
        wet=signal.oaconvolve(mono,ir)[:len(mono)]
        # Control the send after convolution. A narrow-band wind note may
        # otherwise excite an individual room resonance disproportionately.
        ratio=np.sqrt(np.sum(mono**2,dtype='d')/max(np.sum(wet**2,dtype='d'),1e-14))
        result[:,side]=dry+wet*(ratio*depth)
    return result
