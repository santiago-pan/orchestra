"""Purcell, The Cold Song and the scene around it, from King Arthur, Act III. Run with python -m scores.winter.

Five numbers in their order, from Purcell's own parts as engraved by Jean-Charles Malahieude: the prelude, the Cold Song,
Great love, the second prelude, and the chorus of the Cold People with the music that follows it. The songs between
them, for Cupid and a bass line, are left out. Nobody sings here. The cellos and horn play the Cold Genius, as in
scores.cold_whole, and oboes, horn and bassoon play the chorus. The strings keep Purcell's notes, shivering eighths
included, and pass through plucked strings, short bows and tremolo.
"""
import argparse
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import numpy as np

from scores import cold, cold_whole
from scores.common import options, publish
from src.lilypond import english
from src.score import ROOT, Note

TITLE = 'The Cold Song'
FOLDER = ROOT/'scores/source/Purcell_Z.628_3'
# Below this the double basses play the written note, not the octave under it.
LOWEST = 28
# Bars of the chorus where they chatter, and the singers who do it
CHATTER = {10,11,12,18,19}
SINGERS = {'nsoprano':('Oboe',0),'nalto':('Oboe',1),'ntenor':('Horn',0),'nbasse':('Bassoon',0)}

class Number:
    """One number of the scene. Places are in eighths from its first bar line, and an upbeat comes before zero."""
    def __init__(self, folder, bar, tempo, loud, pause):
        self.bar, self.tempo, self.loud, self.pause = bar,tempo,loud,pause
        self.parts, ends = {},set()
        for path in sorted((FOLDER/folder).glob('*.ily')):
            part,begin,end = english(path.stem,path.read_text(),bar)
            self.parts[path.stem] = [(float(2*(bar*(n.bar-1)+n.at)),float(2*n.length),n.pitch) for n in part.notes]
            ends.add((2*begin,2*end))
        if len(ends)!=1:
            raise ValueError(f'{folder}: parts of different length')
        self.begin,self.end = map(float,ends.pop())

    def level(self, h):
        return float(np.interp(h,*zip(*self.loud)))

# tempo in quarter notes a minute and loudness as a MIDI velocity, both as (eighth, value). pause is the silence after it.
NUMBERS = {
    'A': Number('A',4,[(0,98),(80,100),(88,92),(96,70)],[(0,72),(30,82),(56,74),(84,92),(96,86)],1.1),
    'C': Number('C',4,cold_whole.TEMPO+[(284,40)],cold.LOUD[:-1]+cold_whole.LOUD,.3),
    'E': Number('E',4,[(-4,104),(40,112),(136,116),(180,112),(192,84),(196,66)],[(-4,58),(32,66),(64,60),(104,64),(136,76),(168,84),(184,72),(196,58)],.9),
    'G': Number('G',3,[(-.5,132),(180,136),(194,116),(204,88)],[(-.5,60),(42,72),(48,56),(90,70),(110,58),(160,78),(192,86),(204,70)],.6),
    'H': Number('H',4,[(0,84),(70,86),(150,84),(176,82),(190,80),(280,84),(292,74),(302,46)],
        [(0,46),(24,62),(48,54),(70,80),(76,60),(96,66),(104,76),(130,62),(150,56),(176,82),(190,60),(200,56),(224,74),(250,66),(272,90),(292,84),(302,58)],0),
}

def timing():
    """Where each number starts on one long count of eighths, and the second of every fiftieth of an eighth."""
    origin, places, clock, at, now = {},[],[],0.,.6
    for name,n in NUMBERS.items():
        # The next bar line falls on a multiple of eight, with room for the upbeat.
        origin[name] = 8*int(np.ceil((at-n.begin)/8))
        grid = np.linspace(n.begin,n.end,round((n.end-n.begin)*50)+1)
        pulse = 30/np.interp(grid,*zip(*n.tempo))
        seconds = now+np.r_[0,np.cumsum((pulse[1:]+pulse[:-1])/2*np.diff(grid))]
        places.append(origin[name]+grid)
        clock.append(seconds)
        at,now = origin[name]+n.end+1,seconds[-1]+n.pause
    return origin,np.concatenate(places),np.concatenate(clock)

ORIGIN, PLACES, CLOCK = timing()
END = int(PLACES[-1])

def seconds(h):
    return float(np.interp(h,PLACES,CLOCK) if h<=END else CLOCK[-1]+(h-END)*.55)

