"""Purcell, What Power Art Thou (the Cold Song), all 35 bars. Run with python -m scores.cold_whole.

Bars 1-16 are played as in scores.cold. From bar 17 the shiver becomes tremolo. The horn sings
bars 25-28 over short bows and trembling low strings, and everyone trembles for the last verse.
"""
import argparse
from pathlib import Path
import numpy as np

from scores import cold
from scores.common import options, publish
from src.score import ROOT, Note

# Bars 17-35, in the notation of scores.cold
HARMONY = cold.HARMONY+'''
F#:A C Eb|G:G C D,G:F B D
C:E G C|C:Ab C E      D:Ab C F,D:Ab Bb F|E:G Bb C   F:F A C|B:Ab D F    C:G C E|Db:F Ab C,Db:F Bb
C:E G Bb|B:D F Ab     C:Eb F G,C:E G|F:C F Ab       Bb:Db F G|C:C F G,C:C E G
F:C F A|D:D F Bb      Eb:Eb G Bb|C:Eb A C   Bb:F Bb Db|D:D F B  C:G C Eb|G:D G B
C:C Eb G|D:Eb F# C    E:D G Bb|F:D F Ab     F:B D G|E:C G,Eb:C G
D:Bb D F|C:C Eb Ab    B:D F Ab,Bb:D G Bb|A:C Eb G,Ab:C F
G:D G B,F#:C Eb A|G:C Eb G,G:B D F          C:C Eb G,F#:C Eb A|G:C D G,G:B D G'''
# The voice from bar 18. Repeated notes are held as one.
MELODY = '''r:4 C4:4  C4:1 Bb3:7  Bb3:1 A3:3 Ab3:4  G3:3 C4:2 F3:3  E3:4 F3:3 B2:1  C3:4 F3:4  r:8
r:2 F3:6  G3:4 A3:4  Bb3:4 B3:4  C4:4 D4:4  Eb4:4 r:2 Eb4:1 D4:1  D4:3 C4:1 D4:4
B3:4 r:2 C4:2  C4:1 Bb3:4 Ab3:3  Ab3:2 G3:5 F3:1  F3:1 Eb3:3 D3:3 C3:1  C3:4 r:4'''
END = 280
TEMPO = [(0,69),(32,71),(64,72),(100,73),(116,71),(126,65),(136,68),(180,69),(192,68),(224,71),(244,67),(262,60),(272,50),(280,42)]
LOUD = [(128,28),(140,38),(163,54),(176,62),(186,46),(192,40),(208,56),(222,78),(232,96),(246,96),(254,86),(264,62),(272,42),(280,28)]
GRID = np.linspace(0,END,END*50+1)
PULSE = 30/np.interp(GRID,*zip(*TEMPO))
CLOCK = .6+np.r_[0,np.cumsum((PULSE[1:]+PULSE[:-1])/2*np.diff(GRID))]

def seconds(h):
    return float(np.interp(h,GRID,CLOCK) if h<=END else CLOCK[-1]+(h-END)*PULSE[-1])

def loud(h):
    return float(np.interp(h,*zip(*LOUD)))

def score():
    """Notes in eighths."""
    parts = {desk:[n for n in ns if n.start<cold.END] for desk,ns in cold.score().items()}
    def play(desk,h,length,pitch,v,mark):
        parts[desk].append(Note(h,h+length,pitch,int(np.clip(round(v),1,120)),mark))
    now = tuple(parts[desk][-1].pitch for desk in cold.SPAN)
    for h,size,bass,notes in cold.chords(HARMONY,END):
        if h<cold.END:
            continue
        now = cold.voice(notes,now)
        horn = 192<=h<224
        for desk,p in zip(cold.SPAN,now):
            if horn:
                for k in range(size):
                    accent = 1.12 if (h+k)%4==0 else .92 if k%2 else 1.
                    play(desk,h+k,.33,p,loud(h+k)*accent,'spiccato')
            else:
                play(desk,h,size,p,loud(h+size/2)*.82,'tremolo')
        low = bass+24 if bass>=4 else bass+36
        if h<192:
            for k in range(0,size,4):
                play('Double bass',h+k,1,low,max(40,loud(h+k)*1.12),'pizzicato')
        else:
            play('Double bass',h,size,low,loud(h+size/2),'tremolo')
        if horn:
            play('Cellos',h,size,low+12,loud(h+size/2)*.95,'tremolo')
    h = 136
    line = []
    for token in MELODY.split():
        name,length = token.split(':')
        if name!='r':
            p = cold.STEP[name[:-1]]+12*(int(name[-1])+1)
            if line and line[-1][2]==p and sum(line[-1][:2])==h:
                line[-1][1] += int(length)
            else:
                line.append([h,int(length),p])
        h += int(length)
    if h!=END:
        raise ValueError(f'{h} eighths of melody')
    for h,length,p in line:
        v = max(46,loud(h+length/2)*(1.32 if h<192 else 1.2))
        if not 192<=h<224:
            play('Cellos',h,length,p,min(112,v),'')
        if 192<=h<272:
            play('Horn',h,length*.98,p,min(104,v*(1. if h<224 else .74)),'')
    # The song ends on the dominant and leads back. This closing C minor pluck is added.
    for desk,p in zip(('Violins','Violins II','Violas','Cellos','Double bass'),(67,63,60,48,36)):
        play(desk,END,2,p,44,'pizzicato')
    return {desk:sorted(ns,key=lambda n:n.start) for desk,ns in parts.items()}

def make(out, **how):
    parts = score()
    library = (ROOT/'CREDITS.md').read_text()
    credits = f"""Henry Purcell · What Power Art Thou, from King Arthur, 1691 · complete
Notes from the Mutopia Project engraving of G. A. Macfarren's reduction, public domain.
https://www.mutopiaproject.org/
Scoring for strings and horn by Claude. The cellos and horn play the singer's line.
The closing C minor chord is added.

{library[library.index('VSCO 2 Community Edition'):library.index('University of Iowa')]}
Horn from the University of Iowa Electronic Music Studios, performed by Jessica Wiskus.
https://theremin.music.uiowa.edu/MISFrenchhorn.html
"""
    chapters = [(0,'Plucked'),(32,'Shiver'),(64,'What power art thou'),(128,'Tremolo'),(192,'I can scarcely move'),(224,'Let me freeze again'),(256,'To death')]
    publish(out,cold.TITLE,'Henry Purcell  /  King Arthur  ·  complete',credits,cold.timed(parts,seconds),seconds(END)+4.2,
            cold.midi(parts,seconds,END),[(seconds(h),name) for h,name in chapters],
            balance={'Violins':6.,'Violins II':5.,'Violas':2.,'Double bass':-1.,'Horn':-2.},**how)

if __name__=='__main__':
    args = options(argparse.ArgumentParser(description=__doc__.splitlines()[0]),'Cold-Whole')
    make(args.out,concert=args.hall,house=args.house,compare=args.compare)
