import unittest
from unittest.mock import patch
import numpy as np
from src.audio import RATE, render_part
from src.phrasing import SCALES, phrases, scale_for, extend
from src.score import Note, ROOT
from src import stage


class WindTests(unittest.TestCase):
    def test_articulation(self):
        # Connect a step under one breath, then separate a repeated pitch,
        # an actual rest and overlapping polyphonic notes.
        ns = [Note(i,i+.96,p,70) for i,p in enumerate([76,75,75])]
        ns.extend([Note(3.2,4.35,69,67), Note(3.7,4.35,72,65)])
        self.assertEqual([[n.pitch for n in group] for group in phrases(ns)],
                         [[76,75],[75],[69],[72]])

    def test_dynamics(self):
        for desk in ['Clarinet','Oboe','Flute','Bassoon','Horn']:
            for velocity,layer in [(44,'pp'),(92,'mf'),(112,'ff')]:
                root,path,a,b = scale_for(desk,60,velocity)
                self.assertEqual(SCALES[path.name]['dynamic'],layer)
                self.assertGreater(b-a,80)
                self.assertLess(abs(root-60),.5)
        self.assertIsNone(scale_for('Piccolo',84,64))

    def test_sustain(self):
        t=np.arange(RATE)/RATE
        signal=np.cos(2*np.pi*440*t)
        wave=extend(signal,5*RATE,round(RATE/440),RATE)
        self.assertEqual(len(wave),5*RATE)
        self.assertLess(np.max(np.abs(np.diff(wave))),.065)
        self.assertGreater(np.std(wave[-RATE:]),.65)

    @unittest.skipUnless((ROOT/'samples/Scales').exists(),'needs the Iowa scales')
    def test_connected_and_long_notes(self):
        notes=[Note(i*.21,i*.21+.175,pitch,78) for i,pitch in enumerate([76,75,76,71])]
        notes.append(Note(.84,4.8,69,61))
        for desk in ['Clarinet','Flute','Oboe']:
            x=render_part(desk,notes,8*RATE,None)
            self.assertTrue(np.all(np.isfinite(x)))
            self.assertGreater(np.std(x[int(4.1*RATE):int(4.5*RATE)]),.002)
            self.assertLess(np.max(np.abs(x)),1)
            self.assertLess(np.max(np.abs(x[-RATE//2:])),1e-5)
            for i in range(1,5):
                center=round(i*.21*RATE)
                self.assertGreater(np.std(x[center-480:center+480]),.001)

    def test_room_fallback(self):
        with patch.object(stage,'ROOM',ROOT/'missing.sdir'):
            response=lambda: [np.array([.1],dtype='f')]*2
            x=stage.place(np.ones(2400,dtype='f'),.3,RATE,.38,response)
            self.assertEqual(x.shape,(2400,2))
            self.assertGreater(x[:,1].mean(),x[:,0].mean())
