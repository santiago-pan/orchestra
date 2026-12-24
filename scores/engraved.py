"""Perform an engraved score with the orchestra. Each piece is a Piece in repertoire.py.

The notes, dynamics and articulation come from the score. A Piece adds what a conductor decides: the tempo,
how long a fermata lasts, who leads, and the balance.
"""
from collections import Counter
from fractions import Fraction
import re
import mido
import numpy as np
from scipy.interpolate import PchipInterpolator

from src.musicxml import Score, read
from src.score import DESKS, KIT, ROOT, WINDS, Note

LEVELS = {'ppp':18,'pp':26,'p':38,'mp':50,'mf':62,'f':84,'ff':104,'fff':112}
SOLOISTS = {'Solo violin'}
SECTIONS = {'Violins','Violins II','Violas','Cellos','Double bass'}
# Trims in dB for a full orchestra. First violins and trumpets lead, and the woodwinds sit inside it.
BALANCE = {'Piccolo':4.5,'Flute':-2.5,'Oboe':1,'Clarinet':-3,'Bassoon':-3.5,'Horn':-2,'Trumpet':5,'Trombone':0,'Tuba':0,'Timpani':1.5,'Triangle':0,'Bass drum':0,'Cymbals':0,
    'Violins':7.5,'Violins II':4,'Violas':-1,'Cellos':.5,'Double bass':1}
# Seconds added by a fermata, and the breath after it
HOLD, BREATH = 1.2, .22
TRILL = .075
# The longest a glissando takes, in seconds
GLISS = 1.1

SEATS = [(r'Piccolo','Piccolo'),(r'Flute','Flute'),(r'Oboe','Oboe'),(r'Clarinet','Clarinet'),
    (r'Bassoon','Bassoon'),(r'Horn','Horn'),(r'Trumpet','Trumpet'),(r'Trombone','Trombone'),(r'Triangle','Triangle'),(r'Snare drum','Snare drum'),(r'Bass drum','Bass drum'),(r'Cymbals','Cymbals'),(r'Timpani','Timpani'),(r'Tuba','Tuba'),(r'Harp','Harp'),(r'Harpsichord','Harpsichord'),
    (r'Violin solo','Solo violin'),(r'Violins? (1|I)','Violins'),(r'Violins? (2|II)','Violins II'),(r'Violas?','Violas'),(r'(Violonc|C)ello?s?','Cellos'),(r'Contrabass|Double ?bass','Double bass')]

ORDER = ['Piccolo','Flute','Oboe','Clarinet','Bassoon','Horn','Trumpet','Trombone','Tuba','Timpani','Triangle','Snare drum','Bass drum','Cymbals',
    'Harp','Harpsichord','Solo violin','Violins','Violins II','Violas','Cellos','Double bass']
# Players at a desk with another name
EXTRA = {'Contrabassoon':('Bassoon',2),'Alto Trombone':('Trombone',0),'Tenor Trombone':('Trombone',1),'Bass Trombone':('Trombone',2)}

def plain(name):
    """A part name without the key of the instrument: Bb Clarinet 2 is Clarinet 2."""
    return re.sub(r'^([A-H][b#]?(, )?)+ (?=Cla|Hor|Tru|Tim)','',name)

def seat(name):
    """The desk and player for a printed part name."""
    name = plain(name)
    if name in EXTRA:
        return EXTRA[name]
    for pattern,desk in SEATS:
        if m := re.fullmatch(f'(?:{pattern}) ?(\\d?)',name):
            return desk, 0 if desk.startswith('Violins') else int(m[m.lastindex] or 1)-1
    raise ValueError(f'Say who plays {name!r} in seats')

