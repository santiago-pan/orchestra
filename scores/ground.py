"""Ground in C minor, ZD 221, all 39 bars for string quartet. Run with python -m scores.ground.

The notes follow the 1895 Novello edition (public domain), read from its two pages. The quartet scoring
is new: plucked, then short bows, long bows and tremolo, with the theme between them.
"""
import argparse
from pathlib import Path
import re
import mido
import numpy as np

from scores.common import options, publish
from src.score import DESKS, ROOT, Note

TITLE = 'Ground in C minor'
# Lowercase starts at C4, uppercase at C5. x and y are B3 and B4 natural. Lengths are in 32nds, - rests.
PITCH = dict(zip('uvefgabcdABCDEFGHI',[51,55,63,65,67,68,70,60,62,68,70,72,74,75,77,79,80,82]),x=59,y=71)
# The upper part, bar by bar. An exclamation mark gives a low note to the first violin, in the middle of a run.
RETURN = '-2 d4 f4 g4 x2 | -2 c4 e4 a4 g2 f12 b2 a2 | -2 g4 e4 c4 a2 -2 f4 e4 d4 g2'
PLUCKED = f'''-2 g2 -2 e2 -2 c2 -2 e2 {RETURN}
| -2 e4 c4 d4 x2 G8 G6 G2 | G12 G4 F2 G2 H2 G2 F2 E2 D2 C2 | D12 I2 H2 G12 H2 G2 | F12 G2 D2 E3 F1 G4 E4 D2 C2
| -2 g4 e4 c4 e2 {RETURN}'''
TURNS = f'''-2 e4 c2 -4 -2 G2 E4 D2 C2 -4 C1 D1 E2 | D4 g4! -4 E1 F1 G2 E4 D2 C2 -4 F1 G1 H2
| F4 E2 D2 -4 G1 H1 I2 G4 F2 E2 -4 F1 G1 H2 | F4 E2 D2 -4 E1 F1 G2 E4 D2 C2 -4 -2 g2 | e4 d2 c2 -4 -2 e2 {RETURN}'''
SHORT = f'''-2 e2 -2 c2 -2 d2 -2 G2 G3 F1 G3 H1 G3 H1 G3 H1 | G3 F1 E3 F1 D3 G1 F3 G1 E3 F1 D3 E1 C3 H1 G3 H1
| F3 G1 E3 F1 D3 I1 H3 I1 G3 H1 F3 G1 E3 H1 G3 H1 | F3 G1 E3 F1 D3 G1 F3 G1 E3 D1 C3 E1 D3 C1 y3 D1 | C8 -4 -2 e2 {RETURN}'''
RUNNING = f'''e4 d2 c2 -4 -2 y2 C2 y2 C2 D2 E2 D2 E2 F2 | G4 D4 y2 y2 C2 D2 C2 D2 E2 C2 H2 G2 F2 E2
| D4 D1 E1 F2 b4! I2 H2 G2 F2 E2 D2 C4 H2 G2 | F2 E2 D2 C2 D4 E2 F2 E4 D2 C2 E2 D2 C2 y2 | C12 -2 e2 {RETURN}'''
TREMBLING = f'''e4 d2 c2 -4 -2 G2 CEG14 CEG2 | EG4 DF10 DF2 DF4 CE10 FH2 | EG4 DF10 GI2 FH4 EG10 FH2
| EG4 DF10 EG2 DF4 CE10 yD2 | CE12 -2 e2 {RETURN} | -2 e4 c4 d4 x2 uvc16'''
UPPER = [bar.split() for part in (PLUCKED,TURNS,SHORT,RUNNING,TREMBLING) for bar in part.split('|')]
# Half bars of the ground: bass, two inner notes, and a bass note that leads on. The last is a plain run.
GROUND = [[48,55,60,48],[47,50,55,43],[44,48,53,41],[46,53,58,46],[51,59,60,48],[50,57,59,47],[48,51,53,55]]
# Positions from here on are in 32nds. A half bar has 16, and the ground comes back after seven of them.
END = 32*39
TURN, BOW, RUN, SHAKE, CLIMB = (32*(bar-1) for bar in (11,18,25,32,36))
TEMPO = [(0,49),(100,52),(TURN-24,50),(TURN+40,54),(TURN+118,55),(BOW-32,50),(BOW,57),(BOW+128,60),(RUN-32,54),(RUN+16,57),(RUN+120,60),
        (SHAKE-32,53),(SHAKE,48),(CLIMB-40,53),(CLIMB,48),(END-40,43),(END-16,32),(END,28)]
LOUD = [(0,46),(120,56),(200,62),(TURN-32,46),(TURN+20,52),(TURN+110,66),(TURN+140,54),(BOW-40,48),(BOW,54),(BOW+110,76),(BOW+140,64),
        (RUN-32,48),(RUN+16,56),(RUN+112,84),(RUN+140,62),(SHAKE-32,44),(SHAKE,40),(SHAKE+60,62),(CLIMB-36,92),(CLIMB,64),(CLIMB+40,42),(END-32,34),(END,40)]
GRID = np.linspace(0,END,END*8+1)
PULSE = 60/8/np.interp(GRID,*zip(*TEMPO))
CLOCK = .6+np.r_[0,np.cumsum((PULSE[1:]+PULSE[:-1])/2*np.diff(GRID))]

def seconds(t):
    return float(np.interp(t,GRID,CLOCK) if t<=END else CLOCK[-1]+(t-END)*PULSE[-1])

def loud(t):
    return float(np.interp(t,*zip(*LOUD)))

