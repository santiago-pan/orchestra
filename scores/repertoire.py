"""Well-known pieces from engraved scores. Run one with python -m scores.repertoire fate.

The scores are in scores/source, from OpenScore Orchestra (CC0) unless a piece says otherwise. See engraved.py for what each choice means.
"""
import argparse
from pathlib import Path

from scores.common import publish
from scores import carmen, danube, fifth, grieg, king, mahler, mozart, newworld, summer as vivaldi, swan, tell, wedding
from scores.engraved import Piece
from src.halls import HOUSES, USUAL
from src.score import ROOT

SCORE = 'Score: OpenScore Orchestra, edited by Mark Gotham and others, from {}. CC0 1.0\nhttps://github.com/MarkGotham/Hauptstimme\n'

def fate():
    return Piece('Symphony No. 5, first movement','Ludwig van Beethoven  /  Allegro con brio','Beethoven_Op.67_1.mxl',
        # Beethoven asks for 216. Most orchestras are a little steadier.
        {1:196,(5,1.9):196,6:206,59:204,63:201,94:208,124:209,125:204,196:203,228:206,(267,1.9):200,
         268:66,(268,9.9):60,269:206,303:204,346:208,374:211,(478,1.9):206,479:200,(482,1.9):200,483:208,491:211,502:204},
        beat=2,holds={2:1.0,5:1.5,21:1.1,24:1.4,128:1.3,249:1.1,252:1.6,268:.8,479:1.2,482:1.7},
        leads=[('Clarinet',1,5,-4),('Clarinet 2',1,5,-4),('Bassoon 1',303,306,3),('Oboe 1',268,268,3)],
        chapters=[(1,'The motif'),(59,'Horn call'),(63,'Second theme'),(1,'Repeat',2),(125,'Development'),(248,'Return'),
            (268,'Oboe alone'),(374,'Coda')],
        credits=f"""Ludwig van Beethoven (1770-1827), Symphony No. 5 in C minor, Op. 67
First movement, Allegro con brio, complete with its repeat.
{SCORE.format('the edition at IMSLP #575952')}""")

def allegretto():
    return Piece('Symphony No. 7, second movement','Ludwig van Beethoven  /  Allegretto','Beethoven_Op.92_2.mxl',
        # Beethoven asks for 76. Most orchestras are slower.
        {1:62,3:66,75:67,101:67,102:70,138:70,150:67,183:68,214:67,225:70,247:68,255:67,270:65,275:60,(277,1):52,(278,1.9):48},
        beat=1,range=.85,arco={'Violin 2':183},pluck=(255,274),
        leads=[('Clarinet 1',102,138,3),('Bassoon 1',102,138,2),('Flute 1',150,173,2),
            ('Violin 2',27,50,2.5),('Violoncello 1',27,50,-1),('Violoncello 2',27,74,-2),('Violoncello 1',51,74,-2),('Violin 1',51,74,1)],
        chapters=[(1,'Opening chord'),(3,'The march'),(27,'Second violins'),(51,'First violins'),(75,'Full orchestra'),(102,'In A major'),
            (150,'The march returns'),(183,'Fugue'),(225,'A major again'),(255,'Last bars')],
        credits=f"""Ludwig van Beethoven (1770-1827), Symphony No. 7 in A major, Op. 92
Second movement, Allegretto, complete.
{SCORE.format('the edition at IMSLP #06800')}Two corrections: the second violins take up the bow again at bar 183, and the strings are plucked in bars 255-274. The transcription leaves out both.""")

def brahms():
    return Piece('Symphony No. 3, third movement','Johannes Brahms  /  Poco allegretto','Brahms_Op.90_3.mxl',
        {1:40,2:42,12:41,13:42,(24,1):40,25:42,(40,1):39,42:42,(54,.9):38,55:43,78:41,93:41,97:39,(100,.9):35,101:40,102:42,(112,1):41,
         113:42,(140,1):39,142:42,150:43,157:41,162:38,164:36,165:34,(166,.9):34},
        beat=.5,holds={100:.9},dynamics={('Violin 1',13):'mp'},
        leads=[('Violoncello',1,12,5),('Violin 1',42,54,-2),('Flute 1',41,52,3),('Oboe 1',41,52,3),
            ('Horn 1',101,112,4),('Oboe 1',113,124,5),('Bassoon 1',125,128,4),('Clarinet 1',127,132,4),('Violin 1',141,151,5),('Violoncello',141,151,3)],
        chapters=[(1,'Cellos'),(13,'Violins'),(25,'Dialogue'),(41,'Horn and winds'),(55,'Middle section'),(101,'Horn alone'),(113,'Oboe'),
            (125,'Bassoon and clarinet'),(141,'Violins return'),(153,'Close')],
        credits=f"""Johannes Brahms (1833-1897), Symphony No. 3 in F major, Op. 90
Third movement, Poco allegretto, complete.
{SCORE.format('the edition at IMSLP #317593')}One correction: the first violins enter softly at bar 13, mezza voce, where the transcription has forte.""")

