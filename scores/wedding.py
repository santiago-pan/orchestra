"""Mendelssohn, the Wedding March from A Midsummer Night's Dream, complete with every repeat.

The notes are in scores/source/Mendelssohn_Op61_Wedding_March.txt, written out from the printed full score.
The tempo follows a recording from the European Archive bar by bar.
"""
from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Mendelssohn_Op61_Wedding_March.txt'
# The first bar has only its last beat. Bars 66, 67, 75 and 76 are shorter than the others, so each has a step of its own.
SOFT = [(1,67,0,67),(1,68,0,74),(1,75,0,75)]
ROUTE = [(1,1,3,17),(1,6,0,13),(1,18,0,33),(1,18,0,32),(1,34,0,40),(1,35,0,35),(1,139,0,143),(1,42,0,49),(1,42,0,46),(1,144,0,146),
    (1,51,0,65),(1,66,0,66),*SOFT,*SOFT,(1,76,0,76),(1,77,0,120),(1,147,0,154),(1,121,0,138)]
# When each bar of the route begins in the recording, in seconds from half a second before the first note, and the end of the last chord.
# Found by matching the notes to the sound, and then smoothed a little.
BARS = [0.50, 0.85, 2.27, 3.61, 4.92, 6.24, 7.64, 9.04, 10.44, 11.85, 13.27, 14.70, 16.14, 17.57, 18.98, 20.38,
    21.78, 23.17, 24.58, 26.00, 27.44, 28.87, 30.32, 31.79, 33.26, 34.76, 36.26, 37.77, 39.29, 40.81, 42.33, 43.83,
    45.34, 46.86, 48.38, 49.90, 51.41, 52.93, 54.45, 55.98, 57.53, 59.09, 60.65, 62.21, 63.78, 65.34, 66.89, 68.43,
    69.97, 71.50, 73.04, 74.56, 76.08, 77.60, 79.13, 80.66, 82.21, 83.75, 85.29, 86.82, 88.35, 89.88, 91.41, 92.94,
    94.47, 95.99, 97.51, 99.04, 100.58, 102.12, 103.68, 105.24, 106.80, 108.36, 109.92, 111.48, 113.05, 114.61, 116.18, 117.75,
    119.31, 120.88, 122.45, 124.01, 125.58, 127.14, 128.69, 130.23, 131.77, 133.31, 134.87, 136.43, 138.02, 139.61, 141.20, 142.78,
    144.35, 145.90, 147.46, 149.01, 150.56, 151.72, 152.11, 153.66, 155.20, 156.74, 158.27, 159.81, 161.34, 162.86, 163.99, 164.37,
    165.89, 167.40, 168.92, 170.45, 171.98, 173.53, 175.08, 176.26, 176.65, 178.21, 179.76, 181.31, 182.86, 184.41, 185.97, 187.53,
    189.10, 190.66, 192.22, 193.78, 195.32, 196.84, 198.35, 199.84, 201.33, 202.81, 204.30, 205.79, 207.30, 208.82, 210.37, 211.93,
    213.51, 215.10, 216.71, 218.31, 219.91, 221.49, 223.08, 224.67, 226.27, 227.87, 229.48, 231.09, 232.71, 234.33, 235.96, 237.58,
    239.18, 240.76, 242.31, 243.86, 245.40, 246.95, 248.52, 250.10, 251.68, 253.28, 254.88, 256.50, 258.13, 259.77, 261.41, 263.06,
    264.70, 266.34, 267.97, 269.60, 271.24, 272.89, 274.56, 276.26, 277.98, 279.74, 281.59, 283.49, 285.39, 288.13, 291.44]
pair = lambda name: (f'{name} 1',f'{name} 2')
VIOLINS = pair('Violin')
WINDS = pair('Flute')+pair('Oboe')+pair('Clarinet')
TRUMPETS = pair('Trumpet')+('Trumpet 3',)
TROMBONES = pair('Trombone')+('Trombone 3','Tuba')
HORNS = pair('Horn')
STRINGS = VIOLINS+('Viola','Violoncello','Contrabass')
EVERYONE = WINDS+pair('Bassoon')+HORNS+TRUMPETS+TROMBONES+STRINGS+('Timpani','Cymbals')
# (who, first bar, last bar, dB): whoever has the tune comes forward, and the others make room.
LEADS = [(name,a,b,db) for names,a,b,db in (
    # Trumpets alone, then the march: flutes, oboes, clarinets and violins together
    (TRUMPETS,1,5,8),
    *[(names,a,b,db) for a,b in ((6,13),(18,34),(51,58),(93,116)) for names,db in ((VIOLINS+WINDS,2.5),(TROMBONES,-3))],
    # The dance in the winds, over strings that skip
    *[(names,a,b,db) for a,b in ((35,50),(139,146)) for names,db in ((WINDS+pair('Bassoon'),2),(TROMBONES,-2.5))],
    # The quiet tune: violins and cellos with an oboe
    *[(names,59,76,db) for names,db in ((('Violin 1','Violoncello','Oboe 1'),5),(('Violin 2','Viola','Contrabass','Oboe 2')+pair('Flute')+pair('Clarinet')+pair('Bassoon')+HORNS,2.5))],
    # From there it grows until the march is back
    (EVERYONE,77,84,4.5), (('Violin 1',),77,84,1.5), (EVERYONE,85,92,3),
    # Trills over the brass
    *[(names,a,b,db) for a,b in ((121,124),(147,150)) for names,db in ((TRUMPETS,3),(VIOLINS+pair('Flute')+pair('Clarinet'),2))],
    (EVERYONE,129,135,1)) for name in names]
CREDITS = '''Felix Mendelssohn Bartholdy (1809-1847), Hochzeitsmarsch (Wedding March)
from the music for Shakespeare's A Midsummer Night's Dream, Op. 61, complete with every repeat.
Score: written out by Claude from the printed full score, Breitkopf & Haertel, Leipzig, edited by Julius Rietz, at IMSLP #86146, which is in the public domain
https://imslp.org/wiki/Ein_Sommernachtstraum,_Op.61_(Mendelssohn,_Felix)
Tempo: measured from a recording in the European Archive, via Wikimedia Commons, public domain. None of its sound is used.
https://commons.wikimedia.org/wiki/File:A_Midsummer_Night%27s_Dream_Op._61_Wedding_March_(Mendelssohn)_European_Archive.ogg'''

def clock():
    """(quarter note, second) points for the whole route."""
    size = [float(b) for b in read(FILE).bars]
    q,out = 0,[(0,BARS[0])]
    for (_,first,skip,last) in ROUTE:
        for bar in range(first,last+1):
            q += size[bar-1]-(skip if bar==first else 0)
            out.append((q,BARS[len(out)]))
    return out

def score():
    return read(FILE)
