"""Read a score written out by hand from a printed one, in a shorthand that is quick to check against the page.

    = Clarinet 1+2 | -3 | f      who plays, semitones from the printed note to the sound, letters sharpened by the key
    9 !p d#5/b4:6                bar 9, softly: D sharp for the first player and B for the second, for six eighths
    21-22 !f e5>:3 r:3           two equal bars: an accented note, then a rest
    36-50 = 2-16                 the same as earlier bars

A letter is a note of the key, and # b n ## override it for that note only. Up to eight, as in e5/b4/g4, sound together. Without an octave it is the nearest one.
:2 is a length in eighths, one if left out, and half of that inside [ ]. ( ) is a slur, ~ a tie, > an accent, . short,
^ a grace note, & a roll and %2 a trill two semitones up. c5*3 is an eighth in three equal strokes. pizz plucks the bar, or as far as arco.
sixteenths repeats every note of the bar in that rhythm. A line with "time 4/4" sets the time signature, which is 6/8 otherwise, and "time 3/4 from 121" changes it on the way.
"repeat 1-16" plays those bars twice.
!p !f !ff are dynamics, !cresc and !dim are words, and !< !> !. open and close a hairpin.
A sign holds from the next note, or from a place in the bar in eighths, as in !>@2.5 for a swell inside a long note.
"upper" and "lower" after a name are the halves of one string section. Every bar must add up.
"""
from fractions import Fraction
import re

from .musicxml import Part, Score, Written

LETTERS = 'cdefgab'
STEPS = dict(zip(LETTERS,(0,2,4,5,7,9,11)))
SHIFT = {'':0,'n':0,'#':1,'##':2,'b':-1}
PITCH = r'([a-g])(##|#|n|b(?=\d))?(\d)?'
HEAD = r'[a-g](?:[#][#]?|n|b(?=\d))?\d?'
TOKEN = re.compile(rf"""(?P<open>\()|(?P<close>\))|(?P<half>\[)|(?P<whole>\])|!(?P<sign>[<>.]|[a-zù]+)(?:@(?P<when>\d*\.\d+|\d+))?|(?P<bow>pizz|arco)|(?P<repeat>sixteenths)
    |r(?::(?P<rest>\d*\.\d+|\d+/\d+|\d+))?(?![^\s)])
    |(?P<grace>\^)?(?P<heads>{HEAD}(?:/{HEAD}){{0,7}})(?:%(?P<trill>\d))?(?P<accent>>)?(?P<roll>&)?
     (?::(?P<length>\d*\.\d+|\d+/\d+|\d+))?(?:\*(?P<strokes>[2-9]))?(?P<short>\.)?(?P<tie>~)?(?![^\s)\]])""",re.VERBOSE)
DYNAMICS = {'ppp','pp','p','mp','mf','f','ff','fff','fp'}

