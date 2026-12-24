"""Render a score written in Python: stems, mix, MIDI, credits and the player."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import numpy as np
import soundfile as sf

from player import pack
from render import ffmpeg, master
from src import evening, hall, places
from src.audio import RATE, render_part
from src.score import ROOT

def desk_audio(job):
    os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
    return render_part(*job)

def publish(out, title, subtitle, credits, parts, duration, midi, chapters, balance={}, shapes={}, lossless=True, concert=False, compare=None, beats=None, divided=False, ensemble=None, house=hall.USUAL, opening=False, applause=False):
    """parts hold Notes in seconds, balance is a trim in dB and shapes is expression over time.

    concert seats the players in the large hall and draws the stage. compare is an earlier render of the same score.
    beats are the conductor's, as (seconds, opens a bar). They are read from midi otherwise.
    divided gives each player of a string section a line and a place of their own.
    ensemble is a smaller orchestra from hall.ENSEMBLES.
    house is the hall to play in, from halls.HOUSES. It counts only with concert.
    opening has the orchestra tune and the conductor walk on before the music, and applause has the hall clap after it. See src/evening.py.
    Orchestra.wav is the music alone, and Concert.wav the whole evening.
    lossless embeds the exact stems in the player. Long pieces for many players load faster without it.
    """
    frames = round(duration*RATE)
    hall.enter(house if concert else hall.USUAL)
    if concert and house!=hall.USUAL:
        # After the music, and before the recordings of the instruments
        music,*rest = credits.split('\n\n',1)
        credits = '\n\n'.join([music,hall.HOUSES[house].credit,*rest])
    alive = concert and (opening or applause)
    if alive and compare:
        raise ValueError('Compare the music without its audience')
    # Two takes on one page would be very large without compression.
    lossless = lossless and not concert
    (out/'stems').mkdir(parents=True)
    (out/'Credits.txt').write_text(credits)
    midi.save(out/'Orchestra.mid')
    info = dict(title=title,subtitle=subtitle,sharps=True,duration=frames/RATE,parts={},
                presets={'Orchestra':list(parts)},chapters=[[round(t,2),name] for t,name in chapters])
    fade = np.cos(np.linspace(0,np.pi/2,RATE))[:,None]**2
    mix,played = 0,{}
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
            if alive:
                played[desk] = x
            else:
                sf.write(out/'stems'/(desk+'.flac'),x,RATE,subtype='PCM_24')
            info['parts'][desk] = dict(start=0 if lossless else max(0,min(n.start for n in notes)-.25),
                end=info['duration'] if lossless else min(info['duration'],max(n.end for n in notes)+3.1),
                notes=[[round(n.start,4),round(n.end,4),n.pitch,n.velocity]+([hall.who(desk,n,divided)] if concert else []) for n in notes])
            mix = mix+x
    info['mixes'] = {'Orchestra':master(out/'Orchestra.wav',mix,title,credits)}
    if concert:
        around = {}
        if alive:
            credits,around = surround(out,info,parts,played,mix,title,credits,balance,divided,ensemble,opening,applause)
        places.publish(out,store,mix,next(iter(info['mixes'].values())),{d:10**(balance.get(d,0)/20) for d in parts},title,credits,
            small=info['stage']['scale']<1,fade=fade,**around)
    (out/'performance.json').write_text(json.dumps(info))
    pack(out,compare,lossless=lossless)
    hall.enter()

def surround(out, info, parts, stems, music, title, credits, balance, divided, ensemble, opening, applause):
    """Put the evening around the music, which itself stays as it is. Writes the stems and Concert.wav, and moves every time in info.

    Returns the credits with the audience, and what places.publish needs to know."""
    gain = info['mixes']['Orchestra']
    begin = evening.MUSIC if opening else 0
    start = round(begin*RATE)
    claps = begin+max(n.end for notes in parts.values() for n in notes)+evening.RINGS if applause else None
    frames = round((claps+evening.CLAPS)*RATE) if applause else start+len(music)
    seconds = frames/RATE
    tuning = None
    for desk,part in info['parts'].items():
        part.update(start=part['start']+begin,end=part['end']+begin,notes=[[round(n[0]+begin,4),round(n[1]+begin,4),*n[2:]] for n in part['notes']])
        x = np.zeros((frames,2),dtype='f')
        x[start:start+len(music)] = stems[desk]
        stems[desk] = x
    if opening:
        if not info['stage']['conductor']:
            raise ValueError('Nobody walks on: this group plays without a conductor')
        voices = {}
        for desk,voice,*_ in info['stage']['seats']:
            voices.setdefault(desk,set()).add(voice)
        own = evening.tuning({d:sorted(v) for d,v in voices.items()})
        early = {}
        for (desk,_),notes in own.items():
            early.setdefault(desk,[]).extend(notes)
        before = places.Dry(out/'dry-tuning')
        heard = {d:x*10**(balance.get(d,0)/20) for d,x in hall.render(early,round(evening.TUNED*RATE),divided=divided,store=before,ensemble=ensemble,own=own).items()}
        # As loud in every hall, whatever mastering did to the music
        level = evening.TUNING/(gain*hall.heard(sum(heard.values())))
        for desk,x in heard.items():
            stems[desk][:len(x)] += x*np.float32(level)
        for (desk,voice),notes in own.items():
            part = info['parts'][desk]
            part['notes'] = sorted(part['notes']+[[round(n.start,4),round(n.end,4),round(n.pitch),n.velocity,voice] for n in notes])
            part['start'] = max(0,min(n[0] for n in part['notes'])-.25)
        tuning = before,level
    for desk,x in stems.items():
        sf.write(out/'stems'/(desk+'.flac'),x,RATE,subtype='PCM_24')
    # Mastering leaves the audience alone: it is as loud after a quiet piece as after a loud one.
    crowd = evening.audience(frames,opening,claps)/np.float32(gain)
    sf.write(out/'stems/Audience.flac',crowd,RATE,subtype='PCM_24')
    info['parts']['Audience'] = dict(start=0,end=seconds,crowd=True,notes=[[a,b,60,v,-1] for a,b,v in evening.crowd(seconds,opening,claps)])
    info.update(duration=seconds,mixes={'Concert':gain,'Orchestra only':gain},presets={'Concert':[*parts,'Audience'],'Orchestra only':list(parts)},
        chapters=([[0,'Tuning'],[evening.WALK,'Conductor enters']] if opening else [])+[[round(t+begin-(.4 if opening and not t else 0),2),n] for t,n in info['chapters']]
            +([[round(claps,2),'Applause']] if applause else []))
    info['stage']['beats'] = [[round(t+begin,3),strong] for t,strong in info['stage']['beats']]
    if opening:
        info['stage']['enters'] = list(evening.ENTERS)
    (out/'Credits-Orchestra.txt').write_text(credits)
    credits = evening.credits(credits,opening)
    (out/'Credits.txt').write_text(credits)
    whole = sum(stems.values())*np.float32(gain)+crowd*np.float32(gain)
    if not np.isfinite(whole).all() or abs(whole).max()>.85:
        raise ValueError(f'The concert mix is too loud: {abs(whole).max()}')
    sf.write(out/'Concert.wav',whole,RATE,subtype='PCM_24')
    ffmpeg('-i',out/'Concert.wav','-metadata','title='+title+' · In concert','-metadata','comment='+credits,'-c:a','aac','-b:a','288k',out/'Concert.m4a')
    return credits,dict(crowd=crowd,start=start,tuning=tuning)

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
