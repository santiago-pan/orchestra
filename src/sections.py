"""String sections: long bows and tremolo with continuous dynamics, short bows and pizzicato.

The solo strings use the same short bows, pizzicato and tremolo. Their long bows are in phrasing.py.
"""
from functools import lru_cache
import hashlib
import inspect
import json
import os
import re
import numpy as np
from scipy import ndimage, signal
import soundfile as sf
from .score import ROOT
from . import strokes

RATE = 48000
CATALOG = json.loads((ROOT/'samples.json').read_text())['instruments']
# Quiet bank, loud bank, stereo width, level in dB, habitual lead or lag in seconds
SECTIONS = {
    'Violins': ('violins','violins loud',.62,-4.7,-.006), 'Violins II': ('violins','violins loud',.55,-4.7,.002),
    'Violas': ('violas','violas loud',.50,-2.3,.004), 'Cellos': ('cellos','cellos loud',.50,-3.6,0.),
    'Double bass': ('bass vibrato','bass vibrato loud',.35,-6.7,-.010)
}

# Solo desks: recordings, level in dB, habitual lead or lag in seconds
SOLOS = {'Solo violin': ('violin',-5.6,-.004), 'Violin I': ('violin',-5.6,-.004), 'Violin II': ('violin',-5.2,.004), 'Viola': ('viola',-2.9,.003), 'Cello': ('cello',-4.1,0.)}
# Recorded strengths as (used below this velocity, bank). Others have a quiet and a loud bank.
LAYERS = {
    'cello spiccato': ((45,' p'),(62,' mp'),(84,' mf'),(999,' f')), 'cello pizzicato': ((999,''),),
    'viola pizzicato': ((999,''),), 'viola spiccato': ((999,''),)
}
# The solo viola has one take of each note, so it borrows from more of its neighbours.
REACH = {'viola pizzicato':4, 'viola spiccato':4}
# Built from strokes, since these were not recorded: lowest and highest root
BUILT = {'cello tremolo':(36,84), 'viola tremolo':(48,84)}

LINKED = {'slur','slide','gliss'}
# Level in dB beside a long note, longest ring in seconds, the fade once the next note is due,
# and the most sound allowed ahead of the beat. Players in a few takes start raggedly.
SHORT = {'pizzicato': (3.,1.8,.16,.040), 'spiccato': (2.,.9,.10,.090)}
# The lower strings ring more freely. Keep every desk level with its own long notes.
RESONANCE = {
    ('Solo violin','pizzicato'):.5, ('Solo violin','spiccato'):1.4, ('Violin I','pizzicato'):.5, ('Violin II','pizzicato'):.5, ('Viola','pizzicato'):1.9,
    ('Violin I','spiccato'):1.4, ('Violin II','spiccato'):1.9, ('Viola','spiccato'):1.3,
    ('Cellos','pizzicato'):-1.6, ('Double bass','pizzicato'):-3.4, ('Double bass','spiccato'):-1.8}

def level(x, seconds):
    """Smoothed loudness as heard: mostly the centre, with less weight on deep bass."""
    ear = signal.butter(1,180,'high',fs=RATE,output='sos')
    mid = signal.sosfilt(ear,x.mean(1))
    side = signal.sosfilt(ear,(x[:,0]-x[:,1])/2)
    power = ndimage.uniform_filter1d(mid**2+.25*side**2,max(1,round(seconds*RATE)),mode='nearest')
    return np.sqrt(np.maximum(power,1e-14))

