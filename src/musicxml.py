"""Read an engraved orchestral score (MusicXML, .mxl) with the marks a player follows."""
from dataclasses import dataclass, field
from fractions import Fraction
import re
import zipfile
import xml.etree.ElementTree as ET

STEPS = dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
BEAMS = {'eighth':1,'16th':2,'32nd':3,'64th':4}

@dataclass
class Written:
    """One written note at sounding pitch. Times are in quarter notes from the start of its bar."""
    bar: int
    at: Fraction
    length: Fraction
    pitch: int
    slurred: bool = False
    marks: frozenset = frozenset()
    # Length of each repetition for a measured tremolo, or 0 for a free one
    tremolo: Fraction = None
    grace: bool = False
    pizzicato: bool = False
    # Semitones up to the other note of a trill
    above: int = 0

@dataclass
class Part:
    name: str
    notes: list = field(default_factory=list)
    # (bar, position, kind, value): dynamics, sudden accents, and the start or end of hairpins and written crescendos
    signs: list = field(default_factory=list)

@dataclass
class Score:
    parts: list
    # Length of each bar in quarter notes. Bars count from 1 in the order they are printed.
    bars: list
    # Bars that open and close a repeat, and the times through on which a bar is played, for first and second endings
    opens: set = field(default_factory=set)
    closes: dict = field(default_factory=dict)
    endings: dict = field(default_factory=dict)
    # Written jumps such as da capo, as (bar, kind)
    jumps: list = field(default_factory=list)
    # (bar, position, length) of the notes under a fermata
    held: set = field(default_factory=set)

    def route(self):
        """The order in which the bars are played, as (first bar, last bar), with every repeat taken."""
        if self.jumps:
            raise ValueError(f'Give the route by hand. This score jumps at {self.jumps}')
        out, bar, start, time = [], 1, 1, 1
        while bar<=len(self.bars):
            if bar in self.opens and bar!=start:
                start,time = bar,1
            if time in self.endings.get(bar,{time}):
                if out and out[-1][1]==bar-1:
                    out[-1][1] = bar
                else:
                    out.append([bar,bar])
                if bar in self.closes:
                    if time<self.closes[bar]:
                        time += 1
                        bar = start
                        continue
                    # A last ending can still follow, so the count is kept until the next repeat opens.
                    if bar+1 not in self.endings:
                        start,time = bar+1,1
            bar += 1
        return [tuple(s) for s in out]

def root(path):
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith(('.xml','.musicxml')) and not n.startswith('META-INF'))
        data = z.read(name)
    if b'<!ENTITY' in data:
        raise ValueError('Entities are not accepted in a score')
    return ET.fromstring(data)

def upper(step, alter, key):
    """Semitones from a note to the next one up in this key."""
    order = 'FCGDAEB'
    up = 'CDEFGAB'['CDEFGAB'.index(step)-6]
    sharp = up in order[:max(0,key)]
    flat = up in order[7+min(0,key):]
    return (STEPS[up]+sharp-flat-STEPS[step]-alter)%12

def signposts(part):
    """Repeats, endings and jumps. They are printed for everyone, so the first part has them all."""
    opens, closes, endings, jumps, inside = set(), {}, {}, [], None
    for bar,measure in enumerate(part.findall('measure'),1):
        stop = False
        for e in measure.iter():
            if e.tag=='repeat':
                if e.get('direction')=='forward':
                    opens.add(bar)
                else:
                    closes[bar] = int(e.get('times') or 2)
            elif e.tag=='ending':
                if e.get('type')=='start':
                    inside = {int(n) for n in re.findall(r'\d+',e.get('number',''))}
                else:
                    stop = True
            elif e.tag=='sound':
                jumps += [(bar,k) for k in ('dacapo','dalsegno','fine','tocoda','coda','segno') if e.get(k)]
        if inside:
            endings[bar] = inside
        if stop:
            inside = None
    # A repeat with three endings is played three times.
    for bar in closes:
        if bar in endings:
            closes[bar] = max(closes[bar],max(endings[bar])+1)
    return opens, closes, endings, jumps

