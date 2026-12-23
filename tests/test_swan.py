"""The Scene from Tchaikovsky's Swan Lake, with the slips in the engraving put right."""
from collections import defaultdict
from fractions import Fraction
import unittest

import numpy as np

from scores import swan
from scores.repertoire import PIECES
from src import hall
from src.musicxml import read
from src.score import performance

# The tune, from its first note, in half steps
THEME = [0,-7,-5,-4,-2,0,-4,0,-4,0,-7,-4,-7,-11,-4,-7]

class SwanLakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['swan-lake'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.written = {p.name:p for p in swan.score().parts}

    def line(self, name, first, last):
        return [n.pitch for n in sorted(self.written[name].notes,key=lambda n:(n.bar,n.at)) if first<=n.bar<=last]

    def test_it_is_whole(self):
        self.assertEqual(swan.score().bars,[Fraction(4)]*70)
        self.assertEqual(len(self.written),25)
        self.assertAlmostEqual(self.piece.duration,167.7,delta=.2)

    def test_the_tune(self):
        """The oboe has it first, twice. Then the four horns play it in unison."""
        self.assertEqual(self.line('Oboe 1',2,5)[:16],[78+s for s in THEME])
        self.assertEqual(self.line('Oboe 1',6,9)[:16],[78+s for s in THEME])
        for i in range(1,5):
            self.assertEqual(self.line(f'Horn {i}',19,22)[:16],[66+s for s in THEME])

    def test_every_slip_is_put_right_and_nothing_else(self):
        def notes(score):
            return {(swan.plain(p.name),n.bar,n.at,n.pitch) for p in score.parts for n in p.notes}
        file,ours = notes(read(swan.FILE)),notes(swan.score())
        self.assertEqual(file-ours,{(name,bar,at,wrong) for name,bar,at,wrong,_ in swan.SLIPS})
        self.assertLessEqual(ours-file,{(name,bar,at,right) for name,bar,at,_,right in swan.SLIPS})

    def test_only_these_notes_sound_together(self):
        """The chords of the loud bars. Any other note would be a misread one."""
        sound = defaultdict(set)
        for part in self.written.values():
            for n in part.notes:
                for beat in (0,2):
                    if n.at<=beat<n.at+n.length:
                        sound[n.bar,beat].add(n.pitch%12)
        C,Cs,D,E,F,Fs,G,Gs,As,B = 0,1,2,4,5,6,7,8,10,11
        for bar in (34,36,38,40,42):
            self.assertEqual(sound[bar,0],{C,E,G},bar)
        for bar in (35,37):
            self.assertEqual(sound[bar,0],{Cs,Fs,As},bar)
        for bar in (39,41):
            self.assertEqual(sound[bar,0],{Cs,E,Fs,G,B},bar)
            self.assertEqual(sound[bar,2],{Cs,E,Fs,As},bar)
        self.assertEqual(sound[44,0],{D,F,Gs,As})
        for bar in range(54,60):
            self.assertLessEqual(sound[bar,2],{B,D,Fs},bar)

    def test_the_strings_of_the_harp_ring(self):
        harp = self.written['Harp'].notes
        for n in harp:
            again = [o for o in harp if o.pitch==n.pitch and o.bar==n.bar and n.at<o.at<n.at+n.length]
            self.assertEqual(again,[],(n.bar,n.at,n.pitch))
        self.assertGreater(np.mean([float(n.length) for n in harp if n.bar<10]),.8)

    def test_it_hurries_to_the_top_and_dies_away(self):
        pace = 240/np.diff([self.piece.seconds(4*b) for b in range(71)])
        self.assertTrue(74<pace[:18].mean()<88)
        self.assertGreater(np.diff(pace[31:45]).min(),0)
        self.assertGreater(pace[46],2.2*pace[5])
        self.assertLess(np.diff(pace[65:70]).max(),0)

    def test_the_file_can_be_played_again(self):
        again = performance(self.piece.midi(self.parts,self.shapes))
        self.assertEqual({d:len(n) for d,n in again.items()},{d:len(n) for d,n in self.parts.items()})

    def test_everyone_has_a_chair(self):
        chairs = hall.seats(hall.cast(self.parts))
        count = lambda desk: len({(s.x,s.y) for s in chairs if s.desk==desk})
        self.assertEqual([count(d) for d in ('Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet','Trombone','Tuba','Timpani','Harp')],[2,2,2,2,4,2,3,1,1,1])
        places = [(s.x,s.y) for s in chairs]
        self.assertGreater(min(np.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(places) for b in places[:i]),.5)

if __name__=='__main__':
    unittest.main()
