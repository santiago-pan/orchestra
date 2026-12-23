"""Read the parts of a LilyPond engraving, as published by the Mutopia Project, into the same Score as musicxml.py.

This knows the plain notation those editions use: relative and absolute notes with Dutch names, chords, ties, slurs,
two voices on one staff, and Piano or Forte written as text. Anything else is an error, so that nothing is left out unseen.
Every bar line in the file is checked against the length of the music before it.
"""
from fractions import Fraction
import re
from .musicxml import Part, Score, Written

STEPS = dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)
TOKEN = re.compile(r'''\s+ | (?P<text>[_^]?"[^"]*") | (?P<command>\\[A-Za-z]+) | (?P<rest>[rRs](?:\d+\.*)?(?:\*\d+)?(?![A-Za-z]))
    | (?P<note>[a-g](?:isis|eses|is|es|s)?[',]*[?!]?(?:\d+\.*)?(?![A-Za-z])) | (?P<chord><(?!<)[^<>]*>(?:\d+\.*)?) | (?P<mark><<|>>|[{}|()~\[\]^_]) | (?P<other>[^\s]+)''',re.X)
DYNAMICS = {'Piano':'p','Forte':'f','Pianissimo':'pp'}
# These change how the page looks, and nothing in the sound. Some take one word after them.
PRINTED = {'stemUp','stemDown','stemNeutral','tieDown','tieUp'}

def length(text):
    number,dots = re.fullmatch(r'(\d+)(\.*)',text).groups()
    whole = Fraction(4,int(number))
    return whole*(2-Fraction(1,2**len(dots)))

def tokens(text):
    text = re.sub(r'%.*','',text)
    # The name of a voice says nothing about the music.
    text = re.sub(r'\\context\s+Voice\s*=\s*\w+','',text)
    out, at = [], 0
    while at<len(text):
        m = TOKEN.match(text,at)
        at = m.end()
        if m.lastgroup=='other':
            raise ValueError(f'Cannot read {m[0]!r}')
        if m.lastgroup:
            out.append((m.lastgroup,m[0]))
    return out

