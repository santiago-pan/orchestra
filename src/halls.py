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
    # Where the players sit, by the names of SEATINGS in hall.py. None is the usual seating.
    seating: str = None
    # Seats that are somewhere else than in the usual hall: where the ears are. They face the same way.
    seats: dict = field(default_factory=dict)
    # What the conductor asks of a section here, in dB beside the usual hall
    balance: dict = field(default_factory=dict)
    credit: str = ''
    # For the map: north and east in degrees, who built it and when, how many it seats, its real size, and a line or two about it
    at: tuple = None
    built: str = ''
    holds: str = ''
    size: str = ''
    story: str = ''

# A shoebox hall like the famous old ones: 28 m wide, 17 m high, with the back wall behind the timpani.
# Move the listener back, or lower reach, for a more distant orchestra. The first take used (0,-8,4.2) and 13.5.
USUAL = 'hall'
HOUSES = {
    USUAL:House('Concert hall','',dict(left=-14,right=14,floor=0,ceiling=17,back=14.5,far=-29),17,size='43.5 × 28 × 18 m',
        story='The hall of this orchestra. It is like the famous old ones, and stands nowhere but here.'),
    # The Golden Hall of the Musikverein: 48.9 m long, 19.1 m wide and 17.75 m high, by the house's own figures.
    # Its stage plan has 9.18 m from the organ to the edge of the stage and 3.15 m of extension in front, 1.01 m above the stalls.
    # The players sit against the organ, 11.08 m behind the conductor. The wall is 2.35 m further back on either side of it.
    # reach gives a clarity (C80 at 500 and 1000 Hz) near -1 dB over the orchestra, as expected of this echo with an audience.
    'vienna':House('Musikverein, Vienna','Vienna',dict(left=-9.55,right=9.55,floor=0,ceiling=16.75,back=11.08,far=-35.5),17,
        decay=(2.25,2.18,2.04,1.96,1.80,1.62),depth=10.4,seating='organ',
        # The basses stand close to the wall, which makes them 3.7 dB stronger than in the usual hall. Leave them one of these.
        # The timpani have the organ right behind them. The bass drum is 3.4 dB stronger, the tuba 2.5 and the triangle 2.
        balance={'Double bass':-2.6,'Timpani':-1.6,'Tuba':-1.6,'Bass drum':-2.6,'Triangle':-2},
        at=(48.2006,16.3722),built='Theophil Hansen, 1870',holds='1,744 seats, and room for 300 to stand',size='48.9 × 19.1 × 17.75 m',
        story='The Golden Hall, home of the New Year’s Concert, where The Blue Danube is a yearly encore. The Beethoven and Brahms played here were first heard in Vienna, the city where Vivaldi died in 1741.',
        seats={'balcony':(0,-25.9,7.0)},
        credit="""Hall: modelled on the Golden Hall of the Musikverein in Vienna (Theophil Hansen, 1870), from published figures. It is not a recording made there,
and the Musikverein has no part in it. Size and stage: https://www.musikverein.at
Echo with an audience: Leo L. Beranek, Journal of the Acoustical Society of America 120, 1399 (2006), table I. https://doi.org/10.1121/1.2221392"""),
    # The Main Hall of the Concertgebouw: 44 m long, 27.75 m wide and 17 m high. The architect's floor plan, measured, has about 10.8 m
    # from the edge of the stage to the organ, and the organ standing 4.9 m in front of the back wall. The stage is 1.5 m above the stalls.
    # It holds a quarter more air than the Musikverein for the same echo, so reach is further by the square root of that.
    'amsterdam':House('Concertgebouw, Amsterdam','Amsterdam',dict(left=-13.87,right=13.87,floor=0,ceiling=15.5,back=14.5,far=-29.5),19,
        decay=(2.20,2.15,2.05,1.95,1.80,1.55),depth=9,seating='fan',
        # As in Vienna, the lowest notes are stronger than in the usual hall: 4 dB for the basses, 3.5 dB for the bass drum
        # beside the wall and 2.7 dB for the timpani.
        balance={'Double bass':-2.6,'Timpani':-1.6,'Tuba':-.9,'Bass drum':-2.4},
        at=(52.3563,4.8790),built='Adolf Leonard van Gendt, 1888',holds='nearly 2,000 seats, some of them behind the orchestra',size='44 × 27.75 × 17 m',
        story='Gustav Mahler conducted his Fifth Symphony with the orchestra of this house in 1906. Edvard Grieg heard it in 1897, and invited it to Norway. Henry Purcell served a king who came from Holland, William III.',
        seats={'inside':(0,5.45,1.35),'balcony':(0,-26.9,4.6)},
        credit="""Hall: modelled on the Main Hall of the Concertgebouw in Amsterdam (Adolf Leonard van Gendt, 1888), from published figures. The orchestra was not recorded there,
and the Concertgebouw has no part in it. Size: https://www.concertgebouw.nl/en/hall-rental/halls
Echo with an audience: Leo L. Beranek, Journal of the Acoustical Society of America 120, 1399 (2006), table I. https://doi.org/10.1121/1.2221392"""),
    # The Philharmonie: the audience sits all around the orchestra, on terraces like vineyards, so no box fits it. These walls are the surfaces
    # that send the first echoes to the listener: the clouds that hang 12 m above the stage, the terraces beside it and behind it, and the far wall.
    # The hall itself is far larger. For 21,000 m3 of air and this echo, reach is the Musikverein's by the square root, as in Amsterdam.
    # The stage is 18 x 16 m. The architect's plan and section, measured, have 31 m from its edge to either end of the hall.
    'berlin':House('Philharmonie, Berlin','Berlin',dict(left=-13.5,right=13.5,floor=0,ceiling=12,back=17.4,far=-32.6),20.6,
        decay=(2.10,1.85,1.85,1.95,1.80,1.60),depth=12.4,seating='terraces',
        # Again the lowest notes are stronger than in the usual hall, by up to 4 dB, and so is the triangle, by 2 dB.
        balance={'Double bass':-2.6,'Timpani':-1.6,'Tuba':-1,'Bass drum':-2.8,'Triangle':-2},
        at=(52.5100,13.3700),built='Hans Scharoun, 1963',holds='about 2,400 seats, all around the orchestra',size='61 m long, and 21 m high above the stage',
        story='The orchestra sits in the middle. Tchaikovsky conducted the Berlin Philharmonic in 1888, and Bach’s own score of the Brandenburg Concertos is kept in this city. Bismarck said he had seen Carmen 27 times.',
        seats={'balcony':(0,-23.1,6.7)},
        credit="""Hall: modelled on the Philharmonie in Berlin (Hans Scharoun, 1963), from published figures and drawings. The orchestra was not recorded there,
and the Berliner Philharmoniker have no part in it. Height and clouds: https://www.berliner-philharmoniker.de/en/about-us/philharmonie/acoustic/
Echo with an audience: Leo L. Beranek, Journal of the Acoustical Society of America 120, 1399 (2006), table I. https://doi.org/10.1121/1.2221392"""),
}