def read(path):
    tree = root(path)
    names = {p.get('id'):p.findtext('part-name').strip() for p in tree.iter('score-part')}
    parts, bars, held_notes = [], [], set()
    opens, closes, endings, jumps = signposts(tree.find('part'))
    for element in tree.findall('part'):
        part = Part(names[element.get('id')])
        divisions, shift, key = 1, 0, 0
        slurs, held, plucked = set(), {}, False
        for bar,measure in enumerate(element.findall('measure'),1):
            now = longest = start = Fraction(0)
            for e in measure:
                if e.tag=='attributes':
                    divisions = int(e.findtext('divisions') or divisions)
                    key = int(e.findtext('key/fifths') or key)
                    move = e.find('transpose')
                    if move is not None:
                        shift = int(move.findtext('chromatic') or 0)+12*int(move.findtext('octave-change') or 0)
                elif e.tag=='backup':
                    now -= Fraction(int(e.findtext('duration')),divisions)
                elif e.tag=='forward':
                    now += Fraction(int(e.findtext('duration')),divisions)
                elif e.tag=='direction':
                    at = now+Fraction(int(e.findtext('offset') or 0),divisions)
                    for d in e.iter('dynamics'):
                        for s in d:
                            part.signs.append((bar,at,'dynamic',(s.text if s.tag=='other-dynamics' else s.tag).strip()))
                    for w in e.iter('wedge'):
                        part.signs.append((bar,at,'wedge',w.get('type')))
                    for w in e.iter('words'):
                        text = (w.text or '').strip().lower()
                        if text.startswith('pizz'):
                            plucked = True
                        elif text.startswith('arco'):
                            plucked = False
                        elif text:
                            part.signs.append((bar,at,'words',text))
                elif e.tag=='note':
                    grace = e.find('grace') is not None
                    length = Fraction(0) if grace else Fraction(int(e.findtext('duration')),divisions)
                    chord = e.find('chord') is not None
                    if not chord:
                        start = now
                        now += length
                    pitch = e.find('pitch')
                    if pitch is None:
                        longest = max(longest,now)
                        continue
                    midi = STEPS[pitch.findtext('step')]+int(pitch.findtext('alter') or 0)+12*(int(pitch.findtext('octave'))+1)+shift
                    marks, tremolo = set(), None
                    for s in e.iter('slur'):
                        (slurs.add if s.get('type')=='start' else slurs.discard)(s.get('number','1'))
                    for a in e.iter('articulations'):
                        marks |= {x.tag for x in a}
                    for o in e.iter('ornaments'):
                        for x in o:
                            if x.tag=='tremolo':
                                scale = Fraction(int(e.findtext('time-modification/normal-notes') or 1),int(e.findtext('time-modification/actual-notes') or 1))
                                strokes = int(x.text)
                                tremolo = Fraction(0) if strokes>=3 else scale/2**(strokes+BEAMS.get(e.findtext('type'),0))
                            elif x.tag in ('trill-mark','wavy-line'):
                                marks.add('trill')
                    if e.find('.//fermata') is not None:
                        marks.add('fermata')
                        held_notes.add((bar,start,length))
                    ties = {t.get('type') for t in e.findall('tie')}
                    earlier = held.pop(midi,None) if 'stop' in ties else None
                    if earlier:
                        # A tied note lasts across the bar line. Bars are measured as they are read.
                        earlier.length += length
                        earlier.slurred = bool(slurs)
                        earlier.marks |= marks&{'fermata'}
                        note = earlier
                    else:
                        note = Written(bar,start,length,midi,bool(slurs),frozenset(marks),tremolo,grace,plucked)
                        if 'trill' in marks:
                            note.above = upper(pitch.findtext('step'),int(pitch.findtext('alter') or 0),key)
                        part.notes.append(note)
                    if 'start' in ties:
                        held[midi] = note
                longest = max(longest,now)
            if len(bars)<bar:
                bars.append(longest)
            bars[bar-1] = max(bars[bar-1],longest)
        parts.append(part)
    return Score(parts,bars,opens,closes,endings,jumps,held_notes)