class Reader:
    def __init__(self, text, bar):
        self.items, self.i, self.size = tokens(text),0,bar
        self.now, self.last = Fraction(0),Fraction(1)
        self.notes, self.signs, self.held = [],[],set()
        # The note before, for relative pitch. None is absolute.
        self.near = None
        self.slurred, self.ties, self.recent = False,{},[]

    def take(self):
        self.i += 1
        return self.items[self.i-1]

    def expect(self, value):
        if (found := self.take()[1])!=value:
            raise ValueError(f'Expected {value}, found {found} in bar {self.bar(self.now)[0]}')

    def bar(self, q):
        return int(q//self.size)+1, q%self.size

    def pitch(self, name):
        step,change,marks = re.fullmatch(r"([a-g])(isis|eses|is|es|s)?([',]*)[?!]?",name).groups()
        octave = marks.count("'")-marks.count(',')
        alter = {None:0,'is':1,'es':-1,'s':-1,'isis':2,'eses':-2}[change]
        degree = 'cdefgab'.index(step)
        if self.near is not None:
            # The nearest note of that name, counted in steps of the staff
            up = (degree-self.near)%7
            position = self.near+(up if up<=3 else up-7)+7*octave
        else:
            position = degree+7*(3+octave)
        return position, 12*(position//7+1)+STEPS[step]+alter

    def block(self):
        """Everything up to the closing brace."""
        while (item := self.take())[1]!='}':
            self.one(*item)

    def one(self, kind, value):
        if kind=='command':
            self.command(value[1:])
        elif kind=='rest':
            m = re.fullmatch(r'[rRs](\d+\.*)?(?:\*(\d+))?',value)
            self.last = length(m[1]) if m[1] else self.last
            self.recent = [(self.now,self.last,None)]
            self.now += self.last*int(m[2] or 1)
        elif kind in ('note','chord'):
            self.play(value)
        elif kind=='text':
            word = value.strip('_^"').strip()
            if word in DYNAMICS:
                at,_,_ = self.recent[0]
                self.signs.append((*self.bar(at),'dynamic',DYNAMICS[word]))
        elif value=='(':
            self.slurred = True
            for _,_,n in self.recent:
                n.slurred = True
        elif value==')':
            self.slurred = False
            for _,_,n in self.recent:
                n.slurred = False
        elif value=='~':
            self.ties = {n.pitch:n for _,_,n in self.recent}
        elif value=='|':
            if self.now%self.size:
                raise ValueError(f'Bar {self.bar(self.now)[0]} has {self.now%self.size} quarter notes at the bar line')
        elif value=='<<':
            self.together()
        elif value=='{':
            self.block()
        elif value not in ('[',']','^','_'):
            raise ValueError(f'{value} in bar {self.bar(self.now)[0]}')

    def together(self):
        """Voices that sound at once, on one staff."""
        begin, ends = self.now, []
        while self.items[self.i][1]!='>>':
            self.now = begin
            self.one(*self.take())
            ends.append(self.now)
        self.take()
        if len(set(ends))!=1:
            raise ValueError(f'Voices of different length in bar {self.bar(begin)[0]}')

    def command(self, name):
        if name=='relative':
            before,self.near = self.near,None
            self.near = self.pitch(self.take()[1])[0]
            self.expect('{')
            self.block()
            self.near = before
        elif name in ('clef','bar','mark','key','time'):
            raise ValueError(f'\\{name} belongs at the start of a part')
        elif name=='fermata':
            for at,size,n in self.recent:
                self.held.add((*self.bar(at),size))
                if n:
                    n.marks |= {'fermata'}
        elif name not in PRINTED:
            raise ValueError(f'\\{name} in bar {self.bar(self.now)[0]}')

    def play(self, value):
        body,size = re.fullmatch(r'(.*?)(\d+\.*)?',value,re.S).groups()
        self.last = length(size) if size else self.last
        names = body.strip('<>').split()
        first, before, ties, self.recent, self.ties = None,self.near,self.ties,[],{}
        for name in names:
            position,midi = self.pitch(name)
            first = position if first is None else first
            if self.near is not None:
                self.near = position
            if midi in ties:
                note = ties[midi]
                note.length += self.last
            else:
                note = Written(*self.bar(self.now),self.last,midi,self.slurred)
                self.notes.append(note)
            self.recent.append((self.now,self.last,note))
        # What follows a chord is near its first note.
        self.near = first if before is not None else None
        self.now += self.last

def part(name, text, bar, fixes=()):
    """One part. fixes are (printed, corrected) and each must be found once."""
    for old,new in fixes:
        if text.count(old)!=1:
            raise ValueError(f'{old!r} is there {text.count(old)} times')
        text = text.replace(old,new)
    # The clef, key and time come first, once, and the double bar last.
    top,music = re.fullmatch(r'(.*?\\time \d+/\d+(?:\s*\\mark "[^"]*")?)(.*)',text[text.index('{')+1:],re.S).groups()
    beats,unit = map(int,re.search(r'\\time (\d+)/(\d+)',top).groups())
    if Fraction(4*beats,unit)!=bar:
        raise ValueError(f'{name} is in {beats}/{unit}')
    music = re.sub(r'\\bar\s+"[^"]*"','',music)
    r = Reader(music,Fraction(bar))
    r.block()
    if r.slurred or r.ties:
        raise ValueError(f'{name} ends inside a slur or a tie')
    r.notes.sort(key=lambda n:(n.bar,n.at,n.pitch))
    return Part(name,r.notes,r.signs),r.now,r.held

def english(name, text, bar):
    """One part with English note names and no heading, as in the Malahieude edition of King Arthur.

    Returns the part and where it begins and ends, in quarters from the first bar line. Words, trill lines and
    printing are left out here. What is left still has to be understood by the Reader, down to the last note."""
    text = re.sub(r'%.*','',text)
    text = re.sub(r'\\(?:version|language|clef)\s+"[^"]*"|\\override[^\n]*|\^?\\markup\s*\{[^{}]*\}|\^\\[A-Z]+','',text)
    text = re.sub(r'\\(?:TO|TN|melismaEnd|melisma|partcombine\w+|cresc|p|f)(?![A-Za-z])|\\!','',text)
    text = re.sub(r'R1\*3/4','r2.',text)
    upbeat = re.search(r'\\partial\s+(\d+)',text)
    text = re.sub(r'\\partial\s+\d+','',text)
    text = re.sub(r'(?<![A-Za-z\\])([a-g])([fs]?)(?![A-Za-z])',lambda m:m[1]+{'f':'es','s':'is','':''}[m[2]],text)
    # A length may stand apart from its note.
    text = re.sub(r"(?<![A-Za-z\\])([a-g](?:es|is)?[',]*) +(?=\d)",r'\1',text)
    r = Reader(text,Fraction(bar))
    r.now = begin = -length(upbeat[1]) if upbeat else Fraction(0)
    while r.i<len(r.items):
        r.one(*r.take())
    if r.slurred or r.ties:
        raise ValueError(f'{name} ends inside a slur or a tie')
    return Part(name,sorted(r.notes,key=lambda n:(n.bar,n.at,n.pitch)),[]),begin,r.now

def read(folder, files, bar, fixes={}):
    """A score from {part name: file}. Every part must be equally long. fixes is {part name: [(printed, corrected)]}."""
    found = {name:part(name,(folder/file).read_text(),bar,fixes.get(name,())) for name,file in files.items()}
    if len(lengths := {name:float(end/bar) for name,(_,end,_) in found.items()}) and len(set(lengths.values()))!=1:
        raise ValueError(f'Parts of different length in bars: {lengths}')
    count = int(next(iter(found.values()))[1]/bar)
    return Score([p for p,_,_ in found.values()],[Fraction(bar)]*count,held=set().union(*(h for _,_,h in found.values())))
