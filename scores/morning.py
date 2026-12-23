"""Grieg, Morning Mood. Concert-pitch reduction of bars 1–24 for reference listening."""
import argparse
from collections import defaultdict
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile

import mido
import numpy as np
from scipy import signal
import soundfile as sf

from player import pack
from render import master
from src import hall as stage, places
from src.audio import RATE, hall, render_part, render_section
from src.score import DESKS, ROOT, Note

SCORE = 'https://s9.imslp.org/files/imglnks/usimg/7/74/IMSLP02014-Grieg_-_Peer_Gynt_Suite_No.1-1%2C_Op.46-1_%28Full_Score%29.pdf'
COMMONS = 'https://commons.wikimedia.org/wiki/File:Grieg_-_Peer_Gynt_Suite_No._1,_Op._46_-_I._Morning_Mood_(Musopen_Symphony).flac'
URL = 'https://upload.wikimedia.org/wikipedia/commons/c/c2/Grieg_-_Peer_Gynt_Suite_No._1%2C_Op._46_-_I._Morning_Mood_%28Musopen_Symphony%29.flac'
DIGEST = 'b667041ee4766e81b77e062e8fb1861c8aae418b4747fb0e3fec1dc0c80e3292'
DURATION = 60
WINDS = ['Flute','Oboe','Clarinet','Bassoon']
STRINGS = ['Violins','Violas','Cellos','Double bass']
PARTS = WINDS + ['Horn','Timpani'] + STRINGS
# Approximate eighth-note positions heard in the recording. Keep its slight
# accelerations and breaths without stretching the reference audio.
CLOCK = np.array([
     .15,  .67, 1.06, 1.47, 1.82, 2.08,
    2.44, 2.96, 3.30, 3.68, 4.05, 4.41,
    4.82, 5.19, 5.58, 5.99, 6.40, 6.80,
    7.24, 7.69, 8.09, 8.52, 8.93, 9.35,
    9.91,10.38,10.79,11.15,11.54,11.91,
   12.30,12.76,13.13,13.53,13.92,14.31,
   14.76,15.13,15.54,15.93,16.33,16.72,
   17.27,17.74,18.16,18.57,18.98,19.37,
   19.77,20.18,20.57,20.95,21.32,21.70,
   22.09,22.58,22.95,23.33,23.73,24.13,
   24.62,25.00,25.40,25.79,26.24,26.65,
   27.08,27.50,27.91,28.36,28.79,29.24,
   29.79,30.23,30.59,31.00,31.39,31.79,
   32.17,32.66,33.05,33.46,33.83,34.21,
   34.68,35.10,35.51,35.90,36.29,36.73,
   37.09,37.57,38.01,38.44,38.86,39.27,
   39.71,40.13,40.52,40.92,41.30,41.69,
   42.16,42.59,42.99,43.42,43.82,44.22,
   44.65,45.10,45.50,45.93,46.36,46.76,
   47.18,47.73,48.20,48.62,49.12,49.61,
   50.20,50.75,51.15,51.52,51.95,52.36,
   52.76,53.27,53.64,54.00,54.39,54.76,
   55.16,55.58,55.97,56.40,56.80,57.22,
   57.65,58.10,58.50,58.92,59.35,59.75,60.18
])

