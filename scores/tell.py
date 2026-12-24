"""Rossini, William Tell: the finale of the overture, from the trumpet call to the last chord.

The notes are in scores/source/Rossini_William_Tell_Finale.txt, numbered as in the printed score, where the finale begins in bar 226.
The tempo follows a recording by the United States Marine Band bar by bar.
"""
from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Rossini_William_Tell_Finale.txt'
FIRST,LAST = 226,477
ROUTE = [(1,FIRST,0,LAST)]
# When each bar begins in the recording, in seconds from half a second before the first note, and the end of the last chord.
# Found by matching the notes to the sound, and then smoothed a little.
BARS = [0.50, 1.26, 2.01, 2.76, 3.49, 4.23, 4.97, 5.72, 6.48, 7.25, 8.02, 8.81, 9.59, 10.38, 11.17, 11.95,
    12.74, 13.52, 14.30, 15.07, 15.84, 16.61, 17.38, 18.16, 18.94, 19.72, 20.51, 21.29, 22.08, 22.87, 23.66, 24.45,
    25.24, 26.03, 26.83, 27.62, 28.41, 29.21, 30.00, 30.80, 31.60, 32.40, 33.20, 34.00, 34.79, 35.59, 36.38, 37.18,
    37.97, 38.77, 39.58, 40.38, 41.19, 41.99, 42.78, 43.58, 44.38, 45.18, 45.98, 46.77, 47.57, 48.37, 49.15, 49.94,
    50.73, 51.53, 52.32, 53.11, 53.91, 54.70, 55.49, 56.28, 57.08, 57.88, 58.68, 59.50, 60.32, 61.13, 61.94, 62.74,
    63.55, 64.37, 65.18, 66.00, 66.82, 67.64, 68.46, 69.27, 70.09, 70.92, 71.74, 72.57, 73.39, 74.20, 75.03, 75.85,
    76.67, 77.49, 78.31, 79.14, 79.97, 80.81, 81.65, 82.49, 83.33, 84.17, 85.01, 85.86, 86.70, 87.54, 88.38, 89.22,
    90.06, 90.90, 91.74, 92.59, 93.43, 94.27, 95.12, 95.95, 96.79, 97.62, 98.45, 99.29, 100.13, 100.97, 101.82, 102.67,
    103.51, 104.34, 105.18, 106.01, 106.85, 107.69, 108.52, 109.35, 110.17, 110.98, 111.80, 112.61, 113.42, 114.23, 115.04, 115.85,
    116.66, 117.47, 118.28, 119.09, 119.90, 120.72, 121.54, 122.36, 123.19, 124.02, 124.85, 125.68, 126.50, 127.33, 128.15, 128.98,
    129.80, 130.62, 131.44, 132.25, 133.06, 133.87, 134.67, 135.48, 136.29, 137.09, 137.90, 138.70, 139.52, 140.33, 141.14, 141.95,
    142.76, 143.56, 144.38, 145.20, 146.02, 146.86, 147.70, 148.53, 149.34, 150.14, 150.94, 151.73, 152.53, 153.33, 154.15, 154.97,
    155.79, 156.61, 157.43, 158.26, 159.07, 159.88, 160.69, 161.49, 162.30, 163.11, 163.93, 164.74, 165.57, 166.40, 167.24, 168.07,
    168.88, 169.69, 170.48, 171.27, 172.07, 172.88, 173.69, 174.51, 175.33, 176.15, 176.98, 177.80, 178.61, 179.41, 180.21, 180.99,
    181.77, 182.56, 183.35, 184.16, 184.97, 185.79, 186.59, 187.39, 188.19, 188.99, 189.79, 190.58, 191.38, 192.18, 192.98, 193.78,
    194.57, 195.37, 196.16, 196.94, 197.71, 198.47, 199.25, 200.03, 200.83, 201.63, 202.45, 203.37, 204.55]
