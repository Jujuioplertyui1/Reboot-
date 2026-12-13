# REBOOT: Last Class Standing

An original trial-thriller visual novel made with Ren'Py: a prologue and a Free Time chapter. It has
high-contrast pink and black styling, glitch effects, slanted UI and
"slam-in" title cards.

You name your student (default **Kamini**). A black envelope admits them to
Hollow Spire Academy, a school for prodigies. Their listed talent is
**[REDACTED]**. They step through the gate, black out, and wake up in a
classroom with its windows bolted shut. Then the academy's monitor-headed headmaster, PROCTOR,
announces that there is only one way out.

## What's in this build

* **Splash sequence**: the fiction notice shows on the first launch only. After that the REBOOT logo slams in over speed lines with a pink flash.
* **Animated title screen** (`game/main_menu.rpy`):
  * the academy at night in layers (sky, a pulsing pink glow, the building, two banks of drifting fog, the gate), each layer shifting slightly with the mouse for depth
  * the REBOOT logo with RGB-split glitch ghosts
  * a plain column of menu items on the left: CONTINUE (once a save exists), NEW GAME, LOAD, SETTINGS, EXTRAS, ABOUT, QUIT. On hover each slides right and gets a pink bar.
  * menu music, the version number and a **PROLOGUE CLEAR** / **CHAPTER 1 CLEAR** stamp in the footer
* **Student registration** (`game/name_entry.rpy`): a styled name-entry card (default "Kamini", max 16 characters, text-tag characters filtered), then a clickable "Is this right?" card (Yes / Redo). The name is saved in `player_name` and used throughout.
* **No multiple-choice menus, no instruction text.** Everything you interact with is clicked in the scene (`game/investigate.rpy`): things get pink corner brackets and a name tag on hover, and examined ones get a check mark. **Doors** glow cyan with a small arrow at the sill. Their tag says where they lead and who's in there, and locked ones show grey and say so. A small **MENU** chip sits in the top-right corner.
* **Getting around**: every room has its own way out (a door, or the bottom edge of the screen marked with an arrow). They all lead back to the ground-floor **lobby**, which has a door to each room and to the dorms.
* **Prologue** (`game/script.rpy`), about 20 minutes:
  * the academy gate, then a glitch-out and eyes-closing blackout
  * waking up in the sealed classroom: the windows, blackboard, camera, monitor, light and your desk can be examined. The door is locked until PROCTOR's announcement interrupts after three, then the way out opens.
  * the lobby, where every door but the hall's is locked, then the auditorium: Mika, Daichi and Noa, then the fifteen other classmates standing in two neat rows, one up on the stage and one in the aisle, as silhouettes. Click one to introduce yourself (freeze-frame **intro card**). They stay in full colour once you've met.
  * PROCTOR's reveal of the "one way to graduate", Mondo's outburst, the e-Handbook rules, and the class deciding to stick together
* **Chapter 1: EXTRACURRICULAR** (`game/chapter1.rpy`):
  * Day 1: your dorm room (e-Handbook, bed, monitor, ...), out through the lobby to the cafeteria for the first morning meeting, PROCTOR declaring Free Time
  * three days of **Free Time** with short story beats each morning and night
  * the first motive: everyone's secret "Report Card", and the player's own unsettling one
