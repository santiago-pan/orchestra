import io
import unittest
from unittest import mock
import mido
import numpy as np
from scipy import signal
from scores import absence, cold, cold_whole, ground
from src import sections
from src.audio import RATE, render_part
from src.score import Note, ROOT, casting, expression, performance


def pulse(m, low, high):
    """Strength of the loudness changes between two rates per second."""
    smooth = signal.butter(2,45,fs=RATE,output='sos')
    env = np.sqrt(signal.sosfiltfilt(smooth,m**2).clip(1e-14))[::RATE//400]
    env = env/np.convolve(np.pad(env,100,'edge'),np.ones(201)/201,'valid')-1
    power = np.abs(np.fft.rfft(env*np.hanning(len(env))))**2/len(env)
    hz = np.fft.rfftfreq(len(env),1/400)
    return power[(hz>low)&(hz<high)].sum()

class SectionTests(unittest.TestCase):
    def test_divided_lines(self):
        # Two held chords and a moving top voice become three separate lines.
        ns = [Note(0,1,72,60),Note(1,2,74,60),Note(0,2,60,60),Note(0,2,55,60)]
        split = sections.lines(ns)
        self.assertEqual([[n.pitch for n in line] for line in split],[[72,74],[60],[55]])
        for line in split:
            self.assertTrue(all(a.end<=b.start for a,b in zip(line,line[1:])))

    def test_bowing(self):
        ns = [Note(0,.5,60,60),Note(.5,1,62,60),Note(1,1.5,62,60),Note(1.5,2,64,90),Note(3,4,65,60)]
        self.assertEqual(sections.bowing(ns,[n.velocity for n in ns]),['fresh','slur','change','accent','fresh'])
        marked = [Note(0,.5,60,60),Note(.5,1,62,60,'slide')]
        self.assertEqual(sections.bowing(marked,[60,60])[1],'slide')

    def test_dynamics_lead_into_the_next_note(self):
        v = sections.dynamics([Note(0,1,60,40),Note(1,2,62,80)])
        self.assertAlmostEqual(float(v(.5)),40)
        self.assertTrue(40<float(v(1))<80)
        half = sections.dynamics([Note(0,2,60,80)],[(0,1.),(2,.5)])
        self.assertAlmostEqual(float(half(1)),60)

    def test_expression_follows_the_tempo(self):
        mid = mido.MidiFile(ticks_per_beat=480)
        tr = mid.add_track('Violins')
        tr.extend([mido.MetaMessage('set_tempo',tempo=1000000),mido.Message('note_on',note=70),
                   mido.Message('control_change',control=11,value=127,time=480),
                   mido.Message('control_change',control=11,value=0,time=480),mido.Message('note_off',note=70)])
        self.assertEqual(expression(mid),{'Violins':[(0.,1.),(1.,1.),(2.,0.)]})

    def test_absence_score_and_midi(self):
        parts = absence.score()
        buffer = io.BytesIO()
        absence.midi(parts).save(file=buffer)
        buffer.seek(0)
        mid = mido.MidiFile(file=buffer)
        played = performance(mid)
        self.assertEqual(set(expression(mid)),set(parts))
        for desk,ns in absence.timed(parts).items():
            self.assertEqual([n.pitch for n in played[desk]],[n.pitch for n in ns])
            for a,b in zip(played[desk],ns):
                self.assertAlmostEqual(a.start,b.start,delta=.012)

    @unittest.skipUnless((ROOT/'samples/Strings').exists(),'requires python fetch.py')
    def test_render(self):
        for desk,p in [('Violins',74),('Violins II',69),('Violas',62),('Cellos',50),('Double bass',38)]:
            # A slur, a very quick note, then one longer than any recording.
            ns = [Note(.5,1.5,p,70),Note(1.5,1.57,p+2,70),Note(1.57,16,p,70)]
            x = render_part(desk,ns,21*RATE,None)
            self.assertTrue(np.isfinite(x).all())
            self.assertLess(abs(x).max(),1)
            self.assertGreater(np.std(x[14*RATE:15*RATE]),.3*np.std(x[3*RATE:4*RATE]))
            self.assertLess(abs(x[-RATE:]).max(),1e-3)

    @unittest.skipUnless((ROOT/'samples/Strings').exists(),'requires python fetch.py')
    def test_louder_is_brighter(self):
        for desk,p in [('Violins',74),('Violas',62),('Cellos',50)]:
            tone = []
            for v in (35,100):
                x = render_part(desk,[Note(.5,4,p,v)],6*RATE,None).mean(1)[RATE:3*RATE]
                power = abs(np.fft.rfft(x*np.hanning(len(x))))**2
                hz = np.fft.rfftfreq(len(x),1/RATE)
                tone.append(power[(hz>2000)&(hz<9000)].sum()/power.sum())
            self.assertGreater(tone[1],1.4*tone[0],desk)


    def test_playing_style(self):
        self.assertEqual(casting('Cellos pizz.',None),('Cellos','pizzicato'))
        self.assertEqual(casting('Violins II (spiccato)',48),('Violins II','spiccato'))
        self.assertEqual(casting('Violas',45),('Violas','pizzicato'))
        self.assertEqual(casting('Violas',48),('Violas',''))
        self.assertEqual(casting('Violins II trem.',48),('Violins II','tremolo'))
        self.assertEqual(casting('Violas',44),('Violas','tremolo'))
        self.assertEqual(casting('Tremolo Strings',44),('Violins','tremolo'))
        self.assertEqual(casting('Flute',45),('Flute',''))
        # Brief repeated notes bounce. A quick note inside a slur does not.
        ns = [Note(i*.25,i*.25+.18,60,60) for i in range(3)]+[Note(2,2.1,60,60),Note(2.1,3,62,60)]
        self.assertEqual(sections.styles(ns),['spiccato']*3+['',''])
        self.assertEqual(sections.styles([Note(0,1,60,60,'pizzicato'),Note(1,1.1,60,60,'slur')]),['pizzicato',''])

    def test_program_change_inside_a_track(self):
        mid = mido.MidiFile()
        tr = mid.add_track('Violins')
        for program in (45,48):
            tr.extend([mido.Message('program_change',program=program),mido.Message('note_on',note=70),
                       mido.Message('note_off',note=70,time=480)])
        self.assertEqual([n.mark for n in performance(mid)['Violins']],['pizzicato',''])

    def test_cold_song_through_midi(self):
        whole = cold_whole.score()
        for parts,played in [(cold.timed(cold.score()),performance(cold.midi(cold.score()))),
                (cold.timed(whole,cold_whole.seconds),performance(cold.midi(whole,cold_whole.seconds,cold_whole.END)))]:
            self.same_lines(parts,played)

    def same_lines(self, parts, played):
        for desk in ('Violins','Violins II','Violas','Cellos','Double bass'):
            for a,b in zip(sections.lines(parts[desk]),sections.lines(played[desk]),strict=True):
                self.assertEqual(sections.styles(a),sections.styles(b))
                self.assertEqual([n.pitch for n in a],[n.pitch for n in b])

    @unittest.skipUnless((ROOT/'samples/Strings/Violin Section/Pizz').exists(),'requires python fetch.py')
    def test_short_notes(self):
        for desk,p in [('Violins',70),('Violins II',67),('Violas',60),('Cellos',48),('Double bass',36)]:
            for style in ('pizzicato','spiccato'):
                # Far enough apart for each to ring out, so every attack starts from quiet.
                times = [.5+i*2.5 for i in range(4)]
                x = render_part(desk,[Note(t,t+.2,p,75,style) for t in times],11*RATE,None)
                self.assertTrue(np.isfinite(x).all())
                self.assertLess(abs(x[-RATE//2:]).max(),1e-3)
                m = x.mean(1)
                for t in times:
                    before = np.std(m[round((t-.20)*RATE):round((t-.12)*RATE)])
                    near = np.std(m[round((t-.02)*RATE):round((t+.10)*RATE)])
                    self.assertGreater(near,8*before,(desk,style,t))
                # In quick repeats, no recording sounds twice running.
                with mock.patch.object(sections,'recording',wraps=sections.recording) as played:
                    render_part(desk,[Note(.5+i*.25,.65+i*.25,p,75,style) for i in range(12)],5*RATE,None)
                paths = [c.args[0] for c in played.call_args_list]
                self.assertEqual(len(paths),12)
                self.assertTrue(all(a!=b for a,b in zip(paths,paths[1:])),(desk,style))

    @unittest.skipUnless((ROOT/'samples/Strings/Violin Section/Trem').exists(),'requires python fetch.py')
    def test_tremolo(self):
        for desk,p in [('Violins',70),('Violins II',67),('Violas',60),('Cellos',48),('Double bass',36)]:
            shake = {}
            for style in ('','tremolo'):
                # Two joined chords. The first outlasts every recording.
                x = render_part(desk,[Note(.5,14.5,p,70,style),Note(14.5,18,p+2,70,style)],20*RATE,None)
                self.assertTrue(np.isfinite(x).all())
                self.assertLess(abs(x[-RATE//2:]).max(),1e-3)
                m = x[RATE*3//2:RATE*17].mean(1)
                total = np.cumsum(m.astype(float)**2)
                loud = np.sqrt(total[RATE//2:]-total[:-RATE//2])
                self.assertGreater(loud.min(),.3*loud.max(),(desk,style,'gap'))
                # The players do not stroke in step, so a section blurs more than it pulses.
                # Bow noise between the partials tells tremolo from a long bow.
                m = x[RATE*3//2:RATE*14].mean(1)
                power = np.abs(np.fft.rfft(m*np.hanning(len(m))))**2
                hz = np.fft.rfftfreq(len(m),1/RATE)
                f0 = 440*2**((p-69)/12)
                on = off = 0
                for k in range(2,9):
                    away = abs(hz-k*f0)
                    on += power[away<.012*k*f0].sum()
                    off += power[(away>.25*f0)&(away<=.5*f0)].sum()
                shake[style] = 10*np.log10(off/on)
            self.assertGreater(shake['tremolo'],shake['']+6,desk)


    def test_solo_styles(self):
        self.assertEqual(casting('Violin I pizz.',40),('Violin I','pizzicato'))
        self.assertEqual(casting('Cello tremolo',42),('Cello','tremolo'))
        self.assertEqual(casting('Viola',45),('Viola','pizzicato'))
        self.assertEqual(casting('Viola',41),('Viola',''))
        # A soloist takes one quick note in the long bow and a run of them with a short one.
        single = [Note(0,1,60,60),Note(1.5,1.6,64,60),Note(2,3,62,60)]
        self.assertEqual(sections.styles(single,True),['','',''])
        self.assertEqual(sections.styles([Note(i*.25,i*.25+.15,60,60) for i in range(3)],True),['spiccato']*3)

    def test_ground_through_midi(self):
        parts = ground.timed(ground.score())
        played = performance(ground.midi(ground.score()))
        for desk in parts:
            rows = [sorted((round(n.start,3),n.pitch,n.mark) for n in p[desk]) for p in (parts,played)]
            self.assertEqual([r[1:] for r in rows[0]],[r[1:] for r in rows[1]])

    @unittest.skipUnless((ROOT/'samples/Karoryfer').exists(),'requires python fetch.py')
    def test_solo_recordings(self):
        for desk,p in [('Violin I',76),('Violin II',62),('Viola',55),('Cello',45)]:
            for style in ('pizzicato','spiccato'):
                times = [.5+i*2.5 for i in range(3)]
                m = render_part(desk,[Note(t,t+.2,p,70,style) for t in times],8*RATE,None).mean(1)
                self.assertTrue(np.isfinite(m).all())
                for t in times:
                    before = np.std(m[round((t-.20)*RATE):round((t-.12)*RATE)])
                    self.assertGreater(np.std(m[round((t-.02)*RATE):round((t+.10)*RATE)]),8*before,(desk,style,t))
                with mock.patch.object(sections,'recording',wraps=sections.recording) as played:
                    render_part(desk,[Note(.5+i*.25,.65+i*.25,p,75,style) for i in range(12)],5*RATE,None)
                paths = [c.args[0] for c in played.call_args_list if 'built' not in str(c.args[0])]
                self.assertTrue(all(a!=b for a,b in zip(paths,paths[1:])),(desk,style))
            # One player strokes about twelve times a second, which a long bow does not.
            fast = {}
            for style in ('','tremolo'):
                m = render_part(desk,[Note(.5,12.5,p,70,style)],14*RATE,None)[RATE:RATE*12].mean(1)
                fast[style] = pulse(m,9,17)
            self.assertGreater(fast['tremolo'],4*fast[''],desk)

    @unittest.skipUnless((ROOT/'samples/Karoryfer').exists(),'requires python fetch.py')
    def test_built_tremolo_is_even(self):
        # Slower lurching would mean that up bows and down bows do not match. The violin is a real recording.
        for name,roots in [('violin tremolo',(60,72)),('viola tremolo',(48,60)),('cello tremolo',(42,54))]:
            for root in roots:
                x,_,full,stop,_ = sections.recording(sections.bank(name+' loud')[root],root)
                m = x[full:stop].mean(1)
                self.assertGreater(stop-full,4*RATE)
                self.assertGreater(pulse(m,9,17),.4*pulse(m,1,9),(name,root))

    @unittest.skipUnless((ROOT/'samples/Iowa').exists(),'requires python fetch.py')
    def test_held_solo_notes_are_unchanged(self):
        ns = [Note(.5,1.5,62,60),Note(1.5,2.5,64,60),Note(2.8,4,65,60)]
        with mock.patch.object(sections,'play_line',side_effect=AssertionError('sections engine used')):
            self.assertGreater(abs(render_part('Viola',ns,5*RATE,None)).max(),0)


if __name__ == '__main__':
    unittest.main()
