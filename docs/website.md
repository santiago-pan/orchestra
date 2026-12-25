# The page

`Orchestra.html` holds every song in [library.json](../library.json). It opens from a web server or straight from the disk, with the `library` folder beside it. For the sound itself see [engine.md](engine.md).

## Add a song

1. Render it in the hall: `.venv/bin/python render.py song.mid --player --hall --out previews/Song-Hall`. A score in [scores](../scores) works the same way, and takes `--house vienna`, `amsterdam` or `berlin` in place of `--hall`. A piece at home in a real hall is named in `HOMES` in [repertoire.py](../scores/repertoire.py), and the page then shows that hall, its stage and its city.
2. Add an entry to [library.json](../library.json) with an id, title, composer, a short line about it, and the folder. `note` is what **About this piece** shows: where it comes from, an empty line, and what to listen for. Check its facts against sources. `audio` names another recording in it, such as one with an audience.
3. Run `.venv/bin/python library.py`, or `.venv/bin/python library.py the-id` for that song alone.

From an engraved score (MusicXML, .mxl) step 1 is shorter. Put the file in [scores/source](../scores/source) and add a piece to [scores/repertoire.py](../scores/repertoire.py): the file, the tempo at a few bars, the conductor's beat, chapters and credits. Then `.venv/bin/python -m scores.repertoire the-id` renders it. Repeats, first and second endings, fermatas, dynamics, bowing, trills and transposing instruments are read from the score. A piece can also say who leads and where, how long each fermata lasts, and correct a mistake in the transcription. [scores/engraved.py](../scores/engraved.py) explains every choice.

Mutopia publishes LilyPond files instead. [src/lilypond.py](../src/lilypond.py) reads their plain notation into the same form and checks every bar line, and [scores/summer.py](../scores/summer.py) shows what a piece may add: a double bass, a harpsichord and dynamics that the edition leaves out. A `Solo violin` stands beside the conductor, and `ensemble='strings'` seats a small string orchestra instead of the full sections.

Other LilyPond files need more care: [scores/winter.py](../scores/winter.py) reads parts with English note names, joins five numbers of *King Arthur* with a breath between them, and hands the singers' lines to instruments.

