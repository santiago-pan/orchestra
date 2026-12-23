"""Unpitched percussion and the harpsichord. Timpani are in players.py."""
from functools import lru_cache
import numpy as np
import soundfile as sf
from scipy import signal
from .players import roll, stroke
from .score import DESKS
from .sections import CATALOG, RATE, ROOT, extend

# Recorded strengths as (used below this velocity, bank). Each bank has two takes, or one.
STRENGTHS = {
    'Snare drum': ((30,'snare drum v1'),(52,'snare drum v3'),(74,'snare drum v5'),(96,'snare drum v7'),(999,'snare drum v9')),
    'Bass drum': ((24,'bass drum v1'),(40,'bass drum v2'),(56,'bass drum v3'),(72,'bass drum v4'),(88,'bass drum v5'),
                  (106,'bass drum v6'),(999,'bass drum v7')),
    'Cymbals': ((42,'cymbals pp'),(66,'cymbals mp'),(94,'cymbals mf'),(999,'cymbals ff')),
    'Suspended cymbal': ((42,'suspended cymbal pp'),(66,'suspended cymbal mp'),(98,'suspended cymbal f'),(999,'suspended cymbal fff')),
    'Triangle': ((64,'triangle v1'),(999,'triangle v2')),
}
MUTED = {'Triangle': ((64,'triangle muted v1'),(999,'triangle muted v2'))}
# Rolls as (velocity where this recording is heard alone, bank)
ROLLS = {'Snare drum': ((25,'snare drum roll v1'),(60,'snare drum roll v3'),(100,'snare drum roll v5')),
         'Triangle': ((80,'triangle roll'),)}
# Level of a roll beside a single stroke of the same dynamic
ROLL = {'Snare drum':.42, 'Triangle':.5, 'Bass drum':.6}
# Seconds a stroke may ring past the written note, and how it fades
RING = {'Snare drum':(1.5,.4), 'Bass drum':(2.4,1.2), 'Cymbals':(3.4,2.2), 'Suspended cymbal':(4,2.6), 'Triangle':(3.2,2)}
KIT = set(STRENGTHS)

def files(bank):
    return [ROOT/'samples'/path for _,path,_ in CATALOG[bank]]

def hit(desk, n, rng, recent):
    layers = MUTED[desk] if n.mark=='staccato' and desk in MUTED else STRENGTHS[desk]
    takes = files(next(b for limit,b in layers if n.velocity<limit))
    path = next((p for p in takes if p not in recent[-1:]),takes[0])
    recent.append(path)
    return stroke(path)

def rolled(desk, n, rng, count):
    """A held roll. Louder rolls change to brighter recordings as they grow."""
    t = np.arange(count)/RATE
    size = n.end-n.start
    v = n.velocity*(1+((n.swell or n.velocity)/n.velocity-1)*np.clip(t/size,0,1)**1.3)
    if desk=='Bass drum':
        wave,recent = np.zeros(count),[]
        beat = 0.
        while beat<size:
            at = round(beat*RATE)
            x = hit(desk,type(n)(0,0,n.pitch,max(1,round(v[at]*.8))),rng,recent)[:count-at]
            wave[at:at+len(x)] += x*rng.uniform(.8,1)
            beat += rng.uniform(.068,.082)
    else:
        at = [a for a,_ in ROLLS[desk]]
        place = np.interp(v,at,np.arange(len(at)))
        wave = np.zeros(count)
        for i,(_,bank) in enumerate(ROLLS[desk]):
            weight = np.cos(np.pi/2*np.clip(np.abs(place-i),0,1))
            if weight.max()<.02:
                continue
            x = roll(files(bank)[0])
            wave += weight*extend(x[:,None],round(rng.uniform(0,.5)*RATE),len(x),count+4)[:count,0]
    env = np.clip(t/.03,0,1)*np.exp(-np.maximum(0,t-size)/(.6 if desk=='Triangle' else .09 if desk=='Snare drum' else .4))
    return wave*env*np.clip((t[-1]-t)/.1,0,1)*ROLL[desk]*(v/100)**1.35

