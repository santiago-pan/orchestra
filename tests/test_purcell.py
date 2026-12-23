"""The two Purcell pieces against their sources: the Ground from print, the winter scene from Malahieude's engraving."""
from collections import Counter
from fractions import Fraction
import re
import unittest

import numpy as np

from scores import cold, ground, winter
from src.lilypond import english
from src.score import performance

class EnglishTests(unittest.TestCase):
    def test_names_lengths_and_upbeat(self):
        part,begin,end = english('x','\\version "2"\n\\relative c\'\' { \\partial 4 g8\\p r ef4 ~ ef8[ fs b! bf] af 4 | % f2\n R1*3/4 }',4)
        self.assertEqual((begin,end),(-1,7))
        self.assertEqual([(n.bar,n.at,n.pitch,n.length) for n in part.notes],
            [(0,3,67,.5),(1,0,63,1.5),(1,1.5,66,.5),(1,2,71,.5),(1,2.5,70,.5),(1,3,68,1)])

    def test_unknown_things_are_refused(self):
        for music in ('g4 \\trill','g4 h4','g4 (','g4 ~'):
            with self.assertRaises((ValueError,KeyError,IndexError),msg=music):
                english('x','\\relative c\'\' { '+music+' }',4)

class GroundTests(unittest.TestCase):
    def test_all_39_bars(self):
        self.assertEqual(len(ground.UPPER),39)
        for bar in ground.UPPER:
            self.assertEqual(sum(int(re.search(r'\d+',t)[0]) for t in bar),32,bar)
        # Seven half bars of ground, eleven times and one half bar more, fill the piece exactly.
        self.assertEqual(ground.END,16*(7*11+1))

    def test_theme_always_over_the_same_bass(self):
        cello = ground.score()['Cello']
        for bar in (4,11,18,25,32,39):
            first = 32*(bar-1)
            bass = [n.pitch for n in cello if first<=n.start<first+16]
            self.assertEqual([p%12 for p in bass][:4],[0,3,5,7],bar)

    def test_the_theme_returns_unchanged(self):
        bars = [' '.join(b) for b in ground.UPPER]
        for bar in (9,16,23,30,37):
            self.assertEqual(bars[bar-1],bars[1])
            self.assertEqual(bars[bar],bars[2])
        self.assertTrue(bars[13].startswith('F4 E2 D2'))

class WinterTests(unittest.TestCase):
    def test_every_part_is_as_long_as_its_number(self):
        lengths = {name:(Fraction(n.begin),Fraction(n.end)) for name,n in winter.NUMBERS.items()}
        self.assertEqual(lengths,{'A':(0,96),'C':(0,284),'E':(-4,196),'G':(-Fraction(1,2),204),'H':(0,302)})

    def test_the_genius_sings_what_we_had_from_the_piano_score(self):
        # Bar 30 has a D flat where the piano reduction of 1843 has a D.
        new = [(h,p) for h,_,p in winter.held(winter.NUMBERS['C'].parts['nggenius'],1000)]
        old = winter.cold_whole.score()
        old = [(n.start,n.pitch) for n in old['Cellos'] if n.mark not in ('pizzicato','tremolo') and n.start<280]
        self.assertGreater(len(old),25)
        self.assertEqual(set(old)-set(new),{(236,62)})
        self.assertIn((236,61),new)

    def test_the_strings_play_every_note(self):
        parts = winter.score()
        for part,desk in (('violonI','Violins'),('violonII','Violins II'),('viola','Violas')):
            for name,n in winter.NUMBERS.items():
                if part not in n.parts:
                    continue
                origin = winter.ORIGIN[name]
                played = [x for x in parts[desk] if origin+n.begin<=x.start<origin+n.end]
                for h,length,p in n.parts[part]:
                    middle = origin+h+min(.1,length/4)
                    self.assertTrue(any(x.pitch==p and x.start<=middle<x.end for x in played),(name,part,h,p))

    def test_the_cold_people_double_the_strings(self):
        n = winter.NUMBERS['H']
        for part in winter.SINGERS:
            self.assertLessEqual(max(h+length for h,length,_ in n.parts[part]),8*24)
            wrong = [(int(h//8)+1,p) for h,_,p in n.parts[part]
                     if p%12 not in {q%12 for k in ('violonI','violonII','viola','continuo') for a,l,q in n.parts[k] if a<=h<a+l}]
            self.assertLess(len(wrong),6,wrong)

    def test_time_never_stops_or_turns_back(self):
        self.assertTrue((np.diff(winter.PLACES)>0).all() and (np.diff(winter.CLOCK)>0).all())
        for desk,notes in winter.score().items():
            self.assertTrue(all(n.end>n.start for n in notes),desk)
        beats = [t for t,_ in winter.beats()]
        self.assertTrue((np.diff(beats)>.4).all())
        self.assertEqual([t for t,_ in winter.chapters()],sorted(t for t,_ in winter.chapters()))

    def test_through_midi(self):
        parts = cold.timed(winter.score(),winter.seconds)
        played = performance(cold.midi(winter.score(),winter.seconds,winter.END))
        for desk,notes in parts.items():
            self.assertEqual(Counter((n.pitch,n.player) for n in notes),Counter((n.pitch,n.player) for n in played[desk]),desk)

    def test_credit(self):
        self.assertEqual(sum(1 for _ in winter.FOLDER.rglob('*.ily')),25)

if __name__=='__main__':
    unittest.main()
