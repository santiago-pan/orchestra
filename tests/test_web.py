"""The version of the page that goes online."""
from html import escape
import json
import re
import struct
import unittest
from xml.etree import ElementTree
import web
from src.score import ROOT

def box(kind, body):
    return struct.pack('>I4s',len(body)+8,kind)+body

class WebTests(unittest.TestCase):
    def test_index_moves_to_the_front_and_still_finds_the_sound(self):
        start = len(box(b'ftyp',b'M4A '))
        def index(*spots):
            stco = box(b'stco',struct.pack('>II',0,len(spots))+struct.pack(f'>{len(spots)}I',*spots))
            return box(b'moov',box(b'mvhd',b'head')+box(b'trak',box(b'mdia',box(b'minf',box(b'stbl',stco)))))
        sound = box(b'mdat',b'firstsecond')
        moved = web.index_first(box(b'ftyp',b'M4A ')+sound+index(start+8,start+13))
        self.assertEqual([b[0] for b in web.boxes(moved)],['ftyp','moov','mdat'])
        at = moved.index(b'stco')+12
        first,second = struct.unpack_from('>2I',moved,at)
        self.assertEqual((moved[first:first+5],moved[second:second+6]),(b'first',b'second'))
        self.assertEqual(web.index_first(moved),moved)

    @unittest.skipUnless((ROOT/'dist/index.html').exists(),'Run web.py')
    def test_site_is_complete_and_holds_nothing_private(self):
        page = (ROOT/'dist/index.html').read_text()
        self.assertNotIn('id="mixer"',page)
        songs = json.loads(re.search(r'<script id="songs"[^>]*>(.*?)</script>',page,re.S)[1])
        for text in [page]+[(ROOT/'dist/library/songs'/(s['id']+'.js')).read_text() for s in songs]:
            self.assertNotRegex(text,r'/Users/|previews/|localhost')
        for s in songs:
            self.assertRegex(s['v'],r'^[0-9a-f]{10}$')
            data = json.loads((ROOT/'dist/library/songs'/(s['id']+'.js')).read_text()[len('deliver('):-3])
            for path in data['seats'].values():
                with (ROOT/'dist'/path).open('rb') as f:
                    self.assertIn(b'moov',f.read(64),path)
            # Whoever hears the borrowed audience must be told its licence.
            if 'Audience' in data['parts']:
                version = '4.0' if s['id']=='summer' else '3.0'
                self.assertTrue(data['credits'].startswith('The concert hall recordings of this song, from every seat, include the audience credited below.\n'
                    f'They are shared under CC BY-SA {version}: https://creativecommons.org/licenses/by-sa/{version}/'),s['id'])
            if s['id']=='beethoven-5':
                self.assertIn('modelled on the Main Hall of the Concertgebouw',data['credits'])
            if s['id']=='summer':
                self.assertIn('shared under the same licence, CC BY-SA 4.0',data['credits'])
        for hall in json.loads(re.search(r'<script id="places"[^>]*>(.*?)</script>',page,re.S)[1]).values():
            self.assertEqual((ROOT/'dist'/hall['picture'].split('?')[0]).read_bytes()[:2],b'\xff\xd8')
        # Every song has a page of its own, with its name in the preview of a shared link.
        self.assertEqual({p.stem for p in (ROOT/'dist/pages').glob('*.html')},{s['id'] for s in songs})
        texts = set()
        for s in songs:
            self.assertRegex(s['id'],r'^[a-z0-9-]+$')
            self.assertFalse((ROOT/'dist'/s['id']).exists(),'This address belongs to a file')
            alone = (ROOT/'dist/pages'/(s['id']+'.html')).read_text()
            self.assertIn(f'<link rel="canonical" href="{web.SITE}{s["id"]}">',alone)
            self.assertIn(f'<meta property="og:title" content="{escape(s["title"])}, {escape(s["composer"])}">',alone)
            for part,end in (('<style>','<body>'),('<div id="stage">','<dialog id="notes"'),('<dialog id="sources"','</html>')):
                self.assertEqual(alone[alone.index(part):alone.index(end)],page[page.index(part):page.index(end)])
            # Its words are there without the script, and nothing else on the page says otherwise.
            self.assertIn(f'<title>{escape(s["title"])}, {escape(s["composer"])} · Orchestra</title>',alone)
            self.assertIn(f'<h1>{escape(s["title"])}</h1>',alone)
            self.assertIn(f'<p id="story">{escape(s["note"])}</p>',alone)
            self.assertGreater(len(s['note'].split()),60,s['id'])
            facts = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',alone,re.S)[1])
            self.assertEqual((facts['@type'],facts['url'],facts['name']),('MusicRecording',web.SITE+s['id'],s['title']))
            self.assertEqual('composer' in facts['recordingOf'],not s['composer'].startswith('Attributed'))
            told = re.search(r'<meta name="description" content="(.*?)">',alone)[1]
            self.assertLess(len(told),180,s['id'])
            texts.add(told)
        self.assertEqual(len(texts),len(songs))
        # Every song can be reached by a plain link.
        self.assertEqual(re.findall(r'<a class="song" href="/([^"]+)"',page),[s['id'] for s in songs])
        self.assertIn(f'<title>{web.TITLE}</title>',page)
        # A search engine is told of the page and of every song.
        tree = ElementTree.parse(ROOT/'dist/sitemap.xml')
        listed = [loc.text for loc in tree.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(listed,[web.SITE]+[web.SITE+s['id'] for s in songs])
        self.assertIn(f'Sitemap: {web.SITE}sitemap.xml',(ROOT/'dist/robots.txt').read_text().splitlines())
        for name in re.findall(r'(?:href|content)="(?:https://orchestra\.pancarneiro\.com/)?([\w-]+\.(?:svg|png|jpg))"',page):
            self.assertTrue((ROOT/'dist'/name).exists(),name)

if __name__=='__main__':
    unittest.main()