def pitch(text, sharps, near):
    """Printed pitch, and its place on the staff for the next letter without an octave."""
    letter,sign,octave = re.fullmatch(PITCH,text).groups()
    step = LETTERS.index(letter)
    if octave:
        place = int(octave)*7+step
    elif near is None:
        raise ValueError(f'Give {text} an octave')
    else:
        place = near+(step-near+3)%7-3
    raised = SHIFT[sign] if sign else int(letter in sharps)
    return 12*(place//7+1)+STEPS[letter]+raised,place

def bar(text, number, players, shift, sharps, size, state):
    """Written notes for each player, and the signs, of one bar. state carries slurs, ties and hairpins into the next."""
    notes,signs = [[] for _ in range(players)],[]
    at,unit,plucked,repeat,end = Fraction(0),1,False,None,0
    text = text.strip()
    while end<len(text):
        m = TOKEN.match(text,end)
        if not m or m.end()==end:
            raise ValueError(f'Bar {number}: {text[end:]!r}')
        end = m.end()
        while end<len(text) and text[end]==' ':
            end += 1
        if m['open'] or m['close']:
            if state['slur']==bool(m['open']):
                raise ValueError(f'Bar {number}: check the slurs')
            state['slur'] = bool(m['open'])
            if m['close']:
                for line in notes:
                    if line:
                        line[-1].slurred = False
                        for n in line:
                            n.slurred = n.slurred and n.at!=line[-1].at
        elif m['half'] or m['whole']:
            unit = Fraction(1,2) if m['half'] else 1
        elif m['bow']:
            plucked = m['bow']=='pizz'
        elif m['repeat']:
            repeat = Fraction(1,4)
        elif m['sign']:
            sign,when = m['sign'],(Fraction(m['when']) if m['when'] else at)/2
            if sign in '<>.':
                if state['pin']:
                    signs.append((number,when,'wedge','stop'))
                state['pin'] = sign!='.'
                if sign!='.':
                    signs.append((number,when,'wedge','crescendo' if sign=='<' else 'diminuendo'))
            elif sign in ('cresc','dim'):
                signs.append((number,when,'words',sign+'.'))
            elif sign in DYNAMICS or sign=='piùf':
                signs.append((number,when,'dynamic',sign.replace('ù','ù ')))
                state['pin'] = False
            else:
                raise ValueError(f'Bar {number}: !{sign}')
        elif m['heads'] is None:
            at += Fraction(m['rest'] or 1)
        else:
            length = Fraction(0) if m['grace'] else Fraction(m['length'] or unit)
            marks = frozenset(k for k,g in (('accent','accent'),('staccato','short'),('trill','trill')) if m[g])
            heads = []
            for i,head in enumerate(m['heads'].split('/')):
                p,place = pitch(head,sharps,state['near'])
                if not i:
                    first = place
                heads.append(p+shift)
            state['near'] = first
            for i,line in enumerate(notes):
                # Two on a staff take a note each, or share one. A single string part plays every head.
                for p in heads if players==1 else [heads[min(i,len(heads)-1)]]:
                    again = Fraction(0) if m['roll'] else None if m['grace'] else length/2/int(m['strokes']) if m['strokes'] else repeat
                    n = Written(number,at/2,length/2,p,state['slur'],marks,again,bool(m['grace']),plucked,int(m['trill'] or 0))
                    line.append(n)
                    if m['tie']:
                        state['ties'].add(id(n))
            at += length
    if at!=size:
        raise ValueError(f'Bar {number} has {at} eighths: {text}')
    return notes,signs

def read(path):
    """A Score from a file in shorthand."""
    sizes,opens,closes = {1:Fraction(6)},set(),{}
    parts,ties,last = {},set(),0
    size = lambda number: sizes[max(b for b in sizes if b<=number)]
    for row in path.read_text().splitlines():
        if not row.strip() or row.startswith('#'):
            continue
        if row.startswith('time '):
            time,_,start = row[5:].partition(' from ')
            sizes[int(start or 1)] = Fraction(time)*8
            continue
        if row.startswith('repeat '):
            a,b = (int(x) for x in row[7:].split('-'))
            opens.add(a)
            closes[b] = 2
            continue
        if row.startswith('='):
            name,shift,sharps = (x.strip() for x in row[1:].split('|'))
            half = re.search(r' (upper|lower)$',name)
            base = name[:half.start()] if half else name
            m = re.fullmatch(r'(.+) (\d)\+(\d)',base)
            where = [f'{m[1]} {m[2]}',f'{m[1]} {m[3]}'] if m else [base]
            half = half and half[1]
            state = dict(slur=False,pin=False,near=None,ties=ties)
            before,texts = 0,{}
            continue
        numbers,text = row.split(' ',1)
        a,b = (int(x) for x in (numbers.split('-') if '-' in numbers else (numbers,numbers)))
        if a<=before:
            raise ValueError(f'{where}: bar {a} is out of order')
        if a!=before+1 and state['slur']:
            raise ValueError(f'{where}: a slur stops at bar {before}')
        copy = re.fullmatch(r'= (\d+)(?:-(\d+))?',text)
        if copy and int(copy[2] or copy[1])-int(copy[1])!=b-a:
            raise ValueError(f'{where}: bars {numbers} and {text[2:]} are not as many')
        for number in range(a,b+1):
            if copy and int(copy[1])+number-a not in texts:
                raise ValueError(f'{where}: bar {number} repeats a bar that is not written')
            line = texts[number] = texts[int(copy[1])+number-a] if copy else text
            played,signs = bar(line,number,len(where),int(shift),sharps.split(),size(number),state)
            for name,notes in zip(where,played):
                part,seen = parts.setdefault(name,(Part(name),{}))
                if (half in seen.get(number,()) or None in seen.get(number,()) or half is None and number in seen):
                    raise ValueError(f'{name} has bar {number} twice')
                if number not in seen:
                    part.signs += signs
                seen.setdefault(number,[]).append(half)
                part.notes += notes
        before,last = b,max(last,b)
    out = []
    bars = [size(b)/2 for b in range(1,last+1)]
    starts = [sum(bars[:b]) for b in range(last)]
    for part,_ in parts.values():
        part.notes = join(part,starts,ties)
        part.signs.sort(key=lambda s:s[:2])
        out.append(part)
    return Score(out,bars,opens,closes)

def join(part, starts, ties):
    """Tied notes as one. Every tie must lead to the same pitch."""
    where = lambda n: starts[n.bar-1]+n.at
    notes = sorted(part.notes,key=lambda n:(where(n),not n.grace))
    out,open_ = [],{}
    for n in notes:
        held = open_.pop(n.pitch,None) if not n.grace else None
        if held and where(held)+held.length==where(n):
            held.length += n.length
            held.slurred = n.slurred
            n,again = held,id(n) in ties
        else:
            if held:
                raise ValueError(f'{part.name}: the tie in bar {held.bar} leads nowhere')
            out.append(n)
            again = id(n) in ties
        if again:
            open_[n.pitch] = n
    if open_:
        raise ValueError(f'{part.name}: ties lead nowhere in bars {[n.bar for n in open_.values()]}')
    return out
