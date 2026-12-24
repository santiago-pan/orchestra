"""The halls the orchestra can play in: their size, their echo and where the listener sits.

Positions are those of hall.py: metres, with the conductor at (0, 0), the audience at negative y and the stage at height 0.
"""
from dataclasses import dataclass, field

@dataclass(frozen=True)
class House:
    title: str
    # Where it is, for the list of songs
    city: str
    walls: dict
    # Beyond this distance the hall is louder than the player.
    reach: float
    listener: tuple = (0,-5.5,3.6)
    # Seconds until the echo has died away by 60 dB, in octaves from 125 Hz to 4 kHz. None leaves the recorded hall as it is.
    decay: tuple = None
    # How far back a player can sit. None is no limit.
    depth: float = None
    # Seats that are somewhere else than in the usual hall: where the ears are. They face the same way.
    seats: dict = field(default_factory=dict)
    # What the conductor asks of a section here, in dB beside the usual hall
    balance: dict = field(default_factory=dict)
    credit: str = ''

# A shoebox hall like the famous old ones: 28 m wide, 17 m high, with the back wall behind the timpani.
# Move the listener back, or lower reach, for a more distant orchestra. The first take used (0,-8,4.2) and 13.5.
USUAL = 'hall'
HOUSES = {
    USUAL:House('Concert hall','',dict(left=-14,right=14,floor=0,ceiling=17,back=14.5,far=-29),17),
    # The Golden Hall of the Musikverein: 48.9 m long, 19.1 m wide and 17.75 m high, by the house's own figures.
    # Its stage plan has 9.18 m from the organ to the edge of the stage and 3.15 m of extension in front, 1.01 m above the stalls.
    # The players sit against the organ, 11.08 m behind the conductor. The wall is 2.35 m further back on either side of it.
    # reach gives a clarity (C80 at 500 and 1000 Hz) near -1 dB over the orchestra, as expected of this echo with an audience.
    'vienna':House('Musikverein, Vienna','Vienna',dict(left=-9.55,right=9.55,floor=0,ceiling=16.75,back=11.08,far=-35.5),17,
        decay=(2.25,2.18,2.04,1.96,1.80,1.62),depth=10.4,
        # The basses stand close to the wall, which makes them 3.7 dB stronger than in the usual hall. Leave them one of these.
        balance={'Double bass':-2.6},
        seats={'balcony':(0,-25.9,7.0)},
        credit="""Hall: modelled on the Golden Hall of the Musikverein in Vienna (Theophil Hansen, 1870), from published figures. It is not a recording made there,
and the Musikverein has no part in it. Size and stage: https://www.musikverein.at
Echo with an audience: Leo L. Beranek, Journal of the Acoustical Society of America 120, 1399 (2006), table I. https://doi.org/10.1121/1.2221392"""),
}
