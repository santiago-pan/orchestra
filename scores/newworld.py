"""Dvořák, Symphony No. 9, From the New World: the last movement, complete.

The notes are in scores/source/Dvorak_Op95_4.txt, from a typeset score that was compared with the first edition.
The tempo follows a recording from Musopen bar by bar.
"""
from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Dvorak_Op95_4.txt'
# When each bar begins in the recording, in seconds from half a second before the first note, and the end of the last bar.
# Found by matching the notes to the sound, and then smoothed a little.
BARS = [0.50, 2.10, 3.71, 5.32, 6.95, 8.59, 10.24, 11.91, 13.58, 15.26, 16.94, 18.62, 20.30, 21.98, 23.66, 25.34,
    27.02, 28.70, 30.38, 32.06, 33.74, 35.42, 37.10, 38.78, 40.45, 42.12, 43.78, 45.44, 47.08, 48.72, 50.35, 51.99,
    53.63, 55.28, 56.92, 58.55, 60.18, 61.80, 63.43, 65.07, 66.73, 68.38, 70.04, 71.69, 73.34, 74.98, 76.62, 78.27,
    79.92, 81.58, 83.23, 84.88, 86.52, 88.17, 89.82, 91.48, 93.15, 94.83, 96.53, 98.25, 99.99, 101.77, 103.59, 105.44,
    107.31, 109.21, 111.11, 113.02, 114.93, 116.83, 118.72, 120.61, 122.49, 124.37, 126.25, 128.13, 130.00, 131.87, 133.71, 135.52,
    137.32, 139.09, 140.86, 142.63, 144.40, 146.17, 148.13, 150.15, 152.21, 154.31, 156.42, 158.51, 160.56, 162.58, 164.56, 166.50,
    168.42, 170.32, 172.21, 174.10, 176.00, 177.93, 179.87, 181.83, 183.79, 185.74, 187.68, 189.60, 191.52, 193.43, 195.34, 197.26,
    199.19, 201.13, 203.08, 205.06, 207.06, 209.09, 211.13, 213.17, 215.19, 217.19, 219.15, 221.10, 223.04, 224.99, 226.93, 228.87,
    230.79, 232.69, 234.59, 236.48, 238.38, 240.27, 242.16, 244.05, 245.91, 247.75, 249.58, 251.40, 253.24, 255.09, 256.97, 258.85,
    260.74, 262.62, 264.50, 266.38, 268.28, 270.19, 272.11, 274.01, 275.89, 277.74, 279.57, 281.40, 283.25, 285.11, 287.00, 288.92,
    290.84, 292.77, 294.70, 296.62, 298.55, 300.48, 302.41, 304.34, 306.26, 308.19, 310.11, 312.04, 313.96, 315.89, 317.82, 319.76,
    321.71, 323.68, 325.66, 327.65, 329.63, 331.61, 333.57, 335.50, 337.41, 339.30, 341.18, 343.05, 344.93, 346.82, 348.73, 350.64,
    352.55, 354.46, 356.36, 358.25, 360.13, 361.99, 363.85, 365.69, 367.54, 369.38, 371.23, 373.07, 374.90, 376.72, 378.55, 380.37,
    382.22, 384.11, 386.06, 388.08, 390.17, 392.32, 394.56, 396.81, 399.07, 401.35, 403.68, 406.07, 408.54, 411.10, 413.76, 416.53,
    419.42, 422.40, 425.45, 428.13, 430.73, 433.24, 435.68, 438.06, 440.40, 442.73, 445.05, 447.36, 449.67, 451.98, 454.27, 456.54,
    458.77, 460.96, 463.09, 465.20, 467.32, 469.46, 471.64, 473.87, 476.14, 478.43, 480.74, 483.08, 485.44, 487.82, 490.22, 492.64,
    495.08, 497.56, 500.07, 502.59, 505.12, 507.64, 510.15, 512.66, 515.16, 517.65, 520.13, 522.59, 525.03, 527.45, 529.87, 532.30,
    534.75, 537.24, 539.76, 542.12, 544.41, 546.65, 548.83, 550.98, 553.09, 555.17, 557.22, 559.23, 561.21, 563.15, 565.06, 566.94,
    568.79, 570.63, 572.46, 574.30, 576.13, 577.97, 579.82, 581.66, 583.51, 585.34, 587.17, 588.99, 590.81, 592.63, 594.46, 596.29,
    598.12, 599.95, 601.78, 603.63, 605.49, 607.38, 609.31, 611.31, 613.37, 615.49, 617.69, 619.94, 622.26, 624.66, 627.19, 629.85,
    632.66, 635.86, 639.22, 642.77, 646.48, 648.58, 650.43, 653.38, 656.18, 659.28, 662.23, 665.28, 668.13, 671.23, 674.23, 677.23,
    680.33, 682.08, 683.78, 685.44, 687.07, 688.65, 690.18, 691.68, 693.08, 694.53, 695.93, 697.33, 702.93]
