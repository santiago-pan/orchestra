"""Beethoven's Fifth as a concert: a full-size orchestra on stage in a large hall, tuning up, with an audience.

Run with python -m scores.concert. The music is scores/fifth.py. The seats and the hall are src/hall.py.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import lru_cache
import json
import os
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf

from player import pack
from render import ffmpeg, master
from scores import fifth
from src import hall, places
from src.audio import RATE
from src.halls import HOUSES
from src.score import ROOT, Note

# The evening in seconds: the hall murmurs, the oboe gives the A, the conductor walks on, and the music starts.
OBOE, STRINGS, OTHERS, WALK, MUSIC = 3.4, 6.2, 9.0, 13.6, 34.0
END = MUSIC+float(fifth.seconds(fifth.END))
# The last chord rings before anyone claps.
APPLAUSE = END+1.5
DURATION = APPLAUSE+29
# Trims in dB for this hall and these numbers of players. See fifth.BALANCE for the smaller version.
MORE = {'Violins':2,'Violins II':2.5,'Violas':2.5,'Cellos':4.5,'Double bass':5,'Horn':-1,'Trombone':-1.5,'Piccolo':-1.5}
BALANCE = {desk:db-6+MORE.get(desk,0) for desk,db in fifth.BALANCE.items()}
# Loudness of the audience beside the orchestra
LEVEL = .26
AIR = .0018
# Open strings from the lowest
OPEN = {'Violins':(55,62,69,76),'Violins II':(55,62,69,76),'Violas':(48,55,62,69),'Cellos':(36,43,50,57),'Double bass':(28,33,38,43)}
WINDS = {'Flute':(69,81),'Piccolo':(81,),'Clarinet':(69,57),'Bassoon':(57,45),'Horn':(57,),'Trumpet':(69,),'Trombone':(57,45)}

def tuning():
    """The orchestra tunes to the oboe. {(desk, voice): notes}, a little out at first and then together."""
    rng = np.random.default_rng(440)
    out = {('Oboe',0):[Note(OBOE,OBOE+4.6,69,44),Note(OBOE+4.9,OBOE+8.1,69,42)]}
    for desk,strings in OPEN.items():
        for voice in hall.voices(desk):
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
        for voice in hall.voices(desk):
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

# When the audience is heard, for the player's lane and lights: (start, end, how strongly)
CROWD = [(0,WALK+1,26),(WALK,MUSIC-3.5,86),(APPLAUSE,DURATION-.5,112)]

def audience(frames):
    """Real audiences in the Concertgebouw, placed around the performance. Nothing is heard over the music itself."""
    out = np.zeros((frames,2))
    def add(x, at, points):
        """points shape it as (seconds from its start, dB)."""
        a = round(at*RATE)
        x = x[:frames-a]
        t = np.arange(len(x))/RATE
        out[a:a+len(x)] += x*10**(np.interp(t,*zip(*points))/20)[:,None]
    murmur = chain([take('opening',142.5,151.5),take('closing',87.5,97.5)])
    add(murmur,0,[(0,-60),(.8,0),(4,0),(8,-3),(13,-2),(15.5,-20),(17,-60)])
    # The conductor walks on: the start of one welcome joined to its end.
    welcome = chain([take('opening',3.5,14),take('opening',24.5,36)])
    size = len(welcome)/RATE
    add(welcome,WALK,[(0,-60),(.5,-5),(size-6,-7),(size-2.6,-15),(size-.1,-60)])
    add(take('closing',1,31),APPLAUSE,[(0,-60),(.25,0),(21,0),(27.4,-60)])
    # A full hall is never silent. This is the sound of its air, far below the quietest note.
    air = signal.sosfilt(signal.butter(1,[90,700],'band',fs=RATE,output='sos'),np.random.default_rng(3).normal(size=(frames,2)),axis=0)
    ends = np.clip(np.minimum(np.arange(frames),np.arange(frames)[::-1])/RATE,0,1)[:,None]
    out += air/air.std()*ends*AIR
    return (LEVEL*out).astype('f')

def job(task):
    os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
    *task,store = task
    desk,voice = task[:2]
    chairs = [(s.x,s.y) for s in hall.seating() if (s.desk,s.voice)==(desk,voice)]
    # BALANCE was made in the usual hall. In another, make up for the new chair and do what is asked there.
    db = 0. if hall.HOUSE==hall.USUAL else float(hall.trim(desk,hall.position(desk,voice))-hall.TRIM[desk])
    return hall.render_voice(*task,keep=lambda mono,side:store.keep(desk,voice,mono,side,chairs,db))*np.float32(10**(db/20))

def curves(shapes):
    """The section dynamics moved to their place in the evening, with a plain level for the tuning."""
    return {d:[(0,1.),(WALK,1.),(WALK+.1,p[0][1])]+[(t+MUSIC,v) for t,v in p] for d,p in shapes.items()}

def make(out, compare=None, takes=('Further back','Closer'), house=hall.USUAL):
    hall.enter(house)
    score,shapes = fifth.score()
    shapes = curves(shapes)
    early = tuning()
    frames = round(DURATION*RATE)
    parts, tasks, where = {}, [], []
    store = places.Dry(out/'dry')
    for desk,notes in score.items():
        notes = [replace(n,start=n.start+MUSIC,end=n.end+MUSIC) for n in notes]
        # Player -1 is the whole section.
        shared = desk in hall.GROUPS
        parts[desk] = [(n,-1 if shared else n.player) for n in notes]
        for voice in hall.voices(desk):
            extra = early.get((desk,voice),[])
            parts[desk] += [(n,voice) for n in extra]
            mine = [n for n in notes if shared or n.player==voice]
            tasks.append((desk,voice,sorted(extra+mine,key=lambda n:n.start),frames,shapes.get(desk),store))
            where.append(desk)
        parts[desk].sort(key=lambda p:(p[0].start,p[0].pitch))
    # Long jobs first, so that no single one is left at the end.
    order = sorted(range(len(tasks)),key=lambda i:-len(tasks[i][2]))
    (out/'stems').mkdir(parents=True)
    text = fifth.credits().replace('Tempo, balance and performance by Claude.',
        'Tempo, balance, seating, hall and performance by Claude. The orchestra tunes before the music; that is not part of the score.')
    crowd = (ROOT/'CREDITS.md').read_text()
    crowd = crowd[crowd.index('Audience •'):crowd.index('University of Iowa Electronic')]
    if house!=hall.USUAL:
        music,rest = text.split('\n\n',1)
        text = '\n\n'.join([music,hall.HOUSES[house].credit,rest])
    (out/'Credits.txt').write_text(crowd+'\n'+text)
    (out/'Credits-Orchestra.txt').write_text(text)
    fifth.midi(score,fifth.score()[1]).save(out/'Orchestra.mid')
    stems = {}
    with ProcessPoolExecutor(7,initializer=hall.quiet_threads,initargs=(house,)) as pool:
        for i,x in zip(order,pool.map(job,[tasks[i] for i in order])):
            stems[where[i]] = stems[where[i]]+x if where[i] in stems else x
    info = dict(title=fifth.TITLE,subtitle='Ludwig van Beethoven  /  In concert',sharps=True,duration=frames/RATE,parts={},
        presets={'Concert':[*score,'Audience'],'Orchestra only':list(score)},
        chapters=[[0,'Tuning'],[WALK,'Conductor enters']]+[[round(t+MUSIC-(.4 if not t else 0),2),n] for t,n in fifth.chapters()]+[[round(APPLAUSE,2),'Applause']])
    mix = 0
    for desk in score:
        x = stems[desk]*10**(BALANCE[desk]/20)
        if not np.isfinite(x).all() or not 0<abs(x).max()<1:
            raise ValueError(f'Check the level of {desk}: {abs(x).max()}')
        sf.write(out/'stems'/(desk+'.flac'),x,RATE,subtype='PCM_24')
        info['parts'][desk] = dict(start=max(0,min(n.start for n,_ in parts[desk])-.25),end=min(DURATION,END+3.4),
            notes=[[round(n.start,3),round(n.end,3),round(n.pitch),n.velocity,who] for n,who in parts[desk]])
        mix = mix+x
    crowd = audience(frames)
    sf.write(out/'stems/Audience.flac',crowd,RATE,subtype='PCM_24')
    info['parts']['Audience'] = dict(start=0,end=DURATION,crowd=True,notes=[[a,b,60,v,-1] for a,b,v in CROWD])
    info['stage'] = dict(seats=[[s.desk,s.voice,s.x,s.y] for s in hall.seating()],
        beats=[[round(t+MUSIC,3),strong] for t,strong in fifth.beats()],enters=[WALK+.8,WALK+7],
        **({} if house==hall.USUAL else dict(house=house)))
    # Loudness follows the music. The version without the audience starts just before it.
    span = slice(round((MUSIC-.5)*RATE),round((END+3.6)*RATE))
    fade = np.cos(np.linspace(0,np.pi/2,RATE))[:,None]**2
    music = mix[span].copy()
    music[-RATE:] *= fade
    gain = master(out/'Orchestra.wav',music,fifth.TITLE,text)
    whole = (mix+crowd)*gain
    sf.write(out/'Concert.wav',whole,RATE,subtype='PCM_24')
    ffmpeg('-i',out/'Concert.wav','-metadata','title='+fifth.TITLE+' · In concert','-metadata','comment='+(out/'Credits.txt').read_text(),
           '-c:a','aac','-b:a','288k',out/'Concert.m4a')
    if abs(whole).max()>.85:
        raise ValueError(f'The concert mix is too loud: {abs(whole).max()}')
    info['mixes'] = {'Concert':gain,'Orchestra only':gain}
    places.publish(out,store,mix*gain,gain,{d:10**(db/20) for d,db in BALANCE.items()},fifth.TITLE+' · In concert',(out/'Credits.txt').read_text(),crowd=crowd)
    if compare:
        info['takes'] = list(takes)
    (out/'performance.json').write_text(json.dumps(info))
    pack(out,compare)
    hall.enter()

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--out',type=Path,default=ROOT/'previews/Fifth-Concert')
    parser.add_argument('--house',choices=HOUSES,default=hall.USUAL,help='The hall to play in')
    parser.add_argument('--compare',type=Path,help='An earlier concert to switch to in the player')
    parser.add_argument('--takes',nargs=2,metavar=('A','B'),default=['Further back','Closer'],help='What to call the earlier concert and this one')
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Choose an unused --out folder to preserve previous renders.')
    make(args.out,args.compare,args.takes,args.house)
