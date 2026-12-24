"""Mozart, Symphony No. 40: the first movement, complete with its repeat.

The notes are in scores/source/Mozart_K550_1.txt, from a typeset score that was compared with the printed one.
The tempo follows a recording by the Fulda Symphonic Orchestra bar by bar.
"""
from src.score import ROOT
from src.shorthand import read

FILE = ROOT/'scores/source/Mozart_K550_1.txt'
ROUTE = [(1,1,0,100),(1,1,0,299)]
# When each bar begins in the recording, in seconds from half a second before the first note, and the end of the last bar.
# Bars 1 to 100 are there twice. Found by matching the notes to the sound, and then smoothed a little.
BARS = [0.50, 1.68, 2.87, 4.06, 5.26, 6.46, 7.66, 8.86, 10.08, 11.31, 12.53, 13.76, 14.98, 16.20, 17.41, 18.62,
    19.82, 21.03, 22.24, 23.46, 24.68, 25.91, 27.14, 28.37, 29.60, 30.82, 32.04, 33.24, 34.44, 35.64, 36.84, 38.03,
    39.23, 40.42, 41.61, 42.79, 43.98, 45.16, 46.35, 47.54, 48.73, 49.94, 51.16, 52.40, 53.63, 54.87, 56.13, 57.40,
    58.67, 59.94, 61.20, 62.46, 63.73, 65.00, 66.29, 67.57, 68.86, 70.14, 71.41, 72.68, 73.93, 75.17, 76.40, 77.62,
    78.84, 80.05, 81.27, 82.48, 83.69, 84.91, 86.14, 87.36, 88.58, 89.81, 91.03, 92.27, 93.52, 94.76, 96.00, 97.24,
    98.49, 99.75, 101.00, 102.23, 103.45, 104.65, 105.84, 107.02, 108.21, 109.38, 110.56, 111.74, 112.92, 114.11, 115.31, 116.50,
    117.70, 118.90, 120.11, 121.32, 122.54, 123.77, 124.99, 126.21, 127.43, 128.64, 129.86, 131.08, 132.30, 133.53, 134.75, 135.97,
    137.18, 138.38, 139.58, 140.78, 141.99, 143.19, 144.40, 145.61, 146.83, 148.04, 149.27, 150.49, 151.71, 152.93, 154.14, 155.33,
    156.53, 157.73, 158.92, 160.12, 161.32, 162.52, 163.72, 164.91, 166.09, 167.27, 168.45, 169.63, 170.82, 172.04, 173.26, 174.48,
    175.69, 176.91, 178.15, 179.40, 180.65, 181.88, 183.11, 184.32, 185.54, 186.77, 188.01, 189.27, 190.52, 191.78, 193.03, 194.28,
    195.51, 196.72, 197.93, 199.13, 200.34, 201.55, 202.76, 203.97, 205.19, 206.40, 207.62, 208.83, 210.05, 211.27, 212.49, 213.71,
    214.93, 216.14, 217.36, 218.59, 219.82, 221.04, 222.26, 223.48, 224.69, 225.90, 227.10, 228.30, 229.48, 230.66, 231.83, 232.99,
    234.17, 235.35, 236.54, 237.73, 238.93, 240.14, 241.35, 242.59, 243.83, 245.08, 246.32, 247.53, 248.74, 249.95, 251.15, 252.36,
    253.56, 254.78, 255.99, 257.21, 258.42, 259.62, 260.82, 262.01, 263.21, 264.41, 265.61, 266.81, 268.01, 269.22, 270.43, 271.64,
    272.84, 274.04, 275.24, 276.44, 277.64, 278.84, 280.03, 281.23, 282.43, 283.63, 284.82, 286.02, 287.22, 288.43, 289.64, 290.86,
    292.08, 293.30, 294.53, 295.76, 297.00, 298.25, 299.50, 300.76, 302.01, 303.27, 304.53, 305.80, 307.07, 308.34, 309.61, 310.86,
    312.11, 313.34, 314.57, 315.80, 317.04, 318.28, 319.52, 320.77, 322.03, 323.28, 324.52, 325.75, 326.98, 328.20, 329.42, 330.62,
    331.82, 333.02, 334.22, 335.42, 336.61, 337.81, 339.01, 340.20, 341.38, 342.57, 343.77, 344.97, 346.18, 347.39, 348.61, 349.82,
    351.03, 352.23, 353.42, 354.62, 355.80, 356.98, 358.15, 359.33, 360.50, 361.66, 362.83, 364.00, 365.19, 366.37, 367.56, 368.74,
    369.93, 371.13, 372.32, 373.52, 374.71, 375.90, 377.09, 378.27, 379.46, 380.66, 381.86, 383.06, 384.26, 385.46, 386.66, 387.85,
    389.05, 390.24, 391.44, 392.64, 393.85, 395.09, 396.33, 397.58, 398.83, 400.09, 401.36, 402.62, 403.88, 405.13, 406.38, 407.64,
    408.90, 410.16, 411.42, 412.66, 413.89, 415.11, 416.33, 417.55, 418.77, 419.97, 421.17, 422.36, 423.54, 424.72, 425.89, 427.05,
    428.22, 429.40, 430.59, 431.77, 432.96, 434.15, 435.35, 436.54, 437.75, 438.95, 440.17, 441.38, 442.59, 443.79, 445.00, 446.22,
    447.45, 448.66, 449.85, 451.03, 452.21, 453.39, 454.57, 455.75, 456.93, 458.11, 459.28, 460.46, 461.67, 462.89, 464.15, 465.40,
    466.65, 467.88, 469.11, 470.34, 471.59, 472.83, 474.07, 475.28, 476.48, 477.66, 478.84, 480.03, 481.25, 482.51, 483.87, 485.37]
