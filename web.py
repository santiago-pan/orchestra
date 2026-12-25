"""Build dist/: the library page as a website, without the mixer pages. deploy.sh publishes it."""
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
import struct
import sys
from src.score import ROOT

SITE = 'https://orchestra.pancarneiro.com/'
ABOUT = 'Sit in a concert hall and hear a virtual orchestra play Beethoven, Vivaldi, Mozart, Strauss, Rossini, Brahms, Bach, Mendelssohn, Mahler, Grieg, Tchaikovsky, Dvořák, Bizet and Purcell. Choose your seat, or stand among the players.'
TITLE = 'Orchestra: classical music in 3D concert halls'
OUT = ROOT/'dist'

def stated(value):
    """Facts for search engines, in the words of schema.org."""
    return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org',**value},ensure_ascii=False).replace('<','\\u003c')+'</script>'

def head(path='', title=TITLE, about=ABOUT, facts=''):
    """What a browser tab, a search engine and a link preview say about the page, or about one song."""
    title,about = escape(title),escape(about)
    return f'''<meta name="description" content="{about}">
<link rel="canonical" href="{SITE}{path}"><meta name="robots" content="max-image-preview:large">
<link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon-180.png">
<meta name="theme-color" content="#1a1613">
<meta property="og:type" content="website"><meta property="og:site_name" content="Orchestra"><meta property="og:url" content="{SITE}{path}"><meta property="og:title" content="{title}">
<meta property="og:description" content="{about}">
<meta property="og:image" content="{SITE}share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A virtual orchestra playing in a concert hall">
<meta name="twitter:card" content="summary_large_image">
{facts}'''

def recording(song, about):
    piece = {'@type':'MusicComposition','name':song['title']}
    # A piece that is only attributed to someone names nobody here.
    if not song['composer'].startswith('Attributed'):
        piece['composer'] = {'@type':'Person','name':song['composer']}
    minutes,seconds = divmod(int(song['duration']),60)
    return stated({'@type':'MusicRecording','name':song['title'],'url':SITE+song['id'],'description':about,'image':SITE+'share.jpg',
        'duration':f'PT{minutes}M{seconds}S','isAccessibleForFree':True,'recordingOf':piece})

def programme(songs, places):
    """The list of songs as plain links. The script of the page puts its own in place of it."""
    text = '<h2>Tonight’s programme</h2>'
    for hall in dict.fromkeys(s['hall'] for s in songs):
        place = places[hall]
        text += f"<h3>{escape(', '.join(filter(None,(place['name'],place['city']))))}</h3>"
        text += ''.join(f'<a class="song" href="/{s["id"]}"><b>{escape(s["title"])}</b><span>{escape(s["composer"])}</span></a>' for s in songs if s['hall']==hall)
    return f'<div id="list">{text}</div>'

def fill(page, title, about, composer='', note=''):
    """Put the words of a song in the page itself, for those who read it without its script."""
    for empty,full in (('<div class="small" id="composer"></div>',f'<div class="small" id="composer">{escape(composer)}</div>'),
                       ('<h1></h1>',f'<h1>{escape(title)}</h1>'),('<p id="about"></p>',f'<p id="about">{escape(about)}</p>'),
                       ('<h2 id="piece"></h2>',f'<h2 id="piece">{escape(title)}</h2>'),('<p id="story"></p>',f'<p id="story">{escape(note)}</p>')):
        if page.count(empty)!=1:
            sys.exit('Orchestra.html is not as expected: '+empty)
        page = page.replace(empty,full)
    return page

def boxes(data, start=0, end=None):
    at,end = start,len(data) if end is None else end
    while at<end:
        size,kind = struct.unpack_from('>I4s',data,at)
        head = 8
        if size==1:
            size,head = struct.unpack_from('>Q',data,at+8)[0],16
        elif size==0:
            size = end-at
        yield kind.decode('latin1'),at,head,size
        at += size

def index_first(data):
    """The same recording with its index before the sound, so that a browser can play it while it loads."""
    parts = list(boxes(data))
    kinds = [p[0] for p in parts]
    if kinds.index('moov')<kinds.index('mdat'):
        return data
    _,at,_,size = parts[kinds.index('moov')]
    moov = bytearray(data[at:at+size])
    def shift(start, end):
        for kind,at,head,length in boxes(moov,start,end):
            if kind in ('trak','mdia','minf','stbl'):
                shift(at+head,at+length)
            elif kind in ('stco','co64'):
                form = 'I' if kind=='stco' else 'Q'
                count = struct.unpack_from('>I',moov,at+head+4)[0]
                spots = struct.unpack_from(f'>{count}{form}',moov,at+head+8)
                struct.pack_into(f'>{count}{form}',moov,at+head+8,*(s+size for s in spots))
    shift(8,len(moov))
    first = parts[0]
    cut = first[1]+first[3]
    return data[:cut]+bytes(moov)+data[cut:at]+data[at+size:]