When there is only a printed score, write it out in the shorthand of [src/shorthand.py](../src/shorthand.py), which refuses a bar that does not add up, a tie that leads nowhere or a slur left open. [Morning Mood](../scores/source/Grieg_Op.46_1.txt) was made this way, and [scores/grieg.py](../scores/grieg.py) times it from a recording. So was [In the Hall of the Mountain King](../scores/source/Grieg_Op.46_4.txt), in 4/4 and with the whole percussion, timed in [scores/king.py](../scores/king.py). The [Prelude to *Carmen*](../scores/source/Bizet_Carmen_Prelude.txt) repeats its first bars, changes its time signature on the way, and copies the passages that the print has twice. [scores/carmen.py](../scores/carmen.py) follows a recording for the fast part and the printed tempo for the slow one. The [finale of *William Tell*](../scores/source/Rossini_William_Tell_Finale.txt) began as a typeset score. Every note head was compared with the score printed in 1899, which put right some notes and gave back 24 missing bars. [scores/tell.py](../scores/tell.py) times it. The [Adagietto](../scores/source/Mahler_Symphony_5_4.txt) of Mahler came the same way: the note heads, ties, slurs and hairpins were read from a typeset PDF, every bar had to add up, and the result was compared with the print of 1904. [scores/mahler.py](../scores/mahler.py) times it from a recording of 1926, half a bar at a time, and lets its harp ring. The first movement of [Mozart's Symphony No. 40](../scores/source/Mozart_K550_1.txt) was read from a typeset PDF as well and compared with the print of 1880, head by head, sign by sign and rest by rest. That gave back a line of the bassoon and four bars of the violas. [scores/mozart.py](../scores/mozart.py) times it from a recording that takes the repeat. The last movement of Dvořák's symphony [*From the New World*](../scores/source/Dvorak_Op95_4.txt) came the same way, from a typeset PDF compared with the first edition of 1894. [scores/newworld.py](../scores/newworld.py) times its 348 bars from a recording. Mendelssohn's [*Wedding March*](../scores/source/Mendelssohn_Op61_Wedding_March.txt) was written out by eye from the print, and its 6,700 note heads were compared with the scan. [scores/wedding.py](../scores/wedding.py) plays every repeat, as the recording that times it does. [*The Blue Danube*](../scores/source/Strauss_Blue_Danube.txt) is the longest, with 424 bars for 27 players or groups, read from the printed score by eye and then compared with the note heads in the scan. [scores/danube.py](../scores/danube.py) chooses among its many repeats, times it from two recordings, and gives the accompaniment its early second beat.

An engraved file can have slips of its own. The scene from *Swan Lake* was compared with the score printed in 1900, and [scores/swan.py](../scores/swan.py) lists every note it puts right, so that the file itself stays as it was published. It also lets the strings of the harp ring on.

## The map and the programme of each hall

The list of songs goes hall by hall, in the order of [halls.py](../src/halls.py), with the usual hall last. At present every song has a real hall, and the usual one is used for new scores that name none. Within a hall it follows library.json, which has each programme in the order of a concert: something to open with, smaller or quieter pieces in the middle, and a strong end. The first piece opens the evening: name it in `OPENS` in [repertoire.py](../scores/repertoire.py), render it again, and give it `"audio": "Concert.m4a"`. A test checks that the two files agree. A song belongs to the hall of its folder, and appears on the map in the programme of that hall. Nothing else needs to be said.

What the map says about a hall is in halls.py too: `at` is its place in degrees north and east, `built`, `holds`, `size` and `story` fill its card, and the echo is the one its sound is made with. Its picture is `src/pictures/<hall>.jpg`, 720 pixels wide and taken from our own balcony. A hall without `at` has a button of its own beside the map, as long as a song is played there. The map frames all its halls by itself, and grows from Europe to the world when one is added far away. Names move to the other side of their light when two would touch, and a name without any room waits until its hall is chosen.

[map.js](../src/map.js) draws it. The land is a grid of dots in `src/land.js`, 15 kB for the whole world, made once by [land.py](../src/land.py) from [Natural Earth](https://www.naturalearthdata.com), which is in the public domain. No map service is asked for anything, so nobody learns what you look at.

## Links to a song

Every song has an address made from its id. Online it is `/brahms-3`; from the disk it is `Orchestra.html#brahms-3`. Both forms work in both places. The address follows the song that is chosen, and an unknown one opens the page as usual. [web.py](../web.py) also writes the page once for each song in `dist/pages`, so that a shared link shows its title, and [deploy.sh](../deploy.sh) puts them online without `.html`. An id in [library.json](../library.json) is therefore a public address: do not change it later.

## How it is made

[library.py](../library.py) builds the page from [src/library.html](../src/library.html). The people are drawn in code too, with nothing downloaded: [faces.js](../src/live/faces.js) sculpts ten faces and ten hairstyles in the manner of an animated film, with large eyes and soft features, [people.js](../src/live/people.js) cuts the clothes, and each player gets a mix of these that stays the same every time. Those near you are drawn in full detail and the others more simply. The live view is in [src/live](../src/live) and needs nothing extra from a new song: players, bows, breaths and beats all follow from its seats and notes. An instrument that is new to the library needs a shape in [instruments.js](../src/live/instruments.js). The stage in [src/stage.js](../src/stage.js) is shared with the mixer pages.

## Publishing

The page is at **https://orchestra.pancarneiro.com**. After a change, build it with `library.py` as usual, then publish it with the AWS CLI signed in:

```sh
./deploy.sh
```

[web.py](../web.py) makes the online version in `dist`: the same page without the mixer pages, which are about 1 GB. Songs play while they load, so it moves the index of each recording to the front of the file; the sound stays exactly the same. It also adds the icon, the link preview, and for search engines the title and list of songs as plain text and links, a few facts in the words of [schema.org](https://schema.org), a `robots.txt` and a `sitemap.xml` with the page and every song, so a new song is listed by itself. Google Search Console knows the site by a TXT record on `orchestra` in Route 53, which must stay. The credits of a recording with the Concertgebouw audience begin with its licence, which must stay with it (CC BY-SA 3.0, or 4.0 for *Summer*). [deploy.sh](../deploy.sh) uploads what changed, the page last, and clears the CloudFront cache.

The site is set up like Voyage: a private S3 bucket in Frankfurt that only its CloudFront distribution can read, the wildcard certificate in us-east-1, and Route 53 aliases for IPv4 and IPv6. The ignored `.deploy.env` holds `BUCKET`, `REGION` and `DIST_ID`.

A phone or tablet keeps its screen on while music plays, and may sleep again once it stops. Safari plays only what a tap has started, so the first tap frees all the players of the page at once. On iPhone and iPad a page cannot set the volume, so a change of seat there is a direct switch instead of a crossfade.