@lru_cache
def swells():
    """Rolls on the suspended cymbal that grow to a peak, as (sound, sample where it peaks)."""
    out = []
    for path in files('suspended cymbal swell'):
        x,sr = sf.read(path,always_2d=True)
        x = signal.resample_poly(x.mean(1),RATE,sr)
        rms = np.sqrt(signal.oaconvolve(x**2,np.ones(RATE//10)/(RATE//10),'same').clip(0))
        out.append((x/rms.max(),int(rms.argmax())))
    return out

def swelling(size, rng, tail):
    """One of those rolls, made to peak after size samples. Short overlapping pieces keep its sound while the time stretches."""
    x,peak = min(swells(),key=lambda s:abs(np.log(s[1]/size)))
    width = 2*(RATE//8)
    window = np.sqrt(signal.get_window('hann',width))
    out = np.zeros(size+tail+width)
    padded = np.pad(x,(width,width))
    # Pieces end at the peak. The recording then rings on by itself.
    for at in range(-width//2,size,width//2):
        middle = min(1,(at+width/2)/size)*peak
        a = round(np.clip(middle+rng.uniform(-.02,.02)*RATE,0,peak))+width//2
        lo = max(0,at)
        piece = padded[a:a+width]*window
        piece = piece*np.where(np.arange(at,at+width)<size,1,0)
        out[lo:at+width] += piece[lo-at:]
    fade = min(size,width//2)
    out[size-fade:size] *= np.cos(np.linspace(0,np.pi/2,fade))
    a = max(0,peak-fade)
    rest = x[a:a+fade+tail].copy()
    rest[:fade] *= np.sin(np.linspace(0,np.pi/2,fade))[:len(rest)]
    out[size-fade:size-fade+len(rest)] += rest
    out = out[:size+tail]
    out[:min(size,RATE//10)] *= np.linspace(0,1,min(size,RATE//10))
    return out*np.clip((len(out)-np.arange(len(out)))/(1.5*RATE),0,1)

def strike(desk, notes, frames, rng):
    """One percussionist. A mark of tremolo asks for a roll, and staccato for a stroke stopped with the hand."""
    mono = np.zeros(frames)
    gain = .053*10**(DESKS[desk][2]/20)
    recent = []
    for n in notes:
        a = max(0,round((n.start-.009+float(np.clip(rng.normal(0,.003),-.006,.006)))*RATE))
        bright = (n.velocity/100)**1.35
        if n.mark=='tremolo':
            if desk=='Suspended cymbal':
                y = swelling(max(RATE//5,round((n.end-n.start)*RATE)),rng,4*RATE)*((n.swell or n.velocity)/100)**1.35
            else:
                y = rolled(desk,n,rng,round((n.end-n.start+1.6)*RATE))
        else:
            x = hit(desk,n,rng,recent)
            stopped = n.mark=='staccato' and desk not in MUTED
            ring,fall = (.05,.12) if stopped else RING[desk]
            count = min(len(x),round((n.end-n.start+ring+fall)*RATE))
            y = x[:count]*(bright*rng.uniform(.94,1.05))
            fade = min(count,round(fall*RATE))
            y[-fade:] *= np.cos(np.linspace(0,np.pi/2,fade))**2
        y = y[:frames-a]
        mono[a:a+len(y)] += y*gain
    return mono.astype('f')

@lru_cache(maxsize=128)
def string(path):
    # Two distant microphones that disagree in the treble. Listen to one.
    x,sr = sf.read(path,always_2d=True)
    x = signal.sosfilt(signal.butter(2,28,'high',fs=sr,output='sos'),x[:,0])
    x = signal.resample_poly(x,RATE,sr)
    return x[int(np.argmax(np.abs(x)>.05*np.abs(x).max())):]

def harpsichord(notes, frames, rng):
    """Every pluck is equally strong, whatever the touch. The jack falls back and damps the string at the end of a note."""
    mono = np.zeros(frames)
    gain = .053*10**(DESKS['Harpsichord'][2]/20)
    for n in notes:
        key,path,_ = min(CATALOG['harpsichord'],key=lambda r:abs(r[0]-n.pitch))
        x = string(ROOT/'samples'/path)
        power = np.sqrt(np.mean(x[:round(.4*RATE)]**2))
        ratio = 2**((n.pitch-key+rng.normal(0,.012))/12)
        a = max(0,round((n.start-.003+float(np.clip(rng.normal(0,.004),-.008,.008)))*RATE))
        held = max(.03,n.end-a/RATE)
        level = gain*(n.velocity/100)**.35/power
        count = min(frames-a,round((held+.4)*RATE),int((len(x)-2)/ratio))
        t = np.arange(count)/RATE
        y = np.interp(np.arange(count)*ratio,np.arange(len(x)),x)*np.exp(-np.maximum(0,t-held)/.055)
        y[-240:] *= np.linspace(1,0,len(y[-240:]))
        mono[a:a+count] += y*level
        # The string still sounds a little as the jack falls, so this is tuned to the note as well.
        root,path,_ = min(CATALOG['harpsichord release'],key=lambda r:abs(r[0]-n.pitch))
        off = string(ROOT/'samples'/path)
        ratio *= 2**((key-root)/12)
        off = np.interp(np.arange(int((len(off)-1)/ratio))*ratio,np.arange(len(off)),off)
        b = a+round(held*RATE)
        off = off[:max(0,frames-b)]
        mono[b:b+len(off)] += off*level
    return mono.astype('f')
