"""The live view: every player on stage, with hands that reach their instruments."""
import base64
import hashlib
import json
import re
import shutil
import subprocess
import unittest
import library
from scores.repertoire import OPENS
from src import hall
from src.halls import HOUSES
from src.places import PLACES, place
from src.score import ROOT

THREE = 'exxddbKNneFQQuKzdPg1ZtjHFGaXr4/etFWLD7UopYU='  # Published with three 0.159.0
READY = shutil.which('node') and (ROOT/'library/songs').exists()

class LiveTests(unittest.TestCase):
    def test_three_is_the_published_file(self):
        folder = ROOT/'vendor/three'
        self.assertEqual(base64.b64encode(hashlib.sha256((folder/'three.min.js').read_bytes()).digest()).decode(),THREE)
        self.assertIn('MIT',(folder/'LICENSE').read_text())

    @unittest.skipUnless((ROOT/'Orchestra.html').exists(),'Run library.py')
    def test_page_holds_the_current_live_view(self):
        page = (ROOT/'Orchestra.html').read_text()
        for name in ['plans','stage',*('live/'+n for n in library.LIVE)]:
            self.assertIn((ROOT/'src'/(name+'.js')).read_text(),page,'Run library.py')
        self.assertNotRegex(page,r'(src|href)="https?:')

    @unittest.skipUnless(READY,'Needs node and the library')
    def test_everyone_plays_with_hands_on_the_instrument(self):
        run = subprocess.run(['node',ROOT/'tests/live.mjs',ROOT,','.join(library.LIVE)],capture_output=True,text=True,timeout=120)
        self.assertEqual(run.returncode,0,run.stderr[-2000:])
        found = json.loads(run.stdout)
        # What is seen from a seat must match what was recorded there.
        self.assertEqual(list(found['halls']),list(HOUSES))
        self.addCleanup(hall.enter)
        for house,shown in found['halls'].items():
            hall.enter(house)
            seats = shown['seats']
            # So must the walls: an echo comes from where they are drawn.
            self.assertEqual({k:v for k,v in shown['walls'].items() if k!='floor'},{k:v for k,v in hall.WALLS.items() if k!='floor'})
            self.assertEqual(list(seats),['seat',*PLACES])
            self.assertEqual(tuple(seats['seat']['at']),hall.LISTENER)
            for name in PLACES:
                here = seats[name]
                self.assertEqual(((tuple(here['at']),tuple(here['look'][:2])),(tuple(here['close']),tuple(here['closeLook'][:2]))),(place(name,False),place(name,True)),(house,name))
        for name,s in found['shapes'].items():
            with self.subTest(name):
                self.assertEqual(s['bad'],0)
                self.assertGreater(s['triangles'],0)
        # Ten faces and ten heads of hair can be on stage, each in full and simpler from afar.
        for kind in ('head','hair'):
            near = {n for n in found['shapes'] if n.startswith(kind) and not n.endswith(' far')}
            self.assertGreater(len(near),7)
            for n in near:
                self.assertLess(found['shapes'][n+' far']['triangles'],found['shapes'][n]['triangles']/4)
                self.assertLess(found['shapes'][n]['size'],.35)
        self.assertTrue(found['songs'])
        for name,song in found['songs'].items():
            with self.subTest(name):
                self.assertEqual(song['players'],song['seats'])
                self.assertEqual(song['off'],[],'Not on the stage seen from above')
                self.assertEqual(song['squeezed'],[],'Inside a pilaster of the organ')
                self.assertEqual((song['bad'],song['offbow']),(0,0))
                near = min(5,song['players'])
                self.assertEqual(song['near']['heads'],[song['people']-near,near])
                self.assertGreater(song['near']['lids'],10)
                self.assertGreater(song['up'],.99)      # Up in time for every note
                self.assertLess(song['reach'],.02)      # Metres between a hand and where it should be
                self.assertLess(song['fastest'],7)      # Metres a second. Faster would be a jump.
                self.assertGreater(song['shots'],3)
                if d := song['drummed']:
                    self.assertGreater(d['front'],.18)      # Hands before the body, not beside or behind it
                    self.assertGreater(d['apart'],.05)      # and never crossed
                    self.assertLess(d['turn'],3)            # Radians a second
                    self.assertLess(d['miss'],1.1)          # Every stroke on its drum
                # The first piece in each hall begins with the conductor walking on.
                self.assertEqual(bool(song['walk']),name in OPENS)
                if walk := song['walk']:
                    self.assertEqual((walk['off'],walk['ends']),(0,0))
                    self.assertGreater(walk['close'],.5)    # Metres from the nearest chair
                    self.assertLess(walk['step'],1.2*10)    # Even steps along a way of about ten metres
                    self.assertLess(walk['begins'][0],-9)

if __name__=='__main__':
    unittest.main()
