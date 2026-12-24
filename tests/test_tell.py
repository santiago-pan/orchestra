"""The finale of Rossini's William Tell overture, corrected and completed from the printed score."""
from collections import defaultdict
from fractions import Fraction
import unittest

import numpy as np

from scores import tell
from scores.repertoire import PIECES
from src import hall
from src.score import KIT, performance

E,Fs,Gs,A,As,B,Cs,Ds = 4,6,8,9,10,11,1,3
# Half steps from the first note
CALL = [0,0,0,0,0,0, 0,-3,-7,-3,0,-3,0,5]
GALLOP = [0]*6+[5,7,9,0,0]+[0,0,0,5,9,9]+[7,4,0,0,0]

class TellTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['william-tell'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.written = {p.name:p for p in tell.score().parts}

    def tune(self, name, first, last):
        """The highest note at each place of these bars."""
        top = {}
        for n in self.written[name].notes:
            if first<=n.bar<=last:
                top[n.bar,n.at] = max(n.pitch,top.get((n.bar,n.at),0))
        return [top[k] for k in sorted(top)]

    def bar(self, name, number):
        return sorted((n.at,n.pitch,n.length) for n in self.written[name].notes if n.bar==number)

    def test_it_is_whole(self):
        self.assertEqual({n.bar for p in self.written.values() for n in p.notes}-set(range(tell.FIRST,tell.LAST+1)),set())
        self.assertEqual(len(self.written),26)
        self.assertEqual(len(tell.BARS),tell.LAST-tell.FIRST+2)
        self.assertEqual(self.piece.end,2*252)
        self.assertAlmostEqual(self.piece.duration,208.6,delta=.2)

    def test_the_call(self):
        """Trumpets in E alone, then horns below them."""
        self.assertEqual(self.tune('Trumpet 1',226,229),[71+s for s in CALL])
        self.assertEqual({p.name for p in self.written.values() for n in p.notes if n.bar<230},{'Trumpet 1','Trumpet 2'})

    def test_the_gallop(self):
        """Softly in the violins, then an octave higher with everyone, and at the end again."""
        for bar in (244,252,284,292,384):
            self.assertEqual(self.tune('Violin 1',bar,bar+3)[:len(GALLOP)],[59+s for s in GALLOP],bar)
        for name,home in (('Violin 1',71),('Flute',83),('Piccolo',95)):
            self.assertEqual(self.tune(name,392,395)[:len(GALLOP)],[home+s for s in GALLOP],name)

    def test_bars_that_were_corrected_from_the_print(self):
        first = lambda name,bar: [p for at,p,_ in self.bar(name,bar) if at<1.5]
        # Into the loud return: the violins begin on the low E, and the second violins run an octave below the first.
        self.assertEqual(self.tune('Violin 1',299,299),[64,68,64,76,78,80,81,83,85,87])
        self.assertEqual(self.tune('Violin 2',299,299),[64,64,64,64,66,68,69,71,73,75])
        for name in ('Violin 1','Violin 2'):
            self.assertEqual([(n.at,n.pitch,n.tremolo) for n in self.written[name].notes if n.bar==353],[(n.at,n.pitch,n.tremolo) for n in self.written[name].notes if n.bar==301])
        self.assertEqual(first('Violin 1',391),[64,68,64])
        self.assertEqual(first('Clarinet 1',391),[64,59,64])
        for bar in (409,433):
            self.assertEqual([self.bar(f'{x} {i}',bar)[0][1] for x in ('Clarinet','Trumpet') for i in (1,2)],[80,76,76,68],bar)

    def test_the_bars_that_the_typeset_score_leaves_out(self):
        """Bars 423 to 446 are 399 to 422 once more, for all who play."""
        for name in self.written:
            for bar in range(399,423):
                # A roll goes on over the bar line, so only the notes and their places are compared.
                a,b = ([(at,pitch) for at,pitch,_ in self.bar(name,x)] for x in (bar,bar+24))
                self.assertEqual(a,b,(name,bar))

    def test_corrections_from_the_print(self):
        pitches = lambda name,bar: [p for _,p,_ in self.bar(name,bar)]
        self.assertEqual(pitches('Viola',327),[51,56])
        self.assertEqual(pitches('Viola',330),[56,59,55,61])
        self.assertEqual(pitches('Violin 2',271),[73,66,64,76,76])
        self.assertEqual(self.bar('Horn 1',413),[(0,71,Fraction(5,2))])
        self.assertEqual(self.bar('Horn 1',413),self.bar('Horn 1',437))

    def test_only_these_notes_sound_together(self):
        """All that is heard at the start of these bars. Any other note would be a misread one."""
        sound = defaultdict(set)
        for name,part in self.written.items():
            if name not in KIT:
                for n in part.notes:
                    for k in range(int(n.length+n.at)//2+1):
                        if n.at<=2*k<n.at+n.length or (k==0 and n.at==0):
                            sound[n.bar+k].add(n.pitch%12)
        chords = {230:{E,Gs,B},240:{Ds,Fs,B},244:{E,Gs,B},247:{Ds,Fs,B},250:{Ds,Fs,A,B},260:{Cs,E,Gs},267:{Ds,Fs,B},300:{E,Gs,B},302:{Cs,E,A},304:{Ds,Fs,A,B},
            316:{Cs,E,Gs},318:{0,Ds,E,Fs,Gs},326:{Ds,Gs,B},328:{E,Gs,B},332:{Ds,Fs,A,B},334:{Cs,E,Fs,A},399:{E,Gs,B},411:{0,E,7},413:{E,Gs,B},
            417:{0,E,7,As},455:{Ds,Fs,A,B},461:{E,Gs,B},477:{E,Gs,B}}
        for bar,chord in chords.items():
            self.assertEqual(sound[bar],chord,bar)

    def test_silences(self):
        everyone = [n for p in self.written.values() for n in p.notes]
        self.assertFalse([n for n in everyone if n.bar==454])
        self.assertEqual({(n.at,n.length) for n in everyone if n.bar==477},{(0,Fraction(2))})
        a,b = self.piece.seconds(self.piece.place(454)),self.piece.seconds(self.piece.place(455))
        self.assertFalse([d for d,notes in self.parts.items() if any(a+.05<n.start<b-.05 for n in notes)])

    def test_a_steady_gallop(self):
        speed = 120/np.diff([self.piece.seconds(2*b) for b in range(253)])
        self.assertTrue(((speed[18:247]>140)&(speed[18:247]<158)).all())
        self.assertLess(speed[-1],115)
        self.assertTrue((abs(np.diff(speed[:247]))<6).all())

    def test_drums(self):
        """A roll over tied bars is one roll, and the players of the drums and cymbals strike together."""
        self.assertGreater(max(n.end-n.start for n in self.parts['Triangle'] if n.mark=='tremolo'),6)
        self.assertGreater(max(n.end-n.start for n in self.parts['Timpani'] if n.mark=='tremolo'),6)
        self.assertEqual([n.bar for n in self.written['Bass drum'].notes],[n.bar for n in self.written['Cymbals'].notes])
        again = performance(self.piece.midi(self.parts,self.shapes))
        self.assertEqual({d:len(n) for d,n in again.items()},{d:len(n) for d,n in self.parts.items()})

    def test_everyone_has_a_chair(self):
        chairs = hall.seats(hall.cast(self.parts))
        count = lambda desk: len({(s.x,s.y) for s in chairs if s.desk==desk})
        self.assertEqual([count(d) for d in ('Piccolo','Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet','Trombone','Timpani','Triangle','Bass drum','Cymbals')],
            [1,1,2,2,2,4,2,3,1,1,1,1])
        places = [(s.x,s.y) for s in chairs]
        self.assertGreater(min(np.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(places) for b in places[:i]),.5)

    def test_credit(self):
        for text in ('Max Wilkinson','CC BY 3.0','creativecommons.org/licenses/by/3.0','Changed'):
            self.assertIn(text,tell.CREDITS)

if __name__=='__main__':
    unittest.main()
