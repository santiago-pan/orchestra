"""The Light You Left On • piano quintet and expanded orchestration.

Bar numbers here are zero based. An unmarked note lasts one bar. Space-separated
notes split a bar evenly. '-' leaves space. All parts are in concert pitch.
"""
from pathlib import Path
import mido
from src.score import DESKS, ROOT

TITLE = 'The Light You Left On'
STUDIO = ROOT.parent / 'voyage-studio'
SOURCE = STUDIO / 'outputs' / 'Lantern'
CHAMBER = ('Piano','Violin I','Violin II','Viola','Cello')

# Voicings from low to high. Keep the inner voices close across inversions.
VOICES = {
    'A': (44,51,60,68), 'AC': (48,51,60,68), 'AE': (39,51,60,68),
    'G': (43,51,58,67), 'E': (39,55,58,67), 'Es': (39,56,58,68),
    'F': (41,53,60,68), 'Fm': (41,51,60,68), 'Cm': (48,55,58,67),
    'D': (49,53,61,68), 'Dm': (49,52,61,68), 'Bm': (46,53,61,70),
    'C7': (48,52,58,67), 'B7': (46,53,62,68), 'EbB': (46,51,58,67)
}
HARMONY = """
- A G F D AC Bm Es E
A G Fm Cm D Dm AE A
F Cm D A Bm AC D E
F G A C7 D Bm Es E
D A Bm F D Cm B7 E
Fm EbB D AC Bm Dm AE E
A G Fm C7 D AC Bm Es
F G A C7 D Dm AE E
- A G F D AC Bm Es E
D A Bm AC D Dm AE A
D Dm A G D A
""".split()
assert len(HARMONY)==88
LEVELS = [40,46,43,48,38,47,45,41,33,
          48,50,45,36,51,49,41,32,
          51,53,58,55,62,59,49,37,
          54,57,60,55,57,51,45,31,
          47,45,46,39,45,48,54,49,
          58,62,68,54,51,52,45,36,
          62,65,68,62,67,62,65,59,
          67,71,77,82,87,74,60,43,
          26,35,32,31,26,34,35,29,25,
          43,44,41,40,37,35,33,26,
          36,34,30,27,22,18]

