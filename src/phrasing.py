"""Phrase-level sampler for wind solos and bowed melodies."""
from functools import lru_cache
import json
import numpy as np
from scipy import fft, ndimage, signal
import soundfile as sf
from .score import ROOT, DESKS

SCALES = json.loads((ROOT/'winds.json').read_text())
WINDS = {'Flute','Oboe','Clarinet','Bassoon','Horn','Piccolo','Trumpet','Trombone','Tuba'}
SOLOS = {'Solo violin','Violin I','Violin II','Viola','Cello'}
# Attack lead, attack length, release, cutoff at mezzoforte.
PROFILES = {
    'Clarinet': (.041,.081,.120,7800), 'Flute': (.061,.089,.123,8300),
    'Oboe': (.039,.066,.099,5300), 'Bassoon': (.053,.087,.134,6500),
    'Horn': (.094,.165,.185,5400), 'Piccolo': (.038,.067,.105,10200),
    'Trumpet': (.046,.078,.115,7200), 'Trombone': (.062,.101,.148,6100),
    'Tuba': (.085,.134,.185,5400), 'Violin I': (.066,.103,.155,7050), 'Solo violin': (.066,.103,.155,7050),
    'Violin II': (.075,.127,.175,7700), 'Viola': (.084,.15,.19,3600),
    'Cello': (.095,.163,.212,3400)
}

# Soloists recorded with their vibrato, as (used below this strength, bank in samples.json).
SINGING = {'Oboe': ((70,'oboe vibrato v1'),(999,'oboe vibrato v3'))}

# Frequency, gain in dB and width in octaves
EDGE = {'Oboe': (1950,7,.32)}

def singing(desk, pitch, strength):
    bank = next(b for limit,b in SINGING[desk] if strength<limit)
    root,path,_ = min(bank_rows(bank),key=lambda row:abs(row[0]-pitch))
    return root,ROOT/'samples'/path

@lru_cache
def bank_rows(name):
    return json.loads((ROOT/'samples.json').read_text())['instruments'][name]

