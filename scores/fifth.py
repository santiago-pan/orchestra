"""Beethoven, Symphony No. 5: from the return of the scherzo into the finale. Run with python -m scores.fifth.

The notes, dynamics and articulation come from the engraved score in scores/source (OpenScore Orchestra,
CC0). engraved.py decides how the players read them. This file has the route, the tempo and the credits.
"""
import argparse
from copy import copy
from pathlib import Path

from scores.common import publish
from scores.engraved import BALANCE, Piece
from src.hall import TRIM
from src.score import ROOT

# Movement, first bar, beats skipped in it, last bar. The finale jumps from the end of its first
# section, on the dominant, to the closing bars in C.
ROUTE = [(3,238,2,376),(4,1,0,85),(4,426,0,446)]

# Quarter notes a minute. The scherzo is one beat to a bar near Beethoven's 96, the finale near his 84 to the half note.
def tempo(piece):
    q = lambda bar,at=0,m=3: float(piece.place(bar,at,m))
    finale,close = q(1,m=4),q(426,m=4)
    return [(0,276),(q(245),276),(q(246,2),205),(q(247),112),(q(247,1.99),112),(q(247,2),270),(q(255),276),(q(256,2),205),
        (q(257),112),(q(257,1.99),112),(q(257,2),270),(q(326),276),(q(369),282),(finale-.01,270),(finale,158),(q(22,m=4),164),
        (q(26,m=4),162),(q(44,m=4),166),(q(64,m=4),164),(q(80,m=4),168),(close-.01,184),(close,392),(q(434,m=4),400),(q(444,m=4),380),
        (q(446,m=4)-.01,350),(q(446,m=4),72),(piece.end,72)]

PIECE = Piece('Symphony No. 5 in C minor','Ludwig van Beethoven  /  Scherzo into finale',
    {3:'Beethoven_Op.67_3.mxl',4:'Beethoven_Op.67_4.mxl'},tempo,beat={3:3,4:2},route=ROUTE,
    # The tempo above already has the fermatas.
    holds={},
    # The transcription leaves out arco for the second violins, who go on with held notes and tremolo.
    arco={(3,'Violin 2'):327},
    # The scherzo ends in a crescendo, into the finale.
    after={3:96},
    chapters=[((3,238),'Scherzo returns'),((3,327),'Over the drum'),((4,1),'Finale'),((4,26),'Horns'),((4,44),'Second theme'),
        ((4,64),'Clarinets'),((4,426),'Last bars')],
    credits="""Ludwig van Beethoven (1770-1827), Symphony No. 5 in C minor, Op. 67
Third movement from the end of bar 238 to its close, straight into the finale: bars 1-85, then its closing bars 426-446.
Bar numbers are those of this edition, which counts the upbeat.
Score: OpenScore Orchestra, edited by Mark Gotham and others, from the edition at IMSLP #575952. CC0 1.0
https://github.com/MarkGotham/Hauptstimme
The jump from bar 85 to bar 426 is not Beethoven's. One correction: arco restored for the second violins from bar 327. The contrabassoon plays lowered bassoon recordings.""")

TITLE, BARS, END = PIECE.title, PIECE.bars, PIECE.end
seconds, score, midi, beats, chapters, credits = PIECE.seconds, PIECE.score, PIECE.midi, PIECE.beats, PIECE.chapters, PIECE.credits

def place(movement, bar, at=0):
    """Position on the route in quarter notes."""
    return PIECE.place(bar,at,movement)

# Trims in dB for the full orchestra in a hall, beside the smaller version that BALANCE was made for
MORE = {'Violins':2,'Violins II':2.5,'Violas':2.5,'Cellos':4.5,'Double bass':5,'Horn':-1,'Trombone':-1.5,'Piccolo':-1.5}

def in_hall():
    piece = copy(PIECE)
    piece.balance = {desk:db-6+MORE.get(desk,0)-TRIM.get(desk,0) for desk,db in BALANCE.items()}
    return piece

FINALE, CLOSE = float(place(4,1)), float(place(4,426))

def make(out):
    parts,shapes = score()
    publish(out,TITLE,PIECE.subtitle,credits(),parts,PIECE.duration,midi(parts,shapes),
            chapters(),BALANCE,shapes,lossless=False)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--out',type=Path,default=ROOT/'previews/Fifth')
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Choose an unused --out folder to preserve previous renders.')
    make(args.out)
