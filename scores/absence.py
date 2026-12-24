"""The Shape of Absence, bars 45-57, for string orchestra. Run with python -m scores.absence.

The first violins keep the piano melody of Voyage Originals No. 4 note for note. The last
note is held. Notes are pitch:beats. A mark before the pitch chooses the bowing:
  >  accent    =  quiet change of bow    ~  slide    no mark: slur    r  rest
"""
import argparse
from pathlib import Path
import re
import mido
import numpy as np

from scores.common import options, publish
from src.score import DESKS, ROOT, Note

TITLE = 'The Shape of Absence · Strings'
LEAD, TAIL, BEATS = .8, 3.2, 42
PARTS = {
'Violins': '''   =B4:1 E5:1.5 D5:.5     | =D5:1 F#5:1.5 E5:.5    | =D5:1 G5:1 F#5:.5 E5:.5 | =C#5:1 E5:1 C#5:1
                 >F#5:1.5 E5:.5 D5:.5 B4:.5 | =E5:1 D5:.5 C#5:.5 B4:1 | =A4:1 D5:1 A4:1     | =C#5:2 E5:1
                 >G5:1.5 F#5:.5 E5:.5 D5:.5 | =F#5:1 E5:.5 D5:.5 C#5:1 | =G4:1 =G4:1 E4:1    | =C#5:2 r:1
                 r:1 =F#4:1.5 D4:3.5''',
'Violins II': '''=G4:1 B4:2             | =A4:3                   | =B4:3                    | =A#4:1 C#5:1 A#4:1
                 >B4:2 F#4:1            | =B4:1 A4:.5 G4:1.5      | =F#4:3                   | =A4:3
                 >B4:3                  | =A4:1 F#4:2             | =E4:3                    | =A#4:2 r:1
                 =D4:6''',
'Violas': '''    =E4:3                  | =D4:1 F#4:2             | =G4:3                    | =F#4:2 E4:1
                 >D4:3                  | =D4:3                   | =D4:3                    | =E4:3
                 >G4:2 E4:1             | =D4:3                   | =B3:3                    | =C#4:2 r:1
                 =F#3:6''',
'Cellos': '''    =E2:1 B2:1 E3:1        | =F#2:1 D3:1 F#3:1       | =G2:1 D3:1 B3:1          | =F#2:1 C#3:1 A#3:1
                 >B2:1 F#3:1 D3:1       | =G2:1 B2:1 D3:1         | =F#2:1 A2:1 D3:1         | =E3:1 C#3:1 A2:1
                 >E2:1 B2:1 ~G3:1       | =D3:1 F#3:1 B2:1        | =C#3:2 B2:1              | =F#3:2 r:1
                 =B2:6''',
'Double bass': '''=E2:3                 | =F#1:3                  | =G1:3                    | =F#1:3
                 >B1:3                  | =G1:3                   | =F#1:3                   | =E1:3
                 >E1:3                  | =D2:3                   | =C#2:3                   | =F#2:2 r:1
                 =B1:6'''
}
# (beat from bar 45, value). Dynamics run from 0, barely sounding, to 1, everything.
DYNAMICS = [(0,.20),(3,.34),(6,.46),(9,.56),(10.5,.54),(12,.74),(14,.70),(17,.62),(20,.55),(22.5,.60),
            (24,.92),(26,.88),(28,.72),(30,.52),(33,.36),(35,.24),(36,.15),(38,.19),(40,.10),(42,0)]
VOICING = {'Violins':.07,'Violins II':-.05,'Violas':-.03,'Cellos':0,'Double bass':-.04}
# Trim in dB. Let the first violins sing over the others.
BALANCE = {'Violins':0,'Violins II':-1.5,'Violas':-5.4,'Cellos':-5.6,'Double bass':-7}
TEMPO = [(0,57),(5,61),(9,62),(11,56),(12,57),(16,59),(22,60),(23.5,53),(24,54),(27,57),(30,54),
         (33,49),(35,43),(36,46),(38,44),(42,42)]
