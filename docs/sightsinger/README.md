# Sightsinger: karaoke on a real staff

A browser singing game in the style of Rock Band vocals. The difference is that you read your part from **real staff notation** (clef, key signature, rhythms, lyrics), not from scrolling bars. It's built for sight-reading practice and for learning songs you don't know yet.

- **Up to 3 singers, each on their own part:** each singer gets a staff, a colour, and their own USB mic.
- **Live pitch scoring:** your voice is drawn as a line on the staff, notes turn green as you hit them, and you get streak multipliers and Awesome / Strong / OK / Messy ratings.
- **Any octave counts** (can be switched off), so tenors and basses can sing treble parts.
- **No install and no server:** it's one `index.html`. Open it in Chrome or Edge, or serve it with GitHub Pages.

## Songs included

Both are public domain. The 3-part arrangements are our own and released CC0.

| Song | Parts |
|---|---|
| Row, Row, Row Your Boat | 3-part round (6/8) |
| Amazing Grace (lyrics: John Newton, 1779; tune: *New Britain*, 1829) | Melody, Alto, Bass (3/4, G major) |

## Bring your own songs

Under **Settings & import**, load a chart in the [UltraStar](https://usdx.eu/format/) `.txt` format, plus its audio file. Duet charts (`P1`/`P2`) become separate parts. This repo ships no copyrighted charts or audio, so use files you're entitled to use.

The built-in song format is a single line of `PITCH/BEATS/LYRIC` tokens (beats are in quarter notes, `r` is a rest, and `~` holds a syllable over). See `SONGS` at the top of the script.

## Tips

- **Mics:** press *Enable mics* so the browser can list your microphones, then give each singer a part and a mic. Rock Band / SingStar USB mics show up as normal mics.
- **Feedback:** if the accompaniment plays from speakers near the mic, the mic can hear it. Use headphones, or turn down *Your-part guide vol*.
- **Mic latency** (Settings) shifts scoring to make up for audio delay. Raise it if you're on pitch but notes only half-light.

## Status

v1. It was tested in headless Chromium with a synthetic voice singing an octave low (94% pitch accuracy, all five stars). It hasn't been tested yet with real people and real mics.

Ideas: beamed eighths, ties across bar lines, a wait-for-singer practice mode, MusicXML import, and a per-singer clef override (show a treble part in bass clef).

## Licence

Code: MIT. Song arrangements: CC0.

Made by Kasey Markel and Claude Opus 5.5.
