"""Beethoven, Für Elise. Four balances on the same Grand Piano performance clock."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import mido
import numpy as np
import soundfile as sf

from player import pack
from render import master
from scores.lantern import CHAMBER, STUDIO
from src import hall, places
from src.audio import RATE, render_part
from src.score import DESKS, ROOT, performance

TITLE = 'Für Elise'
SUBTITLE = 'Ludwig van Beethoven   /   WoO 59   ·   A minor   ·   Excerpt'
SOURCE = Path('work/Classics/batch/fur-elise')
CHAPTERS = [(0,'Clarinet'), (24,'Violin'), (48,'Flute'), (72,'Oboe'), (95,'Interlude'), (120,'Return'), (152,'Cadence')]
# Sixteenths, with the original ritardando from units 152 to 170.
TPQ = 9600
TEMPOS = [round(840000*(1+.6*min(1,max(0,(i+.5-152)/18)))) for i in range(192)]
TIMES = np.r_[0,np.cumsum(TEMPOS)/4e6]

def tick(time):
    return round(np.interp(time,TIMES,np.arange(len(TIMES)))*TPQ/4)

def score(events):
    """Use the exact performed piano attacks for the melody and its handoffs."""
    parts = defaultdict(list)
    def play(desk,u,length,pitch,vel):
        parts[desk].append((u,u+length,pitch,vel))

    # From the long E down to the A, keep a single singing line. The pickup
    # changes colour at each answer. The left hand crosses middle C at unit 100.
    lead = [(0,'Clarinet',1.33),(24,'Violin I',1.61),(48,'Flute',1.38),
            (72,'Oboe',1.51),(95,'Violin I',1.55),(120,'Clarinet',1.32),
            (144,'Violin I',1.43)]
    for time,kind,p,v in events:
        if kind!=3:
            continue
        i = int(np.argmin(abs(TIMES-time)))
        u = tick(time)*4/TPQ
        if p<60 or i==100:
            # The harp traces the broken left-hand chords, leaving air on the first statement.
            if i>=32:
                play('Harp',u,1.35,p+12 if i<98 else p,round(v*1.01))
            continue
        _,desk,scale = next(item for item in reversed(lead) if i>=item[0])
        length = 7.6 if i==164 else 2.67 if i in (98,104,110) else 2.28 if i in (
            8,14,20,32,38,44,56,62,68,80,86,92,116,128,134,140,152,158) else .83
        play(desk,u,length,p,round(v*scale))
        if 95<=i<116:
            play('Flute',u,length,p+12,round(v*.87))
        if i in (56,68,92,98,110,128):
            play('Glockenspiel',u,1.2,p+12,40)

    # Root, inner string voices, and the singing upper harmony. No chord
    # under the bare chromatic pickups except a soft dominant on the return.
    voices = {'a':(45,52,60,64), 'e':(40,56,59,64), 'c':(48,55,60,67),
              'g':(43,53,59,67)}
    bars = [(8,'a',43),(14,'e',40),(20,'a',38),
            (32,'a',48),(38,'e',45),(44,'a',40),
            (56,'a',52),(62,'e',49),(68,'a',46),
            (80,'a',55),(86,'e',50),(92,'a',57),
            (98,'c',70),(104,'g',65),(110,'a',62),(116,'e',54),
            (128,'a',46),(134,'e',42),(140,'a',40),
            (152,'a',43),(158,'e',41),(164,'a',34)]
    for u,chord,v in bars:
        root,inner,second,upper = voices[chord]
        length = 8 if u==164 else 3.65 if u in (20,44,68,116,140) else 5.68
        play('Cello',u,length,root,v+5)
        play('Viola',u+1,length-1,inner,v-3)
        if u>=14:
            play('Violin II',u+2,length-2,second,v-1)
        if u in (56,62,68,80,86,92,128,134,140):
            play('Violin I',u,2.7 if u==92 else length,upper,v)
        if 80<=u<=116:
            play('Double bass',u,length,root-12,v-10)
            play('Horn',u+.5,length-.7,second,v-5)
        if 92<=u<=116:
            play('Cellos',u,length,root,v-6)
            play('Violins',u,length,upper,v-3)
            play('Bassoon',u,length,inner,v-8)
        if u in (98,104,110):
            play('Clarinet',u,2.7,second+12,v-2)
            play('Clarinet',u+3,2.6,upper,v-8)
        if u in (152,158,164):
            play('Clarinet',u,length,upper,v+1)
    # Echo the turn in the middle register under the second and last statements.
    for u,v in [(48,42),(72,45),(120,39),(144,32)]:
        play('Viola',u,3.8,52,v)
        play('Cello',u+4,3.55,40,v)
    return parts

def midi(events,parts,names):
    mid = mido.MidiFile(ticks_per_beat=TPQ)
    meta = mid.add_track('Fur Elise - Beethoven, WoO 59 - excerpt')
    meta.extend([mido.MetaMessage('time_signature',numerator=3,denominator=8),
                 mido.MetaMessage('key_signature',key='Am')])
    previous = 0
    for i,tempo in enumerate(TEMPOS):
        if i==0 or tempo!=TEMPOS[i-1]:
            meta.append(mido.MetaMessage('set_tempo',tempo=tempo,time=(i-previous)*TPQ//4))
            previous=i
    for j,name in enumerate(names):
        ch = j+(j>=9)
        tr = mid.add_track(name)
        tr.append(mido.Message('program_change',program=DESKS[name][0],channel=ch))
        messages = []
        if name=='Piano':
            for t,kind,p,v in events:
                if kind in (0,3):
                    msg = mido.Message('note_on' if kind else 'note_off',note=p,velocity=v)
                else:
                    msg = mido.Message('control_change',control=64,value=100 if kind==2 else 0)
                messages.append((tick(t),msg))
        else:
            end = 0
            for a,b,p,v in sorted(parts[name]):
                if a<end and name!='Harp':
                    raise ValueError(f'Overlapping notes in {name} at unit {a}')
                end=b
                for unit,op in [(a,'note_on'),(b,'note_off')]:
                    messages.append((round(unit*TPQ/4),mido.Message(op,note=p,
                        velocity=v if op=='note_on' else 0,channel=ch)))
        last=0
        for t,msg in sorted(messages,key=lambda pair:pair[0]):
            tr.append(msg.copy(time=t-last))
            last=t
    return mid

def make(studio,out,reference=None,concert=False):
    source = studio/SOURCE
    events = json.loads((source/'song.json').read_text())['events']
    parts = score(events)
    tutti = [k for k in DESKS if k=='Piano' or k in parts]
    presets = {'Orchestra':tutti[1:],'With piano':tutti,'Quintet':list(CHAMBER),'Piano':['Piano']}
    notes = performance(midi(events,parts,tutti))
    piano,sr = sf.read(source/'hall.wav',dtype='float32')
    if sr!=RATE or piano.shape[1]!=2:
        raise ValueError('Expected the 48 kHz stereo Grand Piano hall take')
    # Preserve the recorded decay including pedal lift. Trim the silent end padding.
    piano = piano[:round(42.5*RATE)]
    if np.max(abs(piano[-RATE//2:]))>.00025:
        raise ValueError('Piano tail still audible at the trim point')
    piano[-RATE//2:] *= np.linspace(1,0,RATE//2)[:,None]
    out.mkdir(parents=True,exist_ok=False)
    (out/'stems').mkdir()
    sample_credits = (ROOT/'CREDITS.md').read_text()
    credits = """Ludwig van Beethoven · Für Elise, Bagatelle in A minor, WoO 59
