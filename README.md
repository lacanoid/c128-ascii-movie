# ASCII movie player for the Commodore 128

Plays long ASCII movies on the C128's 80-column VDC screen, streamed from a 1581 disk, with SID music and sound effects.
It comes with a 47-minute original film.

[![Start screen](screenshots/start.png)](https://www.youtube.com/watch?v=aJzKeSJJ4iY)

**[Watch the film on YouTube](https://www.youtube.com/watch?v=aJzKeSJJ4iY)** (47 minutes, with chapters)

**[Download the disks from Releases](../../releases)**, put `bracket.d81` in a 1581 (drive 8) and reset the C128 in 80-column mode. In VICE:

    x128 -80col -drive8type 1581 -8 bracket.d81

It boots by itself.

## The Unclosed Bracket
> The empty set is open. It is also closed. These are not opposites.
>
> If you drop a map of the place you are in on the floor, one point of it lies exactly on itself. It does not matter how you fold it.
>
> Almost all numbers can never be named. There is no example of this.

All of the above is true. None of it will help you. [Watch the film.](https://www.youtube.com/watch?v=aJzKeSJJ4iY)

A silent movie in 34 parts. The scripts in `movie/` give everything away: watch it first.

## Keys
| Key | |
|---|---|
| SPACE | pause, and go on; on the start screen: start sooner |
| 0-9, also on the keypad | go to a chapter: `7`, or `1` `2` for chapter 12; `0` is the start |
| CRSR left, right | previous or next chapter; press again quickly to go further |
| T | show or hide the playing time |
| STOP | quit, and print statistics |

## State
Tested in VICE 3.10 (x128, PAL and NTSC): every frame on screen was compared with the movie. **Not yet tried on a real C128**;
reports are welcome. It needs a drive with burst mode: a 1581, or a 1571 for movies that fit.

The directory has one entry per chapter that points into the middle of the file MOVIE.
Do not scratch those entries or validate the disk.

## Build
    ./build.sh movie.txt movie.d81          # options: --loop --colour 13 --fps 15 --width 67 --height 13
                                            #          --clock (time shown from the start) --sounds file.snd

Needs 64tass and Python 3. `TITLE="My Movie"` in front of the command names the start screen and the disk.
Make the film and the test animation with:

    mkdir -p build
    python3 movie/bracket.py build/bracket.txt
    TITLE="The Unclosed Bracket" ./build.sh build/bracket.txt build/bracket.d81 --width 80 --height 24 --sounds movie/bracket.snd
    python3 tools/make_demo.py build/demo.txt
    TITLE="Demo" ./build.sh build/demo.txt build/demo.d81

Script and scenes: `movie/bracket.py`; the chapters added later: `movie/chapters.py`.
Shaded 3D: `movie/solid.py`. Studio (cards, balloons, iris, cast): `movie/stage.py`.
Music and effects: `movie/bracket.snd`. `tools/sheet.py` makes contact sheets of frames.

Forty of the effects come from [sonido64](https://github.com/lacanoid/sonido64) by lacanoid: the KLING
tables in `movie/sonido64/` are unchanged copies. A line `kling NAME VOICE TABLE EFFECT` in a sound file
takes one of them, with its chain, and converts it from 50 to 60 steps a second.

## Input
Plain text. Each frame is one line with its duration (in 1/15 s) and then 13 lines of up to 67
characters. This is the usual ASCII-movie layout. A saved web page with the text in a JavaScript
`film = '...'` string is read too. For movies other than this one: use what you have the right to use.
The packer decodes its own output and compares it with the input before writing it.

Films in the same layout but another size, speed or character set can be converted first. The converter finds the
number of lines per frame itself and tells what it repaired:

    python3 tools/convert.py film.ascii film.txt                      # --size 80x24 centres it, --fps 24 for other time units

A duration line can also start sounds, for example `2 !boom`. They are defined in a text file;
the commands are listed in `tools/sounds.py`.

`@7` on a duration line starts chapter 7 (0-99) at that frame. Frames of a chapter never copy from before it,
so the player can start there. The disk directory gets one entry per chapter that points into the middle of MOVIE.

## Several films on one disk
    ./build.sh first.txt build/first.d81                    # packs each film: build/first.amv
    ./build.sh second.txt build/second.d81
    DISK="Film night" python3 tools/mkd81.py films.d81 build/player.prg build/first.amv "First" build/second.amv "Second"

With more than one film (at most 14) the disk gets a file CONTENTS and the player shows a menu: CRSR keys and RETURN, or
the film's number. When a film ends or STOP is pressed, the menu comes back; STOP there quits.
A disk with one film starts it at once. A title after a film is also shown on its start screen.
The form of CONTENTS is described in `src/player.asm`, at `menu`.

## How it works
- **Packing**: each frame is coded as "same as before", literals, spaces, a shifted copy of the
  previous frame, or a copy from the last 36K of decoded frames. Format: top of `tools/asciipack.py`.
- **Start screen**: `tools/mkd81.py` writes its text and adds it to the end of the player on the disk.
- **VDC**: attributes off. The chip is set to exactly width x height cells, so the screen is one
  linear block. Changes become a few long batches: address once, then only data. Long blanks use
  the VDC block fill. A frame is decoded ahead of time and drawn when its time comes.
- **Disk**: 1571/1581 burst fast load, received in small pieces without waiting for the drive,
  into a 36K ring buffer in bank 1. 16K common RAM means the code is visible from both banks.
- **Timing**: two chained CIA timers, set for PAL or NTSC. Interrupts are off.
- **Sound**: each voice runs a small program at 60 Hz, also while frames are unpacked. All sounds (up to
  7.5K) are loaded into RAM before the first frame; the movie only says which one starts when.
  A fourth channel borrows voice 2 for background noises and then gives it back to the tune.

## Test
    python3 tools/vicetest.py /path/to/x128 build/demo.d81 build/demo.amv
    python3 tools/vicetest.py /path/to/x128 build/bracket.d81 build/bracket.amv --jump '7,12,>,<<,0' --frames 40
    python3 tools/keytest.py build/player.prg build/player.lbl      # key scan, without VICE
Runs VICE and compares the VDC memory with the movie after each frame.
`--pick 2` chooses the second film in the menu first; `--pick ddr` does it with the keys: down, down, RETURN.

## Record a video
    python3 tools/record.py /path/to/x128 build/bracket.d81 build/bracket.amv bracket.mp4
Records picture and SID sound from VICE without a window, at twice normal speed. Needs ffmpeg.

## Credits
Sound effects: [sonido64](https://github.com/lacanoid/sonido64) by lacanoid. With a nod to [c128cpm22](https://github.com/lacanoid/c128cpm22).
The player, tools and film were made with AI (Claude Code), directed by lacanoid. The film's drawings and text are original;
the stories it nods to, and the tunes it borrows, are old enough to belong to everybody.

## Licence
- **Player and tools** (`src/`, `tools/`, `build.sh`): [MIT](LICENSE).
- **The film** (`movie/`, `screenshots/`, and the film on `bracket.d81` or in a video): [CC BY 4.0](movie/LICENSE.md).
  Credit it as: "The Unclosed Bracket" by lacanoid, CC BY 4.0.

Copyright (c) 2026 lacanoid.
