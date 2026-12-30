# Notes

What has been tried with this player, and what was learned. Newest first; add a line for each new result, also when something did not work.

## Profiles: what plays well where

A profile is a machine, a screen mode, what the film is read from, and extra memory.

| Machine and screen | Read from | Extra memory | Film | Result | Who |
| --- | --- | --- | --- | --- | --- |
| x128 (VICE), 80 columns | `.d81` image, 1581 | none | *The Unclosed Bracket*, 47 minutes | plays well | watched by lacanoid, 2026-12-30 |
| x128 (VICE 3.10), 80 columns, PAL and NTSC | `.d81` image, 1581 | none | the same | every frame on screen compared with the movie | `tools/vicetest.py` |

Not tried yet: a real C128, a real 1581. Reports are welcome.

## For a new result, note

- machine (real or emulator, version), PAL or NTSC, 40 or 80 columns
- drive or image, and what the image is on
- extra memory (REU, 64 KB of video memory)
- film, player version, and how it went: waits, late pictures, sound
