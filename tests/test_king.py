"""Grieg's In the Hall of the Mountain King, written out from the printed score."""
from collections import defaultdict
from fractions import Fraction
import unittest

import numpy as np

from scores import king
from scores.repertoire import PIECES
from src import hall
from src.score import KIT, performance

THEME = [[0,2,3,5,7,3,7],[6,2,6,5,1,5],[0,2,3,5,7,3,7,12],[10,7,3,7,10]]

class MountainKingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['mountain-king'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.written = {p.name:p for p in king.score().parts}

    def tune(self, name, bar):
        """The highest note at each place of a bar."""
        top = {}
        for n in self.written[name].notes:
            if n.bar==bar and not n.grace:
                top[n.at] = max(n.pitch,top.get(n.at,0))
        return [top[at] for at in sorted(top)]

    def test_it_is_whole(self):
        score = king.score()
        self.assertEqual(score.bars,[Fraction(4)]*88)
        self.assertEqual(len(self.written),27)
        self.assertAlmostEqual(self.piece.duration,153.75,delta=.1)

    def test_everyone_has_the_same_theme(self):
        for name,first,home in (('Violoncello',2,47),('Contrabass',2,35),('Bassoon 1',6,47),('Bassoon 2',6,35),('Contrabass',18,35),('Violin 1',26,71),
                ('Violin 2',26,59),('Oboe 1',30,71),('Clarinet 1',30,59),('Violin 1',42,71),('Oboe 1',46,71),('Oboe 2',46,59)):
            for i,steps in enumerate(THEME[:3]):
                self.assertEqual(self.tune(name,first+i),[home+s for s in steps],(name,first+i))
        for name,home in (('Violin 1',71),('Violin 2',59),('Violoncello',47)):
            self.assertEqual(self.tune(name,{'Violoncello':5}.get(name,29)),[home+s for s in THEME[3]])

    def test_only_these_notes_sound_together(self):
        """All that is heard on the second beat of the loud bars, above the running bass. Any other note would be a misread one."""
        sound = defaultdict(set)
        for name,part in self.written.items():
            if name not in KIT|{'Violoncello','Contrabass'}:
                for n in part.notes:
                    if not n.grace and n.at<=1<n.at+n.length:
                        sound[n.bar].add(n.pitch%12)
        B,C,D,Ds,E,F,Fs,G,Gs,A,As = 11,1,2,3,4,5,6,7,8,9,10
        chords = {(50,52,54,56,66,68,70,72,73,75,79,88):{B,D,Fs}, (51,55,67,71):{C,F,Fs,B}, (53,57,69):{D,Fs,A}, (58,60,62,64):{Fs,As,C},
            (59,61):{Fs,As,D}, (63,65):{Fs,As,Ds}, (74,78,82,83,84,85):{B,D,F,Gs}, (76,80):{G,B,D}, (77,):{Fs,As,C}, (81,):{Fs,As,C,E}}
        for bars,chord in chords.items():
            for bar in bars:
                self.assertEqual(sound[bar],chord,bar)

    def test_from_a_walk_to_a_run(self):
        lengths = np.diff([self.piece.seconds(4*b) for b in range(1,86)])
        pace = 240/lengths
        self.assertTrue(100<pace[0]<110 and 195<pace[70]<210)
        self.assertGreater(np.diff(pace[24:71]).min(),-1.5)
        # The recording plays bar 74 twice. Its time is taken out, and nothing else.
        self.assertTrue(((lengths[72:]>.9)&(lengths[72:]<1.2)).all())

    def test_the_tune_in_sixteenths_is_struck_and_not_blurred(self):
        a,b = self.piece.seconds(4*49),self.piece.seconds(4*50)
        inside = [n for n in self.parts['Violins'] if a-1e-6<=n.start<b-1e-6]
        self.assertEqual(len(inside),16)
        self.assertEqual({n.mark for n in inside},{'spiccato'})

    def test_drums_and_cymbals(self):
        self.assertEqual(len(self.parts['Bass drum']),24+48+8)
        self.assertTrue(all(n.mark=='staccato' for n in self.parts['Cymbals']))
        again = performance(self.piece.midi(self.parts,self.shapes))
        self.assertEqual({d:len(n) for d,n in again.items()},{d:len(n) for d,n in self.parts.items()})

    def test_everyone_has_a_chair(self):
        chairs = hall.seats(hall.cast(self.parts))
        count = lambda desk: len({(s.x,s.y) for s in chairs if s.desk==desk})
        self.assertEqual([count(d) for d in ('Horn','Trumpet','Trombone','Tuba','Timpani','Bass drum','Cymbals','Piccolo')],[4,2,3,1,1,1,1,1])
        places = [(s.x,s.y) for s in chairs]
        self.assertGreater(min(np.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(places) for b in places[:i]),.5)

if __name__=='__main__':
    unittest.main()