def brandenburg():
    seats = {f'{name} {i+1}':(desk,i) for name,desk in (('Violin','Violins'),('Viola','Violas'),('Violoncello','Cellos')) for i in range(3)}
    return Piece('Brandenburg Concerto No. 3, first movement','Johann Sebastian Bach  /  Allegro','Bach_BWV.1048_1.mxl',
        {1:94,134:94,136:90,137:74},beat=1,holds={137:.8},divided=True,seats=seats|{'Violone':('Double bass',0),'Harpsichord':('Harpsichord',0)},
        balance={'Violins':4.5,'Violas':1.5,'Cellos':-1,'Double bass':-1,'Harpsichord':-5},
        # The opening theme in the lower strings
        leads=[(f'Viola {i}',20,21,3) for i in (1,2,3)]+[(f'Violoncello {i}',33,36,3) for i in (1,2,3)],
        chapters=[(1,'Opening theme'),(20,'Violas'),(33,'Cellos'),(79,'Second violins'),(107,'Theme returns'),(127,'Last return')],
        credits=f"""Johann Sebastian Bach (1685-1750), Brandenburg Concerto No. 3 in G major, BWV 1048
First movement, complete. Three violins, three violas, three cellos, violone and harpsichord.
{SCORE.format('https://musescore.com/score/5090058')}The harpsichord plays the printed bass line. A player would improvise chords above it.""")

def summer():
    return Piece('Summer, third movement','Antonio Vivaldi  /  The Four Seasons  ·  Presto',vivaldi.score(),
        {1:150,40:149,41:147,49:145,(51,0):143,55:150,74:147,85:151,97:147,101:151,109:147,113:151,116:146,120:151,(128,0):150,(129,2):141,(130,0):132},
        beat=1,holds={5:.45},ensemble='strings',stress=.14,
        balance={'Solo violin':5,'Violins':3.5,'Violins II':2.5,'Violas':1,'Cellos':0,'Double bass':-1,'Harpsichord':-7},
        # The soloist plays along with the first violins between the solos, as one of them.
        leads=[('Violin solo',a,b,-3) for a,b in ((1,39),(55,73),(85,96),(101,108),(113,115),(120,130))]+[('Violin solo',109,112,1),('Violin solo',116,119,3)],
        chapters=[(1,'The storm breaks'),(10,'Falling scales'),(21,'Rushing upwards'),(40,'Violin alone'),(55,'Orchestra'),(74,'Second solo'),
            (85,'Unison'),(97,'Over one long note'),(101,'Scales return'),(109,'Leaping bow'),(120,'Last storm')],
        credits=vivaldi.CREDITS)

def morning():
    return Piece('Morning Mood','Edvard Grieg  /  Peer Gynt Suite No. 1  ·  Op. 46',grieg.score(),None,beat=1.5,clock=grieg.clock(),
        balance={'Horn':-6,'Clarinet':-4,'Violins':8.5},leads=grieg.LEADS,
        chapters=[(1,'Flute'),(5,'Oboe'),(9,'Flute returns'),(13,'Oboe returns'),(17,'Dialogue'),(21,'Sunrise'),(30,'Waves'),
            (50,'Horn alone'),(56,'Cellos and oboe'),(64,'Violins, softly'),(68,'Birds'),(77,'Horns'),(79,'Last flute'),(85,'Last chord')],
        credits=grieg.CREDITS)

def mountain():
    return Piece('In the Hall of the Mountain King','Edvard Grieg  /  Peer Gynt Suite No. 1  ·  Op. 46',king.score(),None,beat=1,clock=king.clock(),
        balance={'Horn':-5,'Timpani':-1.5,'Violins':9.5,'Violins II':6,'Bass drum':5,'Cymbals':5},range=.92,leads=king.LEADS,
        chapters=[(1,'Horns'),(2,'Cellos and basses'),(6,'Bassoons'),(26,'Violins, plucked'),(30,'Oboe and clarinet'),(34,'Getting faster'),
            (50,'Full orchestra'),(58,'Higher'),(66,'The chase'),(74,'Crashes'),(86,'Drum roll')],
        credits=king.CREDITS)

