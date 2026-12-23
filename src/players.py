"""Wind and brass desks with several players, their short notes, and the timpani.

Long notes are in phrasing.py. Each player there keeps a single line, so two flutes are two breaths.
"""
from dataclasses import replace
from functools import lru_cache
import numpy as np
from scipy import ndimage, signal
import soundfile as sf
from .phrasing import PROFILES, play_line
from .score import DESKS
from .sections import CATALOG, RATE, ROOT, extend, level, lines, recording
from .stage import place

# Recorded strengths as (used below this velocity, bank)
STRENGTHS = {
    'Flute': ((52,'flute staccato v1'),(82,'flute staccato v2'),(999,'flute staccato v3')),
    'Oboe': ((52,'oboe staccato v1'),(82,'oboe staccato v2'),(999,'oboe staccato v3')),
    'Clarinet': ((52,'clarinet staccato v1'),(82,'clarinet staccato v2'),(999,'clarinet staccato v3')),
    'Bassoon': ((62,'bassoon staccato v1'),(999,'bassoon staccato v2')),
    'Piccolo': ((999,'piccolo staccato v2'),),
    'Horn': ((52,'horn staccato v1'),(84,'horn staccato v2'),(999,'horn staccato v3')),
    'Trumpet': ((52,'trumpet staccato v1'),(84,'trumpet staccato v2'),(999,'trumpet staccato v3')),
    'Trombone': ((45,'trombone staccato v1'),(66,'trombone staccato v2'),(110,'trombone staccato v3'),(999,'trombone staccato v4')),
}
# Level of a short note beside a long one of the same desk, in dB
SHORT = {'Flute':1.4, 'Oboe':-2.6, 'Clarinet':-2.4, 'Bassoon':-2.6, 'Piccolo':-1.2, 'Horn':1.8, 'Trumpet':-.6, 'Trombone':-1.2}
STROKES = ((48,('timpani','timpani stroke v1')),(88,('timpani stroke v3',)),(999,('timpani stroke v4',)))
# Timing in seconds, tuning in semitones and seat for each player of a desk
SEATS = ((0,0,0),(.007,.045,.05),(-.005,-.04,-.05),(.010,.03,.09))

def nearest(desk, pitch, v):
    """Takes for a short note, from the recorded strength nearest the written one that reaches the pitch."""
    layers = STRENGTHS[desk]
    best = next(i for i,(limit,_) in enumerate(layers) if v<limit)
    for i in sorted(range(len(layers)),key=lambda i:abs(i-best)):
        rows = CATALOG[layers[i][1]]
        if min(abs(k-pitch) for k,*_ in rows)<=4:
            break
    else:
        rows = CATALOG[layers[best][1]]
    near = sorted({k for k,*_ in rows},key=lambda k:(abs(k-pitch),k))[:2]
    near = [k for k in near if abs(k-pitch)<=max(3.1,abs(near[0]-pitch))]
    return [(k,ROOT/'samples'/path) for k,path,_ in rows if k in near]