def prepare(path, pitch):
    """A tuned, level recording, with the samples at which it starts, speaks fully and stops."""
    x,sr = sf.read(path,always_2d=True)
    low = signal.butter(2,.6*440*2**((pitch-69)/12),'high',fs=sr,output='sos')
    x = signal.resample_poly(signal.sosfiltfilt(low,x,axis=0),RATE,sr,axis=0)
    env = level(x,.02)
    ref = np.percentile(env[::480],80)
    onset = int(np.argmax(env>.07*ref))
    full = int(np.argmax(env>.88*ref))
    stop = len(env)-int(np.argmax(env[::-1]>.5*ref))-round(.15*RATE)
    # True pitch is the shift that best lines six harmonics up with the spectrum.
    seg = x[full:stop].mean(1)
    spectrum = np.abs(np.fft.rfft(seg*np.hanning(len(seg)),1<<20))
    hz = np.fft.rfftfreq(1<<20,1/RATE)
    cents = np.arange(-40,41)
    fit = [sum(np.interp(k*440*2**((pitch-69+c/100)/12),hz,spectrum)/k**.3 for k in range(1,7)) for c in cents]
    # Even out slow fading so the written dynamics are in charge. Vibrato and bow noise stay.
    hold = np.maximum(level(x,.7),.3*ref)
    hold[:full] = hold[min(full+RATE//3,len(hold)-1)]
    return (x/hold[:,None]).astype('f'), onset, full, stop, int(cents[int(np.argmax(fit))])

def prepare_tremolo(path, pitch):
    """As prepare(), but tuned by many partials. Fast strokes smear the low ones that a long bow is tuned by."""
    x,onset,full,stop,_ = prepare(path,pitch)
    seg = x[full:stop].mean(1)
    size = 1<<20
    power = np.cumsum(np.abs(np.fft.rfft(seg*np.hanning(len(seg)),size))**2)
    f0 = 440*2**((pitch-69)/12)
    cents = np.arange(-60,61)
    wide = round(3*size/RATE)
    fit = 0
    for k in range(1,max(6,int(1600/f0))+1):
        at = np.round(k*f0*2**(cents/1200)*size/RATE).astype(int)
        fit = fit+np.log(power[at+wide]-power[at-wide]+1e-12)
    return x, onset, full, stop, int(cents[int(np.argmax(ndimage.uniform_filter1d(fit,9)))])

def stereo(path):
    x,sr = sf.read(path,always_2d=True)
    return (np.repeat(x,2,axis=1) if x.shape[1]==1 else x), sr

def prepare_short(path, pitch):
    """A tuned pluck or short bow, scaled by its loudest moment, with the sample at which it is heard."""
    x,sr = stereo(path)
    low = signal.butter(2,.6*440*2**((pitch-69)/12),'high',fs=sr,output='sos')
    x = signal.resample_poly(signal.sosfiltfilt(low,x,axis=0),RATE,sr,axis=0)
    env = level(x,.006)
    peak = env.max()
    onset = max(0,int(np.argmax(env>.06*peak))-round(.004*RATE))
    heard = int(np.argmax(env>.5*peak))
    x = x[onset:]/level(x,.07).max()
    seg = x[heard-onset:heard-onset+round(.4*RATE)].mean(1)
    spectrum = np.abs(np.fft.rfft(seg*np.hanning(len(seg)),1<<18))
    hz = np.fft.rfftfreq(1<<18,1/RATE)
    cents = np.arange(-35,36)
    fit = [sum(np.log(1e-9+np.interp(k*440*2**((pitch-69+c/100)/12),hz,spectrum)) for k in range(1,6)) for c in cents]
    return x.astype('f'), heard-onset, int(cents[int(np.argmax(fit))])

def prepare_lift(path, pitch):
    """A short bow made from the start of a long one."""
    x,onset,full,_,cents = prepare(path,pitch)
    x = strokes.lift(x[onset:],min(full-onset,round(.09*RATE)))
    env = level(x,.006)
    return (x/level(x,.07).max()).astype('f'), int(np.argmax(env>.5*env.max())), cents

def prepare_built(path, pitch):
    """Tremolo made from quick strokes on the same instrument. path names the bank."""
    group = path.name.split()[0]
    loud = path.name.endswith('loud')
    banks = ('spiccato mf','spiccato f') if loud else ('spiccato p','spiccato mp')
    takes = []
    for name in [f'{group} {b}' for b in banks] if group=='cello' else ['viola spiccato']:
        for key,source in shelf(name):
            if abs(key-pitch)<=(3.2 if group=='cello' else 4):
                x,heard,off = recording(source,key)
                ratio = 2**((pitch-key-off/100)/12)
                pos = np.arange(int((len(x)-4)/ratio))*ratio
                x = np.stack([ndimage.map_coordinates(x[:,c],[pos],order=3) for c in (0,1)],1)
                heard = round(heard/ratio)
                takes.append((x,round(.8*heard),heard+round((.16 if group=='cello' else .11)*RATE)))
    x = strokes.tremble(takes,round(pitch)*2+loud)
    if group=='viola' and not loud:
        x = .35*x+.65*signal.sosfilt(signal.butter(1,1900,fs=RATE,output='sos'),x,axis=0)
    x /= np.maximum(level(x,.7),.3*np.median(level(x,.7)))[:,None]
    return x.astype('f'), round(.02*RATE), round(.1*RATE), len(x)-round(.35*RATE), 0

@lru_cache(maxsize=None)
def recording(path, pitch):
    """A prepared recording, kept on disk. Editing the preparation above refreshes the copy."""
    kind = str(path.relative_to(ROOT)).lower()
    if kind.startswith('built'):
        work,uses = prepare_built,(prepare_lift,prepare_short,prepare,strokes)
    elif 'iowa/viola/viola.arco' in kind:
        work,uses = prepare_lift,(prepare,strokes)
    elif any(s in kind for s in ('pizz','spic','stac')):
        work,uses = prepare_short,()
    elif 'trem' in kind:
        work,uses = prepare_tremolo,(prepare,)
    else:
        work,uses = prepare,()
    code = ''.join(map(inspect.getsource,(work,level,*uses)))
    key = hashlib.sha1(f'{path.relative_to(ROOT)} {pitch} {code}'.encode()).hexdigest()[:16]
    saved = ROOT/'cache'/(key+'.npz')
    if not saved.is_file():
        saved.parent.mkdir(exist_ok=True)
        x,*marks = work(path,pitch)
        part = saved.with_name(f'{key}.{os.getpid()}.npz')
        np.savez(part,x=x,marks=marks)
        part.replace(saved)
    with np.load(saved) as f:
        return (f['x'],*map(int,f['marks']))

def shelf(name):
    """Every take in a bank as (root pitch, path)."""
    if name=='viola spiccato':
        name = 'viola'
    return [(key,ROOT/'samples'/path) for key,path,_ in CATALOG[name]]

def bank(name):
    base = name.removesuffix(' loud')
    if base in BUILT:
        low,high = BUILT[base]
        return {key:ROOT/'built'/name for key in range(low,high+1,3)}
    return dict(shelf(name))

def strengths(name, v):
    """The banks for one style, best first."""
    layers = LAYERS.get(name,((62,''),(999,' loud')))
    best = next(i for i,(limit,_) in enumerate(layers) if v<limit)
    return [name+layers[i][1] for i in sorted(range(len(layers)),key=lambda i:abs(i-best))]

def lines(notes):
    """Split overlapping notes into single lines, each staying near its own register."""
    out = []
    for n in sorted(notes,key=lambda n:(n.start,-n.pitch)):
        free = [v for v in out if v[-1].end<=n.start+.018 and v[-1].start<n.start-.02]
        if free:
            min(free,key=lambda v:abs(v[-1].pitch-n.pitch)+4*min(3,n.start-v[-1].end)).append(n)
        else:
            out.append([n])
    return out

def styles(line, solo=False):
    """Pizzicato, spiccato, tremolo or a long bow for each note.

    Only a mark asks for pizzicato or tremolo. Brief detached or repeated notes without one take a short bow.
    A soloist keeps to the long bow for a single brief note.
    """
    out = []
    for i,n in enumerate(line):
        style = n.mark if n.mark in SHORT or n.mark=='tremolo' else ''
        if not n.mark and n.end-n.start<=.21:
            after = line[i+1] if i+1<len(line) else None
            repeated = i>0 and out[-1]=='spiccato' and line[i-1].pitch==n.pitch and n.start-line[i-1].start<.5
            if after is None or not joined(n,after) or after.pitch==n.pitch or repeated:
                style = 'spiccato'
        out.append(style)
    if solo:
        brief = [s=='spiccato' and not n.mark for s,n in zip(out,line)]
        for i,n in enumerate(line):
            near = [j for j in (i-1,i+1) if 0<=j<len(line) and out[j]=='spiccato' and abs(line[j].start-n.start)<.5]
            if brief[i] and not near:
                out[i] = ''
    return out

def play_short(desk, line, chosen, velocity, out, rng):
    """Plucks and short bows. Alternate takes, so that no recording sounds twice running."""
    group = (SECTIONS.get(desk) or SOLOS[desk])[0].split()[0]
    recent = []
    for i,n in enumerate(line):
        style = chosen[i]
        if style not in SHORT:
            continue
        gain,ring,damp,early = SHORT[style]
        gain += RESONANCE.get((desk,style),0)
        v = float(np.clip(velocity(n.start)*rng.uniform(.95,1.05),1,127))
        name = f'{group} {style}'
        choices = [shelf(b) for b in strengths(name,v)]
        rows = next((r for r in choices if min(abs(k-n.pitch) for k,_ in r)<=4),choices[0])
        # Two takes of the nearest recorded note, then two of its neighbour.
        near = sorted({k for k,_ in rows},key=lambda k:(abs(k-n.pitch),k))[:REACH.get(name,2)]
        near = [k for k in near if abs(k-n.pitch)<=max(REACH.get(name,3),abs(near[0]-n.pitch))]
        takes = [(k,path) for k,path in rows if k in near]
        fresh = ([take for take in takes if take[1] not in recent[-2:]]
                 or [take for take in takes if take[1] not in recent[-1:]] or takes)
        root,path = fresh[rng.integers(len(fresh))]
        recent.append(path)
        x,heard,off = recording(path,root)
        cut = max(0,heard-round(early*RATE))
        x,heard = x[cut:],heard-cut
        ratio = 2**((n.pitch-root+(rng.normal(0,2.5)-off)/100)/12)
        a = round((n.start-.005+float(np.clip(rng.normal(0,.005),-.010,.010)))*RATE-heard/ratio)
        skip = max(0,-a)
        size = min(int((len(x)-4)/ratio),round(ring*RATE)+round(heard/ratio),len(out)-a)
        # The hand leaves the string for the next note.
        if i+1<len(line):
            size = min(size,round((line[i+1].start+damp)*RATE)-a)
        if size-skip<RATE//50:
            continue
        pos = np.arange(size)*ratio
        y = np.stack([ndimage.map_coordinates(x[:,c],[pos],order=3,mode='nearest') for c in (0,1)],1)
        if cut:
            y[:480] *= np.linspace(0,1,len(y[:480]))[:,None]
        fade = min(size//2,round(damp*RATE))
        y[-fade:] *= np.cos(np.linspace(0,np.pi/2,fade))[:,None]**2
        # Within each recorded strength, softer playing is also a little darker.
        soft = np.clip((62-v)/45 if v<62 else (100-v)/60,0,1)
        if len(choices)==1:
            # One recorded strength has to cover them all.
            soft = 2.6*np.clip((112-v)/80,0,1)
        y -= .22*soft*signal.sosfilt(signal.butter(1,2200,'high',fs=RATE,output='sos'),y,axis=0)
        out[a+skip:a+size] += y[skip:]*(.035*(v/100)**1.35*10**(gain/20))

def joined(a, b):
    return b.start-a.end<=.083

def bowing(line, force):
    """How each note begins: fresh, accent, change of bow, slur, slide or gliss. A mark in the score decides.

    force is the velocity of each note after expression.
    """
    marks = []
    began = 0
    for i,n in enumerate(line):
        prev = line[i-1] if i else None
        if prev is None or not joined(prev,n):
            mark = 'accent' if n.mark=='accent' or n.mark in ('','tremolo') and force[i]>=88 and n.end-n.start<2 else 'fresh'
        elif n.mark and n.mark!='tremolo':
            mark = n.mark
        elif force[i]-force[i-1]>=14 and force[i]>=70:
            mark = 'accent'
        # Trembling bows never stop to turn. The next chord grows out of this one.
        elif n.mark=='tremolo':
            mark = 'slur'
        # A bow lasts about three seconds. Loud playing uses it up sooner.
        elif n.pitch==prev.pitch or n.end-began>(3.4 if force[i]<80 else 2.6):
            mark = 'change'
        else:
            mark = 'slur'
        if mark not in LINKED:
            began = n.start
        marks.append(mark)
    return marks

def dynamics(line, expression=None):
    """Velocity as a curve in time. Notes in one phrase lead into each other."""
    times,values = [],[]
    for i,n in enumerate(line):
        if i and not joined(line[i-1],n):
            # Start the next phrase at its own level instead of growing through the rest.
            times += [line[i-1].end+.001,max(line[i-1].end+.002,n.start-.3)]
            values += [line[i-1].velocity,n.velocity]
        size = n.end-n.start
        times += [n.start+.3*size,n.start+.7*size]
        values += [n.velocity]*2
    def at(t):
        v = np.interp(t,times,values)
        if expression:
            v = v*np.interp(t,*zip(*expression))
        return v
    return at

def extend(x, first, stop, need, fade=RATE//2):
    """Repeat the steady part with crossfades when a note outlasts its recording."""
    first = min(first,max(0,stop-RATE*2))
    out = x[first:stop]
    w = np.sin(np.linspace(0,np.pi/2,fade))[:,None]
    middle = out[len(out)//4:]
    while len(out)<need:
        out = np.concatenate([out[:-fade],out[-fade:]*w[::-1]+middle[:fade]*w,middle[fade:]])
    return out[:need]

def play_line(desk, line, frames, rng, expression=None, chair=0, take=None):
    """take is for one of several groups in a section: each starts elsewhere in one of the three nearest recordings."""
    solo = desk in SOLOS
    if solo:
        # Only short notes and tremolo come here. phrasing.py has the long bows.
        group,gain,habit = SOLOS[desk]
        quiet,loud = {},{}
    else:
        quiet,loud,_,gain,habit = SECTIONS[desk]
        group = quiet.split()[0]
        quiet,loud = bank(quiet),bank(loud)
    roots = sorted(set(quiet)&set(loud))
    velocity = dynamics(line,expression)
    out = np.zeros((frames,2))
    chosen = styles(line,solo)
    play_short(desk,line,chosen,velocity,out,rng)
    line,chosen = [n for n,s in zip(line,chosen) if s not in SHORT],[s for s in chosen if s not in SHORT]
    trembling = [bank(f'{group} tremolo'),bank(f'{group} tremolo loud')] if 'tremolo' in chosen else []
    force = [float(velocity(n.start+.3*(n.end-n.start))) for n in line]
    marks = bowing(line,force)
    starts = [n.start+habit+float(np.clip(rng.normal(0,.007),-.014,.014)) for n in line]
    for i,n in enumerate(line):
        prev = i>0 and joined(line[i-1],n)
        after = i+1<len(line) and joined(n,line[i+1])
        slur = marks[i] in LINKED
        leads = after and marks[i+1] in LINKED
        size = (line[i+1].start if after else n.end)-n.start
        tremolo = chosen[i]=='tremolo'
        strength = min(1,force[i]/100)
        slide,gliss = marks[i]=='slide',marks[i]=='gliss'
        rise = .16 if slide else .10 if slur else .09 if marks[i]=='accent' else (.20 if prev else .42)-.12*strength
        fall = .10 if leads else .17 if after else .50-.15*strength
        # Quick notes need quick hands.
        rise,fall = min(rise,.7*size+.02),min(fall,.8*size+.03)
        lead = rise*(.5 if slur else .62)
        end = (starts[i+1] if after else n.end)+fall*(.5 if after else .8)
        a = max(0,round((starts[i]-lead)*RATE))
        count = min(frames,round(end*RATE))-a
        if count<2:
            continue
        t = np.arange(count)/RATE
        # Dynamics move slowly. Shape them a thousand times a second and interpolate.
        tc = np.arange(0,count+48,48)/RATE
        v = velocity(a/RATE+tc)
        if size>1.1:
            v = v*(1+.07*np.sin(np.pi*np.clip((tc-lead)/size,0,1))**2-.03)
        v = np.interp(t,tc,np.clip(ndimage.gaussian_filter1d(v,50,mode='nearest'),1,127))
        cents = np.full(count,rng.normal(0,1.8))
        cents += 3*ndimage.gaussian_filter1d(rng.normal(size=count//2400+3),2).repeat(2400)[:count]
        if gliss:
            # Glide from the note before for the whole length of this one. Neighbours in the glissando meet at the same pitch.
            gap,way = 100*(line[i-1].pitch-n.pitch),1-(t-lead)/size
            first,last = marks[i-1]!='gliss',not leads or marks[i+1]!='gliss'
            cents += gap*np.clip(way,0 if last else None,1 if first else 2)
        elif slur:
            gap = line[i-1].pitch-n.pitch
            cents += np.sign(gap)*min(abs(gap)*(38 if slide else 16),190 if slide else 45)*np.exp(-t/(.075 if slide else .035))
        if leads and not gliss:
            gap = line[i+1].pitch-n.pitch
            cents += np.sign(gap)*min(abs(gap)*12,40)*np.exp((t-t[-1])/.035)
        share = np.sin(np.pi/2*np.clip((v-34)/55,0,1))**2
        if solo:
            # Two recordings at once would stroke at different times and sound like two players.
            share[:] = force[i]>=62
        wave = np.zeros((count,2))
        soft,strong = trembling if tremolo else (quiet,loud)
        for layer,weight in ((soft,np.sqrt(1-share)),(strong,np.sqrt(share))):
            if weight.max()<.02:
                continue
            near = sorted(layer if tremolo else roots,key=lambda r:(abs(r-n.pitch),r))
            # A second group reads a neighbouring recording, so a unison is two sections, not one doubled.
            root = near[1] if chair%2 and (not tremolo or abs(near[1]-n.pitch)<=5) else near[0]
            if take is not None:
                close = [r for r in near[:3] if abs(r-n.pitch)<=4.5] or near[:1]
                root = close[take%len(close)]
            x,onset,full,stop,off = recording(layer[root],root)
            pos = np.concatenate([[0],np.cumsum(2**((n.pitch-root+(cents[:-1]-off)/100)/12))])
            if slur:
                first = full+round(rng.uniform(.25,.9)*RATE)
            elif layer is strong and marks[i]=='accent':
                first = onset
            elif tremolo:
                first = full+round(rng.uniform(.05,.9)*RATE)
            else:
                first = full+round((.10 if take is None else rng.uniform(.05,.8))*RATE)
            body = extend(x,first,stop,int(pos[-1])+4,RATE//16 if solo else RATE//2)
            wave += weight[:,None]*np.stack([ndimage.map_coordinates(body[:,c],[pos],order=3,mode='nearest')
                                             for c in (0,1)],1)
        env = np.sin(np.pi/2*np.clip(t/rise,0,1))**(1 if slur else 1.6)
        env *= np.sin(np.pi/2*np.clip((t[-1]-t)/fall,0,1))**(1 if leads else 1.6)
        if marks[i]=='accent':
            env *= 1+.22*np.exp(-np.maximum(0,t-lead)/.16)
        out[a:a+count] += wave*(env*.035*(v/100)**1.35)[:,None]
    # These recordings are close. Ease the top as distance in a hall would.
    out -= .28*signal.sosfilt(signal.butter(1,2600,'high',fs=RATE,output='sos'),out,axis=0)
    return out*10**(gain/20)