def lake():
    return Piece('Scene from Swan Lake','Pyotr Ilyich Tchaikovsky  /  Act II  ·  Op. 20',swan.score(),None,beat=1,clock=swan.clock(),
        balance={'Horn':-3,'Timpani':-1,'Violins':8.5,'Violins II':5,'Harp':-6.5},range=.92,leads=swan.LEADS,
        chapters=[(1,'Harp'),(2,'Oboe'),(19,'Horns'),(26,'Strings'),(34,'Climbing'),(48,'The descent'),(52,'Full orchestra'),(60,'Echoes'),(68,'Last shiver')],
        credits=swan.CREDITS)

def bullring():
    return Piece('Prelude to Carmen','Georges Bizet  /  Carmen  ·  Act I',carmen.score(),None,beat=1,clock=carmen.clock(),route=carmen.ROUTE,trill='written',
        balance={'Horn':-5,'Timpani':-1,'Violins':8.5,'Violins II':5,'Harp':-4,'Triangle':7,'Cymbals':4.5,'Bass drum':2},range=.92,leads=carmen.LEADS,
        chapters=[(1,'The bullring'),(1,'Repeat',2),(17,'Lightly'),(35,'The bullring again'),(51,'Toreador song'),(79,'Full orchestra'),
            (101,'Last return'),(121,'Fate'),(139,'Rising'),(147,'Last chord')],
        credits=carmen.CREDITS)

def gallop():
    return Piece('William Tell Overture, Finale','Gioachino Rossini  /  Guillaume Tell  ·  Overture',tell.score(),None,beat=1,clock=tell.clock(),route=tell.ROUTE,trill='written',
        balance={'Horn':-5,'Timpani':-3,'Violins':9.5,'Violins II':7,'Piccolo':6,'Flute':1.5,'Triangle':6,'Cymbals':2,'Bass drum':2},range=.92,leads=tell.LEADS,
        chapters=[(226,'The call'),(243,'The gallop'),(259,'Full orchestra'),(275,'Whispering violins'),(283,'The gallop again'),(299,'Charge'),
            (315,'Quick and quiet'),(343,'Charge again'),(383,'Last return'),(399,'Racing home'),(447,'The finish'),(473,'Last chords')],
        credits=tell.CREDITS)

def adagietto():
    return Piece('Adagietto from Symphony No. 5','Gustav Mahler  /  Sehr langsam  ·  Harp and strings',mahler.score(),None,beat=1,clock=mahler.clock(),
        balance={'Violins':8.5,'Violins II':5.5,'Harp':-.5},range=.8,leads=mahler.LEADS,
        chapters=[(1,'Harp'),(2,'First violins'),(10,'Cellos'),(19,'Violas'),(23,'Very slowly again'),(30,'The first height'),(34,'Second violins'),
            (39,'Flowing'),(47,'A new key'),(60,'Brighter'),(72,'Glissando'),(74,'The tune returns'),(86,'Slower still'),(95,'The last height'),(100,'Dying away')],
        credits=mahler.CREDITS)

def waltz():
    return Piece('The Blue Danube','Johann Strauss II  /  Waltz  ·  Op. 314',{1:danube.score(),2:danube.score()},None,beat={1:1.5,2:3},clock=danube.clock(),route=danube.ROUTE,trill='written',
        balance={'Horn':-6.5,'Timpani':-4,'Violins':9,'Violins II':4.5,'Harp':-8,'Snare drum':-4},range=.78,leads=danube.LEADS,
        chapters=[((1,1),'Daybreak'),((2,23),'Waltz time'),((2,45),'First waltz'),((2,45),'First waltz again',2),((2,99),'Second waltz'),
            ((2,134),'Third waltz'),((2,169),'Fourth waltz'),((2,211),'Fifth waltz'),
            ((2,275),'Coda'),((2,353),'The first tune returns'),((2,385),'Farewell'),((2,414),'Home')],
        credits=danube.CREDITS)

def forty():
    return Piece('Symphony No. 40, first movement','Wolfgang Amadeus Mozart  /  Molto allegro  ·  K. 550',mozart.score(),None,beat=2,clock=mozart.clock(),route=mozart.ROUTE,
        balance={'Horn':-5,'Clarinet':-5,'Violins':10,'Violins II':6.5},range=.85,leads=mozart.LEADS,
        chapters=[(1,'Violins, softly'),(28,'Full orchestra'),(44,'Second theme'),(72,'Clarinet and bassoon'),(88,'Scales'),(1,'Repeat',2),(101,'Far from home'),
            (115,'Storm'),(139,'Only two notes'),(164,'The tune returns'),(191,'Storm again'),(227,'Second theme, darker'),(260,'Clarinet and bassoon again'),
            (285,'Last whisper'),(293,'Last chords')],
        credits=mozart.CREDITS)

