"""The shorthand for scores written out by hand, and the whole of Grieg's Morning Mood."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

import numpy as np

from scores import grieg
from scores.repertoire import PIECES
from src import hall
from src.shorthand import read

def written(text):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/'a.txt'
        path.write_text(text)
        return read(path)

def line(bars, head='= Violin 1 | 0 | f c g d'):
    return written(head+'\n'+bars).parts[0]

class ShorthandTests(unittest.TestCase):
    def test_pitches_follow_the_key_and_the_nearest_note(self):
        self.assertEqual([n.pitch for n in line('1 b4 g f e f g').notes],[71,68,66,64,66,68])
        self.assertEqual([n.pitch for n in line('1 bb4 bn4 b#4 b d6 c').notes],[70,71,72,71,87,85])
        self.assertEqual([n.pitch for n in line('1 f##4:6','= Clarinet 1 | -3 | f').notes],[64])

    def test_lengths_slurs_and_graces(self):
        notes = line('1 (b4 ^g4 ^a4 g4 f [e f g f g:1])').notes
        self.assertEqual([n.length for n in notes if not n.grace],[Fraction(1,2)]*3+[Fraction(1,4)]*4+[Fraction(1,2)])
        self.assertEqual([n.pitch for n in notes if n.grace],[68,69])
        self.assertEqual([n.slurred for n in notes][-2:],[True,False])

    def test_two_players_share_a_staff(self):
        s = written('= Oboe 1+2 | 0 | f c g d\n1 b4/g4:3 a4:3')
        self.assertEqual([[n.pitch for n in p.notes] for p in s.parts],[[71,69],[68,69]])
        # A string section plays both.
        self.assertEqual(sorted(n.pitch for n in line('1 b4/g4:6').notes),[68,71])
        self.assertEqual(sorted(n.pitch for n in line('1 e5/b4/g4/b3:6').notes),[59,68,71,76])

    def test_ties_join_over_the_bar(self):
        notes = line('1 b4/g4:6~\n2 b4/g4:3 b4:3').notes
        self.assertEqual([(n.pitch,n.length) for n in sorted(notes,key=lambda n:(n.bar,n.at,n.pitch))],[(68,Fraction(9,2)),(71,Fraction(9,2)),(71,Fraction(3,2))])

    def test_signs(self):
        part = line('1 !p !< b4:3 !> g4:3 !.\n2 !piùf !dim b4:6')
        self.assertEqual(part.signs,[(1,0,'dynamic','p'),(1,0,'wedge','crescendo'),(1,Fraction(3,2),'wedge','stop'),(1,Fraction(3,2),'wedge','diminuendo'),
            (1,3,'wedge','stop'),(2,0,'dynamic','più f'),(2,0,'words','dim.')])

    def test_other_time_signatures(self):
        s = written('time 4/4\n= Violin 1 | 0 | f c\n1 !fff b4:8')
        self.assertEqual((s.bars,s.parts[0].signs),([4],[(1,0,'dynamic','fff')]))
        with self.assertRaises(ValueError):
            written('time 4/4\n= Violin 1 | 0 | f c\n1 b4:6')

    def test_plucked_bowed_and_repeated(self):
        self.assertEqual([n.pizzicato for n in line('1 pizz b4:2 arco a4:2 g4:2').notes],[True,False,False])
        self.assertEqual([n.tremolo for n in line('1 sixteenths b4:2 ^a4 g4:4\n2 b4:6').notes],[Fraction(1,4),None,Fraction(1,4),None])

    def test_bars_can_be_copied(self):
        part = line('1 !f b4:6\n2 (a4:3 g4:3)\n3-4 = 1-2\n5 = 2')
        self.assertEqual([(n.bar,n.pitch,n.slurred) for n in part.notes],[(1,71,False),(2,69,True),(2,68,False),(3,71,False),(4,69,True),(4,68,False),(5,69,True),(5,68,False)])
        self.assertEqual([s[0] for s in part.signs],[1,3])

    def test_the_time_changes_and_bars_repeat(self):
        s = written('time 2/4\ntime 3/4 from 3\nrepeat 1-2\n= Violin 1 | 0 |\n1-2 b4:4\n3 b4:6~\n4 b4:6')
        self.assertEqual(s.bars,[2,2,3,3])
        self.assertEqual(s.route(),[(1,2),(1,4)])
        self.assertEqual([n.length for n in s.parts[0].notes],[2,2,6])
        with self.assertRaises(ValueError):
            written('time 2/4\ntime 3/4 from 2\n= Violin 1 | 0 |\n1-2 b4:4')

    def test_strokes_and_short_rests(self):
        notes = line('1 b4*3 a4:2*4 r:.5 g4:.5 f4:2').notes
        self.assertEqual([n.tremolo for n in notes],[Fraction(1,6),Fraction(1,4),None,None])
        self.assertEqual([n.at for n in notes],[0,Fraction(1,2),Fraction(7,4),2])

    def test_signs_inside_a_long_note(self):
        part = line('1 !pp !<@1 !>@3.5 b4:6 !.')
        self.assertEqual([x for x in part.signs if x[2]=='wedge'],[(1,Fraction(1,2),'wedge','crescendo'),(1,Fraction(7,4),'wedge','stop'),
            (1,Fraction(7,4),'wedge','diminuendo'),(1,3,'wedge','stop')])

    def test_rests_in_triplets_and_wide_chords(self):
        self.assertEqual([n.at for n in line('1 r:2/3 b4:2/3 a4:2/3 g4:4').notes],[Fraction(1,3),Fraction(2,3),1])
        self.assertEqual(len(line('1 c2/g2/c3/e3/g3/c4/e4/g4:6').notes),8)

    def test_mistakes_are_refused(self):
        for bars in ('1 b4:5','1 b4:7','1 h4:6','1 b:6','1 b4:6~','1 b4:6~\n2 a4:6','1 (b4:6\n3 b4:6','1 b4:6)','1 b4:6\n1 b4:6','1 !loud b4:6','1 b4:6x','1 b4:6\n2-3 = 1','1 b4:6\n3 = 2'):
            with self.assertRaises(ValueError,msg=bars):
                line(bars)

class MorningMoodTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['morning-mood'][1]()
        cls.parts,cls.shapes = cls.piece.score()
        cls.written = {p.name:p for p in grieg.score().parts}

    def tune(self, name, bar):
        return [n.pitch for n in self.written[name].notes if n.bar==bar and not n.grace]

    def test_it_is_whole(self):
        self.assertEqual(len(grieg.score().bars),87)
        self.assertEqual(len(self.written),20)
        self.assertAlmostEqual(self.piece.duration,232.75,delta=.1)

    def test_phrases_close_in_their_key(self):
        closes = {('Flute 1',4):[83,80,78,76],('Oboe 1',8):[75,72,70,68],('Flute 1',12):[87,84,82,80],('Oboe 1',16):[78,75,73,71],
            ('Violin 1',24):[85,81,80,78],('Violin 2',24):[85,81,80,78],('Viola',24):[73,69,68,66],('Violoncello',24):[61,57,56,54]}
        for (name,bar),pitches in closes.items():
            self.assertEqual(self.tune(name,bar),pitches,(name,bar))

    def test_the_chord_before_the_sunrise(self):
        # B, D sharp and A, with nobody on G sharp
        held = {n.pitch%12 for name in ('Violin 1','Violin 2','Viola','Violoncello','Bassoon 1','Bassoon 2') for n in self.written[name].notes if n.bar==20}
        self.assertEqual(held,{11,3,9})

    def test_held_notes_clash_only_where_printed(self):
        """Half steps between long notes, each of them in the print and in the recording. Any other would be a misread note."""
        sound = defaultdict(set)
        for part in self.written.values():
            for n in part.notes:
                if n.length>=Fraction(3,2):
                    a = 3*(n.bar-1)+n.at
                    for step in range(int(a*2),int((a+n.length)*2)):
                        sound[step].add(n.pitch%12)
        clash = {step//6+1 for step,s in sound.items() if any((p+1)%12 in s for p in s)}
        self.assertEqual(clash,{29,32,40,66,70})

    def test_timing_follows_the_recording(self):
        for bar,second in ((1,.15),(5,9.91),(21,50.20),(50,123.47),(85,218.07)):
            self.assertAlmostEqual(self.piece.seconds(3*(bar-1))-self.piece.seconds(0)+.15,second,delta=.01)
        lengths = np.diff([self.piece.seconds(3*b) for b in range(87)])
        self.assertTrue(((lengths>2.2)&(lengths<3.6)).all())

    def test_four_horns_have_four_chairs(self):
        chairs = [s for s in hall.seats(hall.cast(self.parts)) if s.desk=='Horn']
        self.assertEqual(len({(s.x,s.y) for s in chairs}),4)

if __name__=='__main__':
    unittest.main()
