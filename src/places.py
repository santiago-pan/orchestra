"""Hear the same performance from other seats in the hall.

hall.py makes the sound for one listener. While it does, it can keep every player before any room was added.
From those, this makes the front row, the podium, a chair among the players and the balcony.
The best seat is the one of hall.py and is not made again here.
"""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path
import shutil
import numpy as np
from scipy import signal
from . import hall
from .audio import RATE

@dataclass(frozen=True)
class Place:
    name: str
    at: tuple        # Ears, in the metres of hall.py. The hall's floor is 1.1 below the stage.
    look: tuple      # The point on stage the listener faces
    close: tuple     # The same two for a chamber group, which sits in half the space
    close_look: tuple
    crowd: float     # Loudness of the audience beside the best seat
    low: bool = False  # Down where the players in front cover the ones behind

PLACES = {
    'front':Place('Front row',(-4.4,-4.3,.25),(-.8,3.5),(-1.6,-4.3,.25),(0,.6),1.1,True),
    'podium':Place('On the podium',(0,-.35,1.9),(0,5),(0,-1.3,1.35),(0,1),.7),
    'inside':Place('Among the players',(0,6.2,1.35),(0,0),(0,3.0,1.35),(0,0),.5),
    'balcony':Place('Balcony',(0,-24.7,6.1),(0,4),(0,-24.7,6.1),(0,.6),1.),
}
# How much of the difference in loudness between seats is kept. All of it would have you reach for the volume.
KEEP = .4
# Nobody has an ear inside an instrument.
NEAR = 1.2
# A player close by stands out, but less than distance alone would have it. The balance is still an orchestra's.
CLOSER = .75

def distance(a, b):
    return float(np.sqrt(sum((p-q)**2 for p,q in zip(a,b))))

def place(name, small):
    p = PLACES[name]
    at,look = (p.close,p.close_look) if small else (p.at,p.look)
    return hall.HOUSES[hall.HOUSE].seats.get(name,at),look

def turned(dx, dy, at, look):
    """A direction in the hall as this listener has it: to the right, and ahead."""
    fx,fy = look[0]-at[0],look[1]-at[1]
    n = np.hypot(fx,fy)
    return (dx*fy-dy*fx)/n,(dx*fx+dy*fy)/n

def nearer(x, y, at, low=False, z=1.1):
    """How much louder a player's own sound is here than in the best seat. low is behind the players in front."""
    home,here = distance((x,y,z),hall.LISTENER),distance((x,y,z),at)
    gain = np.sqrt((home**2+NEAR**2)/(here**2+NEAR**2))
    gain = gain**CLOSER if gain>1 else gain
    return gain*10**(-min(4,.45*max(0,here-6))/20) if low else gain

@lru_cache(maxsize=256)
def heard_from(name, small, chairs, house=hall.USUAL):
    """(what the hall adds, loudness and delay of the direct sound at each ear, dB lost at the top) for players on these chairs.

    house is only there to keep the answers for different halls apart: it has to be the one entered."""
    at,look = place(name,small)
    x,y = np.mean(chairs,axis=0)
    home = distance((x,y,1.1),hall.LISTENER)
    straight,images = hall.paths(x,y,listener=at)
    # Reverberation is nearly the same everywhere, a little weaker far away. Near the players it follows after a gap.
    late = hall.tail()*(home/hall.REACH)*min(1.1,np.exp(-.01*(straight-home)))
    gap = round(max(0,home-straight)/343*RATE)
    late = np.concatenate([np.zeros((gap,2)),late[:len(late)-gap]])
    low = PLACES[name].low
    gain = nearer(x,y,at)
    early = hall.reflections([(s,g*(gain if straight<home else home/straight),*turned(dx,dy,at,look)) for s,g,dx,dy in images],len(late))
    direct = []
    # A group has some width of its own when you sit close to it.
    around = [(nearer(a,b,at,low),hall.ears(*turned(a-at[0],b-at[1],at,look),wide=.9)) for a,b in chairs]
    for side in (0,1):
        direct.append((float(np.sqrt(np.mean([(g*e[side][0])**2 for g,e in around]))),float(np.mean([e[side][1] for _,e in around]))))
    # Air takes the top from a distant sound, and so do the rows of players in between.
    dull = .1*max(0,straight-home)+(min(6,.55*max(0,straight-6)) if low else 0)
    return (late+early).astype('f'),tuple(direct),dull

