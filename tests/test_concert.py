"""The concert: seats, the hall, sections of several groups, tuning up and the audience."""
from pathlib import Path
import unittest
import mido
import numpy as np

from scores import concert, fifth
from src import hall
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
        notes = [n for ns in concert.tuning().values() for n in ns]
        self.assertGreater(min(n.start for n in notes),concert.OBOE-.01)
        self.assertLessEqual(max(n.end for n in notes),concert.WALK)

    def test_beats_follow_the_music(self):
        times = [t for t,_ in fifth.beats()]
        self.assertTrue((np.diff(times)>.2).all())
        self.assertAlmostEqual(min(abs(t-fifth.seconds(fifth.FINALE)) for t in times),0,places=6)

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
        x = concert.audience(round(concert.DURATION*RATE))
        level = lambda a,b: np.sqrt(np.mean(x[round(a*RATE):round(b*RATE)]**2))
        music = level(concert.MUSIC+1,concert.END)
        self.assertGreater(music,0)
        self.assertGreater(level(concert.APPLAUSE+4,concert.APPLAUSE+15),60*music)
        self.assertGreater(level(concert.WALK+7,concert.WALK+10),20*music)
        self.assertTrue(np.isfinite(x).all())

if __name__=='__main__':
    unittest.main()
