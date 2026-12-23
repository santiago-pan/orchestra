"""Grieg, Morning Mood: the whole first movement of the first Peer Gynt suite, written out from the printed score.

The notes are in scores/source/Grieg_Op.46_1.txt. The timing follows the Musopen recording bar by bar. scores/morning.py is an
earlier version of the opening minute, to compare with that recording.
"""
from scores.morning import CLOCK, COMMONS, SCORE
from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Grieg_Op.46_1.txt'
# When bars 25 to 87 begin in the recording, and when the last one would end, in seconds. Found by matching the notes to the sound.
BARS = [60.20, 62.77, 65.28, 67.75, 70.21, 72.69, 75.18, 77.74, 80.32, 82.90, 85.48, 88.07,
    90.66, 93.28, 95.90, 98.46, 100.96, 103.47, 106.04, 108.62, 111.16, 113.68, 116.19, 118.66,
    121.07, 123.47, 125.87, 128.29, 130.72, 133.12, 135.50, 137.91, 140.36, 142.77, 145.16, 147.58,
    150.06, 152.63, 155.37, 158.24, 161.11, 164.02, 167.04, 170.06, 172.94, 175.72, 178.57, 181.45,
    184.23, 186.92, 189.60, 192.30, 195.00, 197.62, 200.22, 202.85, 205.51, 208.31, 211.34, 214.63,
    218.07, 221.51, 224.96, 228.40]
HIGH_WINDS = ('Flute 1','Flute 2','Oboe 1','Oboe 2')
STRINGS = ('Violin 1','Violin 2','Viola','Violoncello')
CLARINETS, BASSOONS, HORNS, TRUMPETS = [tuple(f'{name} {i}' for i in range(1,n+1)) for name,n in (('Clarinet',2),('Bassoon',2),('Horn',4),('Trumpet',2))]
# (who, first bar, last bar, dB): the melody comes forward and the held chords make room for it.
LEADS = [(name,a,b,db) for names,a,b,db in (
    (('Flute 1',),1,4,5), (CLARINETS+BASSOONS,1,4,-2), (('Oboe 1',),5,8,8.5), (STRINGS,5,8,-3),
    (('Flute 1',),9,12,5), (CLARINETS+BASSOONS,9,12,-2), (('Oboe 1',),13,16,8.5), (STRINGS,13,16,-3),
    (('Flute 1',),17,18,6), (('Oboe 1',),18,18,7), (STRINGS,18,18,-3), (('Flute 1','Oboe 1'),19,20,3),
    # The strings have the tune, and the winds a chord.
    (STRINGS,21,29,1), (HIGH_WINDS+CLARINETS+HORNS,21,29,-4),
    (STRINGS,31,31,-3), (STRINGS,39,39,-4), (HIGH_WINDS+CLARINETS+HORNS+TRUMPETS,46,46,-3), (HIGH_WINDS+CLARINETS+HORNS+TRUMPETS,47,47,-6), (STRINGS,47,49,-7),
    (('Horn 3',),50,53,2.5), (('Horn 3',),62,63,4), (('Oboe 1',),56,61,6), (('Violoncello',),56,60,3), (('Bassoon 1',),56,61,2),
    (('Violin 1',),64,65,2), (('Clarinet 1',),66,66,6), (('Clarinet 1',),67,67,-1), (('Clarinet 1',),70,70,5),
    (('Clarinet 1',),71,71,-3), (('Clarinet 1',),73,75,4),
    (('Flute 1',),68,75,8), (('Horn 1','Horn 2'),77,78,-3), (('Flute 1',),79,80,4), (('Violin 2','Viola','Violoncello'),79,81,-5),
    (('Bassoon 1',),81,83,7), (CLARINETS+('Oboe 1','Horn 3'),81,83,-8),
    (STRINGS+BASSOONS+HORNS+CLARINETS+HIGH_WINDS+('Contrabass','Timpani'),85,87,3)) for name in names]
CREDITS = f'''Edvard Grieg (1843-1907), Peer Gynt Suite No. 1, Op. 46
First movement, Morning Mood, complete.
Score: written out by Claude from the printed full score at IMSLP, which is in the public domain
{SCORE}
Tempo: measured from the Musopen Symphony recording, public domain via Wikimedia Commons. None of its sound is used.
{COMMONS}'''

def clock():
    """(quarter note, second) points: every eighth note of the opening, then every bar."""
    return [(i/2,t) for i,t in enumerate(CLOCK[:-1])]+[(3*(24+i),t) for i,t in enumerate(BARS)]

def score():
    return read(FILE)
