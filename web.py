"""Build dist/: the library page as a website, without the mixer pages. deploy.sh publishes it."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import sys
from src.score import ROOT

SITE = 'https://orchestra.pancarneiro.com/'
ABOUT = 'Sit in a concert hall and hear a virtual orchestra play Beethoven, Brahms, Bach, Grieg and Purcell. Choose your seat, or stand among the players.'
OUT = ROOT/'dist'
HEAD = f'''<meta name="description" content="{ABOUT}">
<link rel="canonical" href="{SITE}">
<link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon-180.png">
<meta name="theme-color" content="#1a1613">
<meta property="og:type" content="website"><meta property="og:url" content="{SITE}"><meta property="og:title" content="Orchestra">
<meta property="og:description" content="{ABOUT}">
<meta property="og:image" content="{SITE}share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">'''
AUDIENCE = '''The concert hall recordings of this song, from every seat, include the audience credited below.
They are shared under CC BY-SA 3.0: https://creativecommons.org/licenses/by-sa/3.0/

'''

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
    for entry in songs:
        name = f"library/songs/{entry['id']}.js"
        data = json.loads((ROOT/name).read_text()[len('deliver('):-3])
        for room in data['rooms'].values():
            del room['mixer']
        if 'CC BY-SA 3.0' in data['credits'].split('\n')[0]:
            data['credits'] = AUDIENCE+data['credits']
        text = f"deliver({json.dumps(data,separators=(',',':'),ensure_ascii=False)});\n".encode()
        version = hashlib.sha256(text)
        put(OUT/name,text)
        for path in [r['audio'] for r in data['rooms'].values()]+list(data['seats'].values()):
            sound = index_first((ROOT/path).read_bytes())
            version.update(sound)
            put(OUT/path,sound)
        entry['v'] = version.hexdigest()[:10]
    page = page.replace(listed[0],listed[1]+json.dumps(songs,ensure_ascii=False).replace('<','\\u003c')+listed[3])
    page,mixers = re.subn(r'<a id="mixer".*?</a>','',page)
    if mixers!=1 or page.count('<!--WEB-->')!=1:
        sys.exit('Orchestra.html is not as expected. Run library.py first.')
    put(OUT/'index.html',page.replace('<!--WEB-->',HEAD).encode())
    put(OUT/'credits.txt',(ROOT/'CREDITS.md').read_bytes())
    for source in [*(ROOT/'src/web').glob('*.*'),*(ROOT/'vendor/three').glob('*')]:
        if not source.name.startswith('.'):
            put(OUT/(source.name if source.parent.name=='web' else f'vendor/three/{source.name}'),source.read_bytes())
    size = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())
    print(f'dist: {len(songs)} songs, {size/1e6:.0f} MB')

if __name__=='__main__':
    build()