pair = lambda name: (f'{name} 1',f'{name} 2')
FLUTES, OBOES, CLARINETS, BASSOONS, TRUMPETS, VIOLINS = (pair(n) for n in ('Flute','Oboe','Clarinet','Bassoon','Trumpet','Violin'))
HORNS = pair('Horn')+('Horn 3','Horn 4')
TROMBONES = pair('Trombone')+('Trombone 3',)
LOW = ('Violoncello','Contrabass')
WINDS = FLUTES+OBOES+CLARINETS+BASSOONS
STRINGS = VIOLINS+('Viola',)+LOW
ALL = WINDS+HORNS+TRUMPETS+TROMBONES+('Timpani',)+STRINGS
# (who, first bar, last bar, dB): whoever has the tune comes forward, and the others make room.
LEADS = [(name,a,b,db) for names,a,b,db in (
    # The run up to the march, and the march
    (STRINGS+HORNS+TROMBONES,5,9,4), (HORNS,10,25,5.5), (TRUMPETS,10,25,5), (WINDS+STRINGS+('Timpani',),10,25,3), (TROMBONES,10,25,1),
    (VIOLINS[:1],26,33,2.5), (VIOLINS[:1],34,43,5.5), (TROMBONES,38,43,-2), (VIOLINS[:1],44,59,1.5),
    # The clarinet alone, and the cellos that answer
    (CLARINETS[:1],66,69,-3), (CLARINETS[:1],70,81,-.5), (('Violoncello',),70,81,3), (VIOLINS+('Viola',),70,81,-2.5),
    (HORNS[2:]+WINDS,110,113,-3), (BASSOONS[:1],114,121,4.5), (tuple(n for n in ALL if n!='Bassoon 1'),114,117,-2.5), (STRINGS,122,127,-3), (STRINGS+FLUTES+OBOES,128,131,3),
    (HORNS,145,150,-2.5),
    # The slow movement remembered, from one player to the next
    (CLARINETS[:1],156,159,4.5), (CLARINETS[:1],162,165,4.5), (OBOES[:1],166,170,6), (STRINGS,160,165,1.5),
    (ALL,184,189,3.5), (ALL,208,213,1),
    (OBOES+HORNS[:2],214,217,2.5), (TROMBONES,214,217,-5), (CLARINETS[:1],218,219,1), (STRINGS,218,223,-4),
    # The violins sing. A bassoon and then a horn sing under them
    (VIOLINS[:1],227,230,-4), (BASSOONS[:1],227,230,5), (HORNS[:1],231,234,5), (('Violoncello',),231,242,-2.5), (VIOLINS[:1],243,246,3.5), (WINDS+STRINGS[1:],243,246,1.5),
    (CLARINETS+LOW,251,258,-2), (FLUTES[:1]+OBOES[:1],259,262,4),
    (HORNS,267,270,3.5), (HORNS+('Timpani',),271,274,7), (BASSOONS,275,278,2.5),
    # The sound goes away
    (STRINGS+CLARINETS,307,308,-2.5), (STRINGS+('Timpani',),309,312,-4), (CLARINETS,313,320,-3.5), (LOW,313,320,-4),
    (HORNS[:2],321,324,6), (TROMBONES,321,324,-3), (STRINGS+('Timpani',),325,326,4), (ALL,327,328,-1.5),
    (HORNS+TRUMPETS,333,336,2), (ALL,344,347,2)) for name in names]
CREDITS = '''Antonín Dvořák (1841-1904), Symphony No. 9 in E minor, From the New World, op. 95
Last movement, Allegro con fuoco, complete.
Score: typeset by Brandon Amaro, 2024, at IMSLP #922878, public domain. Corrected by Claude from the first edition of the full score,
N. Simrock, Berlin, 1894, at IMSLP #405834, which is in the public domain
https://imslp.org/wiki/Symphony_No.9,_Op.95_(Dvo%C5%99%C3%A1k,_Anton%C3%ADn)
Tempo: measured from a recording published by Musopen, via Wikimedia Commons, public domain. None of its sound is used.
https://commons.wikimedia.org/wiki/File:Antonin_Dvorak_-_symphony_no._9_in_e_minor_%27from_the_new_world%27,_op._95_-_iv._allegro_con_fuoco.ogg'''

def clock():
    """(quarter note, second) points for the whole movement."""
    return [(4*i,t) for i,t in enumerate(BARS)]

def score():
    return read(FILE)