def hear(mono, side, name, small, chairs, facing=1.):
    """One player or group from this place. side is the width of a section's own recording."""
    impulse,direct,dull = heard_from(name,small,chairs,hall.HOUSE)
    own = mono
    if dull>.2:
        body = signal.sosfilt(signal.butter(1,3200,fs=RATE,output='sos'),mono)
        own = (body+(mono-body)*10**(-dull/20)).astype('f')
    out = np.empty((len(mono),2),dtype='f')
    for ear,(amp,delay) in enumerate(direct):
        lag = round(delay*RATE)
        out[:,ear] = signal.oaconvolve(mono,impulse[:,ear])[:len(mono)]
        out[lag:,ear] += facing*amp*own[:len(own)-lag]
    if side is not None:
        width = nearer(*np.mean(chairs,axis=0),place(name,small)[0])*side
        out += np.stack([width,-width],1)
    return out

class Dry:
    """Every player of one performance before the room, on disk while it is needed. They are large."""
    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True)

    def keep(self, desk, voice, mono, side, chairs, db):
        name = f'{desk}-{voice}'
        np.save(self.folder/(name+'.npy'),np.stack([mono] if side is None else [mono,side]).astype('f'))
        (self.folder/(name+'.json')).write_text(json.dumps(dict(desk=desk,chairs=chairs,db=db)))

    def voices(self):
        return [(p.with_suffix('.npy'),json.loads(p.read_text())) for p in sorted(self.folder.glob('*.json'))]

    def remove(self):
        shutil.rmtree(self.folder)

def some(job):
    """A few voices of one place, mixed."""
    name,small,voices,curves = job
    out = 0
    for path,info in voices:
        x = np.load(path,mmap_mode='r')
        y = hear(np.array(x[0]),np.array(x[1]) if len(x)>1 else None,name,small,tuple(map(tuple,info['chairs'])),hall.FACING.get(info['desk'],1.))
        gain = curves[info['desk']]
        out = out+y*np.asarray(10**(info['db']/20)*(np.load(gain) if isinstance(gain,(str,Path)) else gain),dtype='f')
    return name,out

def everywhere(dry, curves, small=False, desks=None):
    """{place: everyone mixed as heard there}, before mastering."""
    voices = [v for v in dry.voices() if desks is None or v[1]['desk'] in desks]
    files = {}
    for desk in {v[1]['desk'] for v in voices}:
        files[desk] = curves.get(desk,1.)
        if np.ndim(files[desk]):
            np.save(dry.folder/(desk+' curve.npy'),files[desk])
            files[desk] = dry.folder/(desk+' curve.npy')
    jobs = [(name,small,voices[i::4],files) for name in PLACES for i in range(4) if voices[i::4]]
    mixes = dict.fromkeys(PLACES,0)
    with ProcessPoolExecutor(8,initializer=hall.quiet_threads,initargs=(hall.HOUSE,)) as pool:
        for name,x in pool.map(some,jobs):
            mixes[name] = mixes[name]+x
    dry.remove()
    return mixes

def publish(out, dry, mix, gain, curves, title, credits, small=False, desks=None, fade=None, crowd=None, start=0, tuning=None):
    """Write out/seats: the mix from every place, as loud beside the best seat as KEEP allows.

    mix is the best seat as mastered, and gain what mastering did to its level. curves is what the score did
    to each desk after the hall: a number, or a column with one for every sample. crowd is the sound of an audience,
    as long as the whole evening, in which the music begins at the sample start. tuning is what comes before it:
    another Dry, and its level beside the music.
    """
    from render import ffmpeg
    import soundfile as sf
    (out/'seats').mkdir()
    mixes = everywhere(dry,curves,small,desks)
    before = everywhere(tuning[0],curves,small) if tuning else None
    report = {}
    for name in PLACES:
        x = mixes.pop(name)
        if fade is not None:
            x[-len(fade):] *= fade
        x *= np.float32(gain)
        louder = 20*np.log10(hall.heard(x)/hall.heard(mix))
        even = 10**(-(1-KEEP)*louder/20)
        x *= np.float32(even)
        peak = float(np.abs(x).max())
        if not np.isfinite(x).all() or not peak:
            raise ValueError(f'Check the sound of {name}')
        # The same headroom as the best seat, which has about 2 dB
        lower = min(1,.79/peak)
        x *= np.float32(lower)
        if crowd is not None:
            music,x = x,crowd*np.float32(gain*PLACES[name].crowd)
            x[start:start+len(music)] += music
            if tuning:
                early = before.pop(name)
                x[:len(early)] += early*np.float32(gain*tuning[1]*even*lower)
        path = out/'seats'/(name+'.wav')
        sf.write(path,x,RATE,subtype='PCM_24')
        ffmpeg('-i',path,'-metadata','title='+title+' · '+PLACES[name].name,'-metadata','comment='+credits,'-c:a','aac','-b:a','288k',path.with_suffix('.m4a'))
        path.unlink()
        report[name] = [round(float(louder),1),round(20*np.log10(peak),1)]
    print('  '.join(f'{PLACES[n].name} {a:+.1f} dB' for n,(a,_) in report.items()),flush=True)
    return report
