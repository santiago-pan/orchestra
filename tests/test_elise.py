import os
import unittest
from pathlib import Path
import json
from scores import elise
from src.score import performance

SOURCE = Path(os.environ.get('VOYAGE_STUDIO',elise.STUDIO))/elise.SOURCE

@unittest.skipUnless((SOURCE/'song.json').exists(),'needs the Classics piano take')
class EliseTests(unittest.TestCase):
    def setUp(self):
        self.events = json.loads((SOURCE/'song.json').read_text())['events']
        self.parts = elise.score(self.events)

    def test_piano_clock(self):
        ns = performance(elise.midi(self.events,self.parts,['Piano']))['Piano']
        recorded = json.loads((SOURCE/'hall-dry.notes').read_text())
        self.assertEqual(len(ns),len(recorded))
        # Simultaneous left and right hand attacks can round to the same MIDI tick.
        ns.sort(key=lambda n:(n.pitch,n.start))
        recorded.sort(key=lambda n:(n[1],n[0]))
        for note,(time,key,velocity) in zip(ns,recorded):
            self.assertEqual((note.pitch,note.velocity),(key,velocity))
            self.assertAlmostEqual(note.start,time,delta=.0001)

    def test_melody_without_piano(self):
        orch = performance(elise.midi(self.events,self.parts,list(self.parts)))
        self.assertNotIn('Piano',orch)
        # Grand Piano's left-hand arpeggio touches middle C once at unit 100.
        for t,kind,key,_ in self.events:
            if kind!=3 or key<60 or abs(t-elise.TIMES[100])<.01:
                continue
            self.assertTrue(any(note.pitch==key and abs(note.start-t)<.0001
                                for notes in orch.values() for note in notes),(t,key))
        self.assertTrue(all(k in orch for k in elise.CHAMBER if k!='Piano'))
