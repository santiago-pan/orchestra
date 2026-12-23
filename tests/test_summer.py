"""The LilyPond reader, and Vivaldi's Summer with its soloist and small string orchestra."""
from collections import Counter
from fractions import Fraction
import unittest

import numpy as np

from scores import summer
from scores.repertoire import PIECES
from src import hall
from src.lilypond import part, read

def one(music, **more):
    return part('Violin 1','{ \\clef violin \\key g \\minor \\time 3/4 '+music+' }',3,**more)[0].notes

class ReaderTests(unittest.TestCase):
    def test_relative_pitch_is_the_nearest_note(self):
        self.assertEqual([n.pitch for n in one("\\relative g' { g4 d' g, | f'8 g, ees'! d fis cis | }")],[67,74,67,77,67,75,74,78,73])
        # What follows a chord is near its lowest note.
        self.assertEqual([n.pitch for n in one("\\relative c' { <c g' e'>4 d2 }")],[60,67,76,62])
        self.assertEqual([n.pitch for n in one("g'4 a''' bes,")],[67,93,46])

    def test_ties_slurs_and_voices(self):
        notes = one("\\relative g' { g4 ( a) bes | c2. ~ | c4 r2 | }")
        self.assertEqual([(n.pitch,n.length,n.slurred) for n in notes],[(67,1,True),(69,1,False),(70,1,False),(72,4,False)])
        both = one("<< \\context Voice = Up { \\stemUp \\relative g' { g4 a g } } \\context Voice = Down { \\relative d' { d2. } } >>")
        self.assertEqual([(n.at,n.pitch) for n in both],[(0,62),(0,67),(1,69),(2,67)])

    def test_nothing_is_skipped_in_silence(self):
        for music in ("g'4 g' |","g'2. \\trill","g'4 h'2","<< { g'2. } { g'2 } >>","g'2. ("):
            with self.assertRaises((ValueError,IndexError),msg=music):
                one(music)
        with self.assertRaises(ValueError):
            one("g'2.",fixes=[('a','b')])

class SummerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piece = PIECES['summer'][1]()
        cls.parts, cls.shapes = cls.piece.score()

    def test_the_whole_movement(self):
        score = self.piece.scores[1]
        self.assertEqual((len(score.bars),set(score.bars)),(130,{Fraction(3)}))
        self.assertEqual(score.held,{(5,0,3)})
        self.assertTrue(150<self.piece.duration<175)
        # The highest and lowest notes of the solo
        pitches = [n.pitch for n in self.parts['Solo violin']]
        self.assertEqual((min(pitches),max(pitches)),(55,93))

    def test_unison_and_silence(self):
        at = lambda bar,beat=0: self.piece.seconds(self.piece.place(bar,beat))
        # Everybody has C at bar 85, with the misprint put right, and nobody plays in bar 5.
        for desk in ('Violins','Violins II','Violas','Cellos'):
            self.assertEqual({n.pitch%12 for n in self.parts[desk] if at(85)-.01<n.start<at(85,2.9)},{0},desk)
        for desk,notes in self.parts.items():
            self.assertFalse([n for n in notes if at(5)-.01<n.start<at(6)-.05],desk)
        # The violins fall silent under the solo.
        self.assertFalse([n for n in self.parts['Violins'] if at(75)<n.start<at(84)])
        # In a slur the bow does not leave the string.
        self.assertIn('slur',{n.mark for n in self.parts['Solo violin'] if at(74)<n.start<at(78)})

    def test_beats_are_stressed(self):
        at = lambda bar,beat: self.piece.seconds(self.piece.place(bar,beat))
        near = lambda t: next(n.velocity for n in self.parts['Solo violin'] if abs(n.start-t)<.004)
        self.assertGreater(near(at(2,0)),near(at(2,1)))
        self.assertGreater(near(at(2,1)),near(at(2,1.25)))

    def test_harpsichord_adds_no_harmony_of_its_own(self):
        score = summer.score()
        strings,keys = score.parts[:5],score.parts[-1]
        heard = {(n.bar,int(n.at)+k,n.pitch%12) for p in strings for n in p.notes for k in range(max(1,int(n.length)))}
        self.assertLessEqual({(n.bar,int(n.at),n.pitch%12) for n in keys.notes},heard)
        chords = Counter((n.bar,n.at) for n in keys.notes)
        self.assertFalse([b for (b,_),k in chords.items() if k>1 and b in summer.BARE])

    def test_seats(self):
        seats = hall.seats(self.parts,ensemble='strings')
        self.assertEqual(Counter(s.desk for s in seats),{'Violins':6,'Violins II':5,'Violas':4,'Cellos':3,'Double bass':1,'Solo violin':1,'Harpsichord':1})
        gaps = [np.hypot(a.x-b.x,a.y-b.y) for i,a in enumerate(seats) for b in seats[:i]]
        self.assertGreater(min(gaps),.75)
        stage = hall.stage(self.parts,[],ensemble='strings')
        self.assertEqual(set(stage['names']),set(self.parts))
        self.assertTrue(stage['conductor'])

if __name__=='__main__':
    unittest.main()
