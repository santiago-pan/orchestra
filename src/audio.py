"""Offline sampler. The original instruments supply the bow, breath and vibrato."""
from dataclasses import replace
from functools import lru_cache
import json
import numpy as np
from scipy import signal
import soundfile as sf
from .phrasing import PROFILES, SOLOS, WINDS, play_line
from . import kit, players, sections
from .stage import place
from .score import ROOT, DESKS, BANKS

RATE = 48000
CATALOG = json.loads((ROOT/'samples.json').read_text())['instruments']
LOUDER = {'Trumpet':((82,'trumpet loud'),), 'Trombone':((88,'trombone loud'),(58,'trombone medium'))}
STRUCK = {'Harp','Glockenspiel','Timpani','Piano'}
BOWED = {'Solo violin','Violin I','Violin II','Viola','Cello','Violins','Violas','Cellos','Double bass'}

def source(desk, pitch, velocity, piano):
    if desk == 'Piano':
        center = min(108, max(21, round(pitch/3)*3))
        name = ['C','D#','F#','A'][center%12//3]+str(center//12-1)
        layer = np.searchsorted([26,34,36,43,46,50,56,64,72,80,88,96,104,112,120],velocity)+1
        return center, piano / f'{name}v{layer}.wav'
    bank = CATALOG[BANKS.get(desk,desk.lower())]
    if desk in LOUDER:
        # Brass changes colour as it grows louder.
        bank = next((CATALOG[name] for limit,name in LOUDER[desk] if velocity>=limit),bank)
    key, path, _ = min(bank,key=lambda row:abs(row[0]-pitch))
    return key, ROOT/'samples'/path

@lru_cache(maxsize=48)
def load_sample(path, struck):
    x, rate = sf.read(path, dtype='float32', always_2d=True)
    x = x.mean(axis=1)
    x = signal.sosfilt(signal.butter(2, 28, 'high', fs=rate, output='sos'), x)
    block = rate//100
    rms = np.sqrt(np.mean(x[:len(x)//block*block].reshape(-1,block)**2,axis=1))
    # Sample leaders vary by over half a second. Find the first audible attack.
    active = np.flatnonzero(rms > rms.max()*(.075 if struck else .22))
    if not len(active):
        raise ValueError(f'Silent recording {path}')
    start = max(0, active[0] - (1 if struck else 4))*block
    end = len(x) if struck else (active[-1]+1)*block
    ref = rms.max() if struck else np.percentile(rms[active],75)
    return (x[start:end]/ref).astype('f'), rate

def sustain(x,n):
    """Continue the stable middle of a bow with overlapping equal-power crossfades."""
    if len(x)>=n:
        return x[:n]
    loop = x[len(x)//4:len(x)*3//4]
    overlap = min(RATE//4, len(loop)//3)
    if overlap<2:
        raise ValueError('Sample too short to sustain')
    theta = np.linspace(0,np.pi/2,overlap)
    out = np.empty(n,dtype='f')
    end = len(x)*3//4
    out[:end] = x[:end]
    while end<n:
        start = end-overlap
        out[start:end] = out[start:end]*np.cos(theta)+loop[:overlap]*np.sin(theta)
        end = min(start+len(loop),n)
        out[start+overlap:end] = loop[overlap:end-start]
    return out

def perform(desk, note, rng, piano):
    struck = desk in STRUCK
    bow = desk in BOWED
    key,path = source(desk,note.pitch,note.velocity,piano)
    x, rate = load_sample(path, struck)
    # Slight differences across desks, with identical retakes for a given score.
    offset = 0 if struck else rng.uniform(-.026,.026)
    ratio = rate/RATE * 2**((note.pitch-key+offset)/12)
    lead = .007 if struck else (.086 if bow else .048)
    start = max(0, round((note.start-lead + rng.uniform(-.009,.009))*RATE))
    length = max(.035,note.end-start/RATE)
    release = {'Piano':.32,'Timpani':1.7,'Glockenspiel':2.,'Harp':1.2}.get(desk,.24 if bow else .14)
    n = round((length+release)*RATE)
    size = min(n,int((len(x)-1)/ratio))
    y = np.interp(np.arange(size)*ratio, np.arange(len(x)),x).astype('f')
    if not struck:
        y = sustain(y,n)
    t = np.arange(len(y),dtype='f')/RATE
    attack = .002 if struck else min(length*.52, .185 if bow else .100)
    env = np.sin(np.minimum(1,t/attack)*np.pi/2)**2
    tail = min(release,len(t)/RATE*.5)
    env *= np.sin(np.minimum(1,(len(t)/RATE-t)/tail)*np.pi/2)**2
    if not struck:
        phase = np.minimum(1,t/length)
        env *= .74 + .28*np.sin(np.pi*phase) - .09*phase
    brightness = (note.velocity/100)**1.35
    if desk in ('Viola','Cello'):
        cutoff = 1780+brightness*3200
    else:
        cutoff = 5000+brightness*7200
    cutoff = min(18500,cutoff,20000/max(1,ratio))
    y = signal.sosfilt(signal.butter(2,cutoff,fs=RATE,output='sos'),y)
    level = (.053 if struck else .035)*brightness*10**(DESKS[desk][2]/20)
    return start, (y*env*level).astype('f')

@lru_cache
def hall():
    # One room for every desk. Sparse wall reflections lead into a diffuse tail.
    responses = []
    for side in range(2):
        rng = np.random.default_rng(116+side)
        t = np.arange(2*RATE)/RATE
        noise = rng.normal(size=t.size)*np.exp(-3.85*t)*np.clip((t-.028)*28,0,1)
        ir = signal.sosfilt(signal.butter(2,5100,fs=RATE,output='sos'),noise)
        ir *= .28/np.sqrt(np.sum(ir**2))
        for ms,gain in [(19,.14),(33,.11),(48,.085),(67,.06)]:
            ir[round((ms+rng.uniform(-4,4))*RATE/1000)] += gain
        responses.append(ir.astype('f'))
    return responses

def render_section(desk, line, frames, chair=0, expression=None, spread=0., depth=.39):
    """One line of a string section, seated in the hall with the width of the group."""
    rng = np.random.default_rng(529+list(DESKS).index(desk)+100*chair)
    x = sections.play_line(desk,line,frames,rng,expression,chair+(desk=='Violins II'))
    x *= 10**(DESKS[desk][2]/20)
    side = (x[:,0]-x[:,1])*.5*sections.SECTIONS[desk][2]
    seated = place(x.mean(axis=1).astype('f'),DESKS[desk][1]+spread,RATE,depth,hall)
    return (seated+np.stack([side,-side],1)).astype('f')

def render_solo(desk, notes, frames, rng):
    """Long bows by phrase. Short bows, pizzicato and tremolo are shared with the sections."""
    special = []
    for line in sections.lines(notes):
        chosen = sections.styles(line,solo=True)
        special.append([replace(n,mark=style) for n,style in zip(line,chosen) if style])
    marked = {(n.start,n.pitch) for line in special for n in line}
    held = [n for n in notes if (n.start,n.pitch) not in marked]
    mono = play_line(desk,held,frames,RATE,rng,source) if held else np.zeros(frames,dtype='f')
    for i,line in enumerate(special):
        if line:
            own = np.random.default_rng(941+list(DESKS).index(desk)+100*i)
            x = sections.play_line(desk,line,frames,own,chair=i+(desk=='Violin II')).mean(axis=1)
            # The long bows are heard from a seat in the hall. Bring these close recordings back to join them.
            x = signal.sosfilt(signal.butter(2,1.45*PROFILES[desk][3],fs=RATE,output='sos'),x)
            mono += (x*10**(DESKS[desk][2]/20)).astype('f')
    return mono

def dry(desk, notes, frames, piano, rng):
    """One soloist, piano, harp or percussion desk before any room."""
    if desk in SOLOS:
        return render_solo(desk,notes,frames,rng)
    if desk=='Timpani':
        return players.drums(notes,frames,rng)
    if desk in kit.KIT:
        return kit.strike(desk,notes,frames,rng)
    if desk=='Harpsichord':
        return kit.harpsichord(notes,frames,rng)
    mono = np.zeros(frames,dtype='f')
    for note in notes:
        start,wave = perform(desk,note,rng,piano)
        mono[start:start+len(wave)] += wave[:frames-start]
    return mono

def render_part(desk, notes, frames, piano, expression=None, divided=False):
    if desk in sections.SECTIONS and divided:
        # Each player has a line of their own, from left to right.
        voices = sorted({n.player for n in notes})
        return sum(render_section(desk,[n for n in notes if n.player==v],frames,i,expression,.18*(i-(len(voices)-1)/2)) for i,v in enumerate(voices))
    if desk in sections.SECTIONS:
        # Divided players sit a little apart.
        return sum(render_section(desk,line,frames,i,expression,.04*i) for i,line in enumerate(sections.lines(notes)))
    rng = np.random.default_rng(529+list(DESKS).index(desk))
    if desk in WINDS:
        return players.render(desk,notes,frames,rng,source,hall)
    mono = dry(desk,notes,frames,piano,rng)
    pan = DESKS[desk][1]
    depth = .36 if desk in SOLOS else .39
    return place(mono,pan,RATE,depth,hall)
