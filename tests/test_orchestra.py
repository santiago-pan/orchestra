"""The full orchestra: reading an engraved score, wind and brass players, and the timpani."""
from collections import Counter
from pathlib import Path
import unittest
from unittest import mock

import numpy as np

from scores import fifth
from src import players
from src.audio import RATE, render_part
from src.score import Note, casting, performance, seat

ROOT = Path(__file__).resolve().parents[1]
RECORDED = (ROOT/'samples/Percussion/Timpani/Rolls').exists()

def loud(x, a, b):
    return np.sqrt(np.mean(x[round(a*RATE):round(b*RATE)]**2))

class ScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts, cls.shapes = fifth.score()

    def test_bars_are_complete(self):
        # The finale also has bars of three, where the scherzo comes back, but not on this route.
        for movement,first,_,last in fifth.ROUTE:
            self.assertEqual(set(fifth.BARS[movement][first-1:last]),{3 if movement==3 else 4})

    def test_finale_opens_in_c_major(self):
        # Clarinets, horns, piccolo, contrabassoon and basses are all written at another pitch than they sound.
        at = fifth.seconds(fifth.FINALE)
        for desk,notes in self.parts.items():
            first = {n.pitch%12 for n in notes if abs(n.start-at)<.01}
            self.assertTrue(first and first<={0,4,7},(desk,first))

    def test_second_violins_take_up_the_bow(self):
        drum, finale = fifth.seconds(fifth.place(3,327)),fifth.seconds(fifth.FINALE)
        styles = Counter(n.mark for n in self.parts['Violins II'] if drum<=n.start<finale-.01)
        self.assertNotIn('pizzicato',styles)
        self.assertIn('tremolo',styles)
        self.assertIn('pizzicato',{n.mark for n in self.parts['Violins II'] if n.start<drum})

    def test_crescendo_into_the_finale(self):
        start, finale = fifth.seconds(fifth.place(3,369)),fifth.seconds(fifth.FINALE)
        values = np.interp(np.linspace(start,finale+.1,40),*zip(*self.shapes['Violins']))
        self.assertTrue((np.diff(values)>=-1e-9).all())
        self.assertGreater(values[-1],3*values[0])

    def test_through_midi(self):
        played = performance(fifth.midi(self.parts,self.shapes))
        for desk,notes in self.parts.items():
            count = lambda ns: Counter((n.pitch,n.player,n.mark if n.mark in ('pizzicato','spiccato','staccato','tremolo') else '') for n in ns)
            self.assertEqual(count(played[desk]),count(notes),desk)
            self.assertLess(max(abs(a.start-b.start) for a,b in zip(played[desk],notes)),.003)

    def test_names(self):
        self.assertEqual(casting('Flute 2 staccato',73),('Flute','staccato'))
        self.assertEqual(seat('Flute 2 staccato'),('flute',1))
        self.assertEqual(casting('Horn',60),('Horn',''))
        self.assertEqual(casting('Timpani roll',47),('Timpani','tremolo'))
        self.assertEqual(casting('Violins 2',48),('Violins II',''))
        self.assertEqual(seat('Violins 2')[1],0)

@unittest.skipUnless(RECORDED,'requires python fetch.py')
class PlayerTests(unittest.TestCase):
    def test_short_notes(self):
        for desk,p in [('Flute',79),('Oboe',74),('Clarinet',67),('Bassoon',50),('Piccolo',91),('Horn',58),('Trumpet',70),('Trombone',52)]:
            times = [.5+i*.5 for i in range(5)]
            with mock.patch.object(players,'recording',wraps=players.recording) as played:
                x = render_part(desk,[Note(t,t+.12,p,90,'staccato') for t in times],4*RATE,None).mean(1)
            paths = [c.args[0] for c in played.call_args_list]
            self.assertTrue(all(a!=b for a,b in zip(paths,paths[1:])),desk)
            for t in times:
                self.assertGreater(loud(x,t,t+.08),3*loud(x,t-.12,t-.05),desk)

    def test_a_unison_is_two_players(self):
        for desk,p in [('Flute',76),('Trumpet',67)]:
            one = render_part(desk,[Note(.5,2,p,70)],3*RATE,None).mean(1)
            two = render_part(desk,[Note(.5,2,p,70),Note(.5,2,p,70,'',1)],3*RATE,None).mean(1)
            other = two-one
            self.assertGreater(loud(other,.8,1.8),.3*loud(one,.8,1.8))
            a,b = one[RATE:RATE*3//2],other[RATE:RATE*3//2]
            self.assertLess(abs(np.corrcoef(a,b)[0,1]),.98,desk)

    def test_swell(self):
        x = render_part('Horn',[Note(.5,3.5,60,40,'',0,100)],5*RATE,None).mean(1)
        self.assertGreater(loud(x,2.4,2.9),1.7*loud(x,.8,1.3))

    def test_timpani(self):
        x = render_part('Timpani',[Note(.5,3.5,48,30,'tremolo',0,104)],6*RATE,None).mean(1)
        self.assertGreater(loud(x,3,3.4),3*loud(x,.7,1.2))
        self.assertGreater(loud(x,1.8,2),.1*loud(x,3,3.4))
        for v in (30,70,104):
            hit = render_part('Timpani',[Note(.5,1.5,43,v)],4*RATE,None).mean(1)
            self.assertGreater(loud(hit,.5,.7),8*loud(hit,.2,.45))

if __name__ == '__main__':
    unittest.main()
