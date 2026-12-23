import os
from pathlib import Path
import tempfile
import unittest
import json
import numpy as np
import mido
from scores import lantern, prelude
from src.audio import RATE,render_part,sustain
from src.score import DESKS, KIT, ROOT, performance

STUDIO = Path(os.environ.get('VOYAGE_STUDIO',lantern.STUDIO))

class ScoreTests(unittest.TestCase):
    def test_tempo_and_pedal(self):
        mid = mido.MidiFile(ticks_per_beat=480)
        tr = mid.add_track('Piano')
        tr.extend([mido.Message('control_change',control=64,value=127),
                   mido.Message('note_on',note=60),
                   mido.Message('note_off',note=60,time=120),
                   mido.MetaMessage('set_tempo',tempo=1000000,time=360),
                   mido.Message('note_on',note=60),
                   mido.Message('note_on',note=60,velocity=0,time=240),
                   mido.Message('control_change',control=64,value=0,time=240)])
        a,b = performance(mid)['Piano']
        self.assertEqual((a.start,a.end,b.start,b.end),(0,.5,.5,1.5))

    def test_unknown_program(self):
        mid = mido.MidiFile()
        track = mid.add_track()
        track.extend([mido.Message('program_change',program=125),mido.Message('note_on')])
        with self.assertRaisesRegex(ValueError,'track 0'):
            performance(mid)

    def test_midi_program(self):
        mid = prelude.example()
        mid.tracks[1].name = 'Bass line'
        parts = performance(mid)
        self.assertEqual(len(parts),6)
        self.assertEqual(parts['Cello'][0].pitch,38)
        self.assertEqual(len(parts['Violin I']),18)

    def test_sustain(self):
        x = np.sin(np.arange(10000)*.018).astype('f')
        y = sustain(x,100000)
        self.assertEqual(y.size,100000)
        self.assertLess(abs(np.diff(y)).max(),.04)

    @unittest.skipUnless((STUDIO/'work/Lantern/track.json').exists(),'needs Voyage Studio')
    def test_arrangements(self):
        reference = json.loads((STUDIO/'work/Lantern/track.json').read_text())['notes']
        for chamber in [False,True]:
            mid = lantern.build(STUDIO/'outputs/Lantern',chamber)
            with tempfile.TemporaryDirectory() as temp:
                path = Path(temp)/'test.mid'
                mid.save(path)
                parts = performance(mido.MidiFile(path))
            self.assertEqual(set(parts),set(lantern.CHAMBER) if chamber else set(DESKS)-KIT-{'Violins II','Harpsichord','Solo violin'})
            self.assertEqual(sorted((round(n.start,4),n.pitch,n.velocity,round(n.end,4))
                                    for n in parts['Piano']),
                             sorted((t,p,v,end) for t,p,_,v,end in reference))
            for name,notes in parts.items():
                self.assertTrue(all(0<=n.start<n.end<266.84 for n in notes))
                if name not in ('Piano','Harp'):
                    self.assertTrue(all(a.end<=b.start for a,b in zip(notes,notes[1:])))

    @unittest.skipUnless((ROOT/'samples/Strings').exists(),'requires python fetch.py')
    def test_render(self):
        note = performance(prelude.example())['Violin I'][0]
        wave = render_part('Violin I',[note],11*RATE,None)
        self.assertTrue(np.all(np.isfinite(wave)))
        self.assertGreater(abs(wave).max(),.001)
        self.assertLess(abs(wave).max(),1)
        self.assertLess(abs(wave[-RATE:]).max(),1e-5)
        self.assertGreater(np.std(wave[:,0]),np.std(wave[:,1]))

if __name__ == '__main__':
    unittest.main()
