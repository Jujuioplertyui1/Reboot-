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

* **Splash sequence**: a fiction notice, then the REBOOT logo slams in over speed lines with a pink flash.
* **Custom animated main menu** (`game/main_menu.rpy`):
  * a dark halftone backdrop with a huge rotating emblem
  * two tilted caution-stripe bands scrolling in opposite directions
  * the REBOOT logo with RGB-split glitch ghosts
  * numbered menu items that slide in one after another. On hover they shift left, show a pink highlight bar and display a description line.
  * a scrolling ticker band and menu music
  * a **PROLOGUE CLEAR** / **CHAPTER 1 CLEAR** stamp
  * CONTINUE appears automatically once a save exists
* **Student registration** (`game/name_entry.rpy`): a styled name-entry card (default "Kamini", max 16 characters, text-tag characters filtered), then a clickable "Is this right?" card (Yes / Redo). The name is saved in `player_name` and used throughout.
* **No multiple-choice menus.** Everything you interact with is clicked in the scene (`game/investigate.rpy`): hotspots get pink corner brackets and a name tag on hover, examined ones get a check mark.
* **Prologue** (`game/script.rpy`), about 20 minutes:
  * the academy gate, then a glitch-out and eyes-closing blackout
  * waking up in the sealed classroom: click the windows, blackboard, camera, monitor and your desk. PROCTOR's announcement interrupts after three, then the way out opens.
  * the corridor, then the auditorium: Mika, Daichi and Noa, then a clickable crowd of fifteen classmates to introduce yourself to, each with a freeze-frame **intro card**
  * PROCTOR's reveal of the "one way to graduate", Mondo's outburst, the e-Handbook rules, and the class deciding to stick together
* **Chapter 1: EXTRACURRICULAR** (`game/chapter1.rpy`):
  * Day 1: a clickable dorm room (e-Handbook, door nameplate, ...), the first morning meeting, PROCTOR declaring Free Time
  * three days of **Free Time** with short story beats each morning and night
  * the first motive: everyone's secret "Report Card", and the player's own unsettling one
* **Free Time** (`game/freetime.rpy`, `game/hangouts.rpy`): a clickable **campus map** (6 rooms, each showing who's there), rooms where you click a classmate to hang out, a "Spend time with...?" card, **BOND UP** cards with hearts and a note about them. 36 hangout scenes (two per classmate), clickable props in every room, and a short chat with anyone you've maxed out. Bonds show in **Extras > Cast**.
* **Shared effects** (`game/fx.rpy`): transforms (`slam_in`, `glitch_loop`, `glitch_once`, speed lines), transitions (`pink_slash`, `glitch_cut`, `shock_shake`, pink/white flashes, diagonal wipe, eyes open/close), one-call effects (`$ shock()`, `$ splat()` / `call ink_splat`, `$ glitch()`) and reusable screens (`chapter_card`, `intro_card`, `big_statement`, `writing`).
* **Pop-art-noir UI** (`game/theme.rpy`, `game/screens.rpy`): the palette and fonts are defined once in `theme.rpy`. The rest of the UI is built from white masks in `game/gui/ui/` that are tinted with that palette at runtime. It has an angular dialogue slab with a halftone texture, a nameplate tab in each speaker's colour, slanted choice buttons that shake on hover, and game menus with a diagonal pink slab and a torn-paper edge. Buttons tilt, flash and tick on hover.
* **Cast** (`game/characters.rpy`): 15 Danganronpa characters plus the three Hollow Spire originals. Each has a name colour, a nameplate colour, a talent and a profile blurb. **Extras > Cast** shows the portrait grid and profiles.
* **Sprites** (`game/sprites.rpy`): an expression system with a safe placeholder, placement presets, an idle bob, and dimming for anyone who isn't speaking.
* **Truth Bullet debate scaffold** (`game/debate.rpy`): scrolling statements with weak points, a bullet chamber, a transcript panel and hit/miss effects. There is a playable demo in **Extras**.

## Running it

1. Install the [Ren'Py SDK](https://www.renpy.org/latest.html) **8.1 or newer** (tested with 8.3).
2. In the Ren'Py launcher, set the projects directory to the folder that holds this repo, then pick it and press **Launch Project**.

## Adding to it

* **A clickable room**: a list of `Spot(id, label, rect=(x, y, w, h))`, then `call screen investigate(SPOTS, seen_set, exit=...)` in a loop. It returns the clicked id (or `"exit"`). See `prologue_investigate` in `script.rpy`.
* **A Free Time day**: `call freetime(day, slots)`.
* **A new hangout**: write `label ft_<tag>_3:` in `hangouts.rpy`, add a third line to that character's `FT_NOTES`, and raise `FT_EVENTS` to 3.

## Placeholder art and audio

There is no hand-made art yet. Everything is generated by two scripts so the project runs out of the box:

```bash
pip install pillow numpy
python3 tools/make_art.py   # prologue backgrounds, silhouettes, PROCTOR, main-menu pieces
python3 tools/make_rooms.py # Chapter 1 rooms: dorm, corridor, cafeteria, library, gym, garden
python3 tools/make_ui.py    # UI masks (dialogue box, buttons, menus), splatters, placeholder sprite
python3 tools/make_sfx.py   # sound effects + a 16-second menu loop (WAV)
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

| File | What it is |
| --- | --- |
| `game/images/bg/*.png` | gate, classroom, hall, intro-card background, dorm, corridor, cafeteria, library, gym, garden. Clickable hotspots are placed on these layouts (`CLASSROOM_SPOTS`, `DORM_SPOTS`, `FT_LOCATIONS`), so move them if a replacement changes the composition. |
| `game/images/char/*.png` | Mika, Daichi, Noa (620×720 silhouettes, used as their neutral art) |
| `game/images/characters/<tag>/` | cast sprites (see above), plus `_placeholder/silhouette.png` |
| `game/gui/ui/*.png` | white UI masks, tinted at runtime |
| `game/images/proctor/*.png` | PROCTOR: `normal`, `laugh`, `angry` |
| `game/images/mm/*.png` | main-menu backdrop, emblem, stripes, ticker, panel, button highlight |
| `game/images/fx/*.png` | slash, speed lines, wipe masks |
| `game/audio/*.wav` | SFX and `bgm_lastclass.wav` |

## Fonts

Anton (display: names and titles) and Barlow (dialogue and UI) from Google Fonts. Both use the SIL Open Font License 1.1, and the licence files are in `game/fonts/`.

## Characters

The cast in `game/characters.rpy` includes characters from the Danganronpa series, which belong to Spike Chunsoft. This is a non-commercial fan project. The story, Hollow Spire Academy, PROCTOR and the three Hollow Spire students are original.

## Repo notes

This repo started from RenPyGitTemplate. The template's stock GUI images have been removed: the UI is now built from the masks in `game/gui/ui/`. Git LFS is **switched off** for now: the placeholder assets are small and are committed as normal files. The template's LFS rules are kept, commented out, in `.gitattributes`, along with the command to migrate once real art arrives.
