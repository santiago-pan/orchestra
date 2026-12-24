"""Build Orchestra.html: one page with every song in library.json.

Each song names a render in previews/ made with --hall. Run this again after adding one.
A song that has not been rendered yet is left out.
"""
import argparse
import json
from pathlib import Path
import shutil
import numpy as np
import soundfile as sf
from src.halls import HOUSES
from src.places import PLACES
from src.score import ROOT

STEP = 10  # Levels per second, for the lights on stage
OUT = ROOT/'library'
# The live view, in the order the files need each other. It takes the measures of the halls from src/plans.js.
LIVE = ('shapes','hall','vienna','amsterdam','instruments','faces','people','motion','players','view')

def levels(path, frames):
    x,sr = sf.read(path,dtype='float32')
    size = sr//STEP
    power = np.mean(x[:len(x)//size*size].reshape(-1,size*2)**2,axis=1)
    return np.round(100*(power/max(power.max(),1e-12))**.25).astype(int).tolist()

def song(entry):
    """What the page needs to play one song and light its stage. Every time is in seconds.

    also has the same performance in other halls. The notes and the lights are those of the first.
    """
    data = performance(entry,ROOT/'previews'/entry['folder'],entry['id'])
    for name in entry.get('also',[]):
        folder = ROOT/'previews'/name
        house = json.loads((folder/'performance.json').read_text())['stage']['house']
        other = performance(entry,folder,entry['id']+'-'+house)
        if abs(other['duration']-data['duration'])>.01 or {d:p['notes'] for d,p in other['parts'].items()}!={d:p['notes'] for d,p in data['parts'].items()}:
            raise ValueError(f"{entry['id']}: {name} is not the same performance as {entry['folder']}")
        data.setdefault('also',[]).append({k:other[k] for k in ('stage','seats','mixer','credits')})
    return data

def performance(entry, folder, name):
    info = json.loads((folder/'performance.json').read_text())
    if 'stage' not in info:
        raise ValueError(f"{entry['id']}: render {folder.name} with --hall")
    playing = next(iter(info['presets'].values())) if info.get('presets') else list(info['parts'])
    stage = dict(info['stage'],seats=[s for s in info['stage']['seats'] if s[0] in playing])
    if stage.get('conductor') and 'Piano' not in playing:
        stage['conductor'] = [0,-.35]
    best = folder/entry.get('audio','Orchestra.m4a')
    # The same performance from every seat: the best one, and the others for the live view
    seats = {'seat':copied(best,f"{name}-hall.m4a")}
    for seat in PLACES:
        if (heard := folder/'seats'/(seat+'.m4a')).exists():
            seats[seat] = copied(heard,f"{name}-{seat}.m4a")
    return dict(id=entry['id'],stage=stage,seats=seats,duration=round(sf_length(best),3),mixer=f'previews/{folder.name}/Listen.html',
        chapters=[[max(0,t),title] for t,title in info.get('chapters',[])],credits=(folder/'Credits.txt').read_text(),
        parts={desk:dict(notes=part['notes'],crowd=part.get('crowd',False),levels=levels(folder/'stems'/(desk+'.flac'),info['duration']))
               for desk,part in info['parts'].items() if desk in playing})

def copied(source, name):
    copy = OUT/'audio'/name
    if not copy.exists() or copy.stat().st_mtime<source.stat().st_mtime:
        shutil.copy2(source,copy)
    return 'library/audio/'+name

def sf_length(path):
    return sf.info(path.with_suffix('.wav')).duration

def script(name, value):
    # A script tag loads from disk without a server, where fetch does not.
    return f"{name}({json.dumps(value,separators=(',',':'),ensure_ascii=False)});\n"

def build(entries, only=None):
    (OUT/'audio').mkdir(parents=True,exist_ok=True)
    (OUT/'songs').mkdir(exist_ok=True)
    listing = []
    for entry in entries:
        path = OUT/'songs'/(entry['id']+'.js')
        if not path.exists() and not (ROOT/'previews'/entry['folder']/'performance.json').exists():
            print(f"{entry['title']}: left out, not rendered yet ({entry['folder']})",flush=True)
            continue
        if only and entry['id'] not in only and path.exists():
            data = json.loads(path.read_text()[len('deliver('):-3])
        else:
            data = song(entry)
            path.write_text(script('deliver',data))
        listing.append({k:entry[k] for k in ('id','title','composer','about','group')}|dict(duration=data['duration']))
        # The halls it plays in, when they are real ones: the city and the whole name of each
        if data['stage'].get('house'):
            listing[-1]['halls'] = [[HOUSES[d['stage']['house']].city,HOUSES[d['stage']['house']].title] for d in (data,*data.get('also',[]))]
        print(entry['title'],flush=True)
    if not listing:
        raise SystemExit('No song has been rendered yet. Start with: python -m scores.repertoire fate')
    page = (ROOT/'src/library.html').read_text()
    page = page.replace('/*STAGE*/',(ROOT/'src/plans.js').read_text()+(ROOT/'src/stage.js').read_text())
    page = page.replace('/*LIVE*/','\n'.join((ROOT/'src/live'/(n+'.js')).read_text() for n in LIVE))
    page = page.replace('/*SONGS*/',json.dumps(listing,ensure_ascii=False).replace('<','\\u003c'))
    (ROOT/'Orchestra.html').write_text(page)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('song',nargs='*',help='Only rebuild these ids from library.json. Omit for all.')
    args = parser.parse_args()
    entries = json.loads((ROOT/'library.json').read_text())
    unknown = set(args.song)-{e['id'] for e in entries}
    if unknown:
        parser.error('Not in library.json: '+', '.join(sorted(unknown)))
    build(entries,args.song)
