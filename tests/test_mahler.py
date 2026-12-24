"""The Adagietto of Mahler's Fifth Symphony, checked against the score printed in 1904."""
from collections import defaultdict
from fractions import Fraction
import unittest

import numpy as np

from scores import mahler
from scores.repertoire import HOMES, PIECES
from src import hall, sections
from src.score import Note, performance

# The tune, in half steps from its first note: C D E, E F, F B flat A, A G
TUNE = [0,2,4, 4,5,5,10,9, 9,7]

class MahlerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['adagietto'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.written = {p.name:p for p in mahler.score().parts}

    def tune(self, name, first, last):
        return [n.pitch for n in self.written[name].notes if first<=n.bar<=last and not n.grace]

    def heard(self, bar, beat):
        """Every note that sounds on a beat, without its octave."""
        return {n.pitch%12 for p in self.written.values() for n in p.notes if not n.grace and p.name!='Harp'
                and (n.bar-1)*4+n.at<=(bar-1)*4+beat<(n.bar-1)*4+n.at+n.length}

    def test_it_is_whole(self):
        self.assertEqual(mahler.score().bars,[Fraction(4)]*103)
        self.assertEqual(set(self.written),{'Harp'}|set(mahler.STRINGS))
        self.assertEqual(set(self.parts),{'Harp','Violins','Violins II','Violas','Cellos','Double bass'})
        self.assertAlmostEqual(self.piece.duration,436.4,delta=.2)
        self.assertEqual(HOMES['adagietto'],'amsterdam')

    def test_the_tune_and_its_return(self):
        self.assertEqual(self.tune('Violin 1',2,4)[:10],[60+s for s in TUNE])
        # The second violins bring it back in notes twice as slow.
        back = [n for n in self.written['Violin 2'].notes if 73<=n.bar<=76]
        self.assertEqual([n.pitch for n in back],[60+s for s in (0,2,4,4,5,5,7,9,9,7)])

    def test_the_harmony(self):
        C,D,E,F,G,A,B = 0,2,4,5,7,9,11
        for bar,beat,chord in ((3,1,{C,F,A}),(5,0,{C,F,A}),(23,0,{C,A}),(30,2,{F,A,C}),(39,1,{D,F,A}),(47,0,{1,6,10}),(63,3,{1,6,7,A}),
                (95,1,{C,F,A}),(102,0,{F,A,C}),(103,3,{F,A,C})):
            self.assertEqual(self.heard(bar,beat),chord,(bar,beat))

    def test_what_the_first_print_corrects(self):
        at = lambda name,bar,q=None: [n.pitch for n in self.written[name].notes if n.bar==bar and not n.grace and (q is None or n.at==q)]
        self.assertEqual(at('Harp',30)[-3:],[65,72,77])
        self.assertEqual(at('Harp',32)[0],36)
        self.assertIn(72,at('Violin 1',69))
        self.assertEqual(at('Violin 2',44),[63])
        self.assertIn(56,at('Violin 2',94))
        self.assertEqual(at('Contrabass 1',88),[29])
        self.assertEqual(at('Violin 2',49),[69])

    def test_the_tempo_breathes(self):
        """Very slow at first, flowing in the middle, and slower still at the end, but always slow."""
        bars = np.diff([self.piece.seconds(4*b) for b in range(104)])
        self.assertTrue((bars>2.7).all() and (bars<7.6).all())
        self.assertGreater(bars[1],1.6*bars[0])
        self.assertLess(bars[38:45].mean(),.75*bars[2:9].mean())
        self.assertLess(np.diff(np.log(bars[2:86])).max(),.45)

    def test_the_glissando(self):
        """Two octaves down in the first violins, from the note under a circle to middle C."""
        start = self.piece.seconds(4*71)
        fall = [n for n in self.parts['Violins'] if n.mark=='gliss']
        self.assertEqual((fall[0].pitch,fall[-1].pitch),(82,60))
        self.assertTrue(all(abs(a.end-b.start)<1e-6 for a,b in zip(fall,fall[1:])))
        self.assertTrue(start+1<fall[0].start and abs(fall[-1].end-self.piece.seconds(4*71+2))<1e-6)
        self.assertEqual({n.mark for n in self.parts['Violas'] if start<=n.start<start+2.5},{'','gliss'})
        line = [Note(0,1,72,60),Note(1,1.3,69,60,'gliss'),Note(1.3,1.6,65,60,'gliss'),Note(1.6,3,65,60)]
        self.assertEqual(sections.bowing(line,[60]*4)[1:3],['gliss','gliss'])

    def test_the_harp_rings_on(self):
        notes = self.written['Harp'].notes
        self.assertTrue(all(n.at+n.length<=4 for n in notes))
        self.assertGreater(np.median([float(n.length) for n in notes]),1)

    def test_loud_and_soft(self):
        """Fortissimo twice, forte in the middle, and hardly a breath at the end."""
        level = lambda bar: float(np.interp(self.piece.seconds(4*bar-1),*zip(*self.shapes['Cellos'])))
        self.assertTrue(all(level(b)>.95 for b in (30,31,95,96)))
        self.assertTrue(all(level(b)<.45 for b in (3,35,51,65,103)))
        self.assertTrue(all(.7<level(b)<.95 for b in (43,44)),[level(b) for b in (43,44)])

    def test_everyone_has_a_chair_and_the_midi_file_is_the_same(self):
        chairs = hall.seats(hall.cast(self.parts))
        self.assertEqual(sum(len(c) for c in chairs.values()) if isinstance(chairs,dict) else len(chairs),51)
        again = performance(self.piece.midi(self.parts,self.shapes))
        self.assertEqual({d:len(n) for d,n in again.items()},{d:len(n) for d,n in self.parts.items()})

if __name__=='__main__':
    unittest.main()
