# Credits

REBOOT: Last Class Standing is a non-commercial fan project. Characters from
the Danganronpa series belong to Spike Chunsoft. The story, Hollow Spire
Academy, PROCTOR and the three Hollow Spire students are original.

## Music

Music by **Tanner Helland** ([tannerhelland.com](https://tannerhelland.com),
[free-music on GitHub](https://github.com/tannerhelland/free-music)), licensed
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/):

| Track | Where it plays | File |
| --- | --- | --- |
| "Syntheticity" | main menu | `game/audio/music/syntheticity.ogg` |
| "Honky-Tonk Villain" | PROCTOR | `game/audio/music/honky_tonk_villain.ogg` |
| "Daybreak" | Free Time | `game/audio/music/daybreak.ogg` |
| "Ominosity" | after the motive | `game/audio/music/ominosity.ogg` |

Changes: silence trimmed, levelled to the same loudness (-18 LUFS) and
re-encoded as OGG Vorbis by `tools/make_audio.py`.

## Piano

**Salamander Grand Piano V3** by **Alexander Holm**
([archive.org](https://archive.org/details/SalamanderGrandPianoV3)), in the
SFZ edition by kinwie at
[sfzinstruments/salamandergrandpiano](https://github.com/sfzinstruments/salamandergrandpiano),
licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

"Roll Call" (`roll_call.ogg`, `roll_call_fragment.ogg`) is an original piece
for this game, played note by note from these samples. The single keys
(`piano_a4.ogg`, `piano_a4_soft.ogg`, `roll_call_last.ogg`), the PA chime
(`sfx_chime.wav`) and the low strings in `sfx_doom.wav` use them too. Changes:
notes nudged by up to a semitone, damped, mixed with added room reverb.

## Sound effects

From packs by **Kenney** ([kenney.nl](https://kenney.nl)), released under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (public domain;
credit not required, given with thanks):

* **UI Audio**: hover, select, the monitor's power switch, text blips
* **Interface Sounds**: glitch, the e-Handbook chime
* **Impact Sounds**: slam, heartbeat, the monitor's thump

Cut, layered, filtered and levelled by `tools/make_audio.py`. The static
hiss in `sfx_static.wav` is generated noise.

## Fonts

Anton and Barlow from Google Fonts, under the SIL Open Font License 1.1 (see
`game/fonts/`).

## Voices

None yet. Voice barks go in `game/audio/voice/<character>/` (see
`game/barks.rpy`). Credit whoever recorded them here, with their permission.