* **Free Time** (`game/freetime.rpy`, `game/hangouts.rpy`): you start each slot in the lobby and walk through a door (the tag shows who's inside) into one of six rooms where classmates stand around (see below). Click one to walk over: they say hello, then a "Spend time with...?" card. Going back to your dorm and lying on the bed sits the slot out. **BOND UP** cards show hearts and a note about them. Two hangout scenes for each classmate (five for Kaede), clickable props in every room, and a short chat with anyone you've maxed out. Bonds show in **Extras > Cast**.
* **Kaede's route** (`game/route_kaede.rpy`), talk only for now: five Free Time scenes, each in a set room (she waits where her next scene happens), building to "Roll Call", a short piano piece she writes for the class: nineteen notes, one per student. Someone has muted the auditorium's grand with felt woven through the strings, and she plays it anyway. Whenever she's in the auditorium she's at that piano, and she gets up when you come over. Chapter 1 has small beats that change with your bond: a note under your door, a goodnight through it, a look across the table, and what she does when the motive hits.
* **Background characters** (`game/bgchars.rpy`): classmates stand in rooms full-body, sized by perspective from where their feet are. The stand points come from `layout.json` (see below), spaced so nobody hides behind anyone else. A few people have a favourite spot (Kaede at the auditorium piano, or by the garden fountain). Hover one to outline them, click to walk over; everyone else stays in the room, dimmed, while you talk. Real room art if the character has it (`<tag>_bg.png`), otherwise a mannequin in their colour.
* **Shared effects** (`game/fx.rpy`): transforms (`slam_in`, `glitch_loop`, `glitch_once`, speed lines), transitions (`pink_slash`, `glitch_cut`, `shock_shake`, pink/white flashes, diagonal wipe, eyes open/close), one-call effects (`$ shock()`, `$ splat()` / `call ink_splat`, `$ glitch()`) and reusable screens (`chapter_card`, `intro_card`, `big_statement`, `writing`).
* **Pop-art-noir UI** (`game/theme.rpy`, `game/screens.rpy`): the palette and fonts are defined once in `theme.rpy`. The rest of the UI is built from white masks in `game/gui/ui/` that are tinted with that palette at runtime. It has an angular dialogue slab with a halftone texture, a nameplate tab in each speaker's colour, slanted choice buttons that shake on hover, and game menus with a diagonal pink slab and a torn-paper edge. Buttons tilt, flash and tick on hover.
* **Quick buttons** (`quick_row` in `screens.rpy`): Back, Log, Auto, Skip, Save, Load and Settings sit in a small row inside the bottom-right corner of the dialogue box, dim until hovered, and only appear while someone is talking. On touch screens there are four bigger ones.
* **Cast** (`game/characters.rpy`): 15 Danganronpa characters plus the three Hollow Spire originals. Each has a name colour, a nameplate colour, a talent and a profile blurb. **Extras > Cast** shows the portrait grid and profiles.
* **Sprites** (`game/sprites.rpy`): an expression system with a safe placeholder, placement presets, an idle bob, dimming for anyone who isn't speaking, and a small hop when the line passes to someone. Expression aliases (`idle`, `embarrassed`, `worried`, ...) and stand-ins let a script ask for faces a character doesn't have art for yet.
* **Audio from real recordings** (`tools/make_audio.py`): music by Tanner Helland on the menu, for PROCTOR, in Free Time and after the motive; Kaede's "Roll Call" and the hall piano played on a sampled concert grand (Salamander Grand Piano); sound effects cut from Kenney's recorded packs. Who made what: `CREDITS.md`.
* **Voice barks** (`game/barks.rpy`): drop short voice clips into `game/audio/voice/<tag>/`, named after what's said in them (`huh.ogg`, `idontgetit.ogg`, `huh2.ogg` for another take), and they play when that character's line starts with those words. Reaction clips (`laugh`, `sigh`, `hmm`, `shock`...) can also play when someone speaks with a new expression on, and `{bark=laugh}` in a line picks one by hand. None are included yet.
* **Text blips** (`game/characters.rpy`): typewriter text (50 characters a second by default) with optional soft clicks in each character's voice. Off by default; turn on in **Preferences > Text Blips**. Volume follows Voice Volume.
* **Truth Bullet debate scaffold** (`game/debate.rpy`): scrolling statements with weak points, a bullet chamber, a transcript panel and hit/miss effects. There is a playable demo in **Extras**.
* **Dialogue**: every scene is written to each character's own voice: what they want in the moment, how they talk, and what they won't say out loud. Lines are kept short and nobody explains the game to you. The notes at the top of `hangouts.rpy` list the rules.

## Running it

1. Install the [Ren'Py SDK](https://www.renpy.org/latest.html) **8.1 or newer** (tested with 8.3).
2. In the Ren'Py launcher, set the projects directory to the folder that holds this repo, then pick it and press **Launch Project**.

## Adding to it

* **A clickable room**: `room_things("dorm", {"bed": _("Bed"), ...}) + room_exits("dorm", {"door": _("Ground floor")})` builds the spots from the rectangles in `layout.json`, then `call screen investigate(spots, seen_set, title=..., room="dorm")` in a loop. It returns the clicked id, or `"go:<exit id>"` for a door. See `DORM_SPOTS` and `ch1_dorm` in `chapter1.rpy`. A hand-placed spot is still just `Spot(id, label, rect=(x, y, w, h))`.
* **A Free Time day**: `call freetime(day, slots)`.
* **A new hangout**: write `label ft_<tag>_3:` in `hangouts.rpy`, add a third line to that character's `FT_NOTES`, and raise `FT_EVENTS` to 3 (or `FT_EVENT_COUNT["<tag>"] = 3` for one person).
* **A character route**: copy `route_kaede.rpy`. It sets the scene count (`FT_EVENT_COUNT`), the room each scene happens in (`FT_ROUTE_ROOMS`) and the notes, and has the scenes (`ft_<tag>_1` ...), an optional hello that changes with the bond (`ftgreet_<tag>`) and story beats you `call` from a chapter.
* **Where people stand**: each room's `stands` in `game/images/bg/layout.json` (feet positions; size is automatic), written by `tools/make_bgs.py` from points on the room's real floor. In developer mode, press **Shift+P** in a room to drag them around, then **PRINT** to write the new list to `game/stand_points.txt`.
* **Voices**: put clips in `game/audio/voice/<tag>/` (see the top of `barks.rpy` for naming). For a full voiced line, Ren'Py's own `voice "audio/voice/kaede/line_001.ogg"` before the line still works and wins over a bark.
* **Music and sound**: `play music bgm_freetime` and friends are defined in `fx.rpy`. To swap a track, change its entry in `MUSIC` in `tools/make_audio.py` (any file from [tannerhelland/free-music](https://github.com/tannerhelland/free-music)) and re-run it, or drop in your own OGG under the same name.

## Placeholder art, and the audio

Hand-made art so far: Kaede's, Kyoko's and Maki's sprites and room figures, and the auditorium (a painting of the piano room, plus the same room with Kaede at the piano). Everything else is generated by scripts so the project runs out of the box:

```bash
pip install pillow numpy
python3 tools/make_bgs.py   # every background and the title-screen layers, plus layout.json
python3 tools/make_art.py   # intro-card background, silhouettes, PROCTOR, effects
python3 tools/make_ui.py    # UI masks (dialogue box, buttons, menus), splatters, placeholder sprite
```

`make_bgs.py` builds each room out of boxes measured in metres and draws it through one camera (eye height 1.55 m). Because the floor in the picture is a real floor, it also knows exactly where the doors and props landed on screen and how big a person is at any spot. It writes all of that to `game/images/bg/layout.json`, which the game reads at startup: clickable rectangles (`spots`), doors (`exits`), stand points (`stands`), favourite spots (`fav`) and the hall's two rows (`crowd`). Run it with room names to redo only those: `python3 tools/make_bgs.py hall garden`.

**Painted rooms.** A room listed in `PAINTED` (near the bottom of `make_bgs.py`) uses a painting from `art/source/bg/` instead of being drawn, scaled to 1280x720, with its layout measured on the painting by hand. The auditorium is one. Its `seated` entry says Kaede is painted into a second version of the room (`bg hall_kaede`): while she's there the game shows that version, puts a click target exactly over her (`kaede_piano.png`, the outline you see on hover), keeps everyone else from standing in front of her, and switches back to the empty room when she gets up to talk. To use another painting, put it in `art/source/bg/` and give it an entry in `PAINTED`.

The audio is built from real recordings, not synthesised. `tools/make_audio.py` downloads the source files it needs once (into `tools/.cache/`, not committed), then cuts, plays and levels them. It needs numpy and ffmpeg with libvorbis:

```bash
python3 tools/make_audio.py              # everything
python3 tools/make_audio.py piano sfx    # or just some of: piano sfx music blips
```

The UI masks are white shapes, and Ren'Py tints them with the palette in
`game/theme.rpy`. To recolour the UI, change the palette. You don't need to re-run the
script.

### Adding character art

Drop PNGs into `game/images/characters/<tag>/<tag>_<expression>.png`, e.g.
`game/images/characters/maki/maki_angry.png`, then restart the game.

* Tags: `maki kaede miu chiaki toko ibuki sonia sayaka kyoko leon mondo makoto hajime fuyuhiko shuichi mika daichi noa`
* Expressions: `neutral happy sad angry shocked smug blush despair`
* A missing expression falls back to that character's neutral art. Missing neutral art falls back to a flat silhouette in their colour with their name on it, so missing art never crashes the game.
* Use them with `show maki angry at spr_left`, or change the expression while someone talks: `maki shocked "No way."`

To use real art, replace any PNG with a new one of the same name and size. Sprites are anchored bottom-centre, so a taller or wider sprite also works.

**From a drawing on a flat background** (any colour), `tools/cutout.py` removes the background, keeps soft edges, and frames the result. It also keeps a copy of the original in `art/source/`:

```bash
python3 tools/cutout.py Kaede_idle.png kaede neutral        # talk sprite: 600x760, head near the top
python3 tools/cutout.py Embrassed_kaede1.png kaede blush
python3 tools/cutout.py Background_kaede_1.png kaede bg     # room figure: full body, 640px tall
```

* Extra room poses are `bg2`, `bg3`, ...; the game picks one per day.
* Names like `idle`, `embarrassed`, `shy`, `smile`, `worried` and `surprised` are aliases for the eight expressions (see `EXPRESSION_ALIASES` in `sprites.rpy`). `ART_STANDINS` says which face to use while one is missing: Kyoko's "happy" is her proud half-smile, Kaede's "angry" is her disappointed face.
* Options for awkward drawings: `--crop L,T,R,B` (use only part of the image, e.g. to drop a grey strip at the edge), `--blank L,T,R,B` (paint over a shadow or watermark), `--clear-floor` (a floor shadow or reflection under the feet) and `--feather N` (fade out a braid or sleeve that runs off the edge of the drawing instead of leaving a straight cut). The soft pixels just outside the outline are cleaned up automatically, so pale hair on a white background doesn't leave a light rim in dark rooms.
* Every cut is written to `art/source/cuts.txt` with its options, so any sprite can be redone from the copy in `art/source/` by running its line again.

**From a painted scene**, `tools/cut_from_scene.py` cuts a character out with OpenCV's GrabCut, from a box around them and a few points marked as background or as them. That's how Kaede at the piano was made; its full command is in `cuts.txt`.

**A calm face from flustered art**, `tools/calm_face.py` takes the blush off the cheeks and paints out sweat drops. Maki's neutral is made this way from her flustered drawing (her `blush` is the drawing itself). Replace `maki_neutral.png` with a real drawing any time. Both OpenCV tools need `pip install opencv-python-headless`.

| File | What it is |
| --- | --- |
| `game/images/bg/*.png` | gate, classroom, hall (the auditorium painting) and `hall_kaede` (the same room with Kaede at the piano), lobby, dorm, cafeteria, library, gym, garden, and the intro-card background (`card.png`) |
| `game/images/bg/layout.json` | where the clickable things, doors and standing spots are in each background. If a replacement picture moves things around, edit the rectangles here (or the room in `make_bgs.py` and re-run it). |
| `game/images/title/*.png` | title-screen layers: sky, glow, academy, fog, gate, and the shade behind the menu |
| `game/images/char/*.png` | Mika, Daichi, Noa (620×720 silhouettes, used as their neutral art) |
| `game/images/characters/<tag>/` | cast sprites (see above) and room figures (`<tag>_bg.png`), plus `_placeholder/silhouette.png` and `_placeholder/figure.png` (the room mannequin) |
| `art/source/` | the original drawings the cut-outs were made from, `bg/` (the auditorium paintings) and `cuts.txt` (the command that made each cut) |
| `game/gui/ui/*.png` | white UI masks, tinted at runtime |
| `game/images/proctor/*.png` | PROCTOR: `normal`, `laugh`, `angry` |
| `game/images/fx/*.png` | slash, speed lines, wipe masks |
| `game/audio/*.wav` | sound effects (`sfx_*`) |
| `game/audio/*.ogg` | Kaede's piano (`roll_call*`, `piano_a4*`) and the text blips (`blip_*`) |
| `game/audio/music/*.ogg` | background music |
| `game/audio/voice/<tag>/` | voice barks (none yet) |

## Credits

Music by Tanner Helland (CC BY 4.0), piano samples from the Salamander Grand Piano by Alexander Holm (CC BY 3.0), sound effects by Kenney (CC0). Details, links and what was changed: [CREDITS.md](CREDITS.md). The same credits are on the in-game **About** screen.

## Fonts

Anton (display: names and titles) and Barlow (dialogue and UI) from Google Fonts. Both use the SIL Open Font License 1.1, and the licence files are in `game/fonts/`.

## Characters

The cast in `game/characters.rpy` includes characters from the Danganronpa series, which belong to Spike Chunsoft. This is a non-commercial fan project. The story, Hollow Spire Academy, PROCTOR and the three Hollow Spire students are original.

## Repo notes

This repo started from RenPyGitTemplate. The template's stock GUI images have been removed: the UI is now built from the masks in `game/gui/ui/`. Git LFS is **switched off** for now: the placeholder assets are small and are committed as normal files. The template's LFS rules are kept, commented out, in `.gitattributes`, along with the command to migrate once real art arrives.
