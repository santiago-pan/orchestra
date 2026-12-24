"""The concert: seats, the hall, sections of several groups, tuning up and the audience."""
import json
from pathlib import Path
import unittest
import mido
import numpy as np

from scores import fifth
from scores.repertoire import CLOSES, HOMES, OPENS, PIECES
from src import evening, hall
from src.audio import RATE
from src.score import DESKS, WINDS, Note

ROOT = Path(__file__).resolve().parents[1]

class StageTests(unittest.TestCase):
    def test_everyone_has_a_chair(self):
        seats = hall.seating()
        self.assertEqual(len(seats),68)
        at = np.array([(s.x,s.y) for s in seats])
        gaps = np.hypot(*(at[:,None]-at[None]).transpose(2,0,1))+np.eye(len(at))*9
        self.assertGreater(gaps.min(),.75)
        for desk,notes in fifth.score()[0].items():
            needed = {n.player for n in notes} if desk not in hall.GROUPS else set(range(hall.GROUPS[desk]))
            self.assertEqual(set(hall.voices(desk)),needed,desk)

    def test_sound_arrives_on_time_and_from_its_side(self):
        click = np.zeros(4*RATE,dtype='f')
        click[RATE] = 1
        for desk in ('Violins','Trumpet','Double bass'):
            x = hall.seat_sound(click,*hall.position(desk,0))
            first = np.flatnonzero(np.abs(x).max(1)>.3)[0]
            self.assertLess(abs(first-RATE),.001*RATE,desk)
            self.assertLess(np.abs(x[:RATE-2]).max(),1e-4)
        left,right = np.abs(hall.seat_sound(click,*hall.position('Violins',0))[RATE:RATE+40]).max(0)
        self.assertGreater(left,1.3*right)

    def test_the_back_of_the_stage_is_more_distant(self):
        share = lambda desk: np.sum(hall.response(*(round(float(v),2) for v in hall.position(desk,0)))[0]**2)
        self.assertGreater(share('Trombone'),2*share('Violins'))

    def test_reverberation_lasts_about_two_seconds(self):
        power = np.cumsum(hall.tail()[::-1].mean(1)**2)[::-1]
        db = 10*np.log10(power/power[0]+1e-12)
        self.assertTrue(1.6<3*(np.argmax(db<-25)-np.argmax(db<-5))/RATE<2.5)

    def test_orchestra_tunes_before_the_conductor_enters(self):
        full = {d:hall.voices(d) for d in ('Oboe',*evening.OPEN,*evening.WINDS)}
        strings = {'Solo violin':[0],'Harpsichord':[0],'Violins':[0,1,2],'Violins II':[0,1],'Violas':[0,1],'Cellos':[0,1],'Double bass':[0]}
        for voices,first in ((full,'Oboe'),(strings,'Solo violin')):
            tuned = evening.tuning(voices)
            notes = [n for ns in tuned.values() for n in ns]
            self.assertEqual(min(n.start for n in notes),evening.GIVES)
            self.assertEqual({n.pitch for n in tuned[first,0]},{69})
            self.assertLessEqual(max(n.end for n in notes),evening.WALK)
            # Everyone who tunes has a chair here.
            self.assertTrue(all(voice in voices[desk] for desk,voice in tuned))
            self.assertTrue(all(tuned.values()))
        with self.assertRaises(ValueError):
            evening.tuning({'Harp':[0]})

    def test_beats_follow_the_music(self):
        times = [t for t,_ in fifth.beats()]
        self.assertTrue((np.diff(times)>.2).all())
        self.assertAlmostEqual(min(abs(t-fifth.seconds(fifth.FINALE)) for t in times),0,places=6)

class ProgrammeTests(unittest.TestCase):
    def test_the_first_piece_of_each_hall_opens_the_concert(self):
        halls = {}
        for e in json.loads((ROOT/'library.json').read_text()):
            stage = ROOT/'previews'/e['folder']/'performance.json'
            home = HOMES.get(e['id']) or stage.exists() and json.loads(stage.read_text())['stage'].get('house')
            halls.setdefault(home,[]).append(e)
        firsts = {songs[0]['id'] for home,songs in halls.items() if home}
        self.assertEqual(firsts,OPENS)
        for songs in halls.values():
            for e in songs:
                self.assertEqual(e.get('audio')=='Concert.m4a',e['id'] in OPENS|CLOSES,e['id'])
        for name in OPENS:
            piece = PIECES[name][1]()
            parts = hall.cast(piece.score()[0])
            # The conductor needs a podium to walk to, and someone has to give the A.
            self.assertFalse(hall.chamber(parts),name)
            self.assertTrue({'Oboe','Solo violin'}&set(parts),name)

    def test_the_licence_of_the_audience_goes_with_it(self):
        text = evening.credits(PIECES['carmen'][1]().credits(),True)
        self.assertIn('They are shared under CC BY-SA 3.0: https://creativecommons.org/licenses/by-sa/3.0/',text)
        self.assertIn('Audience • Beeld en Geluid',text)
        self.assertIn('The orchestra tunes before the music',text)
        # The score of Summer asks for a later version of the same licence.
        self.assertIn('They are shared under CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/',evening.credits(PIECES['summer'][1]().credits(),True))
        self.assertNotIn('The orchestra tunes',evening.credits(PIECES['beethoven-5'][1]().credits(),False))

