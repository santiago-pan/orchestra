"""Render a MIDI performance, or make both Voyage editions from the original piano master."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import numpy as np
import mido
import soundfile as sf

from scores import lantern
from src.audio import RATE, render_part
from src.score import ROOT, NAMES, expression, performance

def ffmpeg(*args):
    subprocess.run(['ffmpeg','-v','error','-y',*args],check=True)

def master(path, mix, title, credit):
    sf.write(path,mix,RATE,subtype='FLOAT')
    meter = subprocess.run(['ffmpeg','-nostats','-i',path,'-af','ebur128=peak=true',
                            '-f','null','-'],capture_output=True,check=True,text=True).stderr
    lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS',meter)[-1])
    peak = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',meter)[-1])
    gain = min(-23-lufs,-1.7-peak)
    print(f'{title}  {lufs+gain:.1f} LUFS  {peak+gain:.1f} dBTP', flush=True)
    mix *= 10**(gain/20)
    sf.write(path,mix,RATE,subtype='PCM_24')
    ffmpeg('-i',path,'-metadata','title='+title,'-metadata','comment='+credit,
           '-c:a','aac','-b:a','288k',path.with_suffix('.m4a'))
    return 10**(gain/20)

def render(mid, out, piano, demo=None, concert=False):
    from src import hall
    parts = performance(mid)
    shapes = expression(mid)
    source = demo / 'outputs' / 'Lantern' if demo else None
    recording = source/(lantern.TITLE+'.wav') if demo else None
    frames = sf.info(recording).frames if demo else round((max(n.end for ns in parts.values() for n in ns)+4.2)*RATE)
    stems = out/'stems'
    stems.mkdir(parents=True,exist_ok=True)
    credits = (ROOT/'CREDITS.md').read_text()
    if demo:
        credits = (source/'Credits.txt').read_text()+'\n'+credits
        mid.save(out/'Orchestra.mid')
        lantern.build(source,chamber=True).save(out/'Quintet.mid')
    (out/'Credits.txt').write_text(credits)
    info = {'duration':frames/RATE, 'parts':{}, 'mixes':{}}
    if demo:
        track = json.loads((demo/'work/Lantern/track.json').read_text())
        info['chapters'] = track['chapters']
    mix = np.zeros((frames,2),dtype='f')
    staged = {}
    if concert:
        parts = hall.cast(parts)
        info['stage'] = hall.stage(parts,hall.beats(mid,0 if demo else None))
        info['takes'] = ['Small room','Concert hall']
        if not demo and mid.filename:
            info['title'] = Path(mid.filename).stem
        # That piano was recorded with a hall of its own. Give it a little of this one.
        takes = {'Piano':(sf.read(recording,dtype='float32')[0],.45)} if demo else {}
        staged = hall.render(parts,frames,shapes,takes,piano)
    for desk, notes in parts.items():
        print(f'{desk:14s} {len(notes):4d}',flush=True)
        if staged:
            audio = staged.pop(desk)
        elif desk=='Piano' and demo:
            audio,sr = sf.read(recording,dtype='float32')
            assert sr==RATE and audio.shape==mix.shape
        else:
            audio = render_part(desk,notes,frames,piano,shapes.get(desk))
        if not np.isfinite(audio).all() or np.max(np.abs(audio))==0:
            raise ValueError(f'Invalid audio in {desk}')
        mix += audio
        first = max(0,round((notes[0].start-.3)*RATE))
        end = min(frames,round((max(n.end for n in notes)+4.2)*RATE))
        if np.max(np.abs(audio)) >= 1:
            raise ValueError(f'{desk} exceeds full scale. Reduce the score velocities.')
        sf.write(stems/(desk+'.flac'),audio,RATE,subtype='PCM_24')
        info['parts'][desk] = dict(start=first/RATE,end=end/RATE,
            notes=[[round(n.start,4),round(n.end,4),n.pitch,n.velocity]+([hall.who(desk,n)] if concert else []) for n in notes])
        if demo and desk=='Cello':
            info['mixes']['Quintet'] = master(out/'Quintet.wav',mix.copy(),
                lantern.TITLE+' · Piano and String Quartet',credits)
    info['mixes']['Orchestra'] = master(out/'Orchestra.wav',mix,
        lantern.TITLE+' · Piano and Orchestra' if demo else out.name,credits)
    (out/'performance.json').write_text(json.dumps(info))
    return info

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('midi',type=Path,nargs='?',help='Type 0 or 1. Omit for The Light You Left On.')
    parser.add_argument('--studio',type=Path,default=lantern.STUDIO)
    parser.add_argument('--piano',type=Path,default=ROOT.parent/'piano/Samples/SalamanderGrandPianoV3_48khz24bit/48khz24bit')
    parser.add_argument('--out',type=Path,help='A new output directory')
    parser.add_argument('--player',action='store_true',help='Also build a standalone mixer')
    parser.add_argument('--hall',action='store_true',help='Seat the players in the concert hall, with a stage of dots in the player')
    parser.add_argument('--compare',type=Path,help='An earlier render of the same score to switch to in the player')
    parser.add_argument('--part',action='append',default=[],metavar='TRACK=NAME',
                        help='Assign an instrument by zero-based track number. Repeat as needed.')
    args = parser.parse_args()
    out = args.out or ROOT/'previews'/(args.midi.stem if args.midi else 'Lantern')
    if out.exists():
        parser.error('Choose a fresh --out folder to preserve earlier performances.')
    mid = mido.MidiFile(args.midi) if args.midi else lantern.build(args.studio/'outputs/Lantern')
    if args.part and not args.midi:
        parser.error('Track overrides require an input MIDI file.')
    for override in args.part:
        index, _, name = override.partition('=')
        if not index.isdecimal() or int(index)>=len(mid.tracks) or name.lower() not in NAMES:
            parser.error(f'Invalid assignment {override!r}. Check the track index and instrument.')
        mid.tracks[int(index)].name = NAMES[name.lower()]
    render(mid,out,args.piano,None if args.midi else args.studio,args.hall)
    if args.player:
        from player import pack
        pack(out,args.compare)
