"""Mahler, Symphony No. 5: the Adagietto, for harp and strings.

The notes are in scores/source/Mahler_Symphony_5_4.txt, checked against the first printed score of 1904.
The tempo follows the recording Willem Mengelberg made with the Concertgebouw Orchestra in 1926, half a bar at a time.
Mahler had conducted the symphony with the same orchestra in 1906. Most later recordings are slower.
"""
from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Mahler_Symphony_5_4.txt'
# When each half bar begins in the recording, in seconds from half a second before the first note, and the end of the last note.
# Found by matching the notes to the sound, and then smoothed a little. The record is turned over after bar 46, which is left out.
HALVES = [0.50, 2.14, 3.82, 6.25, 9.88, 13.12, 15.81, 18.22, 20.46, 22.87, 25.46, 27.90, 30.15, 32.45, 34.85, 37.40, 40.07,
    42.52, 44.75, 47.14, 49.75, 52.14, 54.20, 56.10, 57.86, 59.43, 60.96, 62.71, 64.67, 66.76, 69.10, 71.57, 73.81,
    75.86, 77.81, 79.93, 82.16, 84.12, 86.08, 88.25, 90.49, 92.74, 95.05, 97.60, 100.36, 103.30, 106.47, 109.22,
    111.86, 114.56, 117.22, 119.75, 122.16, 124.44, 126.51, 128.36, 130.11, 131.83, 133.56, 135.40, 137.26, 139.17,
    141.57, 144.40, 147.07, 149.34, 151.29, 153.15, 155.25, 157.40, 159.56, 161.88, 164.35, 166.59, 168.61, 170.57,
    172.49, 174.27, 175.97, 177.59, 179.20, 180.76, 182.20, 183.63, 185.15, 186.79, 188.40, 189.92, 191.45, 193.06,
    194.84, 196.98, 199.58, 201.73, 203.55, 205.43, 207.34, 209.18, 211.14, 212.99, 214.63, 216.16, 217.75, 219.32,
    220.94, 222.45, 223.91, 225.42, 226.94, 228.35, 229.81, 231.39, 232.90, 234.58, 236.61, 238.54, 240.33, 242.06,
    243.77, 245.46, 247.21, 248.87, 250.51, 252.20, 253.92, 255.63, 257.29, 258.76, 260.13, 261.58, 263.02, 264.42,
    265.89, 267.57, 269.47, 271.37, 273.32, 275.41, 277.61, 279.60, 281.58, 283.98, 286.76, 289.45, 291.92, 294.38,
    296.84, 298.84, 300.58, 302.29, 304.01, 305.65, 307.29, 309.06, 310.98, 313.28, 315.64, 317.93, 320.24, 322.54,
    324.91, 327.40, 329.92, 332.27, 334.67, 337.20, 339.75, 341.94, 343.89, 345.81, 347.73, 349.59, 351.58, 354.14,
    357.34, 360.29, 363.03, 365.77, 368.43, 370.86, 373.21, 375.49, 377.60, 379.58, 381.56, 383.46, 385.37, 387.33,
    389.23, 391.07, 392.90, 394.82, 396.86, 398.84, 400.78, 402.71, 404.85, 407.23, 409.71, 412.21, 414.68, 417.01,
    419.34, 421.99, 425.12, 428.67, 432.40]
# Bars where the harmony changes halfway, and the harp stops ringing for it
CHANGES = {5,8,16,18,23,27,28,45,46,78,81,87,91,92,94}
STRINGS = ('Violin 1','Violin 2','Viola 1','Viola 2','Violoncello 1','Violoncello 2','Contrabass 1','Contrabass 2')
UNDER = lambda *lead: tuple(n for n in STRINGS if n not in lead)
CELLOS, VIOLAS = ('Violoncello 1','Violoncello 2'), ('Viola 1','Viola 2')
# (who, first bar, last bar, dB): whoever has the tune comes forward, and the others make room.
LEADS = [(name,a,b,db) for names,a,b,db in (
    (('Violin 1',),2,9,2), (UNDER('Violin 1'),2,9,-1.5),
    (('Violoncello 1',),10,17,4), (UNDER('Violoncello 1'),11,16,-2),
    (('Violin 2',),17,18,2.5), (VIOLAS,19,21,2.5), (CELLOS,20,21,2),
    (('Violin 1',),23,29,2), (UNDER('Violin 1'),23,26,-1.5),
    (('Violin 2',),33,37,3), (UNDER('Violin 2'),34,37,-1.5),
    (('Violin 1',),39,45,2), (VIOLAS,41,42,2), (UNDER('Violin 1'),50,55,-1.5), (('Violin 1',),47,71,1.5),
    # The first violins only hold one long note under the second, who bring the tune back.
    (('Violin 1',),73,78,-2), (('Violin 2',),73,81,3.5), (VIOLAS+CELLOS,74,81,-1),
    (CELLOS,82,85,3), (('Violin 2',),86,87,2), (('Violin 1',),86,93,2), (VIOLAS,88,90,-1.5)) for name in names]
CREDITS = '''Gustav Mahler (1860-1911), Symphony No. 5
Fourth movement, Adagietto, complete, for harp and strings.
Score: typeset by Luukas Hiltunen, 2015, IMSLP #360483, CC BY 4.0. https://creativecommons.org/licenses/by/4.0/
Changes: written out as text by Claude, and corrected from the first printed full score, C. F. Peters, Leipzig, 1904,
IMSLP #13083, which is in the public domain.
https://imslp.org/wiki/Symphony_No.5_(Mahler,_Gustav)
Tempo: measured from the recording by Willem Mengelberg and the Concertgebouw Orchestra, Amsterdam, May 1926.
None of its sound is used.
https://archive.org/details/willem-mengelberg-cgo-col-l-1798-wax-1548-9-1926'''

def clock():
    """(quarter note, second) points for the whole piece."""
    return [(2*i,t) for i,t in enumerate(HALVES)]

def ring(notes):
    """The strings of a harp sound on until one is plucked again or its neighbour is, or the bar or the harmony ends."""
    for n in notes:
        span = 2 if n.bar in CHANGES else 4
        ends = [(n.at//span+1)*span]+[o.at for o in notes if o.bar==n.bar and o.at>n.at and abs(o.pitch-n.pitch)<=2]
        n.length = max(n.length,min(ends)-n.at)

def score():
    out = read(FILE)
    parts = {p.name:p for p in out.parts}
    ring(parts['Harp'].notes)
    for name in ('Violin 1',)+VIOLAS:
        # The print writes glissando from the first note of bar 72 down to the second.
        for n in parts[name].notes:
            if n.bar==72 and n.at==0:
                n.marks |= {'gliss'}
    return out
