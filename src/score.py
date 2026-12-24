"""One performance clock for all desks. Each MIDI track can select its own instrument."""
from collections import defaultdict, deque
from dataclasses import dataclass
from pathlib import Path
import re
import mido

ROOT = Path(__file__).resolve().parents[1]
# General MIDI program (zero based), stage pan, gain in dB
DESKS = {
    'Piano': (0, 0, 0), 'Violin I': (40, -.50, -2), 'Violin II': (40, -.24, -2),
    'Viola': (41, .18, -2), 'Cello': (42, .42, 0),
    'Violins': (48, -.42, -2), 'Violas': (48, .23, -2), 'Cellos': (48, .48, 0),
    'Double bass': (43, .62, 2), 'Harp': (46, -.58, 0),
    'Flute': (73, -.19, -3), 'Oboe': (68, .14, -5), 'Clarinet': (71, -.09, -2),
    'Bassoon': (70, .29, -1), 'Piccolo': (72, -.34, -8),
    'Horn': (60, -.38, -1), 'Trumpet': (56, .06, -6), 'Trombone': (57, .33, -2),
    'Tuba': (58, .48, 1), 'Timpani': (47, -.13, 3), 'Glockenspiel': (9, .40, -8),
    'Violins II': (48, -.22, -3.5),
    # Percussion is chosen by name, or by the note on a drum channel. It has no program of its own.
    'Harpsichord': (6, 0, -7), 'Snare drum': (47, -.28, 0), 'Bass drum': (47, .02, 3),
    'Cymbals': (47, .22, -1), 'Suspended cymbal': (47, -.36, -7), 'Triangle': (47, -.42, -10),
    # In front of an orchestra, beside the conductor
    'Solo violin': (40, -.14, -2)
}
KIT = {'Snare drum','Bass drum','Cymbals','Suspended cymbal','Triangle'}
# General MIDI drum notes, as (desk, style)
DRUMS = {35:('Bass drum',''), 36:('Bass drum',''), 38:('Snare drum',''), 40:('Snare drum',''),
         49:('Cymbals',''), 57:('Cymbals',''), 51:('Suspended cymbal',''), 59:('Suspended cymbal',''),
         80:('Triangle','staccato'), 81:('Triangle','')}
BANKS = {'Solo violin':'violin', 'Violin I':'violin', 'Violin II':'violin', 'Double bass':'bass', 'Glockenspiel':'bells'}
PROGRAMS = {p:name for name,(p,_,_) in reversed(DESKS.items())}
PROGRAMS.update({1:'Piano', 44:'Violins', 45:'Violins', 49:'Violins', 59:'Trumpet', 61:'Horn'})
TREMOLO, PIZZICATO = 44, 45
NAMES = {name.lower():name for name in DESKS}
NAMES.update({'violin':'Violin I','violin solo':'Solo violin','doublebass':'Double bass','french horn':'Horn',
              'contrabass':'Double bass','grand piano':'Piano','strings':'Violins',
              'snare':'Snare drum','side drum':'Snare drum','gran cassa':'Bass drum','cembalo':'Harpsichord',
              'clash cymbals':'Cymbals','crash cymbals':'Cymbals','piatti':'Cymbals','suspended cymbals':'Suspended cymbal',
              'violins i':'Violins','violins 1':'Violins','violins 2':'Violins II'})

STRINGS = {'Violins','Violins II','Violas','Cellos','Double bass','Violin I','Violin II','Viola','Cello','Solo violin'}
WINDS = {'Flute','Oboe','Clarinet','Bassoon','Horn','Piccolo','Trumpet','Trombone','Tuba'}
SEAT = re.compile(r'^(.*\D)\s*([1-4])$')
STYLES = re.compile(r'[\s,(]+(?:(pizz(?:icato)?)|(spicc(?:ato)?|stacc(?:ato)?)|(trem(?:olo)?|roll))\.?\)?$')

def seat(name):
    """Split Flute 2 into flute and player 1, counting from 0. Only wind and brass desks have numbered players."""
    name = STYLES.sub('',name.strip().lower())
    match = SEAT.match(name)
    if match and NAMES.get(match[1].strip()) in WINDS:
        return match[1].strip(), int(match[2])-1
    return name, 0

def casting(name, program, percussion=False):
    """Choose the desk, and for the strings the playing style, from a track name and program."""
    name = name.strip().lower()
    style = STYLES.search(name)
    plain = name[:style.start()] if style else name
    desk = NAMES.get(plain) or NAMES.get(seat(plain)[0])
    if not desk and not percussion:
        desk = PROGRAMS.get(program)
    if desk in WINDS:
        return desk, 'staccato' if style and style[2] else ''
    if desk=='Timpani' or desk in KIT:
        return desk, 'tremolo' if style and style[3] else 'staccato' if style and style[2] and desk in KIT else ''
    if desk not in STRINGS:
        return desk, ''
    if style:
        return desk, 'pizzicato' if style[1] else 'spiccato' if style[2] else 'tremolo'
    return desk, '' if percussion else {PIZZICATO:'pizzicato',TREMOLO:'tremolo'}.get(program,'')