def score():
    lines = {name:defaultdict(list) for name in PARTS}
    def add(name, bar, beat, length, pitch, velocity, voice=0):
        at = (bar-1)*6 + beat
        start,end = np.interp([at,at+length],np.arange(len(CLOCK)),CLOCK)
        lines[name][voice].append(Note(float(start),min(float(end),DURATION),pitch,velocity))

    def melody(name,bar,pitches,strength,offset=0,steps=None,voice=0):
        steps = steps or [1]*len(pitches)
        for pitch,v,length in zip(pitches,strength,steps,strict=True):
            add(name,bar,offset,length,pitch,v,voice)
            offset += length

    # Two four-bar statements, each answered by a single oboe over divided strings.
    # Each answer turns to a new key, and its last bar falls onto the new keynote.
    def theme(name,bar,tonic,level,home=None,minor=False):
        home = home or tonic
        a,b,c,d = tonic+7,tonic+4,tonic+2,tonic
        top = tonic+(8 if tonic%12==8 else 9)
        def phrase(i,notes,accents,steps=None):
            melody(name,bar+i,notes,[level+v for v in accents],steps=steps)
        phrase(0,[a,b,c,d,c,b],[3,0,-1,-4,-1,2])
        phrase(1,[a,tonic+5,b,c,d,c,b,c,b],[4,-4,0,-3,-5,-2,0,-1,1],
               [.82,.18,1,1,1,.5,.5,.5,.32])
        add(name,bar+2,-.18,.18,tonic+5,level-3)
        phrase(2,[a,b,a,top,tonic+5 if home-tonic==3 else b,top],[4,0,4,8,2,6])
        phrase(3,[home+7,home+(3 if minor else 4),home+2,home],[4,0,-5,-9],[1,1,1,1.8])

    def chord(name,bar,beat,length,notes,v,voice=1):
        for i,p in enumerate(notes):
            add(name,bar,beat,length,p,v-i,voice+i)

    def strings(bar,beat,length,root,v):
        third = root+4
        fifth = 9 if bar==20 else 7
        chord('Violins',bar,beat,length,[third+24,root+24,root+12+fifth,third+12],v)
        chord('Violas',bar,beat,length,[root+12],v+2)
        chord('Cellos',bar,beat,length,[root+fifth,root],v+1)

    for bar,shift in [(1,0),(9,4)]:
        theme('Flute',bar,76+shift,65-shift)
        theme('Oboe',bar+4,64+shift,72-shift,home=71 if shift else 68)
        for i,beat,n,v in [(0,0,6,30),(1,0,6,28),(2,0,3,33),(2,3,3,37),(3,0,4.85,29)]:
            high,low = (61,49) if beat else (59,52)
            if beat and shift:
                high,low=60,47
            chord('Bassoon',bar+i,beat,n,[high+shift,low+shift],v)
            upper = 71 if shift and i>=2 else 68+shift
            chord('Clarinet',bar+i,beat,n,[upper,64+shift],v+2)
        add('Flute',bar+2,3,3,76 if shift else 73,40,1)
        add('Flute',bar+3,0,4.85,71+shift,31,1)
        add('Horn',bar+2,3,3.72,56+shift,32)
        melody('Violas',bar+3,[59+shift,56+shift,54+shift],[55,52,48],3)
        strings(bar+4,0,11.95,40+shift,24)
        strings(bar+6,0,3,40+shift,27)
        # Keep the upper strings on common tones through the change of bass.
        chord('Violins',bar+6,3,3,[73,68,64,61] if shift else [68,64,61,56],30)
        chord('Violas',bar+6,3,3,[52+shift],32)
        chord('Cellos',bar+6,3,3,[49,37],30)
        strings(bar+7,0,6.6,47 if shift else 44,30)
        melody('Bassoon',bar+7,[63,60,58] if not shift else [66,63,61],[53,50,45],3)

    # In B major the dialogue speeds up from whole bars to half bars.
    turn = [90,87,85,83,85,87,85,87]
    for i,name in enumerate(['Flute','Oboe']):
        melody(name,17+i,[p-i*12 for p in turn],
               [v+i*8 for v in [64,60,57,55,59,61,59,64]],steps=[1,1,1,1,.5,.5,.5,.5])
    strings(18,0,6.6,47,35)
    for bar in [19,20]:
        melody('Flute',bar,[90,87,83],[73,69,66] if bar==19 else [78,74,71])
        melody('Oboe',bar,[78,75,71],[81,76,71] if bar==19 else [88,84,78],3)
        if bar==20:
            melody('Oboe',20,[66,63,59],[60,58,56],3,voice=1)
        for beat in ([3] if bar==19 else [0,3]):
            strings(bar,beat,2.77,47,41 if bar==19 else 46+beat*2)
    for bar,beat,length,v in [(17,0,5.9,33),(19,0,2.8,43),(20,0,2.75,49),(20,3,2.92,55)]:
        chord('Clarinet',bar,beat,length,[71,66],v)
        chord('Bassoon',bar,beat,length,[69 if bar==20 else 66,59],v)
        if bar>17:
            add('Flute',bar,beat,length,78,v,1)
    chord('Horn',20,3,2.97,[59,47],51)
    for i in range(28):
        add('Timpani',20,i*6/28+.018*np.sin(i*2.7),.16,47,16+round(25*(i/27)**2)+i%2*3)
    add('Timpani',21,0,1.65,40,78)

    # Letter A. Three octaves of bowed melody rise through the held wind choir.
    for name,p,v in [('Violins',76,99),('Violas',64,84),('Cellos',52,80)]:
        theme(name,21,p,v,home=p+2,minor=True)
    for bar,beat,length,v in [(21,0,5.9,57),(22,0,5.9,54),(23,0,3,58),(23,3,3,61),(24,0,3.7,51)]:
        minor = bar==24
        chord('Flute',bar,beat,length,[85 if beat or minor else 83,81 if minor else 80],v-14)
        chord('Oboe',bar,beat,length,[76,73 if minor or beat else 71],v-5)
        chord('Clarinet',bar,beat,length,[69,66] if minor else [68,64],v)
        chord('Horn',bar,beat,length,[61,54,49] if minor else [64,59,52,47],v)
        chord('Bassoon',bar,beat,3 if minor else length,[54,42] if minor else [52,40],v)
        add('Double bass',bar,beat,3 if minor else length,42 if minor else 40,v+10)
    melody('Bassoon',24,[61,57,56],[57,53,49],3,voice=1)
    melody('Bassoon',24,[49,45,44],[57,53,49],3,voice=2)
    melody('Double bass',24,[37,33,32],[57,53,49],3)
    return {desk:[sorted(ns,key=lambda n:n.start) for ns in voices.values()] for desk,voices in lines.items()}