def partials(x, sr, root, count=16):
    """Frequency and level in dB of each harmonic in the held part of a note, beside its total."""
    x = x[len(x)//8:len(x)*3//4]
    size = 1<<18
    power = np.abs(np.fft.rfft(x*np.hanning(len(x)),size))
    f = 440*2**((root-69)/12)*np.arange(1,count+1)
    f = f[f<.42*sr]
    level = np.array([power[int(v*.985*size/sr):int(v*1.015*size/sr)+1].max() for v in f])
    return f, 20*np.log10(level/np.sqrt(np.sum(level**2))+1e-6)

@lru_cache
def body(desk):
    """The tone all recordings of an instrument share, as level over frequency."""
    points = []
    for _,bank in SINGING[desk]:
        for root,path,_ in bank_rows(bank):
            points += zip(*partials(*close(ROOT/'samples'/path),root))
    f,level = np.array(points).T
    grid = np.arange(np.log2(200),np.log2(16000),1/12)
    near = np.exp(-.5*((grid[:,None]-np.log2(f))/.2)**2)
    level = near@level/near.sum(1)
    # The studio microphone was softer than a hall on the reedy edge. Measured beside the Musopen Morning Mood.
    at,gain,width = EDGE[desk]
    return grid, level+gain*np.exp(-.5*((grid-np.log2(at))/width)**2)

@lru_cache(maxsize=32)
def close(path):
    # Two spaced microphones. Their sum would cancel some harmonics, so listen to one.
    x,sr = sf.read(path,always_2d=True,dtype='float32')
    return x[:,0],sr

@lru_cache(maxsize=96)
def even(desk, path, root, pitch, share=.7):
    """A recording moved towards the shared tone at the pitch it will play, so neighbouring notes belong together."""
    x,sr = close(path)
    f,level = partials(x,sr,root)
    ratio = 2**((pitch-root)/12)
    wanted = np.interp(np.log2(f*ratio),*body(desk))
    wanted -= 10*np.log10(np.sum(10**(wanted/10)))
    gain = np.clip(share*(wanted-level),-9,9)
    size = fft.next_fast_len(len(x)+sr//4)
    curve = np.interp(np.fft.rfftfreq(size,1/sr),f,gain)
    return np.fft.irfft(np.fft.rfft(x,size)*10**(curve/20),size)[:len(x)].astype('f'),sr

def scale_for(desk, pitch, strength):
    # Keep one dynamic across a slur. Avoid the most
    # unstable pianissimo takes around the clarinet register break.
    medium = 88 if desk=='Flute' else 53
    dynamic = 'pp' if strength<medium else 'mf' if strength<100 else 'ff'
    if desk=='Clarinet' and 67<=pitch<=71 and dynamic=='pp':
        dynamic='mf'
    candidates = []
    for name,group in SCALES.items():
        if group['desk']!=desk:
            continue
        for start,end,root in group['notes']:
            if abs(pitch-root)>1.65:
                continue
            cost = abs(pitch-root) + (0 if group['dynamic']==dynamic else
                    1.1 if group['dynamic']=='mf' else 1.6 if group['dynamic']=='pp' else 3.2)
            candidates.append((cost,root,name,start,end))
    if candidates:
        cost,root,name,a,b=min(candidates)
        if cost<2.8:
            return root,ROOT/'samples/Scales'/name,a,b
    return None

@lru_cache(maxsize=96)
def recording(path,a,b,desk):
    with sf.SoundFile(path) as f:
        sr=f.samplerate
        f.seek(round(a*sr/100))
        x=f.read(round((b-a)*sr/100) if b else -1,always_2d=True,dtype='float32').mean(axis=1)
    return trimmed(x,sr,desk,f'{path} at {a}')

@lru_cache(maxsize=96)
def sung(desk,path,root,pitch):
    return trimmed(*even(desk,path,root,pitch),desk,path)

def trimmed(x,sr,desk,label):
    x=signal.sosfilt(signal.butter(2, max(32, min(125, .32*440*2**((lowest_pitch(desk)-69)/12))),
                                  'high',fs=sr,output='sos'),x)
    step=sr//200
    rms=np.sqrt(np.mean(x[:len(x)//step*step].reshape(-1,step)**2,axis=1))
    ref=np.percentile(rms,80)
    # Anchor each transient to its speaking point and retain a little air ahead of it.
    voiced=np.flatnonzero(ndimage.gaussian_filter1d(rms,2)>ref*.46)
    if not len(voiced):
        raise ValueError(f'No sustained sound in {label}')
    lo=max(0,voiced[0]-8)
    hi=voiced[-1]+1
    x=x[lo*step:hi*step]/ref
    return x,sr

def lowest_pitch(desk):
    return {'Clarinet':50,'Oboe':58,'Flute':59,'Piccolo':74,'Bassoon':34,'Horn':34,
            'Solo violin':55,'Violin I':55,'Violin II':55,'Viola':48,'Cello':36}.get(desk,30)

def slur(a,b):
    if a.pitch==b.pitch or abs(a.pitch-b.pitch)>12:
        return False
    return -.018<=b.start-a.end<=.083 and b.start-a.start>.075

def phrases(notes):
    group=[]
    for n in notes:
        if group and (not slur(group[-1],n) or n.start-group[0].start>6.5):
            yield group
            group=[]
        group.append(n)
    if group:
        yield group

def align(left,right,max_lag):
    """Match waveform phase over a short join without quantizing the onset."""
    scores=signal.correlate(right[:len(left)+max_lag],left,mode='valid')
    return int(np.argmax(scores))

def extend(x,size,period,rate):
    if len(x)>=size:
        return x
    # Keep the naturally evolving centre of the recording. Find a correlated
    # join on each iteration to avoid beating or a hole in the held tone.
    out=np.empty(size)
    end=int(.84*len(x))
    out[:end]=x[:end]
    width=min(int(.075*rate),end//6)
    while end<size:
        tail=out[end-width:end]
        restart=len(x)//5
        restart+=align(tail,x[restart:],period*2)
        segment=x[restart:int(len(x)*.84)]
        blend=np.sin(np.linspace(0,np.pi/2,width))**2
        tail+=(segment[:width]-tail)*blend
        count=min(len(segment)-width,size-end)
        if count<=0:
            raise ValueError('Too little sustained audio for a clean loop')
        out[end:end+count]=segment[width:width+count]
        end+=count
    return out

def play_line(desk,notes,frames,rate,rng,source):
    mono=np.zeros(frames,dtype='f')
    lead,attack,release,cutoff=PROFILES[desk]
    bowed=desk in SOLOS
    for line in phrases(notes):
        strength=np.median([n.velocity for n in line])
        # Each phrase has one continuous arc. Preserve written accents inside it.
        shape=rng.uniform(.16,.27)
        origin=line[0].start
        span=max(.07,line[-1].end-origin)
        for i,n in enumerate(line):
            prev=i>0
            linked=i+1<len(line)
            if desk in SINGING:
                root,path=singing(desk,n.pitch,strength)
                x,sr=sung(desk,path,root,round(n.pitch))
            else:
                rec=scale_for(desk,n.pitch,strength)
                if not rec:
                    key,path=source(desk,n.pitch,strength,None)
                    rec=(key,path,0,0)
                root,path,a,b=rec
                x,sr=recording(path,a,b,desk)
            duration=n.end-n.start
            freq=440*2**((n.pitch-69)/12)
            period=round(rate/freq)
            # Fingering changes happen inside a breath. Join short slurs on
            # stable sound, without replaying the recorded tongue or bow onset.
            join=.036 if bowed else (.017 if freq>220 else .025)
            start=max(0,round((n.start-(join/2 if prev else lead))*rate))
            end=round((line[i+1].start+join/2 if linked else n.end+release)*rate)
            count=end-start
            t=np.arange(count+period*2)/rate
            onset=start/rate-n.start
            detune=rng.normal(0,1.35)
            bend=np.zeros(len(t))
            if prev:
                bend+=np.clip(line[i-1].pitch-n.pitch,-3,3)*(7 if bowed else 3)*np.exp(-t/.023)
            if not linked:
                bend-=np.clip((t+onset-duration+.045)/release,0,1)*5
            ratio=2**((n.pitch-root+(detune+bend)/100)/12)
            pos=np.cumsum(ratio)*(sr/rate)
            # Select different parts of the sustain on repeated slurs.
            if prev:
                pos+=rng.uniform(.16,.42)*min(len(x),sr*1.38)
            elif duration<.32:
                pos+=.021*sr
            # Avoid the dying end of a scale note when extending the sustain.
            if pos[-1] > .82*len(x):
                x=x[:int(.81*len(x))]
            x=extend(x,int(pos[-1])+4,max(2,round(sr/(440*2**((root-69)/12)))),sr)
            y=ndimage.map_coordinates(x,[pos],order=3,mode='nearest')
            # Calibrate each selected portion, retaining its local vibrato.
            core=y[int(.35*count):int(.8*count)]
            y/=np.clip(np.sqrt(np.mean(core*core)),.55,1.65)**.78
            bright=np.clip(n.velocity/80,.42,1.28)
            corner=min(16400,cutoff*(.54+.46*bright),19500/max(1,np.max(ratio)))
            y=signal.sosfilt(signal.butter(2,corner,fs=rate,output='sos'),y)
            if prev:
                overlap=last_end-start
                shift=align(mono[start:start+overlap],y,period*2)
                y=y[shift:shift+count]
            else:
                y=y[:count]
            t=t[:count]
            # Smooth each dynamic change across the handover.
            frac=np.clip((t+start/rate-origin)/span,0,1)
            arc=1-shape+shape*np.sin(np.pi*frac**.9)
            amp=(n.velocity/100)**1.31
            if n.swell:
                # A held breath grows or fades towards its last dynamic.
                amp=amp*(1+((n.swell/n.velocity)**1.31-1)*np.clip((t+onset)/duration,0,1)**1.3)
            if prev:
                amp=amp+(.44*((line[i-1].velocity/100)**1.31-amp))*np.exp(-t/.045)
            trim={'Solo violin':-2.5, 'Violin I':-2.5, 'Violin II':-2.2, 'Horn':2., 'Clarinet':1.7, 'Flute':1.5, 'Cello':-1.45, 'Viola':-1.,'Oboe':-.8}.get(desk,0)
            y*=arc*amp*.031*10**((DESKS[desk][2]+trim)/20)
            # Let the air ease before an interval and recover on the next
            # pitch. Small steps keep the breath moving through the change.
            if linked and not bowed:
                fall=.26 if abs(line[i+1].pitch-n.pitch)>2 else .105
                y*=1-fall*np.exp(-((t-t[-1])/.039)**2)
            if not linked and not bowed:
                y*=1-.24*np.clip((t+onset-duration+.11)/.17,0,1)**1.4
            if prev:
                # A light rearticulation on accented changes, and less
                # separation within the same fingering pattern.
                width=.025 if not bowed else .045
                accent=.29 if abs(line[i-1].pitch-n.pitch)>3 or i%3==2 else .105
                y*=1-accent*np.exp(-((t-.55*join)/width)**2)
                w=np.sin(np.linspace(0,np.pi/2,overlap))**2
                mono[start:start+overlap]*=1-w
                y[:overlap]*=w
            else:
                y*=np.sin(np.minimum(1,t/min(attack,.54*count/rate))*np.pi/2)**2
            if not linked and duration>.72:
                # A long closing bow or sustained breath comes to rest gradually.
                taper=min(.76,duration*.37)
                end_frac=np.clip((t+onset-duration+taper)/taper,0,1)
                y*=1-.56*np.sin(end_frac*np.pi/2)**2
            if not linked:
                y*=np.sin(np.minimum(1,(count/rate-t)/min(release+.022,.58*count/rate))*np.pi/2)**2
            mono[start:end]+=y[:frames-start]
            last_end=end
    return mono
