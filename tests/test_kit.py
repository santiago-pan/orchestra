"""The singing oboe, the percussion and the harpsichord."""
import unittest
import mido
import numpy as np
from src import hall, kit, phrasing
from src.audio import RATE, dry, source
from src.score import DESKS, KIT, ROOT, Note, casting, performance

RECORDED = (ROOT/'samples/Percussion/cymbal-crash1_ff_rr1.wav').exists()

def play(desk, notes, seconds=5):
    return dry(desk,notes,round(seconds*RATE),None,np.random.default_rng(3))

def level(x, a, b):
    return 20*np.log10(np.sqrt(np.mean(x[round(a*RATE):round(b*RATE)]**2))+1e-9)

class NameTests(unittest.TestCase):
    def test_names_choose_the_instrument_and_style(self):
        self.assertEqual(casting('Snare drum roll',0,True),('Snare drum','tremolo'))
        self.assertEqual(casting('Cymbals staccato',0,True),('Cymbals','staccato'))
        self.assertEqual(casting('Gran cassa',0,True),('Bass drum',''))
        self.assertEqual(casting('',6),('Harpsichord',''))
        self.assertEqual(casting('',47),('Timpani',''))

    def test_a_drum_channel_is_shared_out_by_note(self):
        mid = mido.MidiFile(ticks_per_beat=480)
        track = mid.add_track('Percussion')
        for note in (36,38,49,81):
            track += [mido.Message('note_on',channel=9,note=note,velocity=80),mido.Message('note_off',channel=9,note=note,time=240)]
        self.assertEqual(set(performance(mid)),{'Bass drum','Snare drum','Cymbals','Triangle'})

    def test_every_new_instrument_has_a_seat(self):
        for desk in KIT|{'Harpsichord'}:
            self.assertIn(desk,DESKS)
            self.assertTrue(hall.CHAIRS_MORE[desk])
            self.assertIn(desk,hall.TRIM)

@unittest.skipUnless(RECORDED,'Run fetch.py for the recordings')
class SoundTests(unittest.TestCase):
    def test_strokes_grow_with_the_written_dynamic(self):
        for desk in sorted(KIT):
            loud = [level(play(desk,[Note(.5,1.5,60,v)]),.45,1.2) for v in (20,45,70,95,120)]
            self.assertTrue(all(b>a+1 for a,b in zip(loud,loud[1:])),(desk,loud))

    def test_strokes_are_on_time(self):
        for desk in sorted(KIT|{'Harpsichord'}):
            x = np.abs(play(desk,[Note(1,1.5,60,80)]))
            self.assertAlmostEqual(np.argmax(x>.15*x.max())/RATE,1,delta=.03,msg=desk)

    def test_rolls_swell_and_stop(self):
        for desk in sorted(KIT-{'Cymbals'}):
            x = play(desk,[Note(.5,3.5,60,40,'tremolo',0,110)],9)
            self.assertGreater(level(x,3,3.5),level(x,.7,1.2)+5,desk)
            self.assertLess(level(x,8.5,9),level(x,3,3.5)-30,desk)

    def test_a_cymbal_roll_peaks_where_it_is_written(self):
        for length in (1.2,3,6,10):
            x = play('Suspended cymbal',[Note(.5,.5+length,60,40,'tremolo',0,110)],length+6)
            rms = np.sqrt(np.convolve(x**2,np.ones(RATE//5)/(RATE//5),'same').clip(0))
            self.assertAlmostEqual(rms.argmax()/RATE,.5+length,delta=.35)

    def test_a_stopped_cymbal_does_not_ring(self):
        ring,stop = (play('Cymbals',[Note(.5,.8,60,100,m)]) for m in ('','staccato'))
        self.assertLess(level(stop,1.2,1.6),level(ring,1.2,1.6)-25)

    def test_the_harpsichord_ignores_touch_and_damps(self):
        soft,loud = (play('Harpsichord',[Note(.5,1.5,60,v)]) for v in (40,110))
        self.assertLess(level(loud,.5,1.5)-level(soft,.5,1.5),4)
        self.assertLess(level(loud,2,2.4),level(loud,1.1,1.5)-20)

    def test_a_released_key_leaves_no_other_note_behind(self):
        # There is a recording for every second key. The keys between borrow one, and its ring has to be tuned too.
        for pitch in (55,67,69,75):
            x = play('Harpsichord',[Note(.5,.7,pitch,100)])[round(.74*RATE):round(1.04*RATE)]
            wave = np.abs(np.fft.rfft(x*np.hanning(len(x)),1<<18))
            def tone(p):
                at = [440*2**((p-69)/12)*h*(1<<18)/RATE for h in (1,2,3)]
                return np.sqrt(sum(wave[round(f*.98):round(f*1.02)].max()**2 for f in at))
            self.assertGreater(20*np.log10(tone(pitch)/tone(pitch-1)),6,pitch)

    def test_the_oboe_has_vibrato_and_a_full_tone(self):
        x = phrasing.play_line('Oboe',[Note(.5,3.5,71,75)],4*RATE,RATE,np.random.default_rng(1),source)
        f = 440*2**(2/12)
        band = lambda k:np.abs(np.fft.rfft(x[RATE:3*RATE]*np.hanning(2*RATE)))[round(2*f*k)-30:round(2*f*k)+30].max()
        # The fundamental was 20 dB down in the earlier recordings.
        self.assertGreater(20*np.log10(band(1)/max(band(k) for k in range(1,6))),-9)
        rms = np.sqrt(np.mean(x[RATE:3*RATE].reshape(-1,RATE//100)**2,axis=1))
        wave = np.abs(np.fft.rfft((rms/rms.mean()-1)*np.hanning(len(rms)),2048))
        rate = np.fft.rfftfreq(2048,.01)
        self.assertTrue(3.8<rate[(rate>2)&(rate<12)][wave[(rate>2)&(rate<12)].argmax()]<6.5)

if __name__=='__main__':
    unittest.main()