def put(path, data):
    """Leave a file that has not changed alone, so that it is not uploaded again."""
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists() or path.read_bytes()!=data:
        path.write_bytes(data)

def build():
    page = (ROOT/'Orchestra.html').read_text()
    listed = re.search(r'(<script id="songs"[^>]*>)(.*?)(</script>)',page,re.S)
    songs = json.loads(listed[2])
    heard = set()
    for entry in songs:
        name = f"library/songs/{entry['id']}.js"
        data = json.loads((ROOT/name).read_text()[len('deliver('):-3])
        del data['mixer']
        text = f"deliver({json.dumps(data,separators=(',',':'),ensure_ascii=False)});\n".encode()
        version = hashlib.sha256(text)
        put(OUT/name,text)
        for path in data['seats'].values():
            sound = index_first((ROOT/path).read_bytes())
            version.update(sound)
            put(OUT/path,sound)
            heard.add(OUT/path)
        entry['v'] = version.hexdigest()[:10]
    places = json.loads(re.search(r'<script id="places"[^>]*>(.*?)</script>',page,re.S)[1])
    for hall in places.values():
        path = hall['picture'].split('?')[0]
        put(OUT/path,(ROOT/path).read_bytes())
    page = page.replace(listed[0],listed[1]+json.dumps(songs,ensure_ascii=False).replace('<','\\u003c')+listed[3])
    page,mixers = re.subn(r'<a id="mixer".*?</a>','',page)
    if mixers!=1 or page.count('<!--WEB-->')!=1:
        sys.exit('Orchestra.html is not as expected. Run library.py first.')
    if page.count('<button id="credits">')!=1 or page.count('<title>Orchestra</title>')!=1:
        sys.exit('Orchestra.html is not as expected. Run library.py first.')
    page = page.replace('<button id="credits">',programme(songs,places)+'<button id="credits">')
    site = stated({'@type':'WebSite','name':'Orchestra','alternateName':SITE.split('/')[2],'url':SITE,'description':ABOUT})
    front = fill(page,'Orchestra',ABOUT).replace('<title>Orchestra</title>',f'<title>{escape(TITLE)}</title>')
    put(OUT/'index.html',front.replace('<!--WEB-->',head(facts=site)).encode())
    # Recordings that no song uses any more
    for old in set((OUT/'library/audio').glob('*.m4a'))-heard:
        old.unlink()
    # The same page at the address of each song, so that a shared link shows its name. deploy.sh serves these without .html.
    for old in (OUT/'pages').glob('*.html'):
        if old.stem not in {s['id'] for s in songs}:
            old.unlink()
    for s in songs:
        name = f"{s['title']}, {s['composer']}"
        where = places[s['hall']]
        room = f"a 3D model of the {where['name']}, {where['city']}" if where['city'] else 'a 3D concert hall'
        about = f"{s['about']}. Played by a virtual orchestra in {room}. Choose your seat."
        alone = fill(page,s['title'],s['about'],s['composer'],s.get('note','')).replace('<title>Orchestra</title>',f'<title>{escape(name)} · Orchestra</title>')
        put(OUT/'pages'/(s['id']+'.html'),alone.replace('<!--WEB-->',head(s['id'],name,about,recording(s,about))).encode())
    # What a search engine reads: every address of the site
    pages = ''.join(f'  <url><loc>{SITE}{path}</loc></url>\n' for path in ['',*(s['id'] for s in songs)])
    put(OUT/'sitemap.xml',f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{pages}</urlset>\n'.encode())
    put(OUT/'robots.txt',f'User-agent: *\nDisallow:\n\nSitemap: {SITE}sitemap.xml\n'.encode())
    put(OUT/'credits.txt',(ROOT/'CREDITS.md').read_bytes())
    for source in [*(ROOT/'src/web').glob('*.*'),*(ROOT/'vendor/three').glob('*')]:
        if not source.name.startswith('.'):
            put(OUT/(source.name if source.parent.name=='web' else f'vendor/three/{source.name}'),source.read_bytes())
    size = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())
    print(f'dist: {len(songs)} songs, {size/1e6:.0f} MB')

if __name__=='__main__':
    build()