@dataclass(frozen=True)
class Note:
    start: float
    end: float
    pitch: int
    velocity: int
    # Style for all strings: pizzicato, spiccato or tremolo. For winds and brass: staccato. For timpani and percussion: tremolo, a roll. For percussion: staccato, stopped with the hand. Bowing for the sections: accent, change, slur, slide or gliss, which glides all the way from the note before.
    mark: str = ''
    # Which player of a wind or brass desk, from 0. Each one breathes, tunes and times for themselves.
    player: int = 0
    # Velocity at the end of a held wind or brass note, or 0 to keep it level.
    swell: int = 0

def performance(mid):
    """Read absolute timestamps after merging tempo events. Keep overlapping notes distinct."""
    if mid.type == 2 or mid.ticks_per_beat <= 0:
        raise ValueError('Use synchronous type 0 or 1 MIDI with musical ticks')
    programs = defaultdict(int)
    playing = defaultdict(deque)
    held = defaultdict(list)
    sustain = defaultdict(bool)
    parts = defaultdict(list)
    clock = 0.
    tempo = 500000
    last = 0
    events = []
    for i, track in enumerate(mid.tracks):
        tick = port = 0
        for msg in track:
            tick += msg.time
            if msg.type == 'midi_port':
                port = msg.port
            events.append((tick, i, port, msg))

    def stop(note):
        desk, start, pitch, velocity, mark, player = note
        parts[desk].append(Note(start, max(start + .025, clock), pitch, velocity, mark, player))

    for tick, i, port, msg in sorted(events, key=lambda x:x[0]):
        clock += mido.tick2second(tick-last, mid.ticks_per_beat, tempo)
        last = tick
        if msg.type == 'set_tempo':
            tempo = msg.tempo
        if not hasattr(msg, 'channel'):
            continue
        ch = (port, msg.channel)
        if msg.type == 'program_change':
            programs[ch] = msg.program
        elif msg.type == 'control_change' and msg.control == 64:
            sustain[ch] = msg.value >= 64
            if not sustain[ch]:
                for note in held.pop(ch, []):
                    stop(note)
        elif msg.type in ('note_on','note_off'):
            key = (i,ch,msg.note)
            if msg.type == 'note_on' and msg.velocity:
                name = mid.tracks[i].name.strip().lower()
                desk, mark = casting(name, programs[ch], msg.channel==9)
                if not desk and msg.channel==9:
                    desk, mark = DRUMS.get(msg.note,(None,''))
                if not desk:
                    raise ValueError(f'Assign track {i} ({name!r}) a supported instrument name')
                # A new hammer strike supersedes the pedalled sound of this key.
                if desk == 'Piano':
                    for note in held[ch][:]:
                        if note[2] == msg.note:
                            stop(note)
                            held[ch].remove(note)
                playing[key].append((desk,clock,msg.note,msg.velocity,mark,seat(name)[1] if desk in WINDS else 0))
            elif playing[key]:
                note = playing[key].popleft()
                if sustain[ch] and note[0] == 'Piano':
                    held[ch].append(note)
                else:
                    stop(note)
    for group in [*playing.values(),*held.values()]:
        for note in group:
            stop(note)
    if not parts:
        raise ValueError('No playable notes')
    return {k:sorted(parts[k], key=lambda n:n.start) for k in DESKS if k in parts}

def expression(mid):
    """MIDI expression (CC11) for each desk as (seconds, 0 to 1). It shapes held notes in the string sections."""
    events = []
    for i, track in enumerate(mid.tracks):
        tick = port = 0
        for msg in track:
            tick += msg.time
            if msg.type == 'midi_port':
                port = msg.port
            events.append((tick, i, port, msg))
    clock, tempo, last = 0., 500000, 0
    values, programs, players = defaultdict(list), {}, {}
    for tick, i, port, msg in sorted(events, key=lambda x:x[0]):
        clock += mido.tick2second(tick-last, mid.ticks_per_beat, tempo)
        last = tick
        if msg.type == 'set_tempo':
            tempo = msg.tempo
        elif msg.type == 'program_change':
            programs[port,msg.channel] = msg.program
        elif msg.type == 'control_change' and msg.control == 11:
            values[port,msg.channel].append((clock, msg.value/127))
        elif msg.type == 'note_on' and msg.velocity:
            ch = (port,msg.channel)
            players[casting(mid.tracks[i].name, programs.get(ch,0), msg.channel==9)[0]] = ch
    # MIDI expression rests at full until the first message.
    return {desk:([(0.,1.)] if values[ch][0][0]>0 else [])+values[ch] for desk,ch in players.items() if desk and values.get(ch)}
