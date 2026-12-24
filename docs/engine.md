# The engine

How the sound is made, how to bring your own music, and what each instrument can do. For the page and the 3D hall see [website.md](website.md).

## Bring a score

Double-click **Play MIDI.command** in Finder and choose a .mid or .midi file. Each run creates a dated folder in previews and opens the mixer. Alternatively, in Terminal from this directory run

```sh
.venv/bin/python render.py path/to/music.mid --out previews/MyPiece --player
```

Use a synchronous type 0 or 1 file in concert pitch. Track names below take priority over General MIDI programs. Untagged channels without a program play piano. Unrecognized programs and unassigned drum channels give a track number to reassign. Timpani and Glockenspiel use actual concert pitches. A drum channel without an instrument name is shared out by General MIDI note: bass drum 35 and 36, snare 38 and 40, cymbals 49 and 57, suspended cymbal 51 and 59, triangle 80 and 81.

| Family | Track names |
| --- | --- |
| Keyboard and harp | Piano, Harp |
| Solo strings | Violin I, Violin II, Viola, Cello |
| String sections | Violins, Violins II, Violas, Cellos, Double bass |
| Woodwinds | Flute, Piccolo, Oboe, Clarinet, Bassoon |
| Brass | Horn, Trumpet, Trombone, Tuba |
| Percussion | Timpani, Glockenspiel, Snare drum, Bass drum, Cymbals, Suspended cymbal, Triangle |
| Keyboards | Harpsichord |

To change the players, assign zero-based track indices. For example, to give the first and second musical tracks of the included [prelude](../scores/prelude.py) to bassoon and clarinet, write its MIDI file with `.venv/bin/python -m scores.prelude`, then run

```sh
.venv/bin/python render.py previews/Prelude.mid --part 1=Bassoon --part 2=Clarinet --out previews/ReedStudy --player
```

The program plays the written parts. It does not derive a symphonic arrangement from a solo MIDI file. The [Prelude score](../scores/prelude.py) shows how to write parts directly. Tracks assigned the same instrument share a fader. Standard MIDI players that ignore MIDI ports may combine programs in Orchestra.mid. Use this player or a multi-port sequencer for the complete score.

## Rendering and tests