def score():
    """Notes in 32nds."""
    parts = {desk:[] for desk in ('Violin I','Violin II','Viola','Cello')}
    def play(desk,t,length,pitch,v,style=''):
        parts[desk].append(Note(t,t+length,pitch,int(np.clip(round(v),1,120)),style))
    def style(t):
        return 'pizzicato' if t<BOW or t>=END-16 else 'spiccato' if t<RUN else '' if t<SHAKE else 'tremolo'
    def brief(length,s):
        return min(length*.8,1.6) if s=='spiccato' else length
    t = 0
    for bar in UPPER:
        for token in bar:
            names,length = re.fullmatch(r'([A-Za-z]+|-)(\d+)!?',token).groups()
            length = int(length)
            if names=='-':
                t += length
                continue
            pitches = sorted(PITCH[c] for c in names)
            s = style(t)
            # The theme belongs to the second violin. The first takes the variations.
            theme = len(pitches)==1 and pitches[0]<71 and not token.endswith('!')
            if t>=END-16:
                for desk,p in zip(('Viola','Violin II','Violin I'),(pitches[0],pitches[1],pitches[2]+12)):
                    play(desk,t,length,p,loud(t)*1.05,s)
            elif theme:
                # The returning theme is plucked under long bows and trembling chords.
                own = 'pizzicato' if s in ('tremolo','') else s
                play('Violin II',t,brief(length,own),pitches[0],max(44,loud(t)*1.12),own)
            elif s=='pizzicato':
                play('Violin I',t,length*.98,pitches[0],loud(t)*1.16)
            else:
                play('Violin I',t,brief(length,s),pitches[-1],loud(t)*(1.1 if length>1 else .9),s)
                for p in pitches[:-1]:
                    play('Violin II',t,length,p,loud(t)*.84,s)
            t += length
        if t%32:
            raise ValueError(f'{t} in {bar}')
    if t!=END:
        raise ValueError(f'{t} thirty-seconds in the upper part')
    for i in range(END//16):
        pattern = GROUND[i%7]
        for j,p in enumerate(pattern):
            at = 16*i+4*j
            s = style(at)
            if at>=END-16:
                continue
            run = i%7==6
            length = 4 if run else (12,4,8,4)[j]
            desk = 'Cello' if run or j in (0,3) else 'Viola'
            play(desk,at,brief(length,s),p,loud(at)*(1. if desk=='Cello' else .84)*(1.06 if j==0 else 1.),s)
    play('Cello',END-16,8,48,loud(END)*.9,'pizzicato')
    play('Cello',END-8,8,36,loud(END)*1.1,'pizzicato')
    return {desk:sorted(ns,key=lambda n:(n.start,n.pitch)) for desk,ns in parts.items()}

def timed(parts):
    return {desk:[Note(seconds(n.start),seconds(n.end),n.pitch,n.velocity,n.mark) for n in ns] for desk,ns in parts.items()}

def midi(parts):
    """One track for each player and style, such as Violin I spiccato."""
    mid = mido.MidiFile(ticks_per_beat=480)
    lead = mid.add_track(TITLE)
    lead.append(mido.MetaMessage('set_tempo',tempo=600000))
    for t in range(END+1):
        lead.append(mido.MetaMessage('set_tempo',tempo=round((seconds(t+1)-seconds(t))*8e6),time=480 if t==0 else 60))
    for channel,(desk,ns) in enumerate(parts.items()):
        for style in dict.fromkeys(n.mark for n in ns):
            track = mid.add_track(f'{desk} {style}'.strip())
            track.append(mido.Message('program_change',channel=channel,program=DESKS[desk][0]))
            events = [(480+round(n.start*60),1,'note_on',n.pitch,n.velocity) for n in ns if n.mark==style]
            events += [(480+round(n.end*60),0,'note_off',n.pitch,0) for n in ns if n.mark==style]
            last = 0
            for tick,_,kind,pitch,v in sorted(events):
                track.append(mido.Message(kind,channel=channel,note=pitch,velocity=v,time=tick-last))
                last = tick
    return mid

def make(out, **how):
    parts = score()
    library = (ROOT/'CREDITS.md').read_text()
    vsco = library[library.index('VSCO 2 Community Edition'):library.index('Karoryfer')]
    cello = library[library.index('Karoryfer'):library.index('University of Iowa')]
    credits = f"""Ground in C minor, ZD 221 · complete
Traditionally attributed to Henry Purcell, also to William Croft.
The Works of Henry Purcell, volume VI, Novello, Ewer & Co., 1895. Public domain. IMSLP #816736
https://imslp.org/wiki/Ground_in_C_minor,_ZD_221_(Purcell,_Henry)
Scoring for string quartet by Claude. The last chord is spread over the quartet.

{vsco}
{cello}
Solo viola and the cello's long bows from the University of Iowa Electronic Music Studios.
Viola by Manuel Tabora, cello by Yoo-Jung Chang. https://theremin.music.uiowa.edu/mis.html
The viola's short bows, and the tremolo of the viola and cello, are built from single strokes.
"""
    chapters = [(0,'Plucked'),(112,'The violin sings'),(TURN,'Turns'),(BOW,'Short bows'),(RUN,'Long bows'),(SHAKE,'Tremolo'),(CLIMB,'The theme returns')]
    publish(out,TITLE,'Attributed to Henry Purcell  /  String quartet',credits,timed(parts),seconds(END)+3.6,midi(parts),
            [(seconds(t),name) for t,name in chapters],balance={'Violin I':3.5,'Violin II':1.5,'Viola':.5,'Cello':-1.5},**how)

if __name__=='__main__':
    args = options(argparse.ArgumentParser(description=__doc__.splitlines()[0]),'Ground')
    make(args.out,concert=args.hall,house=args.house,compare=args.compare)
