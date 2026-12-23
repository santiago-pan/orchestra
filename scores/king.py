"""Grieg, In the Hall of the Mountain King: the last movement of the first Peer Gynt suite, written out from the printed score.

The notes are in scores/source/Grieg_Op.46_4.txt. The timing follows the Musopen recording bar by bar, from a walk to a run.
"""
from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Grieg_Op.46_4.txt'
# When bars 1 to 73 begin in the recording, in seconds. Found by matching the notes to the sound.
BARS = [.55, 4.33, 6.69, 8.97, 11.22, 13.44, 15.66, 17.88, 20.10, 22.31, 24.53, 26.74,
    28.96, 31.18, 33.40, 35.65, 37.90, 40.16, 42.42, 44.67, 46.90, 49.13, 51.36, 53.61,
    55.83, 58.02, 60.15, 62.26, 64.33, 66.38, 68.42, 70.43, 72.43, 74.40, 76.34, 78.27,
    80.16, 82.03, 83.87, 85.69, 87.47, 89.22, 90.94, 92.63, 94.28, 95.89, 97.45, 98.97,
    100.45, 101.93, 103.41, 104.89, 106.36, 107.81, 109.22, 110.60, 111.98, 113.35, 114.72, 116.07,
    117.42, 118.77, 120.10, 121.42, 122.74, 124.05, 125.34, 126.62, 127.88, 129.13, 130.36, 131.57, 132.76]
# The last bars, as (bar, beat, second), from the attack of each chord. The recording plays bar 74 twice and the score does not,
# so everything after it is .955 seconds earlier here.
END = [(74,0,133.965),(74,1,134.265),(75,0,135.15),(75,1,135.415),(76,0,136.165),(77,0,137.14),(78,0,138.11),(78,1,138.37),
    (79,0,139.06),(79,1,139.325),(80,0,140.06),(81,0,141.05),(82,0,142.005),(82,1,142.25),(83,0,142.93),(83,1,143.18),
    (84,0,143.88),(84,1,144.135),(84,2,144.38),(84,3,144.635),(85,0,144.89),(85,1,145.15),(85,2,145.405),(85,3,145.645),
    (86,0,145.915),(86,2,147.065),(87,0,147.565),(88,0,148.565),(88,1,148.875),(89,0,149.80)]
pair = lambda name: (f'{name} 1',f'{name} 2')
HORNS = pair('Horn')+('Horn 3','Horn 4')
VIOLINS, LOW = pair('Violin'), ('Violoncello','Contrabass')
WINDS = pair('Flute')+pair('Oboe')+pair('Clarinet')+pair('Bassoon')
BRASS = HORNS+pair('Trumpet')+pair('Trombone')+('Bass Trombone','Tuba')
EVERYONE = ('Piccolo',)+WINDS+BRASS+VIOLINS+('Viola',)+LOW+('Timpani','Bass drum','Cymbals')
# (who, first bar, last bar, dB): whoever has the tune comes forward, and the others make room.
LEADS = [(name,a,b,db) for names,a,b,db in (
    # The softer the start, the longer the climb. The stopped horns answer from far away.
    (('Horn 1','Horn 2'),1,1,5), (EVERYONE,2,29,-1.5), (EVERYONE,34,45,-1.5), (pair('Horn'),2,25,-8.5),
    (LOW,2,5,3), (pair('Bassoon'),2,5,-2), (pair('Bassoon'),6,9,4), (LOW,6,9,-1), (LOW,10,13,3), (pair('Bassoon'),10,13,-2),
    (pair('Bassoon'),14,17,4), (LOW,14,17,-1), (LOW,18,21,3), (pair('Bassoon'),18,21,-2), (pair('Bassoon'),22,25,4), (LOW,22,25,-1),
    (VIOLINS,26,29,3), (HORNS+LOW+('Viola',),26,29,-2), (('Oboe 1','Clarinet 1'),30,33,4), (HORNS+LOW+('Viola',)+VIOLINS,30,33,-3),
    (VIOLINS,34,37,3), (HORNS+LOW+('Viola',),34,37,-2), (('Oboe 1','Clarinet 1'),38,41,4), (HORNS+LOW+('Viola',)+VIOLINS,38,41,-3),
    (VIOLINS,42,45,3), (HORNS,42,49,-2), (pair('Oboe'),46,49,4), (VIOLINS+('Viola',),46,49,-2),
    # The whole orchestra beats time around the tune in the strings.
    (VIOLINS+('Viola',),50,73,3), (HORNS+pair('Trumpet')+pair('Trombone'),50,57,-3), (HORNS+pair('Trumpet')+pair('Trombone'),66,73,-3),
    (pair('Oboe')+pair('Clarinet')+pair('Flute')+VIOLINS,76,77,2), (pair('Oboe')+pair('Clarinet')+pair('Flute')+VIOLINS,80,81,2),
    # The last crescendo reaches the top before the silence.
    (EVERYONE,84,84,2), (EVERYONE,85,85,6), (('Timpani',),86,87,5)) for name in names]
CREDITS = '''Edvard Grieg (1843-1907), Peer Gynt Suite No. 1, Op. 46
Fourth movement, In the Hall of the Mountain King, complete.
Score: written out by Claude from the printed full score at IMSLP, which is in the public domain
https://s9.imslp.org/files/imglnks/usimg/a/ac/IMSLP02017-Grieg_-_Peer_Gynt_Suite_No.1-4%2C_Op.46-4_%28Full_Score%29.pdf
Tempo: measured from the Musopen Symphony recording, public domain via Wikimedia Commons. None of its sound is used.
https://commons.wikimedia.org/wiki/File:Musopen_-_In_the_Hall_Of_The_Mountain_King.ogg'''

def clock():
    """(quarter note, second) points: every bar, and every chord at the end."""
    return [(4*i,t) for i,t in enumerate(BARS)]+[(4*(bar-1)+beat,t) for bar,beat,t in END]

def score():
    return read(FILE)
