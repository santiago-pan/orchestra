"""Vivaldi, Summer, third movement: the Mutopia engraving with what its players added.

The edition has five parts: the soloist, two violins, viola, and one bass line for everyone below them.
A double bass doubles that line an octave lower, and a harpsichord fills in the harmony, as in Vivaldi's day.
"""
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction

from src.lilypond import read
from src.musicxml import Part, Written
from src.score import ROOT

FOLDER = ROOT/'scores/source/Vivaldi_Op.8_2_3'
FILES = {'Violin solo':'summer3.ly','Violin 1':'summer3a.ly','Violin 2':'summer3b.ly','Viola':'summer3c.ly','Violoncello':'summer3d.ly'}
# Everyone plays C in unison in bar 85. The engraving gives the first violins an A for one beat.
FIXES = {'Violin 1':[('a16 a a a\tc c c c','c16 c c c\tc c c c')]}
# The engraving prints Piano and Forte for the violins. The others change with them, and a storm begins loud.
SIGNS = {'Violin solo':[(1,'f')],'Violin 1':[(1,'f')],'Violin 2':[(1,'f')],'Viola':[(1,'f'),(113,'f')],
    'Violoncello':[(1,'f'),(53,'mp'),(74,'mp'),(85,'f'),(97,'p'),(101,'f'),(109,'p'),(113,'f')]}
# Only the bass sounds here: tasto solo, or the soloist's own harmony.
BARE = {53,54,97,98,99,100}
CHORDS = [{0,4,7},{0,3,7},{0,3,6},{0,4,7,10},{0,3,7,10},{0,4,7,11},{0,3,6,10},{0,3,6,9}]
# Root, third and fifth
TRIAD = lambda chord: set(sorted(chord)[:3])
CREDITS = '''Antonio Vivaldi (1678-1741), The Four Seasons, Concerto No. 2 in G minor, Op. 8 No. 2, RV 315, "L'estate" (Summer)
Third movement, Presto, complete. Solo violin, strings and harpsichord.
Score: Mutopia Project, Mutopia-2010/02/08-336, engraved from a facsimile of the 1725 print. CC BY-SA 4.0
https://github.com/MutopiaProject/MutopiaProject/tree/a7a4cb420d/ftp/VivaldiA/O8/summer
https://creativecommons.org/licenses/by-sa/4.0/
This performance is made from that score, so its recordings are shared under the same licence, CC BY-SA 4.0.
Changes: the first violins play C with everyone else in bar 85, where the engraving has an A for one beat.
The violas and basses follow the violins' Piano and Forte. The double bass and the harpsichord chords are added.'''

def harmony(parts):
    """{(bar, beat): pitch classes} wherever a full chord sounds. Nothing is added to it, and passing notes are left out."""
    heard = defaultdict(lambda: defaultdict(Fraction))
    for part in parts:
        for n in part.notes:
            at = 3*(n.bar-1)+n.at
            for beat in range(int(at),-int(-(at+n.length)//1)):
                heard[divmod(beat,3)][n.pitch%12] += min(at+n.length,beat+1)-max(at,beat)
    out = {}
    for (bar,beat),found in heard.items():
        pcs = {p for p,long in found.items() if long>=Fraction(1,2)}
        if any(TRIAD(c)<={(p-root)%12 for p in pcs}<=c for root in range(12) for c in CHORDS):
            out[bar+1,beat] = pcs
    return out

def harpsichord(parts, bass):
    """The bass line in eighth notes, with its scales complete, and a chord whenever the harmony changes or a bar begins."""
    notes, chords, before = [],harmony(parts),None
    beats = defaultdict(list)
    for n in bass.notes:
        beats[n.bar,int(n.at)].append(n)
    for (bar,beat),group in sorted(beats.items()):
        scale = len({n.pitch%12 for n in group})>2
        for n in group:
            if scale or (n.at*2).denominator==1:
                notes.append(replace(n,length=n.length if scale else max(n.length,Fraction(1,2)),slurred=False))
        pcs = chords.get((bar,beat))
        if pcs and bar not in BARE and (beat==0 or pcs!=before):
            for pc in pcs:
                # In the middle of the keyboard, between the violas and the violins
                notes.append(Written(bar,Fraction(beat),Fraction(1),60+(pc-60)%12,False))
        before = pcs
    return Part('Harpsichord',sorted(notes,key=lambda n:(n.bar,n.at,n.pitch)),list(bass.signs))

def score():
    s = read(FOLDER,FILES,3,FIXES)
    for part in s.parts:
        part.signs = sorted(part.signs+[(bar,Fraction(0),'dynamic',v) for bar,v in SIGNS[part.name]],key=lambda x:x[:2])
    solo,bass = s.parts[0],s.parts[-1]
    for n in solo.notes:
        # The moving voice shares a bow with the long note under it.
        if 51<=n.bar<=54:
            n.slurred = True
    double = Part('Contrabass',[replace(n,pitch=n.pitch-12) for n in bass.notes],list(bass.signs))
    s.parts += [double,harpsichord(s.parts,bass)]
    return s