class AnyPieceTests(unittest.TestCase):
    def test_chords_are_shared_among_players(self):
        chord = [Note(1,2,p,70) for p in (60,64,67)]
        notes = hall.cast({'Horn':chord+[Note(2.05,3,65,70)],'Violins':chord})
        self.assertEqual({n.player for n in notes['Horn'][:3]},{0,1,2})
        self.assertEqual({n.player for n in notes['Violins']},{0})
        written = [Note(1,2,60,70,'',1),Note(1,2,64,70)]
        self.assertEqual(hall.cast({'Horn':written})['Horn'],written)

    def test_every_instrument_has_its_own_seat(self):
        crowd = [Note(1,2,60+i,70,'',i) for i in range(4)]
        for parts in ({d:crowd if d in WINDS-{'Tuba'} else [Note(1,2,60,70)] for d in DESKS},
                      {d:[Note(1,2,60,70)] for d in hall.CHAMBER}):
            seats = hall.seats(parts)
            self.assertEqual({s.desk for s in seats},set(parts))
            at = np.array([(s.x,s.y) for s in seats])
            gaps = np.hypot(*(at[:,None]-at[None]).transpose(2,0,1))+np.eye(len(at))*9
            self.assertGreater(gaps.min(),.7)

    def test_a_quartet_plays_on_a_small_stage(self):
        quartet = {d:[Note(1,2,60,70)] for d in ('Violin I','Violin II','Viola','Cello')}
        info = hall.stage(quartet,[[0,1]])
        self.assertEqual((len(info['seats']),info['scale'],info['conductor'],info['beats']),(4,.5,None,[]))
        self.assertEqual(hall.stage({**quartet,'Violins':quartet['Viola']},[[0,1]])['scale'],1)

    def test_beats_follow_the_tempo(self):
        mid = mido.MidiFile(ticks_per_beat=480)
        track = mid.add_track('Flute')
        track += [mido.MetaMessage('time_signature',numerator=6,denominator=8),mido.MetaMessage('set_tempo',tempo=600000),
                  mido.Message('note_on',note=70,velocity=60),mido.MetaMessage('set_tempo',tempo=300000,time=1440),
                  mido.Message('note_off',note=70,time=1440)]
        self.assertEqual(hall.beats(mid),[[0,1],[.9,0],[1.8,1],[2.25,0],[2.7,1]])

    def test_loudness_does_not_depend_on_the_seat(self):
        noise = np.random.default_rng(1).normal(size=2*RATE).astype('f')*.05
        levels = [hall.heard(hall.seat_sound(noise,*at))*10**(hall.trim('Flute',at)/20) for at in ((-2.1,2.9),(-.6,7.7),(-5,7.1))]
        self.assertLess(20*np.log10(max(levels)/min(levels)),1)

@unittest.skipUnless((ROOT/'samples/Audience/opening.ogg').exists(),'requires python fetch.py')
class ConcertTests(unittest.TestCase):
    def test_groups_are_separate_players(self):
        for desk,pitch in (('Violins',72),('Double bass',40)):
            groups = [hall.render_voice(desk,v,[Note(.5,2.5,pitch,80)],3*RATE)[RATE:2*RATE].mean(1) for v in (0,1)]
            self.assertLess(abs(np.corrcoef(*groups)[0,1]),.6,desk)

    def test_audience_is_quiet_during_the_music(self):
        claps = evening.MUSIC+30
        level = lambda x,a,b: np.sqrt(np.mean(x[round(a*RATE):round(b*RATE)]**2))
        both = evening.audience(round((claps+evening.CLAPS)*RATE),True,claps)
        music = level(both,evening.MUSIC+1,claps)
        self.assertGreater(music,0)
        self.assertGreater(level(both,claps+4,claps+15),60*music)
        self.assertGreater(level(both,evening.WALK+7,evening.WALK+10),20*music)
        # An opening alone ends in silence, and applause alone begins in it.
        first = evening.audience(round(claps*RATE),True,None)
        self.assertLess(level(first,evening.MUSIC+1,claps-1),1.05*music)
        last = evening.audience(round((30+evening.CLAPS)*RATE),False,30)
        self.assertLess(level(last,1,29),1.05*music)
        self.assertGreater(level(last,34,45),60*music)
        for x in (both,first,last):
            self.assertTrue(np.isfinite(x).all())

if __name__=='__main__':
    unittest.main()