Excerpt from the Grand Piano A–A–B–A arrangement.
Score and programmed performance from Grand Piano, Songs.swift, furElise().
Voyage Studio, Classics hall take and song.json, work/Classics/batch/fur-elise.
Orchestration and piano quintet arrangement by OpenAI Codex for Orchestra.
The orchestra edition carries the complete excerpt without piano.
The remaining editions retain the Voyage piano take and its phrasing.

""" + sample_credits[sample_credits.index('VSCO 2 Community Edition'):]
    (out/'Credits.txt').write_text(credits)
    info = dict(title=TITLE,subtitle=SUBTITLE,sharps=True,duration=len(piano)/RATE,presets=presets,
                chapters=[[round(TIMES[i],4),label] for i,label in CHAPTERS],parts={},mixes={})
    audio={'Piano':piano}
    if concert:
        notes = hall.cast(notes)
        whole = midi(events,parts,tutti)
        # The piece starts with two sixteenths before the first bar.
        info.update(stage=hall.stage(notes,hall.beats(whole,TPQ//2)),takes=['Small room','Concert hall'])
        # The same piano performance without its room, at the level of the finished one.
        dry,_ = sf.read(source/'hall-dry.wav',dtype='float32',always_2d=True)
        dry = dry[:len(piano)]*np.float32(hall.heard(piano)/hall.heard(dry[:len(piano)]))
        store = places.Dry(out/'dry')
        audio = hall.render(notes,len(piano),recordings={'Piano':(dry,1.)},store=store)
        fade = np.linspace(1,0,RATE//2)[:,None]
        for x in audio.values():
            x[-RATE//2:] *= fade
    for name,ns in notes.items():
        if name not in audio:
            audio[name]=render_part(name,ns,len(piano),None)
        x=audio[name]
        if not np.isfinite(x).all() or not 0<np.max(abs(x))<1:
            raise ValueError(f'Invalid audio for {name}')
        sf.write(out/'stems'/(name+'.flac'),x,RATE,subtype='PCM_24')
        info['parts'][name]=dict(start=0,end=info['duration'],
            notes=[[round(n.start,5),round(n.end,5),n.pitch,n.velocity]+([hall.who(name,n)] if concert else []) for n in ns])
    for label,names in presets.items():
        base=out/label.title().replace(' ','')
        midi(events,parts,names).save(base.with_suffix('.mid'))
        mix=sum(audio[k] for k in names)
        info['mixes'][label]=master(base.with_suffix('.wav'),mix,TITLE+' · '+label,credits)
    if concert:
        # The edition without piano. That recording has a room of its own.
        names = presets['Orchestra']
        places.publish(out,store,sum(audio[k] for k in names)*info['mixes']['Orchestra'],info['mixes']['Orchestra'],{},TITLE,credits,desks=names,fade=fade)
    (out/'performance.json').write_text(json.dumps(info))
    pack(out,reference=reference,lossless=not concert)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--studio',type=Path,default=STUDIO)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--hall',action='store_true',help='Seat the players in the concert hall, with a stage of dots')
    parser.add_argument('--compare',type=Path,help='Earlier performance of the same score')
    args=parser.parse_args()
    make(args.studio,args.out or ROOT/'previews'/('Elise-Hall' if args.hall else 'Elise-Winds'),args.compare,args.hall)
