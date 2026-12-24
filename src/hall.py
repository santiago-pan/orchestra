"""A full-size orchestra on a concert stage: who sits where, and what the hall does to each of them.

Positions are in metres. x runs to the right as the audience sees it and y runs away from the audience,
from the conductor at (0, 0). The seats drawn in the player are the ones used for the sound.
"""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import lru_cache
import os
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf
from . import players, sections
from .audio import RATE, dry, source
from .halls import HOUSES, USUAL
from .score import DESKS, WINDS

# Seats in each row of a string section from the front, and the slice of the arc it fills in degrees.
# 180 is the front edge of the stage on the left, 90 is straight ahead of the conductor.
ARC = {'Violins':((2,3,4,5),(141,179)), 'Violins II':((2,3,3,4),(98,136)),
       'Violas':((2,2,3,3),(46,86)), 'Cellos':((2,3,3),(3,40))}
ROWS = (2.5,3.8,5.1,6.4)
# Independent groups in each section. The recordings are of small groups, so a section is several of them.
GROUPS = {'Violins':4, 'Violins II':3, 'Violas':3, 'Cellos':3, 'Double bass':6}
BASSES = [(6.6,1.3),(7.9,1.7),(6.5,2.7),(7.8,3.1),(6.2,4.1),(7.5,4.5)]
# One seat for each wind and brass player, and the timpanist.
CHAIRS = {'Flute':[(-.6,7.7),(-1.7,7.6)], 'Piccolo':[(-2.8,7.5)], 'Oboe':[(.6,7.7),(1.7,7.6)],
    'Clarinet':[(-.6,9),(-1.7,8.9)], 'Bassoon':[(.6,9),(1.7,8.9),(2.8,8.8)],
    'Horn':[(-3.4,10.1),(-4.6,9.8)], 'Trumpet':[(.6,10.4),(1.7,10.3)],
    'Trombone':[(3,10.1),(4.1,9.9),(5.2,9.6)], 'Timpani':[(-1.1,11.6)]}

# Other ways to seat the full orchestra. On a wide and shallow stage the rows are closer together,
# and the brass, basses and percussion spread to the sides, on steps that go around the strings.
# In Vienna the timpani come forward, to stand between the horns and the trumpets in front of the organ,
# and the drums are beside the horns at the left.
# In Berlin the last two basses stand on the first of the steps that go around the orchestra.
SEATINGS = {'organ':dict(chairs={'Timpani':[(-1.4,10.2)],'Snare drum':[(-7.4,9.8)],'Bass drum':[(-8.4,8.9)]}),
    'terraces':dict(basses=[(6.5,1.2),(7.7,1.5),(6.3,2.4),(7.45,2.75),(6.9,5.1),(8.0,4.0)]),
    'fan':dict(rows=(2.35,3.45,4.55,5.65),basses=[(6.58,1.52),(7.7,1.78),(6.17,2.75),(7.2,3.2),(5.53,3.87),(6.47,4.53)],
    chairs={'Flute':[(-.6,6.65),(-1.7,6.45),(-3.8,5.5),(-4.7,4.8)], 'Piccolo':[(-2.8,6.05),(-5.4,3.95),(-6,3)], 'Oboe':[(.6,6.65),(1.7,6.45),(2.8,6.05),(3.8,5.5)],
        'Clarinet':[(-.6,7.75),(-1.7,7.55),(-2.75,7.2),(-3.7,6.75)], 'Bassoon':[(.6,7.75),(1.7,7.55),(2.75,7.2),(3.7,6.75)],
        'Horn':[(-2.95,8.4),(-4,7.95),(-4.95,7.4),(-5.8,6.75)], 'Trumpet':[(.9,8.8),(2,8.65),(-3.8,8.9),(-4.9,8.4)],
        'Trombone':[(3.1,8.35),(4.15,7.9),(5.1,7.3)], 'Tuba':[(6,6.6)], 'Timpani':[(-.9,8.5)],
        'Snare drum':[(-6.8,5.9)], 'Cymbals':[(-7.5,4.9)], 'Suspended cymbal':[(-8.1,3.8)], 'Bass drum':[(-8.5,2.4)], 'Triangle':[(-7,3.6)],
        'Glockenspiel':[(-6.4,4.6)], 'Harp':[(-6.8,1.9)]})}

