"""The page with every song."""
import json
import re
import subprocess
import unittest
import library
from src.halls import HOUSES, USUAL
from src.places import PLACES
from src.score import ROOT

ENTRIES = json.loads((ROOT/'library.json').read_text())
BUILT = (ROOT/'Orchestra.html').exists()

def length(path):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',ROOT/path],capture_output=True,text=True,check=True).stdout)

class LibraryTests(unittest.TestCase):
    def test_songs_have_different_names(self):
        self.assertEqual(len({e['id'] for e in ENTRIES}),len(ENTRIES))
        for e in ENTRIES:
            self.assertRegex(e['id'],r'^[a-z0-9-]+$')

    @unittest.skipUnless(BUILT,'Run library.py')
    def test_every_song_is_ready_to_play(self):
        page = (ROOT/'Orchestra.html').read_text()
        listed = json.loads(re.search(r'<script id="songs"[^>]*>(.*?)</script>',page,re.S)[1])
        made = [e for e in ENTRIES if (ROOT/'library/songs'/(e['id']+'.js')).exists()]
        self.assertEqual({s['id'] for s in listed},{e['id'] for e in made})
        for e in made:
            text = (ROOT/'library/songs'/(e['id']+'.js')).read_text()
            data = json.loads(text[len('deliver('):-3])
            self.assertTrue((ROOT/data['mixer']).exists())
            self.assertTrue(all(0<=t<data['duration'] for t,_ in data['chapters']))
            self.assertTrue({s[0] for s in data['stage']['seats']}<=set(data['parts']))
            # The same moment in every seat of the hall, so that you can change seats while it plays
            self.assertEqual(set(data['seats']),{'seat',*PLACES},e['id'])
            for path in data['seats'].values():
                self.assertAlmostEqual(length(path),length(data['seats']['seat']),delta=.001)
            # And in every other hall, so that you can travel there in the middle of a bar
            self.assertEqual(len(data.get('also',[])),len(e.get('also',[])))
            for other in data.get('also',[]):
                self.assertTrue((ROOT/other['mixer']).exists())
                self.assertNotEqual(other['stage']['house'],data['stage'].get('house'))
                self.assertEqual(sorted(s[:2] for s in other['stage']['seats']),sorted(s[:2] for s in data['stage']['seats']))
                self.assertEqual(other['stage']['beats'],data['stage']['beats'])
                self.assertEqual(set(other['seats']),set(data['seats']))
                self.assertFalse(set(other['seats'].values())&set(data['seats'].values()))
                for path in other['seats'].values():
                    self.assertAlmostEqual(length(path),length(data['seats']['seat']),delta=.001)
        # The list of songs names every hall, the page describes it, and the credits say what the hall is.
        halls = json.loads(re.search(r'<script id="places"[^>]*>(.*?)</script>',page,re.S)[1])
        self.assertEqual(set(halls),{h for s in listed for h in s['halls']})
        for name,p in halls.items():
            self.assertTrue((ROOT/p['picture'].split('?')[0]).exists(),name)
            self.assertTrue(p['story'] and p['size'],name)
            self.assertEqual('at' in p,name!=USUAL)
        # Hall by hall: the songs of one follow each other.
        first = [s['halls'][0] for s in listed]
        self.assertEqual(first,sorted(first,key=list(halls).index))
        for s in listed:
            data = json.loads((ROOT/'library/songs'/(s['id']+'.js')).read_text()[len('deliver('):-3])
            here = [data,*data.get('also',[])]
            self.assertEqual(s['halls'],[d['stage'].get('house',USUAL) for d in here])
            for d in here:
                if d['stage'].get('house'):
                    self.assertIn(HOUSES[d['stage']['house']].credit,d['credits'])

if __name__=='__main__':
    unittest.main()
