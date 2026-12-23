"""The page with every song."""
import json
import re
import subprocess
import unittest
import library
from src.places import PLACES
from src.score import ROOT

ENTRIES = json.loads((ROOT/'library.json').read_text())
BUILT = (ROOT/'Orchestra.html').exists()

def length(path):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',ROOT/path],capture_output=True,text=True,check=True).stdout)

def info(*starts):
    return dict(parts={'Flute':dict(notes=[[t,t+.5,70,60] for t in starts])})

class LibraryTests(unittest.TestCase):
    def test_rooms_must_hold_the_same_music(self):
        self.assertTrue(library.same_music(info(1,2),info(1,2),0))
        self.assertFalse(library.same_music(info(1,2.1),info(1,2),0))
        self.assertFalse(library.same_music(info(1),info(1,2),0))
        # Tuning up in the hall comes before the music.
        self.assertTrue(library.same_music(info(3,35,36),info(1,2),34))

    def test_songs_have_different_names(self):
        self.assertEqual(len({e['id'] for e in ENTRIES}),len(ENTRIES))
        for e in ENTRIES:
            self.assertRegex(e['id'],r'^[a-z0-9-]+$')

    @unittest.skipUnless(BUILT,'Run library.py')
    def test_every_song_is_ready_to_play(self):
        page = (ROOT/'Orchestra.html').read_text()
        listed = json.loads(re.search(r'<script id="songs"[^>]*>(.*?)</script>',page,re.S)[1])
        made = [e for e in ENTRIES if (ROOT/'library/songs'/(e['id']+'.js')).exists()]
        self.assertEqual([s['id'] for s in listed],[e['id'] for e in made])
        for e in made:
            text = (ROOT/'library/songs'/(e['id']+'.js')).read_text()
            data = json.loads(text[len('deliver('):-3])
            for room in data['rooms'].values():
                self.assertTrue((ROOT/room['audio']).exists() and (ROOT/room['mixer']).exists())
                self.assertTrue(all(0<=t<room['duration'] for t,_ in room['chapters']))
            self.assertTrue({s[0] for s in data['stage']['seats']}<=set(data['parts']))
            # The same moment in every seat of the hall, so that you can change seats while it plays
            self.assertEqual(set(data['seats']),set(PLACES),e['id'])
            for path in data['seats'].values():
                self.assertAlmostEqual(length(path),length(data['rooms']['hall']['audio']),delta=.001)
            self.assertAlmostEqual(data['rooms']['hall']['duration']-data['rooms']['room']['duration']
                if not data['rooms']['room']['offset'] else 0,0,delta=.05)

if __name__=='__main__':
    unittest.main()
