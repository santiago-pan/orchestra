"""The Prelude to Bizet's Carmen, written out from the first printed score."""
from collections import defaultdict
from fractions import Fraction
import unittest

import numpy as np

from scores import carmen
from scores.repertoire import PIECES
from src import hall
from src.score import KIT, performance

# Half steps from the first note: the bullring, the Toreador song and fate
BULLRING = [0,0,0,0,-5,-7,-5, 0,0,0,0,2,4,2, 0,0,0,2,0,-1,0]
TOREADOR = [0,2,0,-3,-3,-2,-3,-5,-3,-2,-3]
FATE = [0,-1,-4,-1,-5, -5,-6,-9,-6,-10]

class CarmenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['carmen'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.written = {p.name:p for p in carmen.score().parts}

    def tune(self, name, first, last):
        """The highest note at each place of these bars."""
        top = {}
        for n in self.written[name].notes:
            if first<=n.bar<=last:
                key = (n.bar,n.at,not n.grace)
                top[key] = max(n.pitch,top.get(key,0))
        return [top[k] for k in sorted(top)]

    def test_it_is_whole(self):
        score = carmen.score()
        self.assertEqual(score.bars,[Fraction(2)]*120+[Fraction(3)]*28)
        self.assertEqual(len(self.written),27)
        self.assertEqual(score.route(),[(1,16),(1,148)])
        self.assertEqual(self.piece.end,2*136+3*28)
        self.assertAlmostEqual(self.piece.duration,217.6,delta=.2)

    def test_the_bullring(self):
        for name,home in (('Piccolo',93),('Flute 1',81),('Oboe 1',81),('Clarinet 1',69),('Violin 1',81),('Violin 2',69)):
            for bar in (1,9,101,109):
                if (name,bar) not in (('Clarinet 1',101),('Violin 2',101)):  # A chord above the tune
                    self.assertEqual(self.tune(name,bar,bar+2),[home+s for s in BULLRING],(name,bar))

    def test_the_toreador_song(self):
        """Three octaves of strings, first softly and then with the winds."""
        for name,home in (('Violin 1',72),('Violin 2',72),('Viola',60),('Violoncello',60)):
            self.assertEqual(self.tune(name,55,58),[home+s for s in TOREADOR],name)
        for name in ('Flute 1','Oboe 1','Violin 1'):
            self.assertEqual(self.tune(name,80,82),[81,81,82,81,79,81,82,81],name)

    def test_fate(self):
        """The same five notes four steps lower each time, from low clarinet, bassoon, cornet and cellos in unison."""
        for name in ('Clarinet 1','Bassoon 1','Trumpet 1','Violoncello'):
            self.assertEqual(self.tune(name,123,126),[62+s for s in FATE],name)
            self.assertEqual(self.tune(name,131,134),[65+s for s in FATE],name)

    def test_only_these_notes_sound_together(self):
        """All that is heard on the beats of the loud bars. Any other note would be a misread one."""
        sound = defaultdict(set)
        for name,part in self.written.items():
            if name not in KIT:
                for n in part.notes:
                    for beat in range(3):
                        if not n.grace and n.at<=beat<n.at+n.length:
                            sound[n.bar,beat].add(n.pitch%12)
        C,Cs,D,Ds,E,F,Fs,G,Gs,A,As,B = range(12)
        chords = {(1,0):{A},(1,1):{E,A},(3,1):{E,Gs,B},(4,0):{Fs,A,B},(4,1):{E,B},(5,0):{D,A},(5,1):{D,A},(7,1):{Gs,A,B},(8,0):{Cs,E,Gs},(8,1):{E,Gs},
            (13,0):{C,E},(13,1):{C,E,G},(15,0):{E},(15,1):{D,E,Gs},(25,0):{D},(25,1):{D,E},(28,1):{Cs,Gs},(51,0):{C,F,A},(59,0):{D,F,G,As},(62,0):{C,E,G},
            (79,0):{C,F,A},(80,1):{C,F,A},(86,0):{C,E,G},(98,0):{E},(115,1):{C,E,G},(117,0):{E},(119,0):{Cs,E,A},(119,1):{A},(121,0):{D,F,A},(125,0):{D,F,A,B},
            (133,0):{C,D,F,Gs},(140,2):{Ds,G,As},(142,2):{C,F,A},(143,0):{C,Ds,Fs,A},(145,1):{C,Ds,A},(147,0):{Cs,E,G,As}}
        for place,chord in chords.items():
            self.assertEqual(sound[place],chord,place)

    def test_silences(self):
        """Nobody plays in bar 120, nor after the last chord."""
        everyone = [n for p in self.written.values() for n in p.notes]
        self.assertFalse([n for n in everyone if n.bar in (120,148)])
        self.assertEqual({(n.at,n.length) for n in everyone if n.bar==147},{(0,Fraction(1,2))})
        a,b = self.piece.seconds(270),self.piece.seconds(272)
        self.assertAlmostEqual(b-a,carmen.SILENCE,places=2)
        self.assertFalse([d for d,notes in self.parts.items() if any(a<n.start+.2<b for n in notes)])

    def test_a_fast_part_and_a_slow_one(self):
        fast = 120/np.diff([self.piece.seconds(2*b) for b in range(136)])
        self.assertTrue(122<fast.min() and fast.max()<140)
        slow = 180/np.diff([self.piece.seconds(272+3*b) for b in range(28)])
        self.assertTrue((abs(slow[:22]-58)<.1).all())
        self.assertTrue(((slow>52)&(slow<63)).all())
        strong = [i for i,(_,first) in enumerate(self.piece.beats()) if first]
        self.assertEqual([b-a for a,b in zip(strong,strong[1:])],[2]*136+[3]*27)

    def test_trills_begin_on_the_written_note_and_grow(self):
        a,b = self.piece.seconds(self.piece.place(31)),self.piece.seconds(self.piece.place(35))
        trill = sorted((n for n in self.parts['Flute'] if a-1e-6<=n.start<b-1e-6),key=lambda n:n.start)
        self.assertEqual([n.pitch for n in trill[-3:]],[92,90,92])
        self.assertEqual({n.pitch for n in trill[:-2]},{92,93})
        self.assertEqual(trill[0].pitch,92)
        self.assertGreater(trill[-1].velocity,1.5*trill[0].velocity)

    def test_triangle_drum_and_cymbals(self):
        self.assertGreater(max(n.end-n.start for n in self.parts['Triangle'] if n.mark=='tremolo'),3)
        self.assertEqual(len(self.parts['Cymbals']),len(self.parts['Bass drum'])+4)
        again = performance(self.piece.midi(self.parts,self.shapes))
        self.assertEqual({d:len(n) for d,n in again.items()},{d:len(n) for d,n in self.parts.items()})

    def test_everyone_has_a_chair(self):
        chairs = hall.seats(hall.cast(self.parts))
        count = lambda desk: len({(s.x,s.y) for s in chairs if s.desk==desk})
        self.assertEqual([count(d) for d in ('Piccolo','Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet','Trombone','Timpani','Triangle','Bass drum','Cymbals','Harp')],
            [1,1,2,2,2,4,2,3,1,1,1,1,1])
        places = [(s.x,s.y) for s in chairs]
        self.assertGreater(min(np.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(places) for b in places[:i]),.5)

if __name__=='__main__':
    unittest.main()