def build(src=SOURCE, chamber=False):
    mid = mido.MidiFile(src / (TITLE+'.mid'))
    assert mid.ticks_per_beat == 480
    # Keep both hands on the same pedal channel and preserve every piano event.
    for track in mid.tracks[1:]:
        for msg in track:
            if hasattr(msg, 'channel'):
                msg.channel = 0
    parts = {}
    balance = {'Flute':1.49, 'Oboe':1.54, 'Clarinet':1.39, 'Bassoon':1.22,
               'Piccolo':1.32, 'Glockenspiel':1.67, 'Horn':1.12, 'Trumpet':1.22,
               'Violins':1.23, 'Violas':1.14, 'Harp':1.12}
    def play(desk, bar, pitches, strength=1., start=0, length=6, gate=.975):
        if chamber and desk not in CHAMBER:
            return
        notes = str(pitches).split()
        step = length*240 / len(notes)
        for j, p in enumerate(notes):
            if p=='-':
                continue
            t = round(bar*1440 + start*240 + j*step)
            velocity = max(1, round(LEVELS[bar]*strength*balance.get(desk,1)*(1 if not j else .93)))
            parts.setdefault(desk, []).append((t,t+round(step*gate),int(p),velocity))

    # First the low voice, then a viola answer. Let the piano make the final cadence alone.
    for i,chord in enumerate(HARMONY):
        if chord=='-' or i>=85:
            continue
        c,v,b,a = VOICES[chord]
        if i not in (4,16,32,64,66,67,68,69,73,81):
            play('Cello',i,c,.99, length=4.8 if i in (8,12,24,36,48) else 6)
        if 3<=i<=63 or 70<=i<=83:
            if i not in (8,16,24,32,36,48,73,81):
                play('Viola',i,v,.81, start=3 if i in (3,17,33,70) else 0, length=3 if i in (3,17,33,70) else 6)
        if 5<=i<=63 or 74<=i<=81:
            if i not in (8,12,16,24,32,33,34,35,36,48,80,81):
                play('Violin II',i,b,.73)
        if 17<=i<=31 or 41<=i<=63:
            play('Double bass',i,c-12 if c>=40 else c,.72, length=4.9)
        if 49<=i<=63:
            play('Cellos',i,c,.73)
            play('Violas',i,v,.71)
            play('Violins',i,a,.76)
        if i in (17,18,19,21,22,23,37,38,39,41,42,43,45,46,49,50,51,53,54,55,57,58,59,60,61):
            play('Harp',i,f'{c} {v} {b} {a} {b+12} {a}',.60,gate=1.6)
        if i in (21,22,23,29,30,31,39,40,41,42,43,44,45,46,47,48) or 49<=i<=63:
            play('Horn',i,b,.79, length=5.45)
        if i in (17,18,19,20,25,26,27,28,37,38,39,40,53,54,55,57,58,59,60,61,62):
            play('Bassoon',i,v,.58)
        if i in (51,52,57,58,59,60,61,62):
            play('Trombone',i,v,.58)
            play('Tuba',i,c-12,.52)
        if i in (49,53,57,59,60,62):
            play('Timpani',i,c,.73,length=3)
    # Phrases crossing the piano's rests. Each entry is one bar.
    def phrase(desk,i,line,level):
        for j,bar in enumerate(line.split('|')):
            play(desk,i+j,bar,level)
    phrase('Violin I',4,'- 65 68|63 68|70 65|68 67|67 -',.84)
    phrase('Violin I',9,'72 68|70 73|72 68|67 -|65 68|68 64|63 67|68 -',.92)
    phrase('Violin I',17,'68|67 70|73 68|72 -|70 73|75 72|73 68|67 -',.97)
    phrase('Violin I',25,'72 68|70 67|68 72|70 64|65 68|70 65|68 65|67 -',.94)
    phrase('Violin I',37,'- 68|67 63|65 68|70 -|72 75|77 73|72 68|68 -|65 70|68 64|63 68|67 -',.97)
    phrase('Violin I',49,'72 70 68|70 72 73|72 75 80|79 -|77 75 72|75 73 72|73 72 70|70 -',1.)
    phrase('Violin I',57,'72 68|70 73|75 72|79 76|77 80|80 76|75 72|70 -',1.04)
    phrase('Violin I',74,'72 68|70 72|73 70|68 -|65 68|68 64|63 67|68 -',.85)
    phrase('Violin I',82,'- 65|64 61|60 -',.73)
    phrase('Clarinet',13,'- 65|64 61|60 63|68 -',.74)
    phrase('Clarinet',25,'65 68|67 63|60 63|64 -|65 68|70 65|63 65|67 -',.81)
    phrase('Clarinet',41,'68 72|70 67|68 65|63 -|65 70|68 64|63 60|58 -',.77)
    phrase('Clarinet',74,'- 65|63 60|61 65|63 -',.67)
    phrase('Flute',21,'- 77|75 72|73 77|75 -',.72)
    phrase('Flute',33,'80 77|75 72|73 70|72 -',.78)
    phrase('Flute',49,'- 75|79 77|80 84|79 -|77 80|75 72|73 77|75 -',.71)
    phrase('Flute',57,'80 77|79 82|84 87|88 91|89 85|88 85|87 84|82 -',.62)
    phrase('Oboe',17,'72 68|70 67|65 68|63 -',.80)
    phrase('Oboe',33,'- 73|72 68|70 65|68 -|65 68|70 67|68 74|75 -',.89)
    phrase('Oboe',53,'73 77|75 72|70 73|70 -',.69)
    phrase('Trumpet',57,'- 72|70 67|68 75|76 79|77 73|76 73|72 -',.62)
    phrase('Piccolo',59,'- 87|88 91|92 89|88 -',.42)
    for i,p in [(21,89),(33,92),(41,84),(51,92),(59,87),(61,92),(74,84)]:
        play('Glockenspiel',i,p,.44,length=3)

    for index,name in enumerate(parts,1):
        port,channel = divmod(index,15)
        channel += channel>=9
        track = mid.add_track(name)
        track.append(mido.MetaMessage('midi_port',port=port))
        track.append(mido.Message('program_change',channel=channel,program=DESKS[name][0]))
        events = []
        prev = -1
        for a,b,p,v in sorted(parts[name]):
            if a<prev and name!='Harp':
                raise ValueError(f'{name} overlap in measure {a//1440+1}')
            prev = b
            events += [(a,1,p,v),(b,0,p,0)]
        last = 0
        for tick,on,p,v in sorted(events):
            track.append(mido.Message('note_on' if on else 'note_off',channel=channel,
                                      note=p,velocity=v,time=tick-last))
            last = tick
    return mid