def midi(parts):
    mid=mido.MidiFile(type=1,ticks_per_beat=960)
    conductor=mid.add_track('Grieg / Morning Mood')
    conductor.append(mido.MetaMessage('time_signature',numerator=6,denominator=8))
    conductor.append(mido.MetaMessage('key_signature',key='E'))
    conductor.append(mido.MetaMessage('set_tempo',tempo=600000))
    ticks = 240+480*np.arange(len(CLOCK))
    last=0
    for tick,dt in zip(ticks,np.diff(CLOCK)):
        conductor.append(mido.MetaMessage('set_tempo',tempo=round(dt*2e6),time=int(tick)-last))
        last=int(tick)
    for ch,(name,lines) in enumerate(parts.items()):
        track=mid.add_track(name)
        channel=ch if ch<9 else ch+1
        track.append(mido.Message('program_change',channel=channel,program=DESKS[name][0]))
        events=[]
        for line in lines:
            for n in line:
                for t,v in [(n.start,n.velocity),(n.end,0)]:
                    events.append((round(np.interp(t,CLOCK,ticks)),v,n.pitch))
        last=0
        for tick,v,p in sorted(events):
            track.append(mido.Message('note_on',channel=channel,note=p,velocity=v,time=tick-last))
            last=tick
    return mid

def credits():
    library=(ROOT/'CREDITS.md').read_text()
    vsco=library[library.index('VSCO 2 Community Edition'):library.index('The solo violins')]
    winds=library[library.index('Wind scales'):library.index('Piano • Alexander')]
    return f"""Edvard Grieg • Peer Gynt Suite No. 1, Op. 46 • I. Morning Mood
Opening excerpt, bars 1–24. Full score, pages 1–4, via IMSLP
{SCORE}

A • Musopen Symphony, public domain via Wikimedia Commons
{COMMONS}
Opening minute with level adjustment and an end fade. No time stretching.

B • Independent virtual performance, concert-pitch reduction by OpenAI Codex
Timing estimated from the Musopen performance. Section doublings and inner
voices are condensed. All sounds on B come from the instrument libraries.

{vsco}String sections, double bass, percussion and supplementary wind samples.

{winds}"""

def reference(path):
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        with NamedTemporaryFile(dir=path.parent) as tmp:
            subprocess.run(['curl','-fLsS','--retry','3',URL,'-o',tmp.name],check=True)
            if hashlib.sha256(tmp.read()).hexdigest()!=DIGEST:
                raise ValueError('Unexpected Musopen recording')
            with path.open('xb') as f:
                tmp.seek(0)
                f.write(tmp.read())
    if hashlib.sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Use the original Musopen Symphony FLAC from '+COMMONS)
    audio,sr=sf.read(path,dtype='float32',frames=RATE*DURATION)
    if sr!=RATE or audio.shape!=(RATE*DURATION,2):
        raise ValueError('Expected a 48 kHz stereo reference')
    return audio

def render_desk(name,lines,frames):
    audio=np.zeros((frames,2),dtype='f')
    for i,line in enumerate(lines):
        if name in STRINGS[:3]:
            # Stagger the divided players across the stage, deeper in the hall.
            audio+=render_section(name,line,frames,i,spread=.085*i,depth=.54)
        else:
            audio+=render_part(name,line,frames,None)
    audio*=balance(name,frames)
    # Let phrases ring across a change of desk in the large hall.
    dry=audio.copy()
    for side,ir in enumerate(hall()):
        late=signal.oaconvolve(dry[:,1-side],ir)[:frames]
        rms=np.linalg.norm(audio[:,side])/np.linalg.norm(late)
        audio[:,side]+=(.56 if name in WINDS else .38)*rms*late
    return audio