def curve(part, lengths, after=None):
    """The written dynamics of one part as (position, velocity) points, and its sudden accents.

    A crescendo grows until the next dynamic. after is the level it reaches if the movement ends first.
    """
    bars = np.r_[0,np.cumsum([float(b) for b in lengths])]
    points, accents, now, growing, more = [(0.,62)], set(), 62, None, False
    def arrive(q, value):
        nonlocal growing
        if growing:
            begun,way = growing
            points.append((begun,now))
            # A sudden piano after a crescendo still leaves the crescendo.
            top = value if (value-now)*way>0 else float(np.clip(now+16*way,18,112))
            points.append((max(begun,q-.01),top))
        else:
            points.append((max(points[-1][0],q-.01),now))
        points.append((q,value))
        growing = None
    for bar,at,kind,value in sorted(part.signs,key=lambda s:(s[0],s[1])):
        q = float(bars[bar-1]+float(at))
        if kind=='dynamic':
            word = value.lower().replace('sempre','').strip()
            if word.startswith('più') and word in ('più','più f'):
                more = True
                word = word[3:].strip()
            if word in ('sf','sfz','fz','rf','rfz'):
                accents.add(q)
            elif word in ('fp','sfp','ffp'):
                accents.add(q)
                level = LEVELS['p']
                points += [(max(points[-1][0],q-.01),now),(q,LEVELS['f']),(q+.4,LEVELS['f']),(q+.9,level)]
                now,growing = level,None
            elif word in LEVELS:
                level = LEVELS[word]+(9 if more else 0)
                arrive(q,level)
                now,more = level,False
        elif kind=='words' and re.match(r'(poco a poco )?cresc',value) or kind=='wedge' and value=='crescendo':
            growing = (q,1)
        elif kind=='words' and re.match(r'dim|decresc',value) or kind=='wedge' and value=='diminuendo':
            growing = (q,-1)
        elif kind=='wedge' and value=='stop' and growing:
            level = float(np.clip(now+14*growing[1],18,112))
            arrive(q,level)
            now = level
    if growing:
        arrive(bars[-1],after or now+16*growing[1])
    points.append((bars[-1],points[-1][1]))
    return points, accents

def lift(points, spans):
    """Raise or lower the dynamics between two positions, in dB. spans are (from, to, dB)."""
    for a,b,db in spans:
        edges = (a-.25,a,b-.01,b+.24)
        at = sorted({q for q,_ in points}|{q for q in edges if points[0][0]<q<points[-1][0]})
        value = lambda q: float(np.interp(q,*zip(*points)))*10**(float(np.interp(q,edges,(0,db,db,0)))/27)
        points = [(q,value(q)) for q in at]
    return points

def loudest(curves):
    """One curve that is never below any of these."""
    if len(curves)==1:
        return curves[0]
    at = sorted({q for c in curves for q,_ in c})
    return [(q,max(float(np.interp(q,*zip(*c))) for c in curves)) for q in at]

def strokes(note):
    """(offset, length) of each repetition of a measured tremolo."""
    count = max(1,round(note.length/note.tremolo))
    return [(note.tremolo*i,note.tremolo) for i in range(count)]

def steps(points):
    """Strictly increasing times, for interpolation."""
    out = []
    for t,v in points:
        if out and t<=out[-1][0]:
            t = out[-1][0]+1e-4
        out.append((t,v))
    return out

def library():
    """The credits for the recordings of the orchestra."""
    text = (ROOT/'CREDITS.md').read_text()
    find = text.index
    return text[find('VSCO 2 Community'):find('OpenScore Orchestra')]+'\n'+text[find('University of Iowa Electronic Music Studios • '):find('Piano •')]

