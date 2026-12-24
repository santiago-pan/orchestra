"""The Blue Danube, written out from the printed full score."""
from collections import defaultdict
from fractions import Fraction
import unittest

import numpy as np

from scores import danube
from scores.repertoire import PIECES
from src import hall
from src.score import KIT, performance
from src.shorthand import read

# The first waltz: up the chord of D and on to the fifth, which stays
RISE = [0,4,7]

class DanubeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['blue-danube'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.score = read(danube.FILE)
        cls.written = {p.name:p for p in cls.score.parts}

    def tune(self, name, first, last):
        """The highest note at each place of these bars, without grace notes."""
        top = {}
        for n in self.written[name].notes:
            if first<=n.bar<=last and not n.grace:
                top[n.bar,n.at] = max(n.pitch,top.get((n.bar,n.at),0))
        return [top[k] for k in sorted(top)]

    def test_it_is_whole(self):
        short = {98:2,99:1,117:2,134:1,276:2,277:1,425:2}
        self.assertEqual(self.score.bars,[Fraction(short.get(b,3)) for b in range(1,426)])
        self.assertEqual(len(self.written),27)
        self.assertEqual(self.piece.end,sum(self.score.bars[b-1] for _,a,_,z in danube.ROUTE for b in range(a,z+1)))
        self.assertAlmostEqual(self.piece.duration,579.3,delta=1)

    def test_every_waltz_starts_on_its_upbeat(self):
        """With the short bars and the repeats, every other bar still has three beats."""
        size,left = self.score.bars,Fraction(0)
        for _,first,_,last in danube.ROUTE:
            for bar in range(first,last+1):
                left = (left+size[bar-1])%3
                self.assertIn((bar,left),{(b,Fraction(2)) for b in (117,276,425)}|{(bar,Fraction(0))})
        self.assertEqual(left,0)

    def test_the_first_waltz(self):
        """Horn, bassoon and cellos rise three times, and the coda brings the tune back unchanged."""
        for name,home in (('Horn 1',62),('Bassoon 1',50),('Violoncello',50),('Violin I',62)):
            self.assertEqual(self.tune(name,45,45),[home+s for s in RISE],name)
            self.assertEqual(self.tune(name,49,49),[home+s for s in RISE],name)
            self.assertEqual(self.tune(name,353,353),[home+s for s in RISE],name)
        for name in ('Violin I','Flute 1','Clarinet 1','Horn 1'):
            self.assertEqual(self.tune(name,45,58),self.tune(name,353,366),name)

    def test_the_introduction_and_the_farewell(self):
        """The horn has the tune before anybody else, and again at the end with the cellos."""
        self.assertEqual(self.tune('Horn 1',2,3)[:3],[57,61,64])
        for name,home in (('Horn 1',62),('Violoncello',62)):
            self.assertEqual(self.tune(name,385,386)[:4],[home,home+4,home+7,home+7],name)

    def test_doubled_tunes_agree(self):
        """Parts that play a tune together were read from different staves. They must give the same notes."""
        same = lambda a,b,first,last: self.assertEqual([p%12 for p in self.tune(a,first,last)],[p%12 for p in self.tune(b,first,last)],(a,b,first))
        same('Violin I','Violoncello',174,175)
        same('Violin I','Clarinet 1',160,161)
        same('Violin I','Flute 1',269,272)
        same('Violin I','Flute 1',378,383)
        same('Violin I','Violin II',414,421)

    def test_only_these_notes_sound_together(self):
        """All that is heard on some beats. Any other note would be a misread one."""
        sound = defaultdict(set)
        for name,part in self.written.items():
            if name not in KIT:
                for n in part.notes:
                    for beat in range(3):
                        if not n.grace and n.at<=beat<n.at+n.length:
                            sound[n.bar,beat].add(n.pitch%12)
        C,Cs,D,Ds,E,F,Fs,G,Gs,A,As,B = range(12)
        chords = {(1,0):{Cs,E,A},(45,0):{D},(46,0):{D,Fs,A},(47,1):{D,Fs,A},(50,0):{Cs,E,G,A},(54,1):{Cs,G,A,B},(75,0):{Cs,E,G,A,B},(76,0):{D,Fs,A},
            (98,0):{Cs,E,A},(117,0):{D,Fs,A},(169,0):{D,G,B},(211,0):{C,F,A},(276,0):{Cs,E,A},(346,1):{E,G,A},(384,0):set(),
            (402,1):{C,D,Fs,A},(418,0):{D,E,Fs,A},(422,0):{D,Fs,A},(423,0):{D,Fs,A},(424,0):{D}}
        for place,chord in chords.items():
            self.assertEqual(sound[place],chord,place)

    def test_the_second_beat_is_early(self):
        """Only in the accompaniment, and only by a little."""
        played = {p.name:p for p in danube.score().parts}
        moved = [n for p in played.values() for n in p.notes if n.at==1-danube.SWAY]
        self.assertGreater(len(moved),1000)
        self.assertEqual({n.length for n in moved},{1+danube.SWAY})
        self.assertEqual([(n.bar,n.at,n.length,n.pitch) for n in played['Violin I'].notes],[(n.bar,n.at,n.length,n.pitch) for n in self.written['Violin I'].notes])

    def test_the_harp_rings(self):
        """Its low notes begin with the runs above them and last through the bar."""
        low = [n for p in danube.score().parts if p.name=='Harp' for n in p.notes if n.bar==118 and n.pitch<=60 and n.at==0]
        self.assertGreaterEqual(len(low),2)
        self.assertEqual({n.length for n in low if n.pitch<57},{3})

    def test_the_tempo_of_a_waltz(self):
        """About a second a bar. It waits before the first waltz and before the last chord."""
        pace = lambda bar,time=1: self.piece.seconds(self.piece.place(bar,3,2,time))-self.piece.seconds(self.piece.place(bar,0,2,time))
        for bar in (60,85,105,125,140,158,180,200,230,255,300,365,390):
            self.assertTrue(.75<pace(bar)<1.15,(bar,pace(bar)))
        self.assertGreater(pace(45),2)
        self.assertLess(pace(45,2),pace(45))
        self.assertGreater(pace(424),2.5)
        firsts = [t for t,first in self.piece.beats() if first]
        self.assertGreater(min(np.diff(firsts)),.6)

    def test_the_tuba_shares_a_channel(self):
        """There are fifteen MIDI channels for sixteen kinds of instrument. Nothing is lost."""
        again = performance(self.piece.midi(self.parts,self.shapes))
        self.assertEqual({d:len(n) for d,n in again.items()},{d:len(n) for d,n in self.parts.items()})

    def test_everyone_has_a_chair(self):
        hall.enter('vienna')
        self.addCleanup(hall.enter)
        chairs = hall.seats(hall.cast(self.parts))
        count = lambda desk: len({(s.x,s.y) for s in chairs if s.desk==desk})
        self.assertEqual([count(d) for d in ('Piccolo','Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet','Trombone','Tuba','Timpani','Triangle','Snare drum','Bass drum','Harp')],
            [1,2,2,2,2,4,2,1,1,1,1,1,1,1])
        self.assertLessEqual(max(s.y for s in chairs),hall.HOUSES['vienna'].depth)
        places = [(s.x,s.y) for s in chairs]
        self.assertGreater(min(np.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(places) for b in places[:i]),.5)

if __name__=='__main__':
    unittest.main()