MARKS = {'>':'accent','=':'change','~':'slide','':'slur'}
GRID = np.linspace(0,BEATS,BEATS*200+1)
PULSE = 60/np.interp(GRID,*zip(*TEMPO))
CLOCK = LEAD+np.r_[0,np.cumsum((PULSE[1:]+PULSE[:-1])/2*np.diff(GRID))]

def seconds(beat):
    return float(np.interp(beat,GRID,CLOCK))

def pitch(name):
    step = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[name[0]]
    return step+('#' in name)+12*(int(name[-1])+1)

def score():
    """Notes in beats. Expression carries the dynamics, so only accents change the velocity."""
    parts = {}
    for desk,text in PARTS.items():
        beat = 0.
        parts[desk] = []
        for token in text.replace('|',' ').split():
            mark,name,size = re.fullmatch(r'([>=~]?)([A-G]#?\d|r):([\d.]+)',token).groups()
            if name!='r':
                parts[desk].append(Note(beat,beat+float(size),pitch(name),118 if mark=='>' else 110,MARKS[mark]))
            beat += float(size)
        if beat!=BEATS:
            raise ValueError(f'{desk} has {beat} beats')
    return parts

def shape(desk, beat):
    return float(np.clip(.05+.95*(np.interp(beat,*zip(*DYNAMICS))+VOICING[desk]),.05,1))

def timed(parts):
    return {desk:[Note(seconds(n.start),seconds(n.end),n.pitch,n.velocity,n.mark) for n in ns] for desk,ns in parts.items()}

def midi(parts):
    mid = mido.MidiFile(ticks_per_beat=480)
    lead = mid.add_track(TITLE)
    # One silent lead-in beat, then a tempo for every half beat.
    lead.append(mido.MetaMessage('set_tempo',tempo=round(LEAD*1e6)))
    for i in range(BEATS*2):
        span = seconds((i+1)/2)-seconds(i/2)
        lead.append(mido.MetaMessage('set_tempo',tempo=round(span*2e6),time=480 if i==0 else 240))
    for channel,(desk,ns) in enumerate(parts.items()):
        track = mid.add_track(desk)
        track.append(mido.Message('program_change',channel=channel,program=DESKS[desk][0]))
        events = [(480+k*60,1,mido.Message('control_change',channel=channel,control=11,
                   value=round(127*shape(desk,k/8)))) for k in range(BEATS*8+1)]
        for n in ns:
            events.append((480+round(n.start*480),2,mido.Message('note_on',channel=channel,note=n.pitch,velocity=n.velocity)))
            events.append((480+round(n.end*480),0,mido.Message('note_off',channel=channel,note=n.pitch)))
        last = 0
        for tick,_,msg in sorted(events,key=lambda e:e[:2]):
            track.append(msg.copy(time=tick-last))
            last = tick
    return mid

def make(out, **how):
    parts = score()
    library = (ROOT/'CREDITS.md').read_text()
    credits = ('The Shape of Absence · Voyage Originals No. 4 · bars 45-57\nOriginal composition created with OpenAI '
               'Codex for Voyage.\nString orchestra scoring by Claude.\n\n'
               +library[library.index('VSCO 2 Community Edition'):library.index('University of Iowa')])
    beats = np.arange(0,BEATS+.1,.125)
    publish(out,TITLE,'Voyage Originals No. 4  ·  B minor',credits,timed(parts),seconds(BEATS)+TAIL,midi(parts),
            [(seconds(b),name) for b,name in [(0,'Rising'),(12,'With full voice'),(24,'Peak'),(33,'Fading'),(36,'From far away')]],
            BALANCE,{desk:[(seconds(b),shape(desk,b)) for b in beats] for desk in parts},**how)

if __name__=='__main__':
    args = options(argparse.ArgumentParser(description=__doc__.splitlines()[0]),'Absence')
    make(args.out,concert=args.hall,house=args.house,compare=args.compare)
