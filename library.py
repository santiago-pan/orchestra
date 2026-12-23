"""Build Orchestra.html: one page with every song in library.json, in the small room and the concert hall.

Each song names two renders in previews/, one of them made with --hall. Run this again after adding one.
A song that has not been rendered yet is left out.
"""
import argparse
import json
from pathlib import Path
import shutil
import numpy as np
import soundfile as sf
from src.places import PLACES
from src.score import ROOT

STEP = 10  # Levels per second, for the lights on stage
OUT = ROOT/'library'
# The live view, in the order the files need each other
LIVE = ('shapes','hall','instruments','faces','people','motion','players','view')

def performance(take):
    folder = ROOT/'previews'/take['folder']
    return folder,json.loads((folder/'performance.json').read_text())

def same_music(hall, room, starts):
    """Both rooms must hold the same notes, or switching while it plays would jump. starts is when the music begins in the hall."""
    for desk,part in room['parts'].items():
        a = np.array(sorted((n[2],n[0]+starts,n[1]+starts) for n in part['notes']))
        # Tuning up before the music is not part of the score.
        b = np.array(sorted((n[2],n[0],n[1]) for n in hall['parts'].get(desk,{'notes':[]})['notes'] if n[0]>=starts-.05))
        if a.shape!=b.shape or np.abs(a-b).max()>.02:
            return False
    return True

def levels(path, frames):
    x,sr = sf.read(path,dtype='float32')
    size = sr//STEP
    power = np.mean(x[:len(x)//size*size].reshape(-1,size*2)**2,axis=1)
    return np.round(100*(power/max(power.max(),1e-12))**.25).astype(int).tolist()

def song(entry):
    """What the page needs to play one song and light its stage. Every time is in seconds of the hall version."""
    hall_folder,hall = performance(entry['hall'])
    room_folder,room = performance(entry['room'])
    starts = entry['hall'].get('starts',0)
    if 'stage' not in hall:
        raise ValueError(f"{entry['id']}: render {hall_folder.name} with --hall")
    if not same_music(hall,room,starts):
        raise ValueError(f"{entry['id']}: the two rooms do not hold the same performance")
    playing = next(iter(hall['presets'].values())) if hall.get('presets') else list(hall['parts'])
    stage = dict(hall['stage'],seats=[s for s in hall['stage']['seats'] if s[0] in playing])
    if stage.get('conductor') and 'Piano' not in playing:
        stage['conductor'] = [0,-.35]
    data = dict(id=entry['id'],stage=stage,rooms={},credits=(hall_folder/'Credits.txt').read_text(),
        parts={desk:dict(notes=part['notes'],crowd=part.get('crowd',False),levels=levels(hall_folder/'stems'/(desk+'.flac'),hall['duration']))
               for desk,part in hall['parts'].items() if desk in playing})
    for name,take,folder,info,offset in (('hall',entry['hall'],hall_folder,hall,0),('room',entry['room'],room_folder,room,starts)):
        source = folder/take.get('audio','Orchestra.m4a')
        copy = OUT/'audio'/f"{entry['id']}-{name}.m4a"
        if not copy.exists() or copy.stat().st_mtime<source.stat().st_mtime:
            shutil.copy2(source,copy)
        if name=='hall':
            # The same performance from the other seats, for the live view
            data['seats'] = {}
            for seat in PLACES:
                heard = folder/'seats'/(seat+'.m4a')
                if heard.exists():
                    copy = OUT/'audio'/f"{entry['id']}-{seat}.m4a"
                    if not copy.exists() or copy.stat().st_mtime<heard.stat().st_mtime:
                        shutil.copy2(heard,copy)
                    data['seats'][seat] = 'library/audio/'+copy.name
        data['rooms'][name] = dict(audio=f"library/audio/{entry['id']}-{name}.m4a",offset=offset,duration=round(sf_length(folder/take.get('audio','Orchestra.m4a')),3),
            mixer=f'previews/{folder.name}/Listen.html',chapters=[[max(0,t),title] for t,title in info.get('chapters',[])])
    return data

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
        missing = [entry[r]['folder'] for r in ('room','hall') if not (ROOT/'previews'/entry[r]['folder']/'performance.json').exists()]
        if missing and not path.exists():
            print(f"{entry['title']}: left out, not rendered yet ({', '.join(missing)})",flush=True)
            continue
        if only and entry['id'] not in only and path.exists():
            data = json.loads(path.read_text()[len('deliver('):-3])
        else:
            data = song(entry)
            path.write_text(script('deliver',data))
        listing.append({k:entry[k] for k in ('id','title','composer','about','group')}|dict(durations={k:r['duration'] for k,r in data['rooms'].items()}))
        print(entry['title'],flush=True)
    if not listing:
        raise SystemExit('No song has been rendered yet. Start with: python -m scores.repertoire fate')
    page = (ROOT/'src/library.html').read_text()
    page = page.replace('/*STAGE*/',(ROOT/'src/stage.js').read_text())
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
