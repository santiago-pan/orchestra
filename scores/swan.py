"""Tchaikovsky, Swan Lake: the famous Scene from Act II, which also opens the suite.

The notes are in scores/source/Tchaikovsky_Op.20a_1.mxl, checked bar by bar against the score printed in 1900.
The timing follows a recording bar by bar, except in the last bars, where it is too soft to follow.
"""
from dataclasses import replace
from fractions import Fraction
import re

from src.musicxml import read
from src.score import ROOT

FILE = ROOT/'scores/source/Tchaikovsky_Op.20a_1.mxl'
THIRD = Fraction(1,3)
# (part, bar, position, pitch in the file, pitch in the print), where the file has a slip
SLIPS = [('Harp',10,2*THIRD,66,64), ('Harp',10,2+2*THIRD,66,64), ('Harp',10,2,45,43),
    ('Viola',18,0,60,59), ('Bassoon 1',22,0,61,62), ('Harp',26,0,49,47),
    ('Flute 1',30,3,85,86), ('Flute 1',30,3+THIRD,85,86), ('Trumpet 1',44,0,78,77)]
SLIPS += [('Contrabass',bar,at,47,35) for bar in range(56,60) for at in (1,3)]
# The print leaves out a flat here, and has it when the same C major chord returns in bar 38.
SLIPS += [('Clarinet 1',bar,0,73,72) for bar in (34,36)]+[('Clarinet 2',bar,i*THIRD,73,72) for bar in (34,36) for i in range(1,6)]
# Dynamics the file leaves out
SIGNS = [('Bassoon 2',19,'ff'),('Horn 4',19,'f')]
# From here on, the repeated notes of the strings are too fast to count.
FASTER = 38
# When bars 1 to 71 begin in the recording, in seconds. Found by matching the notes to the sound.
BARS = [1.37, 4.31, 7.35, 10.44, 13.59, 16.80, 20.00, 23.14, 26.17, 29.08, 31.93, 34.80, 37.67, 40.53, 43.31,
    46.08, 48.88, 51.83, 55.08, 58.53, 62.06, 65.57, 69.03, 72.47, 75.90, 79.18, 82.14, 84.82, 87.41, 90.04,
    92.72, 95.36, 97.91, 100.35, 102.57, 104.60, 106.53, 108.40, 110.18, 111.88, 113.44, 114.92, 116.32, 117.68, 118.97,
    120.21, 121.45, 122.72, 123.93, 125.10, 126.43, 128.75, 130.72, 132.55, 134.45, 136.12, 137.70, 139.21, 140.76, 142.52,
    143.92, 145.48, 147.17, 148.86, 150.76, 152.72, 154.76, 156.85, 159.10, 161.80, 164.60]
pair = lambda name: (f'{name} 1',f'{name} 2')
HORNS = pair('Horn')+('Horn 3','Horn 4')
UPPER, LOW = pair('Violin')+('Viola',), ('Violoncello','Contrabass')
WINDS = pair('Flute')+pair('Oboe')+pair('Clarinet')+pair('Bassoon')
HEAVY = pair('Trumpet')+pair('Trombone')+('Bass Trombone','Tuba')
# (who, first bar, last bar, dB): whoever has the tune comes forward, and the others make room.
LEADS = [(name,a,b,db) for names,a,b,db in (
    (('Oboe 1',),2,18,4), (UPPER,1,1,-1), (UPPER,2,18,-4), (('Harp',),2,18,1),
    # The horns answer in unison.
    (HORNS,19,25,2), (WINDS,19,25,-4), (UPPER,19,25,-2.5), (HEAVY,19,25,-3),
    # The strings take the tune, and the winds only pulse around it.
    (UPPER,26,33,1.5), (WINDS,26,37,-5), (HORNS,26,37,-3), (UPPER,34,37,4),
    # The top of the climb is the loudest place of all.
    (UPPER,38,47,7), (pair('Flute'),38,47,5), (pair('Bassoon')+LOW,38,47,1.5), (HORNS+HEAVY,38,47,-1.5),
    (UPPER+LOW,48,51,1), (UPPER+pair('Flute'),52,55,1), (HORNS+HEAVY,52,55,-3), (UPPER+pair('Flute'),56,59,-1), (HORNS+HEAVY+('Timpani',)+LOW,56,59,-4),
    # A last echo: winds, then the lowest instruments, over strings that shiver and die away.
    (pair('Flute')+('Oboe 1','Clarinet 1'),60,63,-1.5), (UPPER,60,67,-4), (pair('Bassoon')+LOW,64,67,0.5), (UPPER+LOW,68,70,-8)) for name in names]
CREDITS = '''Pyotr Ilyich Tchaikovsky (1840-1893), Swan Lake, Op. 20
Act II, No. 10, Scene (Moderato), complete, as in No. 1 of the suite, Op. 20a.
Score: engraved by Eugene Gajewski, 2024, CC0 1.0, from IMSLP #917974. Checked against the full score printed by Jurgenson in 1900,
IMSLP #247444, in the public domain, and corrected where the two differ.
https://imslp.org/wiki/Swan_Lake_(suite),_Op.20a_(Tchaikovsky,_Pyotr)
Tempo: measured from a public domain recording via Musopen and Wikimedia Commons, with the last bars shaped after
John Barbirolli and the London Philharmonic, 1933. None of their sound is used.
https://commons.wikimedia.org/wiki/File:Tchaikovsky_-_Swan_Lake_Op.20_-_Act_II_Pt.1.ogg
https://commons.wikimedia.org/wiki/File:Tchaikovsky_Swan_Lake_Op.20_No.10._Sc%C3%A8ne.ogg'''

def clock():
    """(quarter note, second) points for every bar."""
    return [(4*i,t) for i,t in enumerate(BARS)]

def plain(name):
    """Clarinet (A) II is Clarinet 2."""
    name = re.sub(r' \(.*?\)','',name).replace('Tenor ','')
    return re.sub(r' (IV|I{1,3})$',lambda m: f" {['I','II','III','IV'].index(m[1])+1}",name)

def ring(notes):
    """The strings of a harp sound on until they are plucked again or the harmony moves, here within half a bar."""
    for n in notes:
        # Bar 5 has a new chord on every beat.
        span = 1 if n.bar==5 else 2
        until = min([(n.at//span+1)*span]+[o.at for o in notes if o.bar==n.bar and o.pitch==n.pitch and o.at>n.at])
        n.length = max(n.length,until-n.at)

def score():
    out = read(FILE)
    for part in out.parts:
        part.name = plain(part.name)
    parts = {p.name:p for p in out.parts}
    for name,bar,at,wrong,right in SLIPS:
        found = [n for n in parts[name].notes if (n.bar,n.at,n.pitch)==(bar,at,wrong)]
        if len(found)!=1:
            raise ValueError(f'{name} has {len(found)} notes to correct in bar {bar}')
        found[0].pitch = right
    for name,bar,value in SIGNS:
        parts[name].signs.append((bar,Fraction(0),'dynamic',value))
    ring(parts['Harp'].notes)
    for part in out.parts:
        # One trumpet note is written twice.
        part.notes = list({(n.bar,n.at,n.pitch):n for n in part.notes}.values())
        part.notes = [replace(n,tremolo=Fraction(0)) if n.bar>=FASTER and n.tremolo else n for n in part.notes]
    return out