Python 3.10, FFmpeg with AAC and libmp3lame, and curl are used here. On a fresh checkout, install the packages and download the pinned recordings.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python fetch.py
.venv/bin/python -m unittest discover -s tests -v
```

Tests that need the recordings, a render or another project are skipped when those are missing. The first render prepares the recordings in `cache`, up to about 1.4 GB, which can be deleted at any time.

The render command refuses to overwrite an existing folder. To rebuild a mixer page after editing [its interface](../src/player.html), run `.venv/bin/python player.py previews/MyPiece`. It holds trimmed MP3 copies of the instruments; `--lossless` embeds 24-bit FLAC, and `--compare path/to/previous` adds a second take of the same performance.

**Pianos.** Piano tracks read the [Salamander Grand Piano](https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html), which `fetch.py` does not download. By default it is expected in the sibling [piano](https://github.com/santiago-pan/piano) project. Point `--piano` at its `48khz24bit` folder to use it from elsewhere.

**Pieces from other projects.** [The Light You Left On](../scores/lantern.py) starts from a piano performance made for [Voyage](https://github.com/santiago-pan/voyage), which is not included here. The first version of [Morning Mood](../scores/morning.py), its opening minute, compares itself with a [Musopen recording](https://commons.wikimedia.org/wiki/File:Grieg_-_Peer_Gynt_Suite_No._1,_Op._46_-_I._Morning_Mood_\(Musopen_Symphony\).flac) that has to be saved as `samples/Reference/Morning.flac` first.

## Wind recordings and phrasing

[The wind index](../winds.json) maps 571 notes in 60 chromatic scale recordings by University of Iowa musicians. The entries contain start and end in hundredths of a second, then measured pitch in fractional MIDI semitones. The loader reads just that range and aligns the attack. The downloader checks the original files against SHA-256 digests. Source and player credits travel with the renders.

[Phrase rendering](../src/phrasing.py) groups close, successive notes. It selects a recorded dynamic for the phrase, saves the attack for the entrance and matches the waveforms at short joins. Repeated notes and separated phrases get new attacks. The library covers clarinet, flute, oboe, bassoon and horn at pp, mf and ff with some gaps. Other winds and missing ranges use the VSCO recordings. Solo strings use their own bow envelopes. These transitions are modeled from individual recordings, with no recorded note-to-note legato pairs.

## Winds, brass and timpani as a full orchestra

[The players](../src/players.py) add what a large score needs.

* **Several players at a desk.** Name tracks `Flute 1` and `Flute 2`, up to four. Each has their own timing, tuning, seat and recording, so a unison is two players. In a Python score, set `player` on a Note, counting from 0.
* **Short notes.** Name a track `Horn staccato` or `Flute 2 staccato`, or set `mark` to `staccato`. These are recordings of tongued notes in up to four strengths, with alternating takes. The piccolo has one strength. Winds and brass never switch to them unasked.
* **Louder brass.** Trumpet and trombone have separate loud recordings for held notes. The top of a loud held trombone is raised to match its short notes.
* **Timpani.** Three strengths of stroke, and rolls that grow and fade. Name a track `Timpani roll` or set `mark` to `tremolo`.
* **Swells.** `swell` on a Note is the velocity a held wind, brass or rolled note reaches at its end. MIDI files do not carry it.

The contrabassoon plays lowered bassoon recordings, and alto trombone notes above F4 are raised from below. Neither instrument was recorded.

[The score reader](../src/musicxml.py) reads engraved .mxl files with their slurs, dots, dynamics, tremolo and pizzicato. [engraved.py](../scores/engraved.py) decides how the players read those marks. It follows repeats and endings. A da capo or dal segno needs its route written by hand.

## Oboe, percussion and harpsichord

The long notes of the oboe come from recordings played with vibrato. They were made every three to five semitones, so `even` in [phrasing.py](../src/phrasing.py) moves each one towards the tone they share, with a little more edge near 2 kHz to match the oboe in the Musopen recording. [A short tour](../scores/tour.py) plays each percussion instrument alone and then together.

[The percussion and harpsichord](../src/kit.py) follow the names above. Add `roll` to a track name, or set `mark` to `tremolo`, for a roll on the snare drum, bass drum, suspended cymbal or triangle. A roll on the suspended cymbal always grows to a peak at the end of the note. Add `staccato` to stop the cymbals or triangle with the hand. The harpsichord sounds nearly the same however hard a note is played, as a real one does.

## The concert hall

[The hall](../src/hall.py) holds one seating plan, used for the sound, the dots and the live view. The movements are worked out from the notes, not filmed: bow strokes, fingerings and faces are believable, not those of real players. The decoration of the usual 3D hall is invented, with the measures of the modelled one.

**Other seats.** [places.py](../src/places.py) makes the same performance again for four more listeners, from every player's sound before the room. For each seat it works out the distance and direction of each player, the echoes from the walls, and how much of the hall is heard. In the front row the players in front cover the ones behind. Two choices are for enjoyment and not physics: only 40% of the difference in loudness between seats is kept, and a player very close to you stands out less than in life. A render made with `--hall` puts these in its `seats` folder, and `library.py` picks them up. The best seat is 5.5 m in front of the conductor and 3.6 m up.

* **Sections.** 14 first violins, 12 second violins, 10 violas, 8 cellos and 6 double basses. The recordings are of small string groups, so the violins are four independent groups, the other sections three, and the basses six single players. Each has its own timing, tuning, colour and recordings. Every wind and brass player has a chair. The dots of one string group light up together.
* **Hall.** The first reflections are calculated for each seat in a hall 28 m wide and 17 m high. The late reverberation lasts about two seconds. It uses the Apple Prince Hall response if it is installed and a generated one otherwise. Players at the back sound further away. To move the listener, change `listener` and `reach` in [halls.py](../src/halls.py).
* **Audience.** [evening.py](../src/evening.py) opens a concert: the hall murmurs, the oboe or the solo violin gives the A, everyone tunes, and the conductor walks on to applause. It can also end one with applause. `OPENS` and `CLOSES` in [repertoire.py](../scores/repertoire.py) name the pieces. The music is the same, sample for sample, as without it, and the opening is as loud before every piece. Murmur and applause were recorded in the Concertgebouw, and are heard before and after the music only. It has its own stem and fader. **Its licence is CC BY-SA 3.0**: anything shared with it needs the credit and the same licence. `Orchestra.wav`, `Orchestra.m4a` and the other stems do not contain it. `Concert.wav`, `Concert.m4a` and `Listen.html` do.

**Real halls.** [halls.py](../src/halls.py) describes each hall: its walls, how long its echo lasts in every octave, how deep the stage is, and any seat that is somewhere else. [repertoire.py](../scores/repertoire.py) gives a piece its home there, and `--house` tries it in another. The first is the Golden Hall of the Musikverein in Vienna, where Brahms's Third Symphony was first played in 1883:

| | The real hall | The model |
|---|---|---|
| Length, width, height | [48.9 × 19.1 × 17.75 m](https://musikverein.at/en/vermietung/grosser-saal/) | the same |
| Echo at 125, 250, 500, 1000, 2000 and 4000 Hz, with an audience | [2.25, 2.18, 2.04, 1.96, 1.80, 1.62 s](https://doi.org/10.1121/1.2221392) | within 5%, which [a test](../tests/test_halls.py) checks |
| Clarity (C80 at 500 and 1000 Hz) | [−3.1 and −0.6 dB when empty](https://angelofarina.it/Public/papers/243-Acoustics-08.pdf), clearer when full | −1.2 and −0.6 dB over the orchestra, from the best seat |

The late reverberation is the recorded one described below, reshaped octave by octave until it lasts as long as the real one. It is modelled on the hall and not recorded in it: balconies, statues and seats do not send back echoes of their own. The double basses stand close to the wall, which makes them stronger, so they are asked to play a little softer here. So are the timpani, which stand right in front of the organ. The bass drum and the snare drum stand beside the horns at the left, because the organ leaves no room for them in the middle. There is no place for cymbals yet. The [3D hall](../src/live/vienna.js) follows [the stage plan of the house](https://musikverein.at/wp-content/uploads/2025/09/Buehnenplan_Stage-Plan_Grosser-Saal.pdf) and photographs, with the steps, the boxes and the caryatids where they are. The sculptures and paintings are free impressions of the originals. The Musikverein has no part in this.

The second is the Main Hall of the Concertgebouw in Amsterdam:

| | The real hall | The model |
|---|---|---|
| Length, width, height | [44](https://en.wikipedia.org/wiki/Concertgebouw,_Amsterdam) × [27.75](https://www.concertgebouw.nl/en/hall-rental/halls) × 17 m | the same |
| Echo at 125, 250, 500, 1000, 2000 and 4000 Hz, with an audience | [2.20, 2.15, 2.05, 1.95, 1.80, 1.55 s](https://doi.org/10.1121/1.2221392) | within 5%, which the same test checks |

Three things are estimates, because no published figure was found: the stage is 1.5 m high, judged from photographs, and its 10.8 m from the edge to the organ and the 4.9 m behind the front of the organ are measured on [the architect's floor plan](https://commons.wikimedia.org/wiki/File:A.L._van_Gendt_Concertgebouw_1.jpg). That stage is wide and shallow, so `SEATINGS` in [hall.py](../src/hall.py) brings the rows closer together and spreads the horns, trombones, basses and percussion around the strings. Basses and timpani play a little softer here, as in Vienna. The [3D hall](../src/live/amsterdam.js) follows photographs. The names of the composers on the walls are the ones [Wikipedia lists](https://en.wikipedia.org/wiki/Concertgebouw,_Amsterdam), but which name is where is partly a guess. The Concertgebouw has no part in this.

The third is the Philharmonie in Berlin, where the audience sits all around the orchestra:

| | The real hall | The model |
|---|---|---|
| Length and height | about 61 m, measured on [the architect's section](http://aparcsoc.blogspot.com/2015/01/berlin-philharmonie-architectural.html), and [22 m above the stage](https://www.berliner-philharmoniker.de/en/about-us/philharmonie/acoustic/) | 62 m, and 21 m |
| Stage | [18 × 16 m](https://www.ticketpiloten.de/orte/berlin/philharmonie/) | 17 to 21 m wide and 19 m deep, with the seats on its last steps |
| Clouds over the stage | [ten, 12 m up](https://www.berliner-philharmoniker.de/en/about-us/philharmonie/acoustic/) | ten, 12 to 13 m up |
| Echo at 125, 250, 500, 1000, 2000 and 4000 Hz, with an audience | [2.10, 1.85, 1.85, 1.95, 1.80, 1.60 s](https://doi.org/10.1121/1.2221392) | within 5%, which the same test checks |

A hall like this has no four walls. The first echoes are worked out for a box of the surfaces that send them: the clouds, the fronts of the terraces beside and behind the orchestra, and the far wall. The width of that box, 27 m, is an estimate, and so are the heights of the terraces, which come from the section and from photographs. How strong the late echo is follows from the 21,000 m³ of air that acousticians give for the hall. The house itself says 26,000. The [3D hall](../src/live/berlin.js) has every block of [the seating plan](https://www.berliner-philharmoniker.de/en/concerts/ticket-info/price-list-floor-plan/), a little simplified, with 2,260 of its seats, which are about 2,400. Two of the basses stand on the first step around the orchestra, and the lowest instruments play a little softer, as in the other halls. The Berliner Philharmoniker have no part in this.

To add a hall, describe it in halls.py, put its measures and its stage in [plans.js](../src/plans.js), draw it in [src/live](../src/live), and name it in [view.js](../src/live/view.js). The 3D hall and the stage seen from above both use plans.js, so they always agree. A test compares the walls you hear with the walls you see. In Berlin, where no box can be seen, it compares the box in plans.js.

**Any piece can use it.** Add `--hall` to a score, such as `.venv/bin/python -m scores.ground --hall --out previews/GroundHallNew`, or to a MIDI file:

```sh
.venv/bin/python render.py path/to/music.mid --hall --out previews/MyPieceInTheHall --player
```

`--compare path/to/earlier` adds the A and B switch for an earlier render of the same score. Without `--hall` everything renders in the small room as before, including files opened with Play MIDI.command.

* Only the instruments in the piece are seated. Without string sections, a small group gathers at the front with no conductor.
* Overlapping notes in one wind or brass part are shared among up to four players.
* `TRIM` keeps each instrument close to its level in the small room, wherever it sits.
* The piano in The Light You Left On was only saved with a hall of its own, so it gets less of this one.
* Only the first piece in each hall has tuning up and an audience, and only the finale of Beethoven's Fifth has applause at the end.

## String sections

[The section player](../src/sections.py) handles Violins, Violins II, Violas, Cellos and Double bass. Every note has a quiet and a loud recording. One curve moves between them, so a section brightens as it grows. The curve follows the note velocities and joins them within a phrase. MIDI expression (CC11) shapes it further, including inside held notes.

Close notes are slurred, with a fresh bow about every three seconds, on repeated notes and on sudden accents. A score written in Python can set the bowing itself through the `mark` of a Note: accent, change, slur, slide or gliss. A slide is a small one, on the way into a note. A gliss glides all the way from the note before, and in an engraved score the mark `gliss` on a note lets it fall or rise to the next one. Overlapping notes are divided among the players. Violins II read neighbouring recordings, so a unison sounds like two groups. Slurs are modeled. The library has no recorded transitions. The double bass is one player.

**Pizzicato, short bows and tremolo.** Every plucked or short note has two strengths and two takes of each. The player alternates them with the neighbouring note's takes, so no recording sounds twice running. Tremolo is held like a long bow and follows the same dynamics and expression. Joined chords flow into each other. There are three ways to ask for them:

* Name the track, such as `Cellos pizz.`, `Violins spiccato` or `Violas tremolo`. `staccato` also selects short bows.
* Send MIDI program 46 for Pizzicato Strings or 45 for Tremolo Strings (45 and 44 when counted from zero). It can change back to bowing within a track.
* In a Python score, set the `mark` of a Note to `pizzicato`, `spiccato` or `tremolo`.

The solo strings (Violin I, Violin II, Viola and Cello) take the same names, programs and marks, as in `Cello pizz.` or `Violin I tremolo`. Their long bows are as before. A soloist uses one recording at a time, so a held tremolo changes in loudness but not in color.

| Solo desk | Pizzicato | Short bow | Tremolo |
| --- | --- | --- | --- |
| Violins | recorded | recorded | recorded |
| Viola | recorded, one strength | built from the start of long bows | built from those strokes |
| Cello | recorded, one strength | recorded, four strengths | built from short bows |

[The stroke builder](../src/strokes.py) follows the speed, unevenness and dip between strokes measured in the recorded solo violin tremolo. The solo cello's plucked and short notes come from a different cello and player than its long bows.

Unmarked notes of up to about a fifth of a second play with a short bow when they are repeated or separated. Quick notes inside a slur stay slurred. A soloist needs at least two such notes in a row.

[The stage](../src/stage.py) uses the locally installed Apple Concert Hall B response if available and a generated stereo room otherwise. The fallback can sound different. The local impulse is never bundled.

## Sound and scope

[The sampler](../src/audio.py) aligns recorded attacks, shifts nearby pitches, shapes phrases by velocity, crossfades sustained bows and winds, and places the players in a shared stereo hall. Renders use a repeatable small timing and tuning variation. The piano sampler selects velocity layers and follows CC64 sustain. The Voyage demo uses its original, more detailed Grand Piano engine take. The two violinists use the same solo library with distinct parts, seating and phrasing. Section recordings represent groups of players. This first library emphasizes sustained tones, with struck or plucked harp, piano and percussion. MIDI pitch bends, expression outside the string sections, keyswitches and live conducting are outside the current player.

Keep [credits](../CREDITS.md) with exports. Libraries and rendered files are intentionally excluded from Git. Back up the renders you want to keep.
