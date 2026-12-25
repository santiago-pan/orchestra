"""Mendelssohn's Wedding March, written out from the printed full score."""
from collections import defaultdict
from fractions import Fraction
import unittest

import numpy as np

from scores import wedding
from scores.repertoire import PIECES
from src import hall
from src.shorthand import read

class WeddingMarchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['wedding-march'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.score = read(wedding.FILE)
        cls.written = {p.name:p for p in cls.score.parts}

    def tune(self, name, first, last=None):
        """The highest note at each place of these bars, without grace notes."""
        top = {}
        for n in self.written[name].notes:
            if first<=n.bar<=(last or first) and not n.grace:
                top[n.bar,n.at] = max(n.pitch,top.get((n.bar,n.at),0))
        return [top[k] for k in sorted(top)]

    def test_it_is_whole(self):
        short = {66:3,67:1,75:3,76:1}
        self.assertEqual(self.score.bars,[Fraction(short.get(b,4)) for b in range(1,155)])
        self.assertEqual(len(self.written),24)
        played = [b for _,a,_,z in wedding.ROUTE for b in range(a,z+1)]
        self.assertEqual(len(wedding.BARS),len(played)+1)
        self.assertEqual(self.piece.end,sum(self.score.bars[b-1] for b in played)-3)
        self.assertAlmostEqual(self.piece.duration,295.4,delta=.5)

    def test_every_bar_has_four_beats(self):
        """With the short bars and the repeats, too."""
        left = Fraction(3)
        for _,first,skip,last in wedding.ROUTE:
            for bar in range(first,last+1):
                left = (left+self.score.bars[bar-1]-(skip if bar==first else 0))%4
                self.assertEqual(left,3 if bar in (66,75) else 0,bar)

    def test_trumpets_begin_alone(self):
        sound = {name for name,p in self.written.items() for n in p.notes if n.bar<=4}
        self.assertEqual(sound,{'Trumpet 1','Trumpet 2','Trumpet 3'})
        self.assertEqual(self.tune('Trumpet 1',1),[60]*3)

    def test_the_march(self):
        """The best known bars, in flutes, oboes, clarinets and violins, and the same each time they return."""
        for name in ('Violin 1','Flute 1','Oboe 1'):
            self.assertEqual(self.tune(name,6),[84,83,78],name)
            self.assertEqual(self.tune(name,7),[81,79,77,74],name)
        for name in ('Violin 1','Flute 1','Oboe 1','Clarinet 1'):
            for again in (26,51,93):
                self.assertEqual(self.tune(name,6,7),self.tune(name,again,again+1),(name,again))

    def test_doubled_tunes_agree(self):
        """Parts that play a tune together were read from different staves. They must give the same notes."""
        same = lambda a,b,first,last: self.assertEqual([p%12 for p in self.tune(a,first,last)],[p%12 for p in self.tune(b,first,last)],(a,b,first))
        same('Violin 1','Oboe 1',59,65)
        same('Violin 1','Violoncello',60,64)
        same('Violin 1','Oboe 1',67,73)
        same('Violin 1','Oboe 1',18,25)
        same('Flute 1','Oboe 1',35,40)

    def test_only_these_notes_sound_together(self):
        """All that is heard on some beats. Any other note would be a misread one."""
        sound = defaultdict(set)
        for name,part in self.written.items():
            if name!='Cymbals':
                for n in part.notes:
                    for beat in range(4):
                        if not n.grace and n.at<=beat<n.at+n.length:
                            sound[n.bar,beat].add(n.pitch%12)
        self.assertEqual({k:sound[k] for k in CHORDS},CHORDS)

    def test_the_copies_are_like_the_print(self):
        """The bars that are not in the print have the notes of those they repeat. Only notes held from the bar before are not struck again."""
        notes = lambda p,b: sorted((n.at,n.pitch) for n in p.notes if n.bar==b)
        for copy,first in [*zip(range(139,144),(36,37,38,39,41)),*zip(range(144,147),(47,48,50)),*zip(range(147,155),range(121,129))]:
            for name,part in self.written.items():
                missing = set(notes(part,first))-set(notes(part,copy))
                self.assertLessEqual(set(notes(part,copy)),set(notes(part,first)),(name,copy))
                self.assertTrue(not missing or copy in (143,146) and {at for at,_ in missing}=={0},(name,copy,missing))

    def test_the_tempo(self):
        """It hardly changes until the coda, which is a little slower. The last chord is held."""
        order = [b for _,a,_,z in wedding.ROUTE for b in range(a,z+1)]
        size = np.array([float(self.score.bars[b-1]) for b in order])
        pace = 60*size/np.diff(wedding.BARS)
        middle = lambda a,b: float(np.median([p for p,bar in zip(pace,order) if a<=bar<=b]))
        for a,b in ((6,34),(35,50),(59,74),(77,116)):
            self.assertTrue(145<middle(a,b)<170,(a,b,middle(a,b)))
        self.assertTrue(120<middle(132,136)<145)
        self.assertGreater(wedding.BARS[-1]-wedding.BARS[-2],3)
        firsts = [t for t,first in self.piece.beats() if first]
        self.assertGreater(min(np.diff(firsts)),.3)

    def test_everyone_has_a_chair(self):
        hall.enter('berlin')
        self.addCleanup(hall.enter)
        chairs = hall.seats(hall.cast(self.parts))
        count = lambda desk: len({(s.x,s.y) for s in chairs if s.desk==desk})
        self.assertEqual([count(d) for d in ('Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet','Trombone','Tuba','Timpani','Cymbals')],[2,2,2,2,2,3,3,1,1,1])
        places = [(s.x,s.y) for s in chairs]
        self.assertGreater(min(np.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(places) for b in places[:i]),.5)

C,Cs,D,Ds,E,F,Fs,G,Gs,A,As,B = range(12)
CHORDS = {(6,0):{C,E,Fs,A},(6,2):{Ds,Fs,A,B},(7,2):{D,F,A},(8,2):{D,F,G,B},(9,0):{C,E,G},(18,0):{C,E,G},(24,2):{C,D,Fs,A},(30,0):{C,E,Fs,A},(32,2):{C,E,G},(35,0):{G,B},
    (37,2):{C,E,G},(40,0):{D,Fs,A},(42,0):{Ds,B},(43,2):{G,B},(50,0):{D,G,B},(60,2):{C,F,A},(65,1):{C,E,G,As},(66,0):{C,F,A},(75,0):{C,F,A},(80,0):{D,F,A},(85,0):{C,D,Fs,A},
    (92,0):{C,E,Fs,A},(101,0):{C,E,G},(109,0):{C,E,Fs,A},(116,2):{C,E,G},(121,0):{C,E,G,As},(123,0):{C,F,A},(125,0):{C,E,G},(133,0):{C,E,G},(138,0):{C,E,G}}

if __name__=='__main__':
    unittest.main()
