"""Bundle listening copies, optionally with a synchronized previous take."""
from pathlib import Path
import argparse
import base64
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import numpy as np
import soundfile as sf
from scores.lantern import CHAMBER, TITLE
from src.score import ROOT

def score_only(data):
    """Desks and notes, without who plays them or where the audio is trimmed."""
    return {desk:sorted(n[:4] for n in part['notes']) for desk,part in data['parts'].items()}

def pack(folder,reference=None,lossless=False):
    data = json.loads((folder/'performance.json').read_text())
    data.setdefault('title', TITLE if 'Quintet' in data['mixes'] else folder.name)
    data['chamber'] = CHAMBER if 'Quintet' in data['mixes'] else []
    if 'recording' in data:
        if reference:
            raise ValueError('Select either a stereo recording or an earlier mix')
        recording = folder/data['recording']['file']
        info = sf.info(recording)
        if info.channels != 2 or abs(info.duration-data['duration']) > .001:
            raise ValueError('The stereo recording must span the performance')
        data['recording']['audio'] = base64.b64encode(recording.read_bytes()).decode('ascii')
    data['credits'] = (folder/'Credits.txt').read_text()
    if reference:
        previous = json.loads((reference/'performance.json').read_text())
        if (previous['duration']!=data['duration'] or score_only(previous)!=score_only(data)
                or previous.get('presets')!=data.get('presets')):
            raise ValueError('The comparison requires the same score, parts and timings')
        data['previousMixes'] = previous['mixes']
        data['credits'] += '\nEarlier take\n\n'+(reference/'Credits.txt').read_text()
    data['sampleRate'] = 48000 if lossless else 44100
    with TemporaryDirectory() as tmp:
        def encode(name):
            part = data['parts'][name]
            start,end = part['start'],part['end']
            if lossless:
                # Trim only silence common to both takes. Keep all reverb tails.
                start=max(0,min(n[0] for n in part['notes'])-.25)
                end=min(data['duration'],max(n[1] for n in part['notes'])+3.1)
                part['start'],part['end']=start,end
            def take(root):
                wav = root/'stems'/(name+'.flac')
                x,sr = sf.read(wav,dtype='float32')
                if lossless:
                    dest=Path(tmp)/(name+'.flac')
                    sf.write(dest,x[round(start*sr):round(end*sr)],sr,subtype='PCM_24')
                else:
                    dest = Path(tmp)/(name+'.mp3')
                    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(start),'-t',str(end-start),
                        '-i',wav,'-ar','44100','-c:a','libmp3lame','-q:a','2',dest],check=True)
                block = sr//20
                levels = np.mean(x[:len(x)//block*block].reshape(-1,block*2)**2,axis=1)
                return (base64.b64encode(dest.read_bytes()).decode('ascii'),
                        np.round(100*(levels/levels.max())**.25).astype(int).tolist())
            part['audio'],part['levels']=take(folder)
            if reference:
                audio,levels=take(reference)
                if part['audio']!=audio:
                    part['original'],part['oldLevels']=audio,levels
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(encode,data['parts']))
    html = (ROOT/'src/player.html').read_text()
    raw = json.dumps(data,separators=(',',':')).replace('<','\\u003c')
    (folder/'Listen.html').write_text(html.replace('/*STAGE*/',(ROOT/'src/plans.js').read_text()+(ROOT/'src/stage.js').read_text()).replace('/*PERFORMANCE*/',raw))

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--compare',type=Path)
    parser.add_argument('--lossless',action='store_true')
    args = parser.parse_args()
    pack(args.folder,args.compare,args.lossless)
