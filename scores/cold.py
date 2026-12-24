"""Purcell, What Power Art Thou (the Cold Song), bars 1-16. Run with python -m scores.cold.

Harmony and melody follow the Mutopia Project engraving of G. A. Macfarren's reduction, as
transcribed in the sibling ai-music project. The scoring is new: plucked strings, then the
shivering repeated notes with short bows, then the cellos take the singer's line.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import mido
import numpy as np

from scores.common import options, publish
from src.score import DESKS, PIZZICATO, TREMOLO as TREMBLE, ROOT, Note

TITLE = 'The Cold Song'
# One line per bar, two chords. Bass : upper notes from low to high.
HARMONY = '''
C:C Eb G|F:C F Ab     Bb:Bb D F|Eb:Bb Eb G  C:C E G Bb|A:C Eb F A   B:D F G B|C:C Eb G
G:C D G|G:Bb Eb G     F#:D F# A|F:Db F Ab   F:B D F G|Eb:C Eb G     F:C D F Ab|G:C D G,G:B D G
C:C Eb G|C:C Eb Ab    C:D F Ab|B:D F G B    C:C Eb G|Bb:C E G       Ab:C F Ab|A:C Eb F#
G:D G B|G:Eb F# A C   G:D G Bb|F:G B D      E:G C D,Eb:G C|D:F A C,D:F B D    C:C Eb G|F:Ab D F'''
# The voice from bar 9: pitch and length in eighths. r rests.
MELODY = '''r:2 C3:6  D3:8  Eb3:4 E3:4  F3:4 F#3:4  G3:4 r:2 A3:2  Bb3:4 B3:4  C4:7 B3:1  C4:4 r:4'''
STEP = {'C':0,'Db':1,'D':2,'Eb':3,'E':4,'F':5,'F#':6,'G':7,'Ab':8,'A':9,'Bb':10,'B':11}
SPAN = {'Violins':(62,82),'Violins II':(59,75),'Violas':(50,69)}
BARS, END = 16, 128
# (eighth, value): quarter notes a minute, and loudness as a MIDI velocity
TEMPO = [(0,69),(32,71),(64,72),(100,73),(116,69),(124,58),(128,50)]
LOUD = [(0,42),(16,48),(30,44),(32,36),(48,54),(62,66),(64,46),(80,54),(96,72),(104,88),(112,90),(120,66),(128,44)]
GRID = np.linspace(0,END,END*50+1)
PULSE = 30/np.interp(GRID,*zip(*TEMPO))
CLOCK = .6+np.r_[0,np.cumsum((PULSE[1:]+PULSE[:-1])/2*np.diff(GRID))]

def seconds(h):
    return float(np.interp(h,GRID,CLOCK) if h<=END else CLOCK[-1]+(h-END)*PULSE[-1])

def loud(h):
    return float(np.interp(h,*zip(*LOUD)))

def chords(harmony=HARMONY, end=END):
    """(start, length, bass, notes) in eighths."""
    out, h = [], 0
    for bar in harmony.replace('\n','  ').split('  '):
        for half in filter(None,bar.strip().split('|')):
            group = half.split(',')
            for chord in group:
                bass,notes = chord.split(':')
                out.append((h,4//len(group),STEP[bass],[STEP[n] for n in notes.split()]))
                h += 4//len(group)
    if h!=end:
        raise ValueError(f'{h} eighths of harmony')
    return out

def voice(notes, before):
    """The written top note goes to the first violins. The others follow below it by the smallest moves."""
    tops = [p for p in range(*SPAN['Violins']) if p%12==notes[-1]]
    first = min(tops,key=lambda p:abs(p-before[0]))
    inner = notes[:-1]
    best = pick(first,inner,inner,before)
    # A two-note chord may not fit doubled inside. Let the violas double the top note instead.
    return first,*(best or pick(first,inner,notes,before))

def pick(first, inner, allowed, before):
    best = None
    for b in range(SPAN['Violins II'][0],min(SPAN['Violins II'][1],first)):
        for c in range(SPAN['Violas'][0],min(SPAN['Violas'][1],b)):
            if b%12 in inner and c%12 in allowed and (b%12!=c%12 or len(set(inner))==1):
                cost = abs(b-before[1])+abs(c-before[2])+(first-c>19)*6
                if best is None or cost<best[0]:
                    best = cost,b,c
    return best and best[1:]

def score():
    """Notes in eighths."""
    parts = {desk:[] for desk in ('Violins','Violins II','Violas','Cellos','Double bass','Horn')}
    def play(desk,h,length,pitch,v,mark):
        parts[desk].append(Note(h,h+length,pitch,int(np.clip(round(v),1,120)),mark))
    now = (67,63,60)
    for h,size,bass,notes in chords():
        now = voice(notes,now)
        style = 'pizzicato' if h<32 else 'spiccato'
        for desk,p in zip(SPAN,now):
            for k in range(size):
                # The shiver leans on the first of each four.
                accent = 1.12 if (h+k)%4==0 else .92 if k%2 else 1.
                back = .95 if h>=64 else 1.
                play(desk,h+k,.33,p,loud(h+k)*accent*back,style)
        low = bass+24 if bass>=4 else bass+36
        steps = range(0,size,4) if h<32 else range(0,size,2)
        if 96<=h<120:
            play('Double bass',h,size,low,loud(h),'change')
        else:
            for k in steps:
                play('Double bass',h+k,1,low,loud(h+k)*1.12,'pizzicato')
        if h<64:
            for k in steps:
                play('Cellos',h+k,1,low+12,loud(h+k)*.92,'pizzicato')
    h = 64
    for token in MELODY.split():
        name,length = token.split(':')
        length = int(length)
        if name!='r':
            p = STEP[name[:-1]]+12*(int(name[-1])+1)
            size = length if h+length<END-4 else 3.5
            play('Cellos',h,size,p,min(112,loud(h)*1.22),'accent' if h in (96,112) else 'change' if length>=4 else '')
            if 96<=h:
                play('Horn',h,size*.98,p,loud(h)*.80,'')
        h += length
    # An added close on C minor, plucked by everyone, so that the excerpt can stop here.
    for desk,p in zip(('Violins','Violins II','Violas','Cellos','Double bass'),(67,63,60,48,36)):
        play(desk,END,2,p,46,'pizzicato')
    return parts

def timed(parts, seconds=seconds):
    return {desk:[Note(seconds(n.start),seconds(n.end),n.pitch,n.velocity,n.mark) for n in ns] for desk,ns in parts.items()}

def midi(parts, seconds=seconds, end=END):
    """Pizzicato travels as program 45 and tremolo as 44. Short bows are recognised by their length."""
    mid = mido.MidiFile(ticks_per_beat=480)
    lead = mid.add_track(TITLE)
    lead.append(mido.MetaMessage('set_tempo',tempo=600000))
    for h in range(end+1):
        lead.append(mido.MetaMessage('set_tempo',tempo=round((seconds(h+1)-seconds(h))*2e6),time=480 if h==0 else 240))
    for channel,(desk,ns) in enumerate(parts.items()):
        track = mid.add_track(desk)
        events,program = [],None
        for n in ns:
            wanted = {'pizzicato':PIZZICATO,'tremolo':TREMBLE}.get(n.mark,DESKS[desk][0])
            at = 480+round(n.start*240)
            if wanted!=program:
                events.append((at,1,mido.Message('program_change',channel=channel,program=wanted)))
                program = wanted
            events.append((at,2,mido.Message('note_on',channel=channel,note=n.pitch,velocity=n.velocity)))
            events.append((480+round(n.end*240),0,mido.Message('note_off',channel=channel,note=n.pitch)))
        last = 0
        for tick,_,msg in sorted(events,key=lambda e:e[:2]):
            track.append(msg.copy(time=tick-last))
            last = tick
    return mid

def make(out, **how):
    parts = score()
    library = (ROOT/'CREDITS.md').read_text()
    credits = f"""Henry Purcell · What Power Art Thou, from King Arthur, 1691 · bars 1-16
Notes from the Mutopia Project engraving of G. A. Macfarren's reduction, public domain.
https://www.mutopiaproject.org/
Scoring for strings and horn by Claude. The cellos and horn play the singer's line.
The closing C minor chord is added.

{library[library.index('VSCO 2 Community Edition'):library.index('University of Iowa')]}
Horn from the University of Iowa Electronic Music Studios, performed by Jessica Wiskus.
https://theremin.music.uiowa.edu/MISFrenchhorn.html
"""
    publish(out,TITLE,'Henry Purcell  /  King Arthur  ·  C minor',credits,timed(parts),seconds(END)+4.2,midi(parts),
            [(seconds(h),name) for h,name in [(0,'Plucked'),(32,'Shiver'),(64,'What power art thou'),(96,'Beds of snow'),(112,'Everlasting')]],
            balance={'Violins':6.,'Violins II':5.,'Violas':2.,'Double bass':-1.,'Horn':-2.},**how)

if __name__=='__main__':
    args = options(argparse.ArgumentParser(description=__doc__.splitlines()[0]),'Cold')
    make(args.out,concert=args.hall,house=args.house,compare=args.compare)