@dataclass(frozen=True)
class Seat:
    desk: str
    # The wind or brass player, or the group of a string section, counted from 0.
    voice: int
    x: float
    y: float

@lru_cache
def seating():
    plan = SEATINGS.get(HOUSES[HOUSE].seating,{})
    out = []
    for desk,(rows,(low,high)) in ARC.items():
        places = []
        for radius,count in zip(plan.get('rows',ROWS),rows):
            margin = (high-low)/count/2
            for angle in np.linspace(high-margin,low+margin,count):
                a = np.radians(angle)
                places.append((radius*np.cos(a),radius*np.sin(a)))
        # Neighbours belong to the same group: front desks first, then back.
        for i,(x,y) in enumerate(places):
            out.append(Seat(desk,i*GROUPS[desk]//len(places),round(float(x),2),round(float(y),2)))
    out += [Seat('Double bass',i,x,y) for i,(x,y) in enumerate(plan.get('basses',BASSES))]
    out += [Seat(desk,i,x,y) for desk,usual in CHAIRS.items() for i,(x,y) in enumerate(chairs(desk)[:len(usual)])]
    return tuple(out)

def chairs(desk):
    """Every chair there is for a wind or brass player, or for percussion, a harp or a soloist."""
    return SEATINGS.get(HOUSES[HOUSE].seating,{}).get('chairs',{}).get(desk) or CHAIRS.get(desk,[])+CHAIRS_MORE.get(desk,[])

def position(desk, voice):
    """The middle of a group, or the chair of a single player."""
    return tuple(np.mean([(s.x,s.y) for s in seating() if s.desk==desk and s.voice==voice],axis=0))

# The hall the orchestra plays in now. halls.py describes them all.
HOUSE = USUAL
LISTENER,WALLS,REACH = HOUSES[HOUSE].listener,HOUSES[HOUSE].walls,HOUSES[HOUSE].reach
ROOM = Path('/Library/Audio/Impulse Responses/Apple/01 Large Spaces/02 Halls/03.9s Prince Hall One-OST.SDIR')

def enter(house=USUAL):
    """Play in another hall from here on. Every process that makes sound has to enter by itself."""
    global HOUSE,LISTENER,WALLS,REACH
    if house==HOUSE:
        return
    HOUSE,h = house,HOUSES[house]
    LISTENER,WALLS,REACH = h.listener,h.walls,h.reach
    tail.cache_clear()
    response.cache_clear()
    seating.cache_clear()

OCTAVES = (125,250,500,1000,2000,4000)

def lasting(x, seconds):
    """The same echo made to last this long in each of OCTAVES, and as strong in each as it would be in a real room."""
    # An octave below and above, the bass lasts as long and the air takes the top.
    centres = (62.5,*OCTAVES,8000)
    wanted = (seconds[0],*seconds,seconds[-1]*.68)
    n = len(x)
    spectrum = np.fft.rfft(x,2*n,axis=0)
    octave = np.log2(np.maximum(np.fft.rfftfreq(2*n,1/RATE),1)/centres[0])
    t = np.arange(n)/RATE
    out = 0
    for i,(hz,want) in enumerate(zip(centres,wanted)):
        # Neighbouring bands fade into each other and add up to the whole.
        near = np.clip(octave,0,len(centres)-1)-i
        share = np.where(np.abs(near)<1,np.cos(np.pi/2*np.clip(near,-1,1))**2,0)
        band = np.fft.irfft(spectrum*share[:,None],axis=0)[:n]
        left = np.cumsum(np.sum(band**2,axis=1)[::-1])[::-1]
        db = 10*np.log10(left/left[0]+1e-15)
        a,b = np.argmax(db<-5),np.argmax(db<-30)
        now = -60/np.polyfit(t[a:b],db[a:b],1)[0]
        band = band*np.exp(-6.91*t*(1/want-1/now))[:,None]
        # Echo that lasts longer builds up louder. Instruments send less of their highest notes to the sides, and so to the room.
        power = want/seconds[3]*10**(-max(0,np.log2(hz/1000))*1.5/10)*hz
        out = out+band*np.sqrt(power/np.sum(band**2))
    return out

@lru_cache
def tail():
    """Late reverberation, about two seconds. Uses the installed Apple hall when there is one."""
    seconds = HOUSES[HOUSE].decay
    n = round(3.4*RATE)
    if ROOM.is_file():
        x,sr = sf.read(ROOM,always_2d=True)
        x = signal.resample_poly(x[:,:2],RATE,sr,axis=0)
        x = x[max(0,int(np.argmax(np.abs(x).max(1)))-1):][:n]
        x = np.pad(x,((0,n-len(x)),(0,0)))
    else:
        rng = np.random.default_rng(1888)
        t = np.arange(n)/RATE
        x = 0
        for low,high,seconds in ((60,250,2.3),(250,1000,2.1),(1000,3000,1.9),(3000,9000,1.3)):
            band = signal.butter(2,[low,high],'band',fs=RATE,output='sos')
            x = x+signal.sosfilt(band,rng.normal(size=(n,2)),axis=0)*np.exp(-6.91*t/seconds)[:,None]
    t = np.arange(n)/RATE
    # The first reflections are worked out for each seat below. Air and an audience soften the top.
    x = x*np.sin(np.pi/2*np.clip((t-.022)/.055,0,1))[:,None]
    if seconds:
        x = lasting(x,seconds)
    else:
        body = signal.sosfiltfilt(signal.butter(2,2600,fs=RATE,output='sos'),x,axis=0)
        x = body+(x-body)*(.75*np.exp(-t/.7))[:,None]
    x = signal.sosfilt(signal.butter(2,45,'high',fs=RATE,output='sos'),x,axis=0)
    x[-RATE//4:] *= np.linspace(1,0,RATE//4)[:,None]
    return x/np.sqrt(np.mean(np.sum(x**2,axis=0)))

def ears(dx, dy, wide=1.05):
    """Loudness and delay at the left and right for a sound from this direction."""
    pan = float(np.clip(wide*dx/np.hypot(dx,dy),-.95,.95))
    return ((np.sqrt(1-pan),max(0,pan)*.00055),(np.sqrt(1+pan),max(0,-pan)*.00055))

def paths(x, y, z=1.1, listener=None):
    """Image sources up to second order: (extra seconds, loudness beside the direct sound, dx, dy)."""
    lx,ly,lz = listener or LISTENER
    straight = np.sqrt((x-lx)**2+(y-ly)**2+(z-lz)**2)
    images = [(x,y,z,1.,'')]
    out = []
    for _ in range(2):
        fresh = []
        for a,b,c,g,last in images:
            for wall,at in WALLS.items():
                if wall==last:
                    continue
                # Seats soak up what falls on the floor and the far wall.
                loss = {'floor':.45,'far':.5,'ceiling':.72}.get(wall,.8)
                p = (2*at-a,b,c) if wall in ('left','right') else (a,2*at-b,c) if wall in ('back','far') else (a,b,2*at-c)
                fresh.append((*p,g*loss,wall))
        images = fresh
        for a,b,c,g,_ in images:
            d = np.sqrt((a-lx)**2+(b-ly)**2+(c-lz)**2)
            if (d-straight)/343<.085:
                out.append(((d-straight)/343,g*straight/d,a-lx,b-ly))
    return straight,out

@lru_cache(maxsize=64)
def response(x, y):
    """Everything the hall adds to the direct sound of one seat, in stereo, and the seat's distance."""
    straight,images = paths(x,y)
    late = tail()
    out = late*(straight/REACH)
    return (out+reflections(images,len(late))).astype('f'), straight

def reflections(images, frames):
    """The echoes of paths() at both ears."""
    early = np.zeros((frames,2))
    seen = set()
    for seconds,g,dx,dy in images:
        # The same corner is reached in two orders.
        key = (round(seconds,5),round(dx,2))
        if key in seen or seconds<.0015:
            continue
        seen.add(key)
        for side,(amp,delay) in enumerate(ears(dx,dy)):
            early[round((seconds+delay)*RATE),side] += .62*g*amp
    # Plaster and wood scatter a reflection a little and dull it.
    rng = np.random.default_rng(1741)
    smear = rng.normal(size=round(.0045*RATE))*np.exp(-np.arange(round(.0045*RATE))/(.0013*RATE))
    smear[0] = 1.6*np.abs(smear).max()
    smear /= np.linalg.norm(smear)
    early = signal.oaconvolve(early,smear[:,None],axes=0)[:frames]
    return signal.sosfilt(signal.butter(1,5200,fs=RATE,output='sos'),early,axis=0)

def seat_sound(mono, x, y, direct=1.):
    """One player or group heard from the audience. direct below 1 is an instrument that faces away."""
    impulse,_ = response(round(float(x),2),round(float(y),2))
    out = np.empty((len(mono),2),dtype='f')
    for side,(amp,delay) in enumerate(ears(x-LISTENER[0],y-LISTENER[1])):
        lag = round(delay*RATE)
        out[:,side] = signal.oaconvolve(mono,impulse[:,side])[:len(mono)]
        out[lag:,side] += direct*amp*mono[:len(mono)-lag]
    return out

# Horn bells point at the back wall.
FACING = {'Horn':.72}

def body(x, rng):
    """No two instruments are built alike. Two broad, gentle differences in colour."""
    out = x
    for hz in (rng.uniform(450,1100),rng.uniform(1400,3600)):
        band = signal.butter(1,[hz/1.35,hz*1.35],'band',fs=RATE,output='sos')
        out = out+rng.uniform(-.26,.30)*signal.sosfilt(band,x,axis=0)
    return out

def string_group(desk, notes, frames, voice, expression, count=None):
    """One group of a section, or one bass player, with their own timing, tuning, colour and recordings.

    Returns the group in mono, and how its left and right differ.

    count is how many groups play the same line.
    """
    count = count or GROUPS[desk]
    rng = np.random.default_rng(6007+101*list(DESKS).index(desk)+voice)
    late = float(np.clip(rng.normal(0,.007),-.012,.012))
    sharp = float(np.clip(rng.normal(0,.045),-.08,.08))
    notes = [replace(n,start=max(0,n.start+late),end=n.end+late,pitch=n.pitch+sharp) for n in notes]
    x = 0
    # A score can hand the divided players their own lines through player. Otherwise they are worked out.
    divided = sorted({n.player for n in notes})
    given = [[n for n in notes if n.player==p] for p in divided] if divided!=[0] or count==1 else sections.lines(notes)
    for i,line in enumerate(given):
        x = x+sections.play_line(desk,line,frames,rng,expression,take=voice+i+(desk=='Violins II'))
    x = body(x,rng)*10**(DESKS[desk][2]/20)/np.sqrt(count)
    side = (x[:,0]-x[:,1])*.5*sections.SECTIONS[desk][2]
    return x.mean(1).astype('f'),side

def wind_player(desk, notes, frames, voice):
    return next(x for player,x in players.voices(desk,notes,frames,np.random.default_rng(529+list(DESKS).index(desk)),source,voice))

def recorded(x, notes, frames, room, at):
    """A finished stereo recording, such as a piano take, set down on the stage. room is how much hall it still needs."""
    impulse,_ = response(*(round(float(v),2) for v in at))
    out = np.empty((frames,2),dtype='f')
    for side,(amp,_) in enumerate(ears(at[0]-LISTENER[0],at[1]-LISTENER[1])):
        y = np.pad(x[:frames,side],(0,max(0,frames-len(x))))
        out[:,side] = amp*y+room*signal.oaconvolve(y,impulse[:,side])[:frames]
    return (out*(heard(x)/max(heard(out),1e-9))).astype('f')

def render_voice(desk, voice, notes, frames, expression=None, at=None, piano=None, count=None, keep=None):
    """What the audience hears of one player, or one group of a string section. keep(mono, side) gets it before the room."""
    side = None
    if desk in GROUPS:
        mono,side = string_group(desk,notes,frames,voice,expression,count)
    elif desk in WINDS:
        mono = wind_player(desk,notes,frames,voice)
    else:
        mono = dry(desk,notes,frames,piano,np.random.default_rng(529+list(DESKS).index(desk)))
    if keep:
        keep(mono,side)
    out = seat_sound(mono,*(at or position(desk,voice)),FACING.get(desk,1.))
    return out if side is None else (out+np.stack([side,-side],1)).astype('f')

def voices(desk):
    return sorted({s.voice for s in seating() if s.desk==desk})

# Every other piece. Seats are added only for the players it has.
# Soloists sit along the front edge, with a piano in the middle and the conductor behind it.
CHAIRS_MORE = {'Solo violin':[(-1.25,-.2)], 'Violin I':[(-2.7,-.8)], 'Violin II':[(-1.6,-1)], 'Viola':[(1.6,-1)], 'Cello':[(2.7,-.8)], 'Piano':[(0,-.75)],
    'Snare drum':[(-3.8,11.2)], 'Suspended cymbal':[(-5,10.9)], 'Triangle':[(-6.1,10.4)], 'Bass drum':[(.3,12)], 'Cymbals':[(3.2,11.4)],
    'Harpsichord':[(0,1.1)], 'Harp':[(-6.9,5.7)], 'Glockenspiel':[(-2.6,11.5)], 'Tuba':[(6.4,9)],
    'Flute':[(-3.9,7.4),(-5,7.1)], 'Oboe':[(2.8,7.5),(3.9,7.3)], 'Piccolo':[(-3.9,6.4),(-5,6.1),(-6,5.4)],
    'Clarinet':[(-2.8,8.8),(-3.9,8.6)], 'Bassoon':[(3.9,8.6)], 'Horn':[(-5.7,9.4),(-6.7,8.7)],
    'Trumpet':[(1,11.5),(2.1,11.4)], 'Trombone':[(5.1,8.4)]}
# Without a string section the players gather close together at the front.
CHAMBER = {'Harpsichord':[(0,1.7)], 'Violin I':[(-2.2,.4)], 'Violin II':[(-1,1.4)], 'Viola':[(1,1.4)], 'Cello':[(2.2,.4)], 'Piano':[(0,2.9)],
    'Harp':[(-3.4,1.9)], 'Flute':[(-2.1,2.9)], 'Oboe':[(2.1,2.9)], 'Clarinet':[(-1.3,4)], 'Bassoon':[(1.3,4)], 'Horn':[(0,4.7)]}
# A string orchestra where every part has its own place, from left to right: three each of violins, violas and cellos.
def wedge(low, high, *rows):
    """Seats at (distance, how many) from the conductor, between two angles."""
    out = []
    for radius,count in rows:
        margin = (high-low)/count/2
        out += [(round(float(radius*np.cos(a)),2),round(float(radius*np.sin(a)),2)) for a in np.radians(np.linspace(high-margin,low+margin,count))]
    return out
DIVIDED = {'Violins':[wedge(155,178,(3.1,1),(4.4,2)),wedge(131,154,(3.1,1),(4.4,2)),wedge(107,130,(3.1,1),(4.4,2))],
    'Violas':[wedge(85,106,(3.1,1),(4.4,1)),wedge(65,85,(3.1,1),(4.4,1)),wedge(45,65,(3.1,1),(4.4,1))],
    'Cellos':[wedge(30,45,(3.4,1),(4.8,1)),wedge(15,30,(3.4,1),(4.8,1)),wedge(0,15,(3.4,1),(4.8,1))],
    'Double bass':[[(6.1,3.2)]]}
DIVIDED_NAMES = {'Violins':[-4.6,-.45], 'Violas':[1.5,5.05], 'Cellos':[4.3,-.45], 'Double bass':[6.1,3.85]}
# Smaller orchestras: the seats of each section, and how many groups they are heard as. Everyone else has their usual chair.
ENSEMBLES = {'strings':{
    'Violins':(wedge(140,179,(3.1,2),(4.4,2),(5.7,2)),3), 'Violins II':(wedge(97,138,(3.1,2),(4.4,3)),2),
    'Violas':(wedge(47,85,(3.1,2),(4.4,2)),2), 'Cellos':(wedge(6,42,(3.2,1),(4.5,2)),2), 'Double bass':([(6.1,3.2)],1)}}
ENSEMBLE_NAMES = {'strings':{'Violins':[-4.9,-.55], 'Violins II':[-2.6,5.0], 'Violas':[2.4,4.9], 'Cellos':[4.3,-.35], 'Double bass':[6.1,3.85],
    'Solo violin':[-2.0,-.8], 'Harpsichord':[0,1.65]}}
# Level in dB beside the smaller room of stage.py, so that a balance made there still holds here.
# Measured in the full orchestra's seats; trim() corrects it for any other seat.
TRIM = {'Solo violin':-1.9,'Violin I':-1.9,'Violin II':-2.0,'Viola':-0.9,'Cello':-1.6,'Violins':-4.4,'Violins II':-4.4,'Violas':-5.3,'Cellos':-2.5,
    'Double bass':-3.7,'Harp':-4,'Glockenspiel':-7.1,'Flute':-6.7,'Oboe':-6.4,'Clarinet':-4.8,'Bassoon':-4.9,'Piccolo':-6.6,
    'Horn':-6.5,'Trumpet':-7.6,'Trombone':-5.3,'Tuba':-7.2,'Timpani':-6.7,
    'Harpsichord':-2.8,'Snare drum':-6.5,'Bass drum':-5.9,'Cymbals':-5.9,'Suspended cymbal':-7.1,'Triangle':-1.4}

def carry(desk, at):
    """How loud this seat is in the hall, in dB: the direct sound and everything after it."""
    impulse,_ = response(*(round(float(v),2) for v in at))
    direct = np.mean([amp**2 for amp,_ in ears(at[0]-LISTENER[0],at[1]-LISTENER[1])])*FACING.get(desk,1.)**2
    return 10*np.log10(direct+np.mean(np.sum(impulse.astype('d')**2,axis=0)))

def trim(desk, at):
    asked = HOUSES[HOUSE].balance.get(desk,0)
    if desk in GROUPS:
        return TRIM[desk]+asked
    usual = (CHAIRS.get(desk) or CHAIRS_MORE[desk])[0]
    return TRIM.get(desk,0)+asked+carry(desk,usual)-carry(desk,at)

def heard(x):
    """Level with little weight on the deep bass, as the ear has it."""
    ear = signal.butter(1,150,'high',fs=RATE,output='sos')
    return np.sqrt(np.sum(signal.sosfilt(ear,x,axis=0)**2,dtype='d'))

def cast(parts):
    """Give overlapping notes of one wind or brass desk to different players, unless the score already has."""
    out = {}
    for desk,notes in parts.items():
        if desk in WINDS and not any(n.player for n in notes):
            lines = []
            for n in sorted(notes,key=lambda n:(n.start,-n.pitch)):
                free = [i for i,l in enumerate(lines) if l[-1].end<=n.start+.12 and l[-1].start<n.start-.02]
                if free or len(lines)==4:
                    i = min(free or range(4),key=lambda i:abs(lines[i][-1].pitch-n.pitch))
                else:
                    i = len(lines)
                    lines.append([])
                lines[i].append(replace(n,player=i))
            notes = sorted((n for l in lines for n in l),key=lambda n:(n.start,n.pitch))
        out[desk] = notes
    return out

def chamber(parts):
    return all(desk in CHAMBER and (desk not in WINDS or not any(n.player for n in notes)) for desk,notes in parts.items())

def seats(parts, divided=False, ensemble=None):
    """The seats of one piece after cast()."""
    out = []
    for desk,notes in parts.items():
        if chamber(parts):
            out.append(Seat(desk,0,*CHAMBER[desk][0]))
        elif divided and desk in DIVIDED:
            out += [Seat(desk,player,*at) for player in sorted({n.player for n in notes}) for at in DIVIDED[desk][player]]
        elif ensemble and desk in ENSEMBLES[ensemble]:
            places,groups = ENSEMBLES[ensemble][desk]
            out += [Seat(desk,i*groups//len(places),*at) for i,at in enumerate(places)]
        elif desk in GROUPS:
            out += [s for s in seating() if s.desk==desk]
        else:
            for player in sorted({n.player for n in notes}) if desk in WINDS else [0]:
                out.append(Seat(desk,player,*chairs(desk)[player]))
    return out

def who(desk, note, divided=False):
    """Which dots light up for a note. -1 is everyone at the desk."""
    return note.player if desk in WINDS or divided and desk in DIVIDED else -1

def quiet_threads(house=USUAL):
    """How a process that makes sound begins."""
    os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
    enter(house)

def voice_job(task):
    kind,*rest = task
    if kind=='recorded':
        return recorded(*rest)
    *rest,chairs,store = rest
    desk,voice,at = rest[0],rest[1],rest[5]
    db = trim(desk,at)
    keep = store and (lambda mono,side:store.keep(desk,voice,mono,side,chairs,float(db)))
    return render_voice(*rest,keep=keep)*np.float32(10**(db/20))

def render(parts, frames, shapes={}, recordings={}, piano=None, divided=False, store=None, ensemble=None, own=None):
    """A stem for every desk of a piece. parts have been through cast().

    recordings are finished stereo takes to use for a desk, as (samples, how much hall they need).
    store is a places.Dry that keeps every player before the room, to hear them from other seats.
    own is {(desk, voice): notes} when the groups of a section do not play the same, as when they tune.
    """
    chairs = seats(parts,divided,ensemble)
    tasks = []
    for desk,notes in parts.items():
        for voice in sorted({s.voice for s in chairs if s.desk==desk}):
            theirs = [(s.x,s.y) for s in chairs if s.desk==desk and s.voice==voice]
            at = tuple(np.mean(theirs,axis=0))
            if desk in recordings:
                x,room = recordings[desk]
                tasks.append((desk,('recorded',x,None,frames,room,at)))
            else:
                apart = divided and desk in DIVIDED
                count = 1 if apart else ENSEMBLES[ensemble][desk][1] if ensemble and desk in GROUPS else None
                mine = own[desk,voice] if own else [n for n in notes if not (desk in WINDS or apart) or n.player==voice]
                tasks.append((desk,('played',desk,voice,mine,frames,shapes.get(desk),at,piano,count,theirs,store)))
    stems = {}
    with ProcessPoolExecutor(7,initializer=quiet_threads,initargs=(HOUSE,)) as pool:
        for (desk,_),x in zip(tasks,pool.map(voice_job,[t for _,t in tasks])):
            stems[desk] = stems[desk]+x if desk in stems else x
    return stems

def beats(mid, first=None):
    """The conductor's beats from the tempo map: one to a bar in 3/8, two in 6/8, otherwise every quarter note.

    first is the tick of any beat that opens a bar. It defaults to the first note.
    """
    tempo,size,bar = [(0,500000)],1.,4
    start = min((sum(m.time for m in t[:i+1]) for t in mid.tracks for i,m in enumerate(t) if m.type=='note_on' and m.velocity))
    for track in mid.tracks:
        tick = 0
        for m in track:
            tick += m.time
            if m.type=='set_tempo':
                tempo.append((tick,m.tempo))
            elif m.type=='time_signature' and tick<=start:
                size,bar = (1.5,m.numerator//3) if m.denominator==8 and m.numerator%3==0 else (4/m.denominator,m.numerator)
    tempo.sort(key=lambda x:x[0])
    end = max(sum(m.time for m in t) for t in mid.tracks)
    at,clock = [0],[0.]
    for (a,value),(b,_) in zip(tempo,tempo[1:]+[(max(end,tempo[-1][0]+1),0)]):
        at.append(b)
        clock.append(clock[-1]+(b-a)/mid.ticks_per_beat*value/1e6)
    step = size*mid.ticks_per_beat
    first = start if first is None else first
    count = np.arange(-int(first//step),int((end-first)//step)+1)
    return [[round(float(np.interp(first+k*step,at,clock)),3),int(k%bar==0)] for k in count]

def stage(parts, times, divided=False, ensemble=None):
    """What the player draws."""
    small = chamber(parts)
    taken,depth = seats(parts,divided,ensemble),HOUSES[HOUSE].depth
    if depth and max(s.y for s in taken)>depth:
        raise ValueError('The stage of '+HOUSES[HOUSE].title+' is too shallow for '+', '.join(sorted({s.desk for s in taken if s.y>depth})))
    return dict(seats=[[s.desk,s.voice,s.x,s.y] for s in taken],scale=.5 if small else 1,
        beats=[] if small else times,conductor=None if small else [0,.95] if 'Piano' in parts else [0,-.35],
        **(dict(names=DIVIDED_NAMES) if divided else dict(names=ENSEMBLE_NAMES[ensemble]) if ensemble else {}),
        **({} if HOUSE==USUAL else dict(house=HOUSE)))