def held(notes, group=4.):
    """Repeated notes as one long one, as far as the next group of eighths."""
    out = []
    for h,length,p in notes:
        if out and out[-1][2]==p and abs(sum(out[-1][:2])-h)<1e-6 and h%group>1e-6:
            out[-1][1] += length
        else:
            out.append([h,length,p])
    return out

def low(p):
    return p-12 if p-12>=LOWEST else p

def score():
    """Notes in eighths on the long count."""
    parts = {desk:[] for desk in ('Violins','Violins II','Violas','Cellos','Double bass','Oboe','Bassoon','Horn')}
    def play(name, desk, h, length, pitch, v, mark='', player=0):
        at = ORIGIN[name]+h
        parts[desk].append(Note(at,at+length,pitch,int(np.clip(round(v),1,118)),mark,player))
    desks = {'violonI':'Violins','violonII':'Violins II','viola':'Violas'}

    # Prelude. Long notes on the beat, and quick upbeats with the point of the bow.
    n = NUMBERS['A']
    for part,desk in (*desks.items(),('continuo','Cellos')):
        for h,length,p in n.parts[part]:
            quick = length<1
            play('A',desk,h,length*(.8 if quick else .96),p,n.level(h)*(.92 if quick else 1.05),'spiccato' if quick else '')
    for h,length,p in n.parts['continuo']:
        if length>=1:
            play('A','Double bass',h,length*.96,low(p),n.level(h))

    # The Cold Song, scored as in cold_whole and with Purcell's voices
    n = NUMBERS['C']
    horn = lambda h:192<=h<224
    style = lambda h:'pizzicato' if h<32 or h>=280 else 'spiccato' if h<128 or horn(h) else 'tremolo'
    for part,desk in desks.items():
        short = [x for x in n.parts[part] if style(x[0])!='tremolo']
        for h,length,p in short:
            s = style(h)
            accent = 1.12 if h%4==0 else .92 if h%2 else 1.
            play('C',desk,h,2 if h>=280 else .33,p,n.level(h)*accent*(.95 if 64<=h<128 else 1.),s)
        for h,length,p in held([x for x in n.parts[part] if style(x[0])=='tremolo']):
            play('C',desk,h,length,p,n.level(h+length/2)*.82,'tremolo')
    for h,length,p in held(n.parts['continuo']):
        if h>=280:
            play('C','Double bass',h,2,low(p),44,'pizzicato')
            play('C','Cellos',h,2,p,44,'pizzicato')
        elif 96<=h<120:
            play('C','Double bass',h,length,low(p),n.level(h),'change')
        elif h<192:
            # The pulse under everything, one pluck to a quarter note
            for k in np.arange(h,h+length,2 if h<128 else 4):
                play('C','Double bass',k,1,low(p),max(40,n.level(k)*1.12),'pizzicato')
                if h<64:
                    play('C','Cellos',k,1,p,n.level(k)*.92,'pizzicato')
        else:
            play('C','Double bass',h,length,low(p),n.level(h+length/2),'tremolo')
            if horn(h):
                play('C','Cellos',h,length,p,n.level(h+length/2)*.95,'tremolo')
    for h,length,p in held(n.parts['nggenius'],1000):
        v = max(46,n.level(h+length/2)*(1.22 if h<128 else 1.32 if h<192 else 1.2))
        if not horn(h):
            play('C','Cellos',h,length,p,min(112,v),'accent' if h in (96,112) else 'change' if length>=4 and h<128 else '')
        if 96<=h<128 or 192<=h<272:
            play('C','Horn',h,length*.98,p,min(104,v*(.66 if h<128 else 1. if h<224 else .74)))

    # Great love: two violin lines over the bass voice
    n = NUMBERS['E']
    for part,desk in (('violonI','Violins'),('violonII','Violins II'),('nggenius','Cellos')):
        for h,length,p in n.parts[part]:
            play('E',desk,h,length*.98,p,n.level(h+length/2)*(1.08 if desk=='Cellos' else 1.))
    for h,length,p in n.parts['continuo']:
        play('E','Double bass',h,length*.97,low(p),n.level(h)*.85)
        play('E','Bassoon',h,length*.95,p,n.level(h)*.8)

    # The second prelude
    n = NUMBERS['G']
    for part,desk in (*desks.items(),('continuo','Cellos')):
        for h,length,p in n.parts[part]:
            play('G',desk,h,length*.97,p,n.level(h+length/2)*(.9 if length<1 else 1.))
    for h,length,p in n.parts['continuo']:
        play('G','Double bass',h,length*.95,low(p),n.level(h)*.9)
        play('G','Bassoon',h,length*.94,p,n.level(h)*.8)

    # The Cold People. They sing in 24 bars, and the strings go on shivering without them.
    n = NUMBERS['H']
    style = lambda h:'tremolo' if 104<=h<136 or 152<=h<192 or h>=272 else 'spiccato'
    for part,desk in (*desks.items(),('continuo','Cellos')):
        for h,length,p in n.parts[part]:
            if style(h)=='spiccato':
                last = length>=2
                play('H',desk,h,1.6 if last else .33,p,n.level(h)*(1.12 if h%4==0 else .92 if h%2 else 1.),'' if last else 'spiccato')
        for h,length,p in held([x for x in n.parts[part] if style(x[0])=='tremolo']):
            play('H',desk,h,length,p,n.level(h+length/2)*.86,'tremolo')
    for h,length,p in held(n.parts['continuo']):
        play('H','Double bass',h,length*.97,low(p),n.level(h+length/2)*.9)
    for part,(desk,player) in SINGERS.items():
        chatters = lambda h:int(h//8)+1 in CHATTER
        for h,length,p in n.parts[part]:
            if chatters(h):
                play('H',desk,h,length*.55,p,n.level(h)*(1.18 if h%2==0 else 1.02),'',player)
        for h,length,p in held([x for x in n.parts[part] if not chatters(x[0])]):
            play('H',desk,h,length*.95,p,n.level(h+length/2)*1.08,'',player)
    return {desk:sorted(ns,key=lambda x:(x.start,x.pitch)) for desk,ns in parts.items()}

def beats():
    """The conductor: quarter notes, with none in the silences between the numbers."""
    return [(seconds(ORIGIN[name]+h),h%(2*n.bar)==0) for name,n in NUMBERS.items() for h in range(0,int(n.end),2)]

def chapters():
    marks = [('A',0,'Prelude'),('C',0,'The Cold Song, plucked'),('C',32,'Shiver'),('C',64,'What power art thou'),('C',128,'Tremolo'),
        ('C',192,'I can scarcely move'),('C',224,'Let me freeze again'),('E',-4,'Great love'),('G',-.5,'Second prelude'),
        ('H',0,'The Cold People'),('H',72,'Chattering'),('H',192,'Without the voices')]
    return [(seconds(ORIGIN[name]+h),title) for name,h,title in marks]

def make(out, **how):
    parts = score()
    library = (ROOT/'CREDITS.md').read_text()
    credits = f"""Henry Purcell · The Cold Song and the scene around it, from King Arthur, Z. 628, Act III, 1691
Prelude, What power art thou, Great love, Prelude, and See, see, we assemble.
Score: engraved by Jean-Charles Malahieude from Edward Taylor's edition of 1843, IMSLP #194168, Choral Public Domain Library.
https://imslp.org/wiki/King_Arthur,_Z.628_(Purcell,_Henry) · CC BY 3.0, https://creativecommons.org/licenses/by/3.0/
Changes: scored for orchestra by Claude. Instruments play the singers' lines, and tempo, dynamics and bowing are added.

{library[library.index('VSCO 2 Community Edition'):library.index('Karoryfer')]}
Winds from the University of Iowa Electronic Music Studios. Horn by Jessica Wiskus.
https://theremin.music.uiowa.edu/MISoboe.html
https://theremin.music.uiowa.edu/MISbassoon.html
https://theremin.music.uiowa.edu/MISFrenchhorn.html
"""
    publish(out,TITLE,'Henry Purcell  /  King Arthur  ·  Act III',credits,cold.timed(parts,seconds),seconds(END)+4.2,
            cold.midi(parts,seconds,END),chapters(),beats=beats(),lossless=False,
            balance={'Violins':6.,'Violins II':5.,'Violas':2.,'Double bass':-1.,'Horn':-2.,'Oboe':0.,'Bassoon':0.},**how)

if __name__=='__main__':
    args = options(argparse.ArgumentParser(description=__doc__.splitlines()[0]),'Winter')
    make(args.out,concert=args.hall,house=args.house,compare=args.compare)
