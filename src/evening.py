"""What surrounds the music in a concert: the orchestra tunes, the conductor walks on to applause, and at the end the hall claps.

The first piece of each hall opens the evening this way. scores/repertoire.py says which pieces open one, and which end one.
"""
from functools import lru_cache
import numpy as np
from scipy import signal
import soundfile as sf

from .audio import RATE
from .score import ROOT, Note

# The opening in seconds: the hall murmurs, one player gives the A, the conductor walks on, and the music starts.
GIVES, STRINGS, OTHERS, WALK, MUSIC = 3.4, 6.2, 9.0, 13.6, 34.0
# How long the tuning is heard, with its echo
TUNED = 18.0
# The conductor leaves the side of the stage, and stands on the podium.
ENTERS = WALK+.8,WALK+7
# The last chord rings before anyone claps, and then they do for a while.
RINGS, CLAPS = 1.5, 29.0
# Loudness in the finished recording, where every orchestra plays at the same level: of the audience, and of the tuning as hall.heard has it.
LEVEL, TUNING = .1364, 9.4
AIR = .0018
# Open strings from the lowest
OPEN = {'Violins':(55,62,69,76),'Violins II':(55,62,69,76),'Violas':(48,55,62,69),'Cellos':(36,43,50,57),'Double bass':(28,33,38,43)}
WINDS = {'Flute':(69,81),'Piccolo':(81,),'Clarinet':(69,57),'Bassoon':(57,45),'Horn':(57,),'Trumpet':(69,),'Trombone':(57,45)}

def tuning(voices):
    """The orchestra tunes to the oboe, or to the solo violin. {(desk, voice): notes}, a little out at first and then together.

    voices is {desk: the players or groups it has}.
    """
    rng = np.random.default_rng(440)
    first = next((desk for desk in ('Oboe','Solo violin') if desk in voices),None)
    if not first:
        raise ValueError('Nobody can give the A')
    out = {(first,0):[Note(GIVES,GIVES+4.6,69,44),Note(GIVES+4.9,GIVES+8.1,69,42)]}
    for desk,strings in OPEN.items():
        for voice in voices.get(desk,[]):
            notes, t = [], STRINGS+rng.uniform(0,.9)
            # First the A, then pairs of neighbouring strings.
            a = 1 if desk=='Double bass' else 3 if desk in ('Violas','Cellos') else 2
            for k,pair in enumerate([(a,)]+[(i,i+1) for i in rng.permutation(3)]):
                size = rng.uniform(1.5,2.3)
                size = min(size,WALK-.2-t)
                if size<.6:
                    break
                out_of_tune = rng.normal(0,.16 if k==0 else .06)
                notes += [Note(t,t+size,strings[i]+out_of_tune*(1 if n else .4),round(rng.uniform(26,38)),'fresh')
                          for n,i in enumerate(pair)]
                t += size+rng.uniform(.05,.3)
            out[desk,voice] = notes
    for desk,pitches in WINDS.items():
        for voice in voices.get(desk,[]):
            notes, t = [], OTHERS+rng.uniform(0,1.3)
            for k in range(2):
                size = min(rng.uniform(1.2,2.0),WALK-.1-t)
                if size<.5:
                    break
                notes.append(Note(t,t+size,pitches[(voice+k)%len(pitches)]+rng.normal(0,.10 if k==0 else .03),round(rng.uniform(27,37)),player=voice))
                t += size+rng.uniform(.25,.7)
            out[desk,voice] = notes
    return out

@lru_cache
def take(name, a, b):
    path = ROOT/'samples/Audience'/(name+'.ogg')
    if not path.is_file():
        raise SystemExit(f'Missing {path}. Run fetch.py first.')
    with sf.SoundFile(path) as f:
        f.seek(round(a*f.samplerate))
        x = f.read(round((b-a)*f.samplerate),always_2d=True)
        x = signal.resample_poly(x,RATE,f.samplerate,axis=0)
    return signal.sosfilt(signal.butter(2,70,'high',fs=RATE,output='sos'),x,axis=0)

def chain(pieces, fade=1.4):
    """Join recordings with equal-power crossfades."""
    n = round(fade*RATE)
    w = np.sin(np.linspace(0,np.pi/2,n))[:,None]
    out = pieces[0]
    for x in pieces[1:]:
        out = np.concatenate([out[:-n],out[-n:]*w[::-1]+x[:n]*w,x[n:]])
    return out

def crowd(seconds, opening, applause):
    """When the audience is heard, for the player's lane and lights: (start, end, how strongly)."""
    return ([(0,WALK+1,26),(WALK,MUSIC-3.5,86)] if opening else [])+([(applause,seconds-.5,112)] if applause else [])

def audience(frames, opening, applause):
    """Real audiences in the Concertgebouw, placed around the performance. Nothing is heard over the music itself.

    applause is the second when it starts at the end, or None."""
    out = np.zeros((frames,2))
    def add(x, at, points):
        """points shape it as (seconds from its start, dB)."""
        a = round(at*RATE)
        x = x[:frames-a]
        t = np.arange(len(x))/RATE
        out[a:a+len(x)] += x*10**(np.interp(t,*zip(*points))/20)[:,None]
    if opening:
        murmur = chain([take('opening',142.5,151.5),take('closing',87.5,97.5)])
        add(murmur,0,[(0,-60),(.8,0),(4,0),(8,-3),(13,-2),(15.5,-20),(17,-60)])
        # The conductor walks on: the start of one welcome joined to its end.
        welcome = chain([take('opening',3.5,14),take('opening',24.5,36)])
        size = len(welcome)/RATE
        add(welcome,WALK,[(0,-60),(.5,-5),(size-6,-7),(size-2.6,-15),(size-.1,-60)])
    if applause:
        add(take('closing',1,31),applause,[(0,-60),(.25,0),(21,0),(27.4,-60)])
    # A full hall is never silent. This is the sound of its air, far below the quietest note.
    air = signal.sosfilt(signal.butter(1,[90,700],'band',fs=RATE,output='sos'),np.random.default_rng(3).normal(size=(frames,2)),axis=0)
    ends = np.clip(np.minimum(np.arange(frames),np.arange(frames)[::-1])/RATE,0,1)[:,None]
    out += air/air.std()*ends*AIR
    return (LEVEL*out).astype('f')

def credits(text, opening):
    """The credits of a recording with the audience in it. Whoever hears it must be told its licence."""
    ours = (ROOT/'CREDITS.md').read_text()
    ours = ours[ours.index('Audience •'):ours.index('University of Iowa Electronic')]
    # CC BY-SA 3.0 lets a work made from it carry a later version of the same licence. Music under 4.0 can carry no other.
    later = 'recordings are shared under the same licence, CC BY-SA 4.0' in text
    share = 'They are shared under CC BY-SA '+('4.0: https://creativecommons.org/licenses/by-sa/4.0/\nThe licence of the audience allows this later version.'
        if later else '3.0: https://creativecommons.org/licenses/by-sa/3.0/')
    if opening:
        text = text.replace('performance by Claude.','performance by Claude. The orchestra tunes before the music; that is not part of the score.')
    return f'The concert hall recordings of this song, from every seat, include the audience credited below.\n{share}\n\n{ours}\n{text}'
