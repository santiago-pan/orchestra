"""Whole movements from engraved scores: repeats, fermatas, trills and divided strings."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import tempfile
import unittest
import zipfile

import numpy as np

from scores.engraved import plain, seat
from scores.repertoire import PIECES
from src import hall
from src.musicxml import Score, read, upper
from src.score import Note, performance

@lru_cache
def piece(name):
    p = PIECES[name][1]()
    return (p,*p.score())

def bars(n, **more):
    return Score([],[4]*n,**more)

def written(measures):
    """A one-line score with these measures."""
    xml = '<score-partwise><part-list><score-part id="P1"><part-name>Violin 1</part-name></score-part></part-list><part id="P1">'
    xml += ''.join(f'<measure number="{i+1}">{m}</measure>' for i,m in enumerate(measures))+'</part></score-partwise>'
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/'a.mxl'
        with zipfile.ZipFile(path,'w') as z:
            z.writestr('score.xml',xml)
        return read(path)

NOTE = '<note><pitch><step>{}</step><octave>4</octave></pitch><duration>4</duration><type>whole</type>{}</note>'

class RepeatTests(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(bars(6).route(),[(1,6)])
        self.assertEqual(bars(6,closes={3:2}).route(),[(1,3),(1,6)])
        self.assertEqual(bars(9,opens={4},closes={3:2,6:2}).route(),[(1,3),(1,6),(4,9)])
        # First and second endings, then more music
        self.assertEqual(bars(8,opens={2},closes={5:2},endings={5:{1},6:{2}}).route(),[(1,5),(2,4),(6,8)])
        with self.assertRaises(ValueError):
            bars(8,jumps=[(8,'dacapo')]).route()

    def test_read_from_a_score(self):
        s = written(['<attributes><divisions>1</divisions></attributes>'+NOTE.format('C',''),
            '<barline><ending number="1" type="start"/></barline>'+NOTE.format('D','')+'<barline><ending number="1" type="stop"/><repeat direction="backward"/></barline>',
            '<barline><ending number="2" type="start"/></barline>'+NOTE.format('E','<notations><fermata/></notations>')+'<barline><ending number="2" type="stop"/></barline>',
            NOTE.format('F','')])
        self.assertEqual(s.route(),[(1,2),(1,1),(3,4)])
        self.assertEqual(s.held,{(3,0,4)})

    def test_trill_notes(self):
        # E and B in C major lie a semitone below their neighbours. F sharp in G major does too.
        self.assertEqual([upper('C',0,0),upper('E',0,0),upper('B',0,0),upper('F',1,1),upper('A',0,-1),upper('E',0,1)],[2,1,1,1,1,2])

class PieceTests(unittest.TestCase):
    def test_every_written_note_is_played(self):
        for name in PIECES:
            p,parts,_ = piece(name)
            for m,part in ((m,part) for m,s in p.scores.items() for part in s.parts):
                times = [sum(k==m and a<=n.bar<=b for k,a,_,b in p.route) for n in part.notes]
                desk,player = p.seats[part.name]
                want = {n.pitch for n,k in zip(part.notes,times) if k}
                self.assertLessEqual(want,{n.pitch for n in parts[desk]},(name,part.name))
            shortest = .04 if name in ('william-tell','blue-danube') else .05  # A run of seven notes into bar 300, and the end of a flute trill in bar 413
            for desk,notes in parts.items():
                self.assertTrue(all(n.end-n.start>shortest and 1<=n.velocity<=118 for n in notes),(name,desk))
                self.assertLess(max(n.end for n in notes),p.duration)

    def test_through_midi(self):
        for name in PIECES:
            p,parts,shapes = piece(name)
            played = performance(p.midi(parts,shapes))
            self.assertEqual(set(played),set(parts))
            for desk,notes in parts.items():
                self.assertEqual(Counter(n.pitch for n in played[desk]),Counter(n.pitch for n in notes),(name,desk))
                self.assertLess(max(abs(a.start-b.start) for a,b in zip(played[desk],notes)),.003,(name,desk))

    def test_the_motif_is_held(self):
        p,parts,_ = piece('fate')
        first = sorted((n for n in parts['Violins'] if n.start<7),key=lambda n:n.start)
        self.assertEqual([n.pitch for n in first][:8],[67,67,67,63,65,65,65,62])
        short,long = first[0],first[3]
        self.assertGreater(long.end-long.start,8*(short.end-short.start))
        # The second hold is longer, there is silence after each, and everyone lets go together.
        self.assertGreater(first[7].end-first[7].start,long.end-long.start+.4)
        self.assertGreater(first[4].start-long.end,.2)
        # The repeat begins with the same four notes.
        again = p.seconds(p.place(1,.5,time=2))
        self.assertEqual([n.pitch for n in parts['Violins'] if again-.01<=n.start<again+1.2][:4],[67,67,67,63])

    def test_corrections(self):
        p,parts,_ = piece('allegretto')
        fugue,coda,last = (p.seconds(p.place(b)) for b in (183,255,275))
        self.assertNotIn('pizzicato',{n.mark for n in parts['Violins II'] if fugue<=n.start<coda})
        for desk in ('Violins','Violins II','Violas','Cellos','Double bass'):
            self.assertEqual({n.mark for n in parts[desk] if coda<=n.start<last-.01},{'pizzicato'},desk)
            self.assertNotIn('pizzicato',{n.mark for n in parts[desk] if n.start>=last-.01},desk)
        p,_,shapes = piece('brahms-3')
        level = lambda bar: np.interp(p.seconds(p.place(bar,.75)),*zip(*shapes['Violins']))
        self.assertLess(level(14),.75)

    def test_beats_follow_the_bars(self):
        for name in PIECES:
            p,_,_ = piece(name)
            times,strong = zip(*p.beats())
            self.assertTrue((np.diff(times)>.05).all(),name)
        p,_,_ = piece('brahms-3')
        # An upbeat, then three to a bar
        self.assertEqual([s for _,s in p.beats()[:7]],[0,1,0,0,1,0,0])

    def test_nine_strings_have_nine_places(self):
        _,parts,_ = piece('brandenburg-3')
        seats = hall.seats(parts,True)
        places = {(s.desk,s.voice) for s in seats}
        self.assertEqual(len([p for p in places if p[0] in ('Violins','Violas','Cellos')]),9)
        self.assertEqual(len({(s.x,s.y) for s in seats}),len(seats))
        gaps = [np.hypot(a.x-b.x,a.y-b.y) for i,a in enumerate(seats) for b in seats[:i]]
        self.assertGreater(min(gaps),.75)
        note = Note(0,1,60,80,player=2)
        self.assertEqual([hall.who('Violas',note,True),hall.who('Violas',note)],[2,-1])

    def test_names(self):
        self.assertEqual([plain(n) for n in ('Bb Clarinet 2','C, G Timpani','Eb Horn 1','English Horn')],['Clarinet 2','Timpani','Horn 1','English Horn'])
        self.assertEqual([seat(n) for n in ('Bb Clarinet','Oboe 2','Violin 2','Violoncello','Contrabass','Contrabassoon','D Trumpet 2')],
            [('Clarinet',0),('Oboe',1),('Violins II',0),('Cellos',0),('Double bass',0),('Bassoon',2),('Trumpet',1)])
        with self.assertRaises(ValueError):
            seat('Ophicleide')

if __name__=='__main__':
    unittest.main()