class Piece:
    def __init__(self, title, subtitle, source, tempo, beat, chapters, credits, route=None, seats={}, balance={}, holds=None,
                 leads=(), arco={}, pluck=None, after={}, divided=False, dynamics={}, range=1, ensemble=None, stress=0, clock=None, trill='above'):
        """source is the score, or one for each movement by number: a file in scores/source, or a Score.

        tempo is {bar or (bar, position): quarter notes a minute}, or a function returning (quarter, tempo) points for the whole route.
        beat is how many quarter notes the conductor beats, for each movement. chapters are (bar, name) or (bar, name, time through).
        route is (movement, first bar, quarter notes skipped in it, last bar). Without one, every bar and every repeat is played.
        holds is {bar: seconds} for fermatas that last more or less than HOLD. Give {} to play none.
        leads are (part, first bar, last bar, dB) for a line that should come forward or go back.
        arco is {part: bar} where the printed return to the bow is missing.
        pluck is (first bar, last bar) where the strings are plucked and the transcription does not say so.
        dynamics is {(part, bar): dynamic} where the transcription has a wrong one.
        range below 1 brings the soft dynamics nearer to the loud ones, for listening at home.
        ensemble is a smaller orchestra from hall.ENSEMBLES.
        stress leans on the beats, for music in even notes: a share of the loudness on the first note of a bar, and half of it on other beats.
        clock is for a performance timed from a recording: (quarter, second) points for the whole route, in place of tempo.
        trill is where a trill begins: on the note 'above', or on the 'written' one as after about 1830.
        The second kind also follows a crescendo in the winds from stroke to stroke.
        divided keeps the players of a string section on lines of their own, as in a concerto for nine strings.
        """
        self.title, self.subtitle, self.text, self.divided = title,subtitle,credits,divided
        self.ensemble, self.stress, self.trill = ensemble,stress,trill
        self.sources = source if isinstance(source,dict) else {1:source}
        self.scores = {m:s if isinstance(s,Score) else read(ROOT/'scores/source'/s) for m,s in self.sources.items()}
        for (name,bar),value in dynamics.items():
            part = next(p for s in self.scores.values() for p in s.parts if name in (p.name,plain(p.name)))
            wrong = [i for i,s in enumerate(part.signs) if s[0]==bar and s[2]=='dynamic']
            if len(wrong)!=1:
                raise ValueError(f'{name} has {len(wrong)} dynamics in bar {bar}')
            part.signs[wrong[0]] = (*part.signs[wrong[0]][:3],value)
        self.bars = {m:s.bars for m,s in self.scores.items()}
        self.route = route or [(m,a,0,b) for m,s in self.scores.items() for a,b in s.route()]
        self.beat = beat if isinstance(beat,dict) else {m:beat for m in self.scores}
        self.balance, self.range = BALANCE|balance, range
        self.names, self.leads, self.arco, self.pluck, self.after = chapters,leads,arco,pluck or (0,-1),after
        self.seats = {p.name:seats.get(p.name) or seats.get(plain(p.name)) or seat(p.name) for s in self.scores.values() for p in s.parts}
        known = {plain(n) for n in self.seats}|set(self.seats)
        if unknown := ({l[0] for l in leads}|{k[1] if isinstance(k,tuple) else k for k in arco})-known:
            raise ValueError(f'No such part: {sorted(unknown)}')
        self.starts = [Fraction(0)]
        for m,a,skip,b in self.route:
            self.starts.append(self.starts[-1]+sum(self.bars[m][a-1:b])-skip)
        self.end = float(self.starts.pop())
        self.grid = np.linspace(0,self.end,round(self.end*8)+1)
        if clock:
            at = PchipInterpolator(*zip(*clock))(self.grid)
            self.clock = .7+at-at[0]
        else:
            pulse = 60/np.interp(self.grid,*zip(*(tempo(self) if callable(tempo) else self.marks(tempo))))
            self.clock = .7+np.r_[0,np.cumsum((pulse[1:]+pulse[:-1])/2*np.diff(self.grid))]
        self.rest(holds)

    def marks(self, tempo):
        """Tempo points for every time through."""
        out = []
        for (m,a,skip,b),start in zip(self.route,self.starts):
            first = float(sum(self.bars[m][:a-1])+skip)
            at = sorted((float(sum(self.bars[m][:k[0]-1]))+k[1],v) for k,v in ((k if isinstance(k,tuple) else (k,0),v) for k,v in tempo.items()))
            size = float(sum(self.bars[m][a-1:b])-skip)
            inside = [(q-first,v) for q,v in at if 0<=q-first<size]
            level = lambda q: float(np.interp(q+first,*zip(*at)))
            out += [(float(start)+q,v) for q,v in [(0,level(0))]+[p for p in inside if p[0]>0]+[(size-.001,level(size-.001))]]
        return steps(out)

    def rest(self, holds):
        """Stretch the time under each fermata."""
        self.held = []
        if holds=={}:
            return
        for (m,a,skip,b),start in zip(self.route,self.starts):
            for bar in sorted({h[0] for h in self.scores[m].held if a<=h[0]<=b}):
                spans = sorted({(at,at+length) for n,at,length in self.scores[m].held if n==bar and length})
                # Longer notes under the same fermata hold for as long.
                spans = [s for s in spans if not any(o!=s and o[0]<=s[0] and s[1]<=o[1] for o in spans)]
                for low,high in spans:
                    if bar==a and low<skip:
                        continue
                    begin = float(start+sum(self.bars[m][a-1:bar-1])+low-skip)
                    self.held.append((begin,begin+float(high-low),(holds or {}).get(bar,HOLD)))
        for begin,finish,extra in self.held:
            self.clock = self.clock+extra*np.clip((self.grid-begin)/(finish-begin),0,1)

    def place(self, bar, at=0, movement=None, time=1):
        """Position on the route in quarter notes. time is which time through a repeat."""
        for (m,a,skip,b),start in zip(self.route,self.starts):
            if m==(movement or next(iter(self.scores))) and a<=bar<=b:
                time -= 1
                if not time:
                    return start+sum(self.bars[m][a-1:bar-1])+at-skip
        raise ValueError(f'Bar {bar} is not played')

    def seconds(self, q):
        return float(np.interp(float(q),self.grid,self.clock))

    @property
    def duration(self):
        return self.seconds(self.end)+3.8

    def score(self):
        """Notes in seconds for each desk, and the dynamics of the strings over time."""
        parts, shapes = {}, {}
        for (movement,first,skip,last),begin in zip(self.route,self.starts):
            bars = np.r_[0,np.cumsum([float(b) for b in self.bars[movement]])]
            opening, closing = bars[first-1]+float(skip), bars[last]
            here = lambda q: self.seconds(float(begin)+min(q,closing)-opening)
            curves = {}
            for part in self.scores[movement].parts:
                points,accents = curve(part,self.bars[movement],self.after.get(movement))
                spans = [(bars[a-1],bars[b],db) for name,a,b,db in self.leads if name in (part.name,plain(part.name))]
                if self.range!=1:
                    points = [(q,LEVELS['ff']*(v/LEVELS['ff'])**self.range) for q,v in points]
                curves.setdefault(self.seats[part.name][0],[]).append((part,lift(points,spans),accents))
            for desk,voices in curves.items():
                shape = None
                if desk in SECTIONS:
                    shape = loudest([points for _,points,_ in voices])
                    at = lambda q: float(np.interp(q,*zip(*shape)))
                    inside = [(opening,at(opening))]+[p for p in shape if opening<p[0]<closing]+[(closing-.001,at(closing-.001))]
                    shapes.setdefault(desk,[]).extend((here(q),v/100) for q,v in inside)
                notes = parts.setdefault(desk,[])
                for part,points,accents in voices:
                    notes += self.play(movement,desk,part,points,accents,shape if len(voices)>1 else None,bars,opening,closing,here)
        order = [d for d in ORDER if parts.get(d)]
        return {d:self.together(d,parts[d]) for d in order}, {d:steps(p) for d,p in shapes.items() if parts.get(d)}

    def together(self, desk, notes):
        """In order. Two parts of a string section in unison are one line."""
        if desk in SECTIONS and not self.divided and any(n.player for n in notes):
            one = {}
            for n in notes:
                key = (n.pitch,round(n.start,3))
                if key not in one or n.end>one[key].end:
                    one[key] = Note(n.start,n.end,n.pitch,max(n.velocity,one[key].velocity if key in one else 0),n.mark)
            notes = one.values()
        return sorted(notes,key=lambda n:(n.start,n.pitch))

    def play(self, movement, desk, part, points, accents, shape, bars, opening, closing, here):
        """How one player reads one part. shape is the dynamics of the whole desk, where it is shared."""
        notes, beats, player = [], {}, self.seats[part.name][1]
        level = lambda q: float(np.interp(q,*zip(*points)))
        beside = lambda q: level(q)/float(np.interp(q,*zip(*shape))) if shape else 1
        bowed = min((bar for k,bar in self.arco.items() if k in (part.name,plain(part.name),(movement,part.name),(movement,plain(part.name)))),default=10**9)
        # A soloist bows like a section, and shapes the dynamics alone.
        strings, bowed_alone = desk in SECTIONS, desk in SOLOISTS
        for n in part.notes:
            q = bars[n.bar-1]+float(n.at)
            if opening-1e-6<=q<closing:
                beats.setdefault(q,[]).append(n)
        slurred,before = False,-1e9
        for q,chord in sorted(beats.items()):
            graces, chord = [n for n in chord if n.grace],[n for n in chord if not n.grace]
            # Grace notes lead into the beat. After a very short note there is no room for that, and they start on it.
            first,grace,late = here(q)-.072*len(graces),.072,0
            if graces and chord and first<before+.02:
                first,grace = here(q),min(.072,(here(q+float(min(n.length for n in chord)))-here(q))/(len(graces)+1))
                late = grace*len(graces)
            before = here(q)
            for i,n in enumerate(graces):
                a = first+grace*i
                v = 86*beside(q) if strings else level(q)*.86
                notes.append(Note(a,a+grace,n.pitch,round(v),'slur' if i and (strings or bowed_alone) else '',player))
            into = slurred or bool(graces)
            for n in chord:
                plucked = strings and (n.pizzicato and n.bar<bowed or self.pluck[0]<=n.bar<=self.pluck[1])
                whole = here(q+float(n.length))-here(q)
                unit = whole/float(n.length)*float(n.tremolo) if n.tremolo else 0
                # In a tune of quick repeated notes, every stroke is still a note of its own.
                tune = n.tremolo and n.length<=2*n.tremolo
                fast = n.tremolo is not None and (n.tremolo==0 or not tune and unit<(.095 if desk=='Timpani' else .125)) or 'trill' in n.marks and desk=='Timpani'
                if 'gliss' in n.marks:
                    # Hold the note, and then slide down to the next one through every pitch, in steps that share a recording.
                    aim = next(max(o.pitch for o in beats[r]) for r in sorted(beats) if r>q)
                    b,cut = here(q)+whole,min(GLISS,.5*whole)
                    count = max(1,round(abs(aim-n.pitch)/4))
                    notes.append(Note(here(q),b-cut,n.pitch,round(100*beside(q)),'',player))
                    notes += [Note(b-cut+cut*i/count,b-cut+cut*(i+1)/count,round(n.pitch+(aim-n.pitch)*(i+1)/count),round(100*beside(q)),'gliss',player) for i in range(count)]
                    continue
                pieces = [(Fraction(0),n.length)] if n.tremolo is None or fast else strokes(n)
                hit = lambda at: at in accents or 'accent' in n.marks or 'strong-accent' in n.marks
                if 'trill' in n.marks and desk!='Timpani':
                    # Settle on the written note, before any grace note that closes the trill.
                    whole -= .072*sum(o.grace for o in beats.get(q+float(n.length),()))
                    first = int(self.trill=='written')
                    count = max(2,2*round((whole/TRILL-first)/2))+first
                    for i in range(count):
                        a,b = here(q)+whole*i/count,here(q)+whole*(i+1)/count
                        v = 100*beside(q) if strings else min(118,level(q+first*float(n.length)*i/count))
                        notes.append(Note(a,b,n.pitch+(n.above if (i+first)%2==0 else 0),round(v),'slur' if i and (strings or bowed_alone) else '',player))
                    continue
                for i,(offset,length) in enumerate(pieces):
                    at = q+float(offset)
                    a,b = here(at),here(at+float(length))
                    if late and not offset:
                        a += late
                    size = b-a
                    style = ''
                    joined = n.slurred or into or fast
                    if plucked:
                        style = 'pizzicato'
                    elif fast and desk in SECTIONS|{'Timpani'}:
                        style = 'tremolo'
                    elif desk not in KIT|{'Timpani'}:
                        if 'staccatissimo' in n.marks:
                            size = max(.07,size*.45)
                        elif 'staccato' in n.marks:
                            size = max(.07,size*.55)
                        elif not n.slurred and not tune:
                            size -= min(.06,.17*size,max(0,size-.052))
                        if size<=.215 and not joined:
                            style = 'spiccato' if strings or bowed_alone else 'staccato'
                        elif slurred and (strings or bowed_alone):
                            style = 'slur'
                    elif desk in KIT and fast:
                        style = 'tremolo'
                    elif desk in KIT and 'staccato' in n.marks:
                        style = 'staccato'
                    if self.held and 'fermata' in n.marks and a+size<self.seconds(self.end)-.1:
                        size -= BREATH
                    if strings:
                        # The desk follows its dynamics as one. Velocity only adds the accents.
                        v,swell = (114 if hit(at) else 100)*beside(at+.05),0
                    else:
                        v = min(118,level(at+.05)+(12 if hit(at) else 0))
                        swell = round(level(at+float(length)-.05))
                        swell = swell if size>.45 and abs(swell-v)>3 and not hit(at) else 0
                    if self.stress:
                        place = at-float(bars[n.bar-1])
                        v = min(118,v*(1+self.stress*(1 if place<1e-6 else .5 if abs(place-round(place))<1e-6 else -.25)))
                    if desk=='Harpsichord':
                        style,swell = '',0
                    notes.append(Note(a,a+size,n.pitch,round(max(1,v)),style,player,swell))
            slurred = any(n.slurred for n in chord)
        return notes

    def meters(self):
        """[(quarter, beats in a bar, 4 or 8)] along the route, with single beats for a skipped start."""
        out = []
        for (m,a,skip,b),start in zip(self.route,self.starts):
            size = Counter(self.bars[m][a-1:b]).most_common(1)[0][0]
            top,below = (int(size),4) if size.denominator==1 else (int(size*2),8)
            if skip:
                out.append((start,int(self.bars[m][a-1]-skip),4))
                start += self.bars[m][a-1]-skip
            out.append((start,top,below))
        return [o for i,o in enumerate(out) if not i or o[1:]!=out[i-1][1:]]

    def midi(self, parts, shapes):
        """One track for each player and style, such as Flute 2 staccato."""
        size = int(np.ceil(self.end))
        mid = mido.MidiFile(ticks_per_beat=480)
        lead = mid.add_track(self.title)
        lead.append(mido.MetaMessage('set_tempo',tempo=round(self.clock[0]*1e6)))
        changes = [(480+round(q*480),'time_signature',(top,below)) for q,top,below in self.meters()]
        changes += [(480+480*q,'set_tempo',round((self.seconds(min(q+1,self.end))-self.seconds(q))*1e6)) for q in range(size)]
        last = 0
        for tick,kind,value in sorted(changes,key=lambda c:(c[0],c[1])):
            lead.append(mido.MetaMessage(kind,time=tick-last,**(dict(tempo=value) if kind=='set_tempo' else dict(numerator=value[0],denominator=value[1]))))
            last = tick
        whole = np.arange(size+1)
        times = np.array([self.seconds(q) for q in whole])
        ticks = lambda t: max(0,480+round(float(np.interp(t,times,whole))*480))
        special = ('pizzicato','spiccato','staccato','tremolo')
        style_of = lambda n: n.mark if n.mark in special else ''
        channels = [c for c in range(16) if c!=9]
        pitched = [d for d in parts if d not in KIT]
        # There are fifteen channels for instruments with a pitch. In a larger orchestra the tuba plays on the trombones' one.
        shared = {'Tuba':'Trombone'} if len(pitched)>len(channels) and {'Tuba','Trombone'}<=set(pitched) else {}
        given = {d:channels.pop(0) for d in pitched if d not in shared}
        for desk,ns in parts.items():
            channel = 9 if desk in KIT else given[shared.get(desk,desk)]
            for player,style in sorted({(n.player,style_of(n)) for n in ns}):
                number = f' {player+1}' if desk in WINDS and any(n.player for n in ns) else ''
                track = mid.add_track(f'{desk}{number} {style}'.strip())
                track.append(mido.Message('program_change',channel=channel,program=DESKS[shared.get(desk,desk)][0]))
                events = []
                if desk in shapes and style==next(n.mark if n.mark in ('pizzicato','spiccato','tremolo') else '' for n in ns) and player==ns[0].player:
                    events += [(ticks(t),0,'cc',0,round(127*min(1,float(np.interp(t,*zip(*shapes[desk])))/1.12))) for t in np.arange(0,times[-1],.1)]
                for n in ns:
                    if n.player==player and style_of(n)==style:
                        v = min(127,round(n.velocity*(1.12 if desk in shapes else 1)))
                        a,b = ticks(n.start),ticks(n.end)
                        events += [(a,2,'note_on',n.pitch,v),(max(a+1,b),1,'note_off',n.pitch,0)]
                last,held = 0,None
                for tick,_,kind,pitch,v in sorted(events):
                    if kind=='cc':
                        if v==held:
                            continue
                        held = v
                        track.append(mido.Message('control_change',channel=channel,control=11,value=v,time=tick-last))
                    else:
                        track.append(mido.Message(kind,channel=channel,note=pitch,velocity=v,time=tick-last))
                    last = tick
        return mid

    def beats(self):
        """When the conductor's beat falls, and whether it starts a bar."""
        out,phase,full = [],Fraction(0),0
        for (m,a,skip,b),begin in zip(self.route,self.starts):
            # A piece that changes its time signature has a step in the route for each.
            # A step of one short bar belongs to the time before it.
            full = max(Counter(self.bars[m][a-1:b]).most_common(1)[0][0],full if a==b else 0)
            step = Fraction(self.beat[m]).limit_denominator(16)
            q = begin
            for bar in range(a,b+1):
                size = self.bars[m][bar-1]
                if bar==1 and size<full:
                    phase = full-size
                if bar==a and skip:
                    out.append((self.seconds(q),1))
                    q += size-skip
                    continue
                at = -phase%step
                while at<min(size,full):
                    out.append((self.seconds(q+at),int((phase+at)%full==0)))
                    at += step
                phase = (phase+size)%full if size<full else Fraction(0)
                q += size
        return out

    def chapters(self):
        out = []
        for bar,name,*time in self.names:
            movement,bar = bar if isinstance(bar,tuple) else (None,bar)
            q = self.place(bar,0,movement,*time)
            out.append((self.seconds(q) if q>0 else 0,name))
        return out

    def credits(self):
        return f"{self.text}\nTempo, balance and performance by Claude.\n\n{library()}"