pair = lambda name: (f'{name} 1',f'{name} 2')
VIOLINS = pair('Violin')
WINDS = ('Flute',)+pair('Oboe')+pair('Clarinet')+pair('Bassoon')
# (who, first bar, last bar, dB): whoever has the tune comes forward, and the others make room.
LEADS = [(name,a,b,db) for names,a,b,db in (
    # The tune in octaves, over violas that never rest
    *[(names,a,b,db) for a,b in ((1,13),(21,27),(164,176),(184,186)) for names,db in ((VIOLINS,1.5),(('Viola',),-1))],
    # The winds answer the violins
    (('Flute','Clarinet 1','Bassoon 1'),14,15,4), (('Flute','Clarinet 1','Bassoon 1'),177,178,4),
    (('Clarinet 1','Bassoon 1'),45,46,3), (WINDS,51,57,2.5), (('Flute','Oboe 1','Bassoon 1'),228,229,3), (WINDS,234,240,2.5),
    # The two notes that begin the tune, from one to the other
    *[(names,a,b,db) for a,b in ((72,76),(81,84),(260,263),(269,272)) for names,db in ((('Clarinet 1','Bassoon 1'),7),(VIOLINS,-2))],
    (('Flute',),139,152,4), (WINDS,160,165,2),
    # One bassoon under the tune when it returns
    (('Bassoon 1',),168,172,4), (('Flute','Oboe 1','Bassoon 1'),187,190,2),
    (WINDS,285,292,1.5)) for name in names]
CREDITS = '''Wolfgang Amadeus Mozart (1756-1791), Symphony No. 40 in G minor, K. 550
First movement, Molto allegro, complete with its repeat, in the version with clarinets.
Score: typeset by Gaylon Babcock, 2025, at IMSLP #955212, CC BY 4.0. Changed: the first movement only, corrected and completed by Claude from the printed full score,
Breitkopf & Haertel, Leipzig, 1880, at IMSLP #492601, which is in the public domain
https://imslp.org/wiki/Symphony_No.40_in_G_minor,_K.550_(Mozart,_Wolfgang_Amadeus)
https://creativecommons.org/licenses/by/4.0/
Tempo: measured from a recording by the Fulda Symphonic Orchestra under Simon Schindler, 2001, via Wikimedia Commons. None of its sound is used.
https://commons.wikimedia.org/wiki/File:Wolfgang_Amadeus_Mozart_-_Symphony_40_g-moll_-_1._Molto_allegro.ogg'''

def clock():
    """(quarter note, second) points for the whole route."""
    return [(4*i,t) for i,t in enumerate(BARS)]

def score():
    return read(FILE)
