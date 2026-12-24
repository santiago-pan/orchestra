"""Bizet, Carmen: the Prelude, written out from the first printed score.

The notes are in scores/source/Bizet_Carmen_Prelude.txt. The fast part follows the tempo of the Musopen recording bar by bar.
The recording stops before the slow end, the theme of fate, which is played here at the speed Bizet asks for.
"""
import numpy as np

from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Bizet_Carmen_Prelude.txt'
# Bars 1 to 16 are played twice, and the time changes at bar 121.
ROUTE = [(1,1,0,16),(1,1,0,120),(1,121,0,148)]
# When each bar begins in the recording, in seconds, with the repeat and the end of the last chord.
# Found by matching the notes to the sound.
BARS = [0.51, 1.37, 2.26, 3.17, 4.09, 5.01, 5.93, 6.85, 7.76, 8.67, 9.56, 10.45, 11.34, 12.23,
    13.14, 14.05, 14.96, 15.88, 16.78, 17.69, 18.58, 19.48, 20.37, 21.26, 22.15, 23.03, 23.92, 24.80,
    25.69, 26.58, 27.49, 28.40, 29.33, 30.26, 31.19, 32.12, 33.05, 33.97, 34.87, 35.77, 36.68, 37.61,
    38.56, 39.52, 40.48, 41.44, 42.40, 43.37, 44.32, 45.27, 46.20, 47.13, 48.03, 48.93, 49.83, 50.72,
    51.63, 52.53, 53.44, 54.35, 55.24, 56.13, 57.02, 57.91, 58.82, 59.76, 60.70, 61.66, 62.63, 63.60,
    64.56, 65.53, 66.49, 67.46, 68.42, 69.38, 70.34, 71.29, 72.24, 73.17, 74.11, 75.03, 75.96, 76.87,
    77.79, 78.70, 79.62, 80.53, 81.44, 82.35, 83.27, 84.19, 85.12, 86.05, 86.99, 87.92, 88.86, 89.79,
    90.72, 91.63, 92.55, 93.48, 94.42, 95.36, 96.29, 97.22, 98.14, 99.06, 99.97, 100.88, 101.78, 102.68,
    103.56, 104.45, 105.37, 106.30, 107.22, 108.12, 109.01, 109.90, 110.78, 111.67, 112.55, 113.44, 114.32, 115.21,
    116.09, 116.98, 117.86, 118.74, 119.62, 120.50, 121.38, 122.26, 123.13, 124.00]
# Seconds of silence before the slow part, in bar 120
SILENCE = 2.3
# Its tempo in quarter notes a minute. Bizet asks for 58. It broadens into the last chord.
SLOW = {121:58,143:58,146:53,147:56,148:62}
pair = lambda name: (f'{name} 1',f'{name} 2')
HORNS = pair('Horn')+('Horn 3','Horn 4')
TROMBONES = pair('Trombone')+('Trombone 3',)
BRASS = HORNS+pair('Trumpet')+TROMBONES
VIOLINS, STRINGS = pair('Violin'), pair('Violin')+('Viola','Violoncello')
WINDS = ('Piccolo','Flute 1')+pair('Oboe')+pair('Clarinet')+pair('Bassoon')
EVERYONE = WINDS+BRASS+STRINGS+('Contrabass','Timpani','Triangle','Bass drum','Cymbals','Harp')
# (who, first bar, last bar, dB): whoever has the tune comes forward, and the others make room.
LEADS = [(name,a,b,db) for names,a,b,db in (
    # The brass and the drums answer the tune, and would cover it.
    *[(names,a,b,db) for a,b in ((13,15),(47,49),(113,116)) for names,db in ((BRASS+('Timpani',),-4),(WINDS+STRINGS,1))],
    (EVERYONE,17,24,2), (EVERYONE,31,34,3.5),
    # The Toreador song, in the strings over soft brass
    (STRINGS,55,76,2), (pair('Trumpet')+TROMBONES,51,76,-1),
    (VIOLINS+('Viola',),79,100,2), (BRASS,79,100,-3), (EVERYONE,87,96,2.5), (EVERYONE,97,100,2),
    # Fate: clarinet, bassoon, cornet and cellos under a shivering orchestra
    (('Clarinet 1','Bassoon 1'),123,146,3), (('Violoncello',),123,146,2), (VIOLINS+('Viola',),123,146,-5.5),
    (EVERYONE,147,147,3)) for name in names]
CREDITS = '''Georges Bizet (1838-1875), Carmen
No. 1, Prelude, complete.
Score: written out by Claude from the first printed full score, Choudens, Paris, about 1877, at IMSLP #517383, which is in the public domain
https://imslp.org/wiki/Carmen_(Bizet,_Georges)
Tempo of the fast part: measured from the Musopen recording, CC0 1.0 via Wikimedia Commons. None of its sound is used.
https://commons.wikimedia.org/wiki/File:Carmen_-_Prelude_to_Act_1.ogg'''

def clock():
    """(quarter note, second) points for the whole route."""
    points = [(2*i,t) for i,t in enumerate(BARS)]
    # The last chord is in time. Then nothing moves.
    points.insert(-1,(2*len(BARS)-3,(BARS[-2]+BARS[-1])/2))
    q,t = 2*len(BARS),BARS[-1]+SILENCE
    points.append((q,t))
    for beat in range(3*28):
        t += 60/np.interp(121+(beat+.5)/3,*zip(*SLOW.items()))
        points.append((q+beat+1,float(t)))
    return points

def score():
    return read(FILE)
