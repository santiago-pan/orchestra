"""The last movement of Dvořák's symphony From the New World, corrected from the first edition."""
from collections import defaultdict
import unittest

import numpy as np

from scores import newworld
from scores.repertoire import PIECES
from src import hall

# The march, in half steps from its first note
MARCH = [0,2,3,2,0,0,0,-2,-5,-2,0]

class NewWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['new-world'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.score = newworld.score()
        cls.written = {p.name:p for p in cls.score.parts}

    def bar(self, name, number):
        return sorted((n.at,n.pitch,n.length) for n in self.written[name].notes if n.bar==number)

    def pitches(self, name, first, last=None):
        return [p for b in range(first,(last or first)+1) for _,p,_ in self.bar(name,b)]

    def test_it_is_whole(self):
        self.assertEqual(self.score.bars,[4]*348)
        self.assertEqual(len(self.written),24)
        self.assertEqual(self.score.route(),[(1,348)])
        self.assertEqual(len(newworld.BARS),349)
        self.assertEqual(self.piece.end,4*348)
        self.assertAlmostEqual(self.piece.duration,706.9,delta=.5)

    def test_the_march(self):
        """Trumpets and horns begin it. The violins answer, and near the end two horns remember it slowly."""
        for name,bar,home in (('Trumpet 1',10,64),('Violin 1',34,88)):
            self.assertEqual(self.pitches(name,bar,bar+3)[:11],[home+s for s in MARCH],name)
        self.assertEqual({tuple(self.pitches(f'Horn {i}',132,133)) for i in (1,2,3,4)},{(63,65,67,65,63,63)})
        self.assertEqual(self.pitches('Horn 1',321,322),[64,66,67,66,64,64])

    def test_one_cymbal_stroke(self):
        """The only one in the whole symphony. It rings on under the end of the dance."""
        self.assertEqual([(n.bar,n.at) for n in self.written['Cymbals'].notes if not any(o is not n and o.bar<n.bar for o in self.written['Cymbals'].notes)],[(64,2)])
        self.assertEqual(len(self.parts['Cymbals']),1)

    def test_corrections_from_the_print(self):
        self.assertEqual(self.pitches('Viola',35),[57,60,64,66,66,64,60,57])
        self.assertEqual(self.pitches('Viola',37),self.pitches('Viola',38))
        self.assertEqual(self.pitches('Horn 1',298)[-1],66)
        self.assertEqual(self.pitches('Violin 1',106)[4],71)
        self.assertEqual(self.pitches('Oboe 1',187),[76]*8)
        self.assertEqual([self.pitches(n,250)[-1] for n in ('Flute 1','Flute 2','Oboe 2')],[78,78,69])
        self.assertEqual({p%12 for p in self.pitches('Trumpet 2',337)},{4,5})
        self.assertEqual([self.pitches(n,305) for n in ('Trombone 1','Trombone 2')],[[64],[59]])
        # Cellos and basses play the bass of bars 100 to 105 an octave apart.
        self.assertEqual(self.pitches('Violoncello',100,105),[p+12 for p in self.pitches('Contrabass',100,105)])

    def test_only_these_notes_sound_together(self):
        """All that is heard on some beats, with the notes held from before. Any other note would be a misread one."""
        sound = defaultdict(set)
        for part in self.written.values():
            if part.name=='Cymbals':
                continue
            for n in part.notes:
                if n.grace:
                    continue
                begin = 4*(n.bar-1)+n.at
                for beat in range(int(np.ceil(begin)),int(np.ceil(begin+n.length))):
                    sound[beat//4+1,beat%4].add(n.pitch%12)
        got = {place:sound[place] for place in CHORDS}
        self.assertEqual(got,CHORDS)

    def test_the_tempo(self):
        """Fast, slower for the second theme, slower still before the last march, and very fast at the end."""
        pace = 240/np.diff(newworld.BARS)
        middle = lambda a,b: float(np.median(pace[a-1:b]))
        self.assertTrue(140<middle(10,43)<150)
        self.assertTrue(90<middle(251,270)<105)
        self.assertTrue(75<middle(327,336)<88)
        self.assertTrue(145<middle(337,347))
        self.assertGreater(newworld.BARS[-1]-newworld.BARS[-2],5)

    def test_the_last_chord_fades(self):
        """The winds hold it alone. The strings, trombones and timpani only strike it."""
        last = {p.name:max(n.length for n in p.notes if n.bar==348) for p in self.written.values() if any(n.bar==348 for n in p.notes)}
        self.assertEqual({k for k,v in last.items() if v==4},{f'{n} {i}' for n in ('Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet') for i in (1,2)}|{'Horn 3','Horn 4'})
        self.assertEqual(self.written['Flute 1'].signs[-1][3],'ppp')

    def test_everyone_has_a_chair(self):
        hall.enter('berlin')
        self.addCleanup(hall.enter)
        chairs = hall.seats(hall.cast(self.parts))
        count = lambda desk: len({(s.x,s.y) for s in chairs if s.desk==desk})
        self.assertEqual([count(d) for d in ('Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet','Trombone','Timpani','Cymbals','Harp')],[2,2,2,2,4,2,3,1,1,0])

E,Fs,G,Gs,A,As,B,C,Cs,D,Ds,F = 4,6,7,8,9,10,11,0,1,2,3,5
CHORDS = {(10,0):{E,G,B},(26,0):{Ds,Fs,B},(46,0):{D,Fs,A},(60,0):{Cs,E,G,As},(92,0):{D,G,B},(120,0):{D,G,B},(156,0):{C,F,A},(160,0):{Cs,Fs,As},(176,0):{Ds,G,As},
    (182,0):{Ds,Fs,As},(190,0):{C,Ds,Fs,A},(208,0):{C,E,G,B},(222,0):{C,E,G},(226,0):{Cs,E,Fs,As},(250,2):{E,Fs,A,B},(267,0):{E,Gs,B},(275,0):{Cs,E,G,As},(289,0):{C,E,G},
    (298,3):{Ds,Fs,B},(300,0):{D,F,As},(302,0):{Cs,F,Gs},(307,0):{E,G,B},(325,0):{E,G,B},(337,1):{C,D,E,F,Gs},(348,0):{E,Gs,B}}

if __name__=='__main__':
    unittest.main()
