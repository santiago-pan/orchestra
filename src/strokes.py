"""Bow strokes for the solo viola and cello, whose libraries have no tremolo and, for the viola, no short bows.

Both are built from recordings of the same instrument. The timing, the dip at each turn of the bow and the
unevenness follow measurements of the recorded solo violin tremolo and spiccato in VSCO 2 CE.
"""
import numpy as np
from scipy import ndimage, signal

RATE = 48000

def lift(x, full, bow=.028):
    """A short bow from the start of a long one: a quick stroke, then the string rings as the bow leaves."""
    x = x[:full+round(.9*RATE)]
    # A long bow goes on swelling. Hold its level so that the stroke peaks at once.
    power = ndimage.uniform_filter1d(np.mean(x**2,axis=1),round(.04*RATE),mode='nearest')
    held = np.sqrt(np.maximum(power,1e-12))
    held[:full] = held[min(full,len(held)-1)]
    x = x/held[:,None]
    t = np.maximum(0,(np.arange(len(x))-full)/RATE-bow)
    env = .84*np.exp(-t/.052)+.16*np.exp(-t/.16)
    # The upper partials die first once the bow is off the string.
    off = np.clip(t/.15,0,1)[:,None]
    dark = signal.sosfilt(signal.butter(1,2200,fs=RATE,output='sos'),x,axis=0)
    fade = np.clip((len(x)-np.arange(len(x)))/(.05*RATE),0,1)
    return (x*(1-off)+dark*off)*(env*fade)[:,None]

def tremble(takes, seed, seconds=7., speed=12.5, dip=.16, turn=.014, uneven=(.16,2.)):
    """Alternate quick strokes. takes are (recording, first usable sample, last usable sample) at one pitch."""
    rng = np.random.default_rng(seed)
    gaps = 1/speed*np.exp(np.clip(rng.normal(0,uneven[0],round(seconds*speed)),-.4,.4))
    starts = .02+np.cumsum(gaps)
    out = np.zeros((round((starts[-1]+.3)*RATE),takes[0][0].shape[1]))
    last = -1
    for i,(a,gap) in enumerate(zip(starts,np.r_[gaps[1:],gaps[0]])):
        # Down bows and up bows come from different takes where there are enough.
        pool = [k for k in range(len(takes)) if k!=last and (len(takes)<4 or k%2==i%2)] or [0]
        last = pool[rng.integers(len(pool))]
        x,first,stop = takes[last]
        size = round((gap+2*turn)*RATE)
        at = first+rng.integers(max(1,stop-first-size))
        y = x[at:at+size]
        # Takes differ in level. Even them out so that every second stroke is not the louder.
        y = y/np.sqrt(np.mean(y.mean(1)**2)+1e-12)
        t = np.arange(len(y))/RATE
        # Bow speed is zero at the turn. The string keeps sounding through it.
        arch = np.sin(np.pi*np.clip((t-turn/2)/(gap+turn),0,1))
        env = dip+(1-dip)*arch**.8
        env *= np.sin(np.pi/2*np.clip(t/turn,0,1))*np.sin(np.pi/2*np.clip((len(y)/RATE-t)/turn,0,1))
        b = round((a-turn)*RATE)
        out[b:b+len(y)] += y*(env*10**(rng.normal(0,uneven[1])/20))[:,None]
    return out
