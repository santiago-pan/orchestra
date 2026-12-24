"""Hear the percussion and the harpsichord: each alone, from soft to loud, then together. Original music."""
import argparse
import mido
from scores.common import ROOT, options, publish
from src.score import DESKS, KIT, Note

TITLE = 'Percussion and Harpsichord'
BEAT = .6

def score():
    parts,chapters = {},[]
    def play(desk,at,length,velocity,pitch=60,mark='',swell=0):
        parts.setdefault(desk,[]).append(Note(at*BEAT,(at+length)*BEAT,pitch,velocity,mark,0,swell))
    def harpsichord(at,bars):
        for i,(bass,chord) in enumerate(bars):
            play('Harpsichord',at+4*i,3.9,80,bass)
            play('Harpsichord',at+4*i+2,1.9,76,bass+12)
            for j in range(16):
                play('Harpsichord',at+4*i+j/4,.27,72+4*(j%4==0),chord[(0,1,2,3,2,1,2,3)[j%8]])
    minor = [(36,(60,63,67,72)),(41,(60,65,68,72)),(43,(59,62,67,71)),(36,(60,63,67,75)),(44,(60,63,68,72)),(38,(60,65,68,74)),(43,(59,65,67,74))]
    t = 1
    chapters.append((t,'Harpsichord'))
    harpsichord(t,minor)
    for p in (36,48,55,60,63,67,72):
        play('Harpsichord',t+28,3.5,84,p)
    t += 33
    chapters.append((t,'Snare drum'))
    for bar,v in enumerate((28,48,72,94,116)):
        for at,length,accent in ((0,.5,1),(1,.25,.8),(1.25,.25,.7),(1.5,.5,.9),(2,.5,1),(3,.25,.8),(3.25,.25,.7),(3.5,.25,.8),(3.75,.25,.75)):
            play('Snare drum',t+4*bar+at,length,round(v*accent))
    play('Snare drum',t+20,4,30,mark='tremolo',swell=112)
    play('Snare drum',t+24,.5,118)
    t += 27
    chapters.append((t,'Bass drum'))
    for i,v in enumerate((25,50,75,98,120)):
        play('Bass drum',t+2*i,1.5,v)
    play('Bass drum',t+11,4,35,mark='tremolo',swell=105)
    play('Bass drum',t+15,2,118)
    t += 20
    chapters.append((t,'Triangle'))
    for at,v,mark in ((0,50,''),(2,95,''),(4,80,'staccato'),(4.5,65,'staccato'),(5,80,'staccato'),(5.5,65,'staccato'),(6,95,'')):
        play('Triangle',t+at,.4 if mark else 1.5,v,mark=mark)
    play('Triangle',t+8.5,3,60,mark='tremolo',swell=100)
    t += 14
    chapters.append((t,'Cymbals'))
    for i,v in enumerate((35,60,88,118)):
        play('Cymbals',t+4*i,3,v)
    for i in range(3):
        play('Cymbals',t+16+i,.3,104,mark='staccato')
    t += 21
    chapters.append((t,'Suspended cymbal'))
    play('Suspended cymbal',t,3,45)
    play('Suspended cymbal',t+4,3,90)
    play('Suspended cymbal',t+8,6,40,mark='tremolo',swell=112)
    t += 20
    chapters.append((t,'Together'))
    harpsichord(t,[(b,c) for b,c in minor[:3]]+[minor[3]]+minor[4:7])
    for bar in range(7):
        v = 45+9*bar
        for at,accent in ((0,1),(1,.75),(1.5,.7),(2,.9),(3,.75),(3.25,.6),(3.5,.7),(3.75,.65)):
            play('Snare drum',t+4*bar+at,.25,round(v*accent))
        play('Bass drum',t+4*bar,1,v)
        play('Bass drum',t+4*bar+2,1,round(v*.8))
        if bar%2:
            play('Triangle',t+4*bar+1,.8,70)
            play('Triangle',t+4*bar+3,.8,62)
        if bar in (4,6):
            play('Cymbals',t+4*bar,2,v)
    play('Snare drum',t+28,4,50,mark='tremolo',swell=112)
    play('Suspended cymbal',t+26,6,40,mark='tremolo',swell=108)
    end = t+32
    for p in (36,48,55,60,64,67,72,76):
        play('Harpsichord',end,5,90,p)
    play('Bass drum',end,3,118)
    play('Cymbals',end,5,118)
    play('Snare drum',end,.5,112)
    play('Triangle',end,4,100)
    order = [d for d in DESKS if d in parts]
    return {d:sorted(parts[d],key=lambda n:(n.start,n.pitch)) for d in order},[(at*BEAT,name) for at,name in chapters],(end+5)*BEAT

def midi(parts):
    """Percussion on the drum channel, with a track for each instrument and style."""
    mid = mido.MidiFile(ticks_per_beat=480)
    lead = mid.add_track(TITLE)
    lead += [mido.MetaMessage('set_tempo',tempo=round(BEAT*1e6)),mido.MetaMessage('time_signature',numerator=4,denominator=4)]
    for desk,notes in parts.items():
        for style in dict.fromkeys(n.mark for n in notes):
            track = mid.add_track(f'{desk} {style}'.strip())
            channel = 9 if desk in KIT else 0
            if channel==0:
                track.append(mido.Message('program_change',channel=0,program=DESKS[desk][0]))
            events = sorted((round(at/BEAT*480),kind,n.pitch,n.velocity) for n in notes if n.mark==style for at,kind in ((n.start,1),(n.end,0)))
            last = 0
            for tick,kind,pitch,v in events:
                track.append(mido.Message('note_on' if kind else 'note_off',channel=channel,note=pitch,velocity=v if kind else 0,time=tick-last))
                last = tick
    return mid

def make(out, **how):
    parts,chapters,end = score()
    library = (ROOT/'CREDITS.md').read_text()
    vsco = library[library.index('VSCO 2 Community Edition'):library.index('OpenScore')]
    credits = f"""{TITLE}. Original music by Claude, to hear each instrument.

{vsco}"""
    publish(out,TITLE,'Six instruments, alone and together',credits,parts,end+3.5,midi(parts),chapters,**how)

if __name__=='__main__':
    args = options(argparse.ArgumentParser(description=__doc__),'Percussion')
    make(args.out,concert=args.hall,house=args.house,compare=args.compare)
