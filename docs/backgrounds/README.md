# Backgrounds: shared style guide

One file per background in this folder. This page holds the rules that apply
to **all** of them. Read it once, then work from the individual files.

| File | Location | Priority |
| --- | --- | --- |
| [hall_main.md](hall_main.md) | Main hallway, ground floor | 1 |
| [hall_dorm.md](hall_dorm.md) | Dorm hallway | 1 |
| [dorm.md](dorm.md) | Your dorm room | 1 |
| [classroom.md](classroom.md) | Classroom 1-A | 2 |
| [hall.md](hall.md) | The Auditorium | 2 |
| [cafeteria.md](cafeteria.md) | Cafeteria | 3 |
| [library.md](library.md) | Library | 3 |
| [gym.md](gym.md) | Gym | 3 |
| [garden.md](garden.md) | Atrium Garden | 3 |
| [gate.md](gate.md) | Academy exterior | 4 |
| [undercroft.md](undercroft.md) | Hidden chamber (future) | 6 |

Variants (`_blur`, `_close`, `_night`, ...) are priority 5, after every main image.

---

## 1. The look

**Clean, painted anime visual-novel backgrounds. Calm, ordinary, slightly
too clean: a school that has been quietly turned into a prison.** The dread
comes from small wrong details (bolted plates, cameras, locks), never from
colour or gore.

### Your references (in [`reference/`](reference/))

| Reference | Use it for |
| --- | --- |
| [`Room.png`](reference/Room.png) | **The house style.** Thin, clean, dark line-art on structural edges only (door frames, seams, furniture outlines). Soft airbrushed gradients on large surfaces. Flat colour with one soft shadow tone. Daylight that fades gently into the corners. Believable proportions. |
| [`RoomBG.png`](reference/RoomBG.png) | **`_close` variant**: an empty, softly lit wall, no objects, slight vignette. Used behind tight emotional dialogue. |
| [`LibraryBG.png`](reference/LibraryBG.png) | **`_blur` variant**: the whole background with a strong, even blur (≈ 10–14 px Gaussian at 1280×720). Used behind conversations so sprites stand out. |
| [`Table.png`](reference/Table.png) | **`_fg` layer**: a transparent PNG holding only an object that sits *in front of* the characters (a desk edge, a counter). |
| [`Roomglass.png`](reference/Roomglass.png) | **`_memory` variant**: the room washed out to pale, low-contrast pastel, with a soft cream paper border about 36 px wide. Used for flashbacks. |
| [`cavebg.png`](reference/cavebg.png) | The **painterly, soft-focus** treatment for hidden or underground places only. |

### Colour

* **Not pink.** The game's UI is loud. Backgrounds stay quiet so they never fight it.
* Base palette (sampled from your references):

| Role | Colour |
| --- | --- |
| Walls | cream `#F3ECE6`, warm grey `#D5CDBF` |
| Floors | pale mint-grey `#CFDCD8` (glossy), worn wood `#C98A54` |
| Metal | slate `#2D2F2B`, steel grey `#8E9496` |
| Wood | honey `#CB7B4D`, walnut `#5A3A2A` |
| Shadows | cool grey-blue `#7C8794` (never pure black) |
| **Warning accent** | magenta-pink `#FF2E93`: **only** camera lenses, monitor standby lights, the e-Handbook screen, and the gym scoreboard. Under 1% of any image. |

* Lighting: fluorescent or daylight, white to slightly warm, soft and from
  above. Short, soft shadows. **No coloured light washes.**

### Camera (all interiors)

* Eye level about 1.6 m. **Horizon at y = 330 px.**
* Normal lens (about 35 mm). No fisheye, no tilt, no dramatic angles.
* Rooms are drawn **front-on** like `Room.png`. Hallways are **one-point
  perspective**, vanishing point **(640, 330)**.

---

## 2. Canvas and delivery

* **1280 × 720 PNG**, sRGB. If you paint larger, also send 2560 × 1440.
  Every coordinate in these files is in **1280 × 720** space: (x, y) from the
  top-left corner, boxes written as `(x, y, width, height)`.
* No people, no UI, no readable text. Leave signs, plates and boards **blank**:
  the game writes on them.
* **Bottom 210 px stays calm.** The dialogue box covers it during scenes.
  Floor is fine; important objects are not, unless a file says otherwise.
* **Sprite zone:** x 120–1160, y 300–720 is where characters stand. Keep it
  readable, not busy.
* Save to `game/images/bg/<name>.png` (or just send them and I'll place them).

### Variant suffixes

| Suffix | What it is | Needed for |
| --- | --- | --- |
| *(none)* | Main image, sharp | every location |
| `_blur` | Same image, strongly blurred (`LibraryBG.png`) | every location |
| `_close` | Plain wall in the room's colour (`RoomBG.png`) | every interior |
| `_night` | Night hours: lights off, cool blue-grey dark, light only from monitors, exit signs and under doors | dorm, hall_dorm, hall_main |
| `_fg` | Transparent foreground layer (`Table.png`) | where a file asks |
| `_memory` | Washed-out flashback frame (`Roomglass.png`) | where a file asks |

---

## 3. How players use the backgrounds

The game is **point-and-click**: players explore by clicking things in the
picture.

* **Doors** lead to the room behind them, or say they're locked.
* **Objects** give a description when clicked.
* **The bottom edge of the screen** walks you back out of rooms that have no
  visible exit door (like turning around). In those rooms, the way out must
  feel like it's *behind the camera*.
* During Free Time, classmates stand in rooms and are clicked too.

So each file has a **hotspot table**: every listed object must sit inside its
box. Spilling over a little is fine. If your composition needs a different
place, send me the new box; it's one line of code to change.

### School layout (Chapter 1, ground floor)

```
   [ YOUR DORM ROOM ]
          │ door
   ┌──────┴──────────────────── DORM HALLWAY ────────────────────┐
   │ left:  Kaede · Kyoko · Mondo        right: Daichi · Toko · Leon
   │ far end: double doors ────────────────────────┐              │
   └───────────────────────────────────────────────┼──────────────┘
                                                   │
   ┌──────────────────────────── MAIN HALLWAY ─────┴─────────────┐
   │ left:  Classroom 1-A · Library · Stairwell (shuttered)
   │ right: Cafeteria · Gym · Atrium Garden
   │ far end: AUDITORIUM double doors
   └──────────────────────────────────────────────────────────────┘
   Bottom edge in any room returns to the hallway it opens onto.
```

---

## 4. Checklist (every file)

- [ ] 1280×720, horizon at y 330, front-on or one-point as specified
- [ ] Every hotspot object inside its box
- [ ] Blank surfaces left blank
- [ ] Pink only where listed
- [ ] Bottom 210 px calm
- [ ] Variants listed in the file
