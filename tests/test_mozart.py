"""The first movement of Mozart's Symphony No. 40, corrected and completed from the printed score."""
from collections import defaultdict
import unittest

import numpy as np

from scores import mozart
from scores.repertoire import PIECES
from src import hall

# Half steps from the note that is repeated: two short notes and a long one, three times, and a leap
SIGH = [1,0,0]*3+[8]

class MozartTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['mozart-40'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.score = mozart.score()
        cls.written = {p.name:p for p in cls.score.parts}

    def bar(self, name, number):
        return sorted((n.at,n.pitch,n.length) for n in self.written[name].notes if n.bar==number)

    def pitches(self, name, first, last=None):
        return [p for b in range(first,(last or first)+1) for _,p,_ in self.bar(name,b)]

    def level(self, name, bar):
        """The last sign for soft or loud at the beginning of this bar."""
        signs = [(s[0],s[1],s[3]) for s in self.written[name].signs if s[2]=='dynamic' and s[:2]<=(bar,0)]
        return max(signs)[2]

    def test_it_is_whole(self):
        self.assertEqual(self.score.bars,[4]*299)
        self.assertEqual(len(self.written),14)
        self.assertEqual(self.score.route(),[(1,100),(1,299)])
        self.assertEqual(len(mozart.BARS),400)
        self.assertEqual(self.piece.end,4*399)
        self.assertAlmostEqual(self.piece.duration,489.4,delta=.5)

    def test_the_tune(self):
        """The violas begin. The violins play in octaves, and again when the tune returns in bar 164."""
        self.assertEqual({p.name for p in self.written.values() for n in p.notes if n.bar==1 and n.at<3},{'Viola','Violoncello','Contrabass'})
        for bar in (1,164):
            for name,home in (('Violin 1',74),('Violin 2',62)):
                self.assertEqual([p for b in range(bar,bar+4) for at,p,_ in self.bar(name,b) if (b,at)>=(bar,3)][:10],[home+s for s in SIGH],(name,bar))

    def test_the_second_theme_turns_dark(self):
        """B flat major the first time, G minor when it returns."""
        self.assertEqual(self.pitches('Violin 1',44),[77,76])
        self.assertEqual(self.pitches('Violin 1',227),[74,73])
        self.assertEqual(self.pitches('Clarinet 1',45),[75,77,75,74,72])
        for name,home in (('Flute',84),('Oboe 1',72),('Bassoon 1',60)):
            self.assertEqual(self.pitches(name,228,229),[home+s for s in (0,2,0,-2,-3,-5)],name)

    def test_corrections_from_the_print(self):
        for bar in (8,171):
            self.assertEqual({p for at,p,_ in self.bar('Viola',bar) if at==1},{60,69})
        self.assertEqual([self.pitches(n,45) for n in ('Viola','Violoncello')],[[57],[53]])
        self.assertEqual(self.pitches('Violin 1',206),[56,75,80,84])
        self.assertEqual(set(self.pitches('Violin 1',245)),{68,80})
        self.assertEqual(self.pitches('Violin 2',114)[3],59)
        self.assertEqual([self.pitches('Viola',b)[0] for b in (273,274,275,276)],[55,60,62,55])
        # The first violins and the second play the same notes an octave apart here.
        self.assertEqual(self.pitches('Violin 1',282,284),[p+12 for p in self.pitches('Violin 2',282,284)])

    def test_soft_and_loud_reach_everyone(self):
        """A sign between two staves, or for two players, was easily given to one of them only."""
        for bar,loud in ((9,False),(24,False),(30,True),(56,False),(78,True),(86,True),(110,False),(125,True),(170,False),(188,False),(200,True),(230,False),(243,False),(250,True),(266,True),(279,True),(298,True)):
            for name in self.written:
                if any(n.bar==bar for n in self.written[name].notes):
                    self.assertEqual(self.level(name,bar),'f' if loud else 'p',(name,bar))

    def test_only_these_notes_sound_together(self):
        """All that is heard on some beats, with the notes held from before. Any other note would be a misread one."""
        sound = defaultdict(set)
        for part in self.written.values():
            for n in part.notes:
                begin = 4*(n.bar-1)+n.at
                for beat in range(int(np.ceil(begin)),int(np.ceil(begin+n.length))):
                    sound[beat//4+1,beat%4].add(n.pitch%12)
        C,Cs,D,Eb,E,F,Fs,G,Ab,A,Bb,B = range(12)
        for place,chord in {(1,0):{G,Bb},(20,0):{D,Fs,A},(28,0):{D,F,Bb},(42,0):{F,A,C},(88,0):{Bb,D,F},(99,0):{Bb,D,F},(100,0):{D,Fs,A,C},(101,0):{G,Bb,D},
                (138,0):{A,Cs,E},(183,0):{D,Fs,A},(273,0):{G,B,D,F},(274,0):{C,Eb,G},(276,0):{G,Bb,D},(297,0):{G,Bb,D},(299,0):{G,Bb,D}}.items():
            self.assertEqual(sound[place],chord,place)

    def test_the_tempo(self):
        """Very fast, two beats to a bar, and hardly ever changing."""
        pace = 120/np.diff(mozart.BARS)
        self.assertTrue(92<pace[:-2].min() and pace.max()<104)
        firsts = [t for t,first in self.piece.beats() if first]
        self.assertEqual(len(self.piece.beats()),2*len(firsts))

    def test_everyone_has_a_chair(self):
        hall.enter('vienna')
        self.addCleanup(hall.enter)
        chairs = hall.seats(hall.cast(self.parts))
        count = lambda desk: len({(s.x,s.y) for s in chairs if s.desk==desk})
        self.assertEqual([count(d) for d in ('Flute','Oboe','Clarinet','Bassoon','Horn','Timpani','Trumpet')],[1,2,2,2,2,0,0])

if __name__=='__main__':
    unittest.main()
