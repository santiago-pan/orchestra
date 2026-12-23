"""Small independent MIDI example. Run with python -m scores.prelude."""
from pathlib import Path
import mido
from src.score import DESKS

def example():
    mid = mido.MidiFile(ticks_per_beat=480)
    tempo = mid.add_track('Prelude')
    for bpm,ticks in [(70,0),(78,7680),(58,5760)]:
        tempo.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(bpm),time=ticks))
    def part(desk,channel,grid,velocity):
        tr = mid.add_track(desk)
        tr.append(mido.Message('program_change',channel=channel,program=DESKS[desk][0]))
        rest = 0
        for line in grid.split('|'):
            notes = line.split()
            duration = 1920//len(notes)
            for i,p in enumerate(notes):
                if p=='-':
                    rest += duration
                    continue
                tr.append(mido.Message('note_on',channel=channel,note=int(p),
                                       velocity=velocity-4*(i%2),time=rest))
                tr.append(mido.Message('note_off',channel=channel,note=int(p),time=duration-16))
                rest = 16
    part('Cello',0,'38|41|43|45|46|43|45|38',56)
    part('Viola',1,'- 57|60 57|58|57 61|62 65|62 58|57 61|62',51)
    part('Violin I',2,'-|- 69|70 69 67 65|64 61|65 69 72 74|70 67|69 67 64 61|62',63)
    part('Flute',3,'-|-|-|- 76|77 81|79 77 74 70|76 73|74 -',49)
    part('Horn',4,'-|-|55|52|- 53|55|52|50',51)
    part('Harp',5,'50 57 62 65|53 57 60 65|55 58 62 67|57 61 64 69|58 62 65 70|55 58 62 67|57 61 64 69|50 57 62 -',55)
    return mid

if __name__ == '__main__':
    dest = Path('previews/Prelude.mid')
    dest.parent.mkdir(exist_ok=True)
    with dest.open('xb') as f:
        example().save(file=f)