def new_world():
    return Piece('From the New World, last movement','Antonín Dvořák  /  Symphony No. 9  ·  Allegro con fuoco',newworld.score(),None,beat=1,clock=newworld.clock(),trill='written',
        balance={'Horn':-5,'Timpani':-1.5,'Violins':8.5,'Violins II':5,'Cymbals':2},range=.85,leads=newworld.LEADS,
        chapters=[(1,'Gathering speed'),(10,'The march'),(44,'Dance'),(64,'One cymbal stroke'),(66,'Clarinet'),(92,'Full orchestra'),(128,'Echoes'),(178,'Storm'),
            (227,'Violins'),(267,'Horn alone'),(275,'All the themes'),(309,'Almost nothing'),(327,'Last march'),(348,'Last chord')],
        credits=newworld.CREDITS)

def march():
    return Piece('Wedding March','Felix Mendelssohn  /  A Midsummer Night’s Dream  ·  Op. 61',wedding.score(),None,beat=2,clock=wedding.clock(),route=wedding.ROUTE,trill='written',
        balance={'Horn':-5,'Timpani':-1.5,'Violins':8.5,'Violins II':5,'Cymbals':2},range=.9,leads=wedding.LEADS,
        chapters=[(1,'Trumpets'),(6,'The march'),(18,'Second strain'),(35,'Dance'),(51,'The march again'),(59,'Softly'),(67,'Low and tender'),(77,'Rising'),
            (93,'Last return'),(109,'Racing strings'),(117,'Trumpets again'),(121,'Trills'),(137,'Last chords')],
        credits=wedding.CREDITS)

# id: (folder in previews, piece)
PIECES = {'fate':('Fate',fate),'allegretto':('Allegretto',allegretto),'brahms-3':('Brahms-3',brahms),'brandenburg-3':('Brandenburg-3',brandenburg),'summer':('Summer',summer),
    'morning-mood':('Morning-Whole',morning),'mountain-king':('Mountain-King',mountain),'swan-lake':('Swan-Lake',lake),'carmen':('Carmen',bullring),'william-tell':('William-Tell',gallop),
    'adagietto':('Adagietto',adagietto),'blue-danube':('Blue-Danube',waltz),'mozart-40':('Mozart-40',forty),'new-world':('New-World',new_world),'wedding-march':('Wedding-March',march),'beethoven-5':('Fifth',fifth.in_hall)}

# Pieces at home in one of the real halls of src/halls.py. The others play in the usual one.
HOMES = {'brahms-3':'vienna','fate':'vienna','allegretto':'vienna','summer':'vienna','blue-danube':'vienna','mozart-40':'vienna','morning-mood':'amsterdam','mountain-king':'amsterdam','adagietto':'amsterdam','beethoven-5':'amsterdam',
    'swan-lake':'berlin','brandenburg-3':'berlin','carmen':'berlin','william-tell':'berlin','new-world':'berlin','wedding-march':'berlin'}

# The first piece in the programme of a hall, where the orchestra tunes and the conductor walks on. library.json has the order.
OPENS = {'summer','morning-mood','carmen'}
# After these the hall claps.
CLOSES = {'beethoven-5'}

def make(piece, out, house=USUAL, opening=False, applause=False):
    parts,shapes = piece.score()
    publish(out,piece.title,piece.subtitle,piece.credits(),parts,piece.duration,piece.midi(parts,shapes),piece.chapters(),
            piece.balance,shapes,lossless=False,concert=True,beats=piece.beats(),divided=piece.divided,ensemble=piece.ensemble,house=house,opening=opening,applause=applause)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('piece',choices=PIECES)
    parser.add_argument('--house',choices=HOUSES,help='The hall to play in. Each piece has one of its own')
    parser.add_argument('--out',type=Path,help='An unused folder. Usually previews/, the piece and its hall')
    args = parser.parse_args()
    folder,build = PIECES[args.piece]
    house = args.house or HOMES.get(args.piece,USUAL)
    evening = dict(opening=args.piece in OPENS,applause=args.piece in CLOSES)
    out = args.out or ROOT/'previews'/(f'{folder}-{house.title()}'+('-Concert' if any(evening.values()) else ''))
    if out.exists():
        parser.error(f'{out} exists. Choose an unused --out folder to preserve previous renders.')
    make(build(),out,house,**evening)