pair = lambda name: (f'{name} 1',f'{name} 2')
HORNS = pair('Horn')+('Horn 3','Horn 4')
TROMBONES = pair('Trombone')+('Trombone 3',)
BRASS = HORNS+pair('Trumpet')+TROMBONES
VIOLINS, STRINGS = pair('Violin'), pair('Violin')+('Viola','Violoncello')
WINDS = ('Piccolo','Flute')+pair('Oboe')+pair('Clarinet')+pair('Bassoon')
DRUMS = ('Timpani','Triangle','Bass drum','Cymbals')
EVERYONE = WINDS+BRASS+STRINGS+('Contrabass',)+DRUMS
# (who, first bar, last bar, dB): whoever has the tune comes forward, and the others make room.
LEADS = [(name,a,b,db) for names,a,b,db in (
    # The call: two trumpets alone, then four horns
    (pair('Trumpet'),226,229,8), (pair('Trumpet')+HORNS,230,239,5), (EVERYONE,240,242,2),
    # Soft, but clear
    *[(names,a,b,db) for a,b in ((243,248),(284,288),(384,388)) for names,db in ((VIOLINS,4),(WINDS+HORNS+('Viola','Violoncello','Contrabass','Timpani'),2.5))],
    *[(names,a,b,db) for a,b in ((252,256),(292,296)) for names,db in ((VIOLINS+WINDS,3.5),(BRASS+('Viola','Violoncello','Contrabass','Timpani'),1))],
    # A tune in clarinets, oboes and horns under violins that never stop
    *[(names,a,b,db) for a,b in ((276,282),(376,382)) for names,db in ((WINDS+HORNS,7),(STRINGS+pair('Trumpet'),4.5))],
    # The full orchestra: brass and drums make room for the tune.
    *[(names,a,b,db) for a,b in ((260,275),(360,375)) for names,db in ((WINDS+VIOLINS,2.5),(BRASS+('Timpani','Cymbals'),-2.5))],
    *[(names,a,b,db) for a,b in ((300,314),(344,358)) for names,db in ((TROMBONES,-6),(pair('Trumpet')+HORNS,-1.5),(('Piccolo','Flute')+pair('Oboe'),3),(VIOLINS,1.5))],
    # Long notes of the winds, below quick violins
    (WINDS+HORNS,316,342,6), (('Violin 2','Viola','Violoncello','Contrabass'),316,342,3), (('Violin 1',),316,342,-1),
    (VIOLINS+('Flute','Piccolo'),392,398,2.5),
    # Racing home: scales over held chords
    *[(names,399,446,db) for names,db in ((('Violin 1',),4.5),(('Violin 2',),3),(('Piccolo','Flute'),6),(TROMBONES,-3),(pair('Clarinet'),-2),(STRINGS[2:]+pair('Oboe')+pair('Bassoon')+('Contrabass',)+DRUMS,1.5))],
    (EVERYONE,447,453,1.5), (VIOLINS,455,468,2), (TROMBONES+pair('Clarinet'),455,464,-2.5), (EVERYONE,469,472,1.5), (EVERYONE,473,477,2), (TROMBONES,473,477,-5)) for name in names]
CREDITS = '''Gioachino Rossini (1792-1868), Guillaume Tell (William Tell)
Overture, the finale: Allegro vivace, complete.
Score: typeset by Max Wilkinson, 2008, at IMSLP #22579, CC BY 3.0. Changed: the finale only, corrected and completed by Claude from the printed full score,
Breitkopf & Haertel, Leipzig, 1899, at IMSLP #33461, which is in the public domain
https://imslp.org/wiki/Guillaume_Tell_(Rossini,_Gioacchino)
https://creativecommons.org/licenses/by/3.0/
Tempo: measured from a recording by the United States Marine Band, 2000, public domain, via Wikimedia Commons. None of its sound is used.
https://commons.wikimedia.org/wiki/File:Gioachino_Rossini,_William_Tell_Overture_(military_band_version,_2000).ogg'''

def clock():
    """(quarter note, second) points for the whole route."""
    return [(2*i,t) for i,t in enumerate(BARS)]

def score():
    return read(FILE)
