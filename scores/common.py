"""Render a score written in Python: stems, mix, MIDI, credits and the player."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import numpy as np
import soundfile as sf

from player import pack
from render import master
from src import hall, places
from src.audio import RATE, render_part
from src.score import ROOT

def desk_audio(job):
    os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
    return render_part(*job)

def publish(out, title, subtitle, credits, parts, duration, midi, chapters, balance={}, shapes={}, lossless=True, concert=False, compare=None, beats=None, divided=False, ensemble=None, house=hall.USUAL):
    """parts hold Notes in seconds, balance is a trim in dB and shapes is expression over time.

    concert seats the players in the large hall and draws the stage. compare is an earlier render of the same score.
    beats are the conductor's, as (seconds, opens a bar). They are read from midi otherwise.
    divided gives each player of a string section a line and a place of their own.
    ensemble is a smaller orchestra from hall.ENSEMBLES.
    house is the hall to play in, from halls.HOUSES. It counts only with concert.
    lossless embeds the exact stems in the player. Long pieces for many players load faster without it.
    """
    frames = round(duration*RATE)
    hall.enter(house if concert else hall.USUAL)
    if concert and house!=hall.USUAL:
        # After the music, and before the recordings of the instruments
        music,*rest = credits.split('\n\n',1)
        credits = '\n\n'.join([music,hall.HOUSES[house].credit,*rest])
    # Two takes on one page would be very large without compression.
    lossless = lossless and not concert
    (out/'stems').mkdir(parents=True)
    (out/'Credits.txt').write_text(credits)
    midi.save(out/'Orchestra.mid')
    info = dict(title=title,subtitle=subtitle,sharps=True,duration=frames/RATE,parts={},
                presets={'Orchestra':list(parts)},chapters=[[round(t,2),name] for t,name in chapters])
    fade = np.cos(np.linspace(0,np.pi/2,RATE))[:,None]**2
    mix = 0
    store = places.Dry(out/'dry') if concert else None
    if concert:
        parts = hall.cast(parts)
        info['stage'] = hall.stage(parts,[[round(t,3),strong] for t,strong in beats] if beats else hall.beats(midi),divided,ensemble)
        info['takes'] = [TAKES[0],hall.HOUSES[house].title]
    with ProcessPoolExecutor(min(6,len(parts))) as pool:
        if concert:
            stems = hall.render(parts,frames,shapes,divided=divided,store=store,ensemble=ensemble).values()
        else:
            stems = pool.map(desk_audio,[(desk,notes,frames,None,shapes.get(desk),divided) for desk,notes in parts.items()])
        for (desk,notes),x in zip(parts.items(),stems):
            x = x*10**(balance.get(desk,0)/20)
            x[-RATE:] *= fade
            if not np.isfinite(x).all() or not 0<abs(x).max()<1:
                raise ValueError(f'Check the level of {desk}')
            sf.write(out/'stems'/(desk+'.flac'),x,RATE,subtype='PCM_24')
            info['parts'][desk] = dict(start=0 if lossless else max(0,min(n.start for n in notes)-.25),
                end=info['duration'] if lossless else min(info['duration'],max(n.end for n in notes)+3.1),
                notes=[[round(n.start,4),round(n.end,4),n.pitch,n.velocity]+([hall.who(desk,n,divided)] if concert else []) for n in notes])
            mix = mix+x
    info['mixes'] = {'Orchestra':master(out/'Orchestra.wav',mix,title,credits)}
    if concert:
        places.publish(out,store,mix,info['mixes']['Orchestra'],{d:10**(balance.get(d,0)/20) for d in parts},title,credits,
            small=info['stage']['scale']<1,fade=fade)
    (out/'performance.json').write_text(json.dumps(info))
    pack(out,compare,lossless=lossless)
    hall.enter()

TAKES = ['Small room','Concert hall']

def options(parser, default):
    """--out, --hall, --house and --compare, for a score run from the command line."""
    parser.add_argument('--out',type=Path)
    parser.add_argument('--hall',action='store_true',help='Seat the players in the concert hall, with a stage of dots')
    parser.add_argument('--house',choices=hall.HOUSES,help='Another hall to seat them in, instead of the usual one')
    parser.add_argument('--compare',type=Path,help='An earlier render of the same score to switch to')
    args = parser.parse_args()
    args.hall = args.hall or bool(args.house)
    args.house = args.house or hall.USUAL
    args.out = args.out or ROOT/'previews'/(default+(f'-{args.house.title()}' if args.hall else ''))
    if args.out.exists():
        parser.error('Choose an unused --out folder to preserve previous renders.')
    return args