def play_short(desk, notes, frames, rng, turn=0):
    """Tongued notes. Alternate the takes, and start each player on a different one."""
    mono = np.zeros(frames,dtype='f')
    recent = []
    for i,n in enumerate(notes):
        v = float(np.clip(n.velocity*rng.uniform(.95,1.05),1,127))
        takes = nearest(desk,n.pitch,v)
        fresh = [t for t in takes if t[1] not in recent[-2:]] or [t for t in takes if t[1] not in recent[-1:]] or takes
        root,path = fresh[(rng.integers(len(fresh))+turn)%len(fresh)]
        recent.append(path)
        x,heard,off = recording(path,root)
        ratio = 2**((n.pitch-root+(rng.normal(0,3)-off)/100)/12)
        a = round((n.start+float(np.clip(rng.normal(0,.004),-.009,.009)))*RATE-heard/ratio)
        skip = max(0,-a)
        stop = n.end+.11
        if i+1<len(notes):
            stop = min(stop,notes[i+1].start+.05)
        size = min(int((len(x)-4)/ratio),round(stop*RATE)-a,frames-a)
        if size-skip<RATE//50:
            continue
        y = ndimage.map_coordinates(x.mean(1),[np.arange(size)*ratio],order=3,mode='nearest')
        fade = min(size//2,round(.05*RATE))
        y[-fade:] *= np.cos(np.linspace(0,np.pi/2,fade))**2
        mono[a+skip:a+size] += (y[skip:]*(.035*(v/100)**1.31)).astype('f')
    return mono*10**((DESKS[desk][2]+SHORT.get(desk,0))/20)

def second(desk, source):
    """The neighbouring recording for every other player, so that a unison is not one player doubled."""
    def pick(name, pitch, velocity, piano):
        key,path = source(name,pitch,velocity,piano)
        bank = next(rows for rows in CATALOG.values() if any(ROOT/'samples'/p==path for _,p,_ in rows))
        others = [(k,ROOT/'samples'/p) for k,p,_ in bank if k!=key and abs(k-pitch)<=4.1]
        return min(others,key=lambda r:abs(r[0]-pitch)) if others else (key,path)
    return pick

def voices(desk, notes, frames, rng, source, only=None):
    """Each player of a desk alone and dry, as (player, sound)."""
    seats = sorted({n.player for n in notes})
    for player in seats if only is None else [only]:
        own = rng if player==0 else np.random.default_rng(7919+31*list(DESKS).index(desk)+player)
        late,sharp,_ = SEATS[player]
        mine = [n for n in notes if n.player==player]
        if player:
            mine = [replace(n,start=max(0,n.start+late),end=n.end+late,pitch=n.pitch+sharp) for n in mine]
        held = [n for n in mine if n.mark!='staccato' or desk not in STRENGTHS]
        short = [n for n in mine if n.mark=='staccato' and desk in STRENGTHS]
        mono = play_line(desk,held,frames,RATE,own,second(desk,source) if player%2 else source) if held else np.zeros(frames,dtype='f')
        if desk=='Trombone':
            # The held recordings stop short of a real fortissimo. Open the top as their own short notes do.
            loud = [(n.start-.03,n.end+.1) for n in held if n.velocity>=88]
            if loud:
                t = np.arange(frames)/RATE
                ring = np.interp(t,*zip(*sorted((x,y) for a,b in loud for x,y in ((a,0),(a+.03,1),(b-.05,1),(b,0)))))
                mono += (1.1*ring*signal.sosfilt(signal.butter(1,[1200,6500],'band',fs=RATE,output='sos'),mono)).astype('f')
        for line in lines(short):
            # The long notes have a rounded top. Keep the short ones in the same instrument.
            x = play_short(desk,line,frames,own,player)
            mono += signal.sosfilt(signal.butter(2,min(16400,1.5*PROFILES[desk][3]),fs=RATE,output='sos'),x).astype('f')
        yield player,mono

def render(desk, notes, frames, rng, source, hall):
    """Every player of a desk in the hall."""
    return sum(place(mono,DESKS[desk][1]+SEATS[player][2],RATE,.49,hall)
               for player,mono in voices(desk,notes,frames,rng,source))

@lru_cache(maxsize=32)
def stroke(path):
    """One stroke from just before it sounds, scaled by its loudest hundredth of a second."""
    x,sr = sf.read(path,always_2d=True)
    x = signal.sosfilt(signal.butter(2,28,'high',fs=sr,output='sos'),x.mean(1))
    if sr!=RATE:
        x = signal.resample_poly(x,RATE,sr)
    block = RATE//100
    rms = np.sqrt(np.mean(x[:len(x)//block*block].reshape(-1,block)**2,axis=1))
    first = int(np.argmax(rms>.075*rms.max()))
    return x[max(0,first-1)*block:]/rms.max()

@lru_cache(maxsize=8)
def roll(path):
    """A roll held level, so that the written dynamics are in charge."""
    x,sr = sf.read(path,always_2d=True)
    x = signal.sosfilt(signal.butter(2,28,'high',fs=sr,output='sos'),x.mean(1))
    x = signal.resample_poly(x,RATE,sr)
    env = level(np.stack([x,x],1),.5)
    ref = np.percentile(env[::480],70)
    steady = np.flatnonzero(env>.6*ref)
    x = x/np.maximum(env,.4*ref)
    return x[steady[0]+RATE//4:steady[-1]-RATE//2]

def drums(notes, frames, rng):
    """Timpani. A mark of tremolo asks for a roll. Quick strokes damp the one before only a little."""
    mono = np.zeros(frames)
    gain = 10**(DESKS['Timpani'][2]/20)
    recent = []
    for i,n in enumerate(notes):
        bright = (n.velocity/100)**1.35
        if n.mark=='tremolo':
            count = min(frames-round(n.start*RATE),round((n.end-n.start+.9)*RATE))
            t = np.arange(count)/RATE
            size = n.end-n.start
            v = n.velocity*(1+((n.swell or n.velocity)/n.velocity-1)*np.clip(t/size,0,1)**1.3)
            share = np.sin(np.pi/2*np.clip((v-45)/45,0,1))
            wave = 0
            for name,weight in (('timpani roll',np.sqrt(1-share**2)),('timpani roll loud',share)):
                if weight.max()<.02:
                    continue
                key,path,_ = min(CATALOG[name],key=lambda r:abs(r[0]-n.pitch))
                x = roll(ROOT/'samples'/path)
                ratio = 2**((n.pitch-key)/12)
                skip = round(rng.uniform(0,.3)*RATE)
                body = extend(x[:,None],skip,len(x),int(count*ratio)+4)[:,0]
                wave = wave+weight*np.interp(np.arange(count)*ratio,np.arange(len(body)),body)
            env = np.clip(t/.03,0,1)*np.exp(-np.maximum(0,t-size)/.28)*np.clip((t[-1]-t)/.1,0,1)
            a = round(n.start*RATE)
            mono[a:a+count] += wave*env*(.053*ROLL*gain)*(v/100)**1.35
            continue
        banks = next(b for limit,b in STROKES if n.velocity<limit)
        rows = [r for b in banks for r in CATALOG[b]]
        key = min((r[0] for r in rows),key=lambda k:abs(k-n.pitch))
        takes = [ROOT/'samples'/p for k,p,_ in rows if k==key]
        path = next((p for p in takes if p not in recent[-1:]),takes[0])
        recent.append(path)
        x = stroke(path)
        ratio = 2**((n.pitch-key+rng.normal(0,.02))/12)
        a = max(0,round((n.start-.009+float(np.clip(rng.normal(0,.004),-.008,.008)))*RATE))
        # A held note rings. A short one is stopped with the hand.
        ring = max(n.end-n.start,.25)+1.1
        count = min(frames-a,round(ring*RATE),int((len(x)-2)/ratio))
        y = np.interp(np.arange(count)*ratio,np.arange(len(x)),x)
        fade = min(count,round(.9*RATE))
        y[-fade:] *= np.cos(np.linspace(0,np.pi/2,fade))**2
        y = signal.sosfilt(signal.butter(2,5000+7200*bright,fs=RATE,output='sos'),y)
        mono[a:a+count] += y*(.053*gain*bright*rng.uniform(.93,1.05))
    return mono.astype('f')

# A roll is the sum of many strokes. This keeps it beside single strokes of the same dynamic.
ROLL = .36