def balance(name,frames):
    # Conduct a quiet opening, then let the strings overtake the sustained
    # wind chord at letter A. Values are trim in dB at each phrase boundary.
    t=np.arange(frames)/RATE
    cue=[0,4.7,6,9,10,14.7,17,19.5,24,26,29,30,34,37,39,42,45,47,49.95,50.35,52.7,55,56.5,59]
    shape=[-3,-3,-1,-4,-4,-3,2,-3,-3,2,-4,-3,-3,3,0,-1,-1,0,4,1,-2,-2,0,-2]
    trim={
        'Flute':(-2.8,-1,-2),'Oboe':(0,1,-2),'Clarinet':(-2,0,-4),
        'Bassoon':(-1,0,-2),'Horn':(-2,0,-7),'Timpani':(0,8,7),
        'Violins':(2,2,8),'Violas':(1,1,2),'Cellos':(-2,-1,1),'Double bass':(0,0,1)
    }[name]
    db=np.interp(t,cue,shape)+np.interp(t,[35,46,50.12],trim)
    if name=='Timpani':
        db+=np.interp(t,[47,48.5,49.9,50.13,50.22],[-7,-3,1,1,0])
    return (10**(db/20))[:,None]

def render(out,path,concert=False):
    real=reference(path)
    frames=len(real)
    fade=np.cos(np.linspace(0,np.pi/2,round(1.45*RATE)))[:,None]**2
    real[-len(fade):]*=fade
    parts=score()
    out.mkdir(parents=True,exist_ok=False)
    (out/'stems').mkdir()
    credit=credits()
    (out/'Credits.txt').write_text(credit)
    midi(parts).save(out/'Orchestra.mid')
    info=dict(title='Morning Mood',subtitle='Edvard Grieg  /  Peer Gynt Suite No. 1  ·  Op. 46',
              sharps=True,duration=DURATION,parts={},recording={'label':'Musopen','file':'Musopen.flac'},
              presets={'Orchestra':PARTS,'Woodwinds':WINDS,'Strings':STRINGS},
              chapters=[[0,'Flute'],[9.57,'Oboe'],[19.48,'Flute returns'],[29.52,'Oboe returns'],
                        [39.4,'Dialogue'],[46.97,'Crescendo'],[50,'String theme']])
    master(out/'Musopen.wav',real,'Morning Mood · Musopen Symphony · Opening minute',credit)
    sf.write(out/'Musopen.flac',real,RATE,subtype='PCM_24')
    mix=np.zeros_like(real)
    staged={}
    if concert:
        # Each written line of the strings is a division of the section. The winds are shared among the players.
        cast=stage.cast({d:[replace(n,player=i if d in STRINGS[:3] else 0) for i,line in enumerate(l for l in lines if l) for n in line]
                         for d,lines in parts.items()})
        info['stage']=stage.stage(cast,stage.beats(midi(parts),240))
        store=places.Dry(out/'dry')
        staged=stage.render(cast,frames,store=store)
        parts={d:[notes] for d,notes in cast.items()}
    for name,lines in parts.items():
        notes=sorted((n for line in lines for n in line),key=lambda n:n.start)
        print(name,len(notes),flush=True)
        audio=staged[name]*balance(name,frames).astype('f') if concert else render_desk(name,lines,frames)
        audio[-len(fade):]*=fade
        if not 0<np.max(np.abs(audio))<1:
            raise ValueError(f'Check {name} levels')
        sf.write(out/'stems'/(name+'.flac'),audio,RATE,subtype='PCM_24')
        mix+=audio
        info['parts'][name]=dict(start=0,end=DURATION,notes=[
            [round(n.start,5),round(n.end,5),n.pitch,n.velocity]+([stage.who(name,n)] if concert else []) for n in notes])
    gain=master(out/'Orchestra.wav',mix,'Morning Mood · Virtual orchestra · Opening minute',credit)
    info['mixes']=dict.fromkeys(info['presets'],gain)
    if concert:
        places.publish(out,store,mix,gain,{d:balance(d,frames).astype('f') for d in parts},'Morning Mood · Virtual orchestra',credit,fade=fade)
    (out/'performance.json').write_text(json.dumps(info,indent=2))
    pack(out,lossless=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,default=ROOT/'samples/Reference/Morning.flac')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--hall',action='store_true',help='Seat the players in the concert hall, with a stage of dots')
    args=parser.parse_args()
    args.out=args.out or ROOT/'previews'/('Morning-Hall' if args.hall else 'Morning')
    if args.out.exists():
        parser.error('Choose an unused --out folder to preserve previous renders.')
    render(args.out,args.reference,args.hall)
