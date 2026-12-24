"""Johann Strauss II, The Blue Danube: the whole waltz with its introduction and coda, written out from the printed full score.

The notes are in scores/source/Strauss_Blue_Danube.txt. The print repeats more than is usual. This takes the repeats that
the United States Marine Band takes: most parts of a waltz twice, and only the first waltz goes back to its beginning.
The tempo and the early second beat come from the Vienna Philharmonic in 1925. Their record is shortened, so the coda follows the band.
"""
from fractions import Fraction

import numpy as np

from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Strauss_Blue_Danube.txt'
CUT = 425
# The introduction in 6/8 is movement 1, because the conductor beats it in two. The waltzes are in one.
ROUTE = [(1,1,0,22),(2,23,0,93),(2,78,0,92),(2,94,0,97),(2,45,0,75),(2,CUT,0,CUT),
    (2,99,0,115),(2,100,0,114),(2,116,0,116),(2,118,0,133),(2,100,0,114),(2,117,0,117),
    (2,134,0,150),(2,135,0,149),(2,151,0,167),(2,152,0,166),(2,169,0,189),(2,174,0,185),(2,190,0,209),(2,194,0,208),
    (2,211,0,238),(2,223,0,234),(2,239,0,272),(2,275,0,424)]
# Seconds for a bar of three quarter notes, and for bars that wait or hurry. In between they change evenly.
PACE = {1:2.25,5:2.3,9:2.0,12:1.85,13:2.3,14:2.5,15:2.3,20:2.2,22:2.5, 23:.95,24:.86,30:.86,31:1.1,32:1.2,35:1.14,41:1.1,42:1.22,43:1.32,44:1.8,
    45:2.4,46:1.25,48:1.14,49:1.4,50:1.12,53:1.08,60:1.0,69:.99,74:.93,76:.93,77:1.0,78:.92,84:.88,92:.88,94:.95,96:1.0,97:1.4,
    99:1.2,100:.97,104:.92,112:.88,115:.9,116:.95,117:.98,118:1.0,126:.95,133:.92, 134:1.15,135:.95,140:.9,150:.9,151:.93,158:.86,167:.9,169:1.05,
    170:1.05,172:1.12,173:1.7,174:1.25,175:1.18,176:1.1,180:1.0,189:.95,193:.92,194:.86,205:.82,209:.87,211:1.0,
    212:.9,219:.95,220:1.05,221:1.65,222:2.1,223:1.22,225:1.0,230:.95,238:.98,239:.87,246:.8,272:.82,275:.9,276:1.0,
    277:1.25,278:.93,285:.88,292:.94,294:1.08,295:1.25,296:.98,297:.92,300:.9,312:.88,318:.88,322:.93,324:1.05,325:1.15,326:1.4,327:2.1,
    328:1.25,329:1.18,330:1.05,332:.95,340:.9,342:.85,346:.7,350:.7,351:.9,352:1.5,353:2.5,354:1.3,356:1.14,357:1.35,358:1.05,361:1.0,370:.97,376:1.0,
    377:1.65,378:.9,382:.93,383:1.05,384:1.3,385:1.7,386:1.15,388:1.06,400:1.05,408:1.1,412:1.25,413:1.5,
    414:.95,415:.82,416:.74,417:.68,418:.64,421:.64,422:.68,423:1.0,424:3.0, CUT:.95}
# The first waltz does not wait so long the second time.
AGAIN = {45:1.7}
# In Vienna the second beat of the accompaniment comes early and the third does not, so that every bar sways.
# On the record of 1925 it falls at 29 hundredths of the bar in the middle of ten passages, instead of 33.
SWAY = Fraction(1,8)
SWAYING = ('Violin II','Viola','Horn 1','Horn 2','Horn 3','Horn 4')
# (who, first bar, last bar, dB): whoever has the tune comes forward. In the introduction and the farewell
# the first violins only shimmer, high above a horn, a cello, a trumpet and a flute.
LEADS = [('Violin I',1,22,-7),('Horn 1',1,22,5),('Clarinet 1',15,22,-4),('Clarinet 2',15,22,-4),('Contrabass',15,22,-4),
    ('Horn 1',45,61,4),('Violin I',78,92,3),('Violin I',99,116,2),('Violin I',134,167,1.5),('Violin I',211,272,2.5),('Violin I',277,325,1.5),('Horn 1',353,369,4),
    ('Violin I',386,413,-8),('Horn 1',385,400,5),('Flute 1',387,413,4),('Clarinet 1',402,413,-6),('Clarinet 2',402,413,-6),('Trumpet 1',401,413,4)]
CREDITS = '''Johann Strauss II (1825-1899), An der schönen blauen Donau (The Blue Danube), waltz, Op. 314
Complete, for orchestra, without the coda that belongs to the version with chorus.
Score: written out by Claude from the printed full score at IMSLP #13693, which is in the public domain
https://imslp.org/wiki/The_Blue_Danube,_Op.314_(Strauss_Jr.,_Johann)
Tempo: measured from two recordings in the public domain, by the Vienna Philharmonic under Josef Klein, 1925,
and by the United States Marine Band. None of their sound is used.
https://archive.org/details/AnDerSchnenBlauenDonau
https://commons.wikimedia.org/wiki/File:%22An_der_sch%C3%B6nen,_blauen_Donau%22_performed_by_the_US_Marine_Band.mp3'''

def clock():
    """(quarter note, second) points for the whole route."""
    size = [float(b) for b in read(FILE).bars]
    q,t,out,played = 0,0,[(0,0)],set()
    for _,first,_,last in ROUTE:
        for bar in range(first,last+1):
            pace = AGAIN.get(bar) if bar in played else None
            q += size[bar-1]
            t += (pace or float(np.interp(bar,*zip(*PACE.items()))))*size[bar-1]/3
            out.append((q,t))
            played.add(bar)
    return out

def score():
    """The printed notes, with the second beat of the accompaniment a little early."""
    out = read(FILE)
    for part in out.parts:
        if part.name=='Harp':
            for n in part.notes:
                n.length = n.length or out.bars[n.bar-1]-n.at
        if part.name in SWAYING:
            bars = {}
            for n in part.notes:
                bars.setdefault(n.bar,[]).append(n)
            for bar,notes in bars.items():
                # A rest and then two quarter notes
                if 45<=bar<414 and out.bars[bar-1]==3 and {(n.at,n.length) for n in notes}=={(1,1),(2,1)} and not any(n.grace or n.slurred for n in notes):
                    for n in notes:
                        if n.at==1:
                            n.at,n.length = n.at-SWAY,n.length+SWAY
    return out
