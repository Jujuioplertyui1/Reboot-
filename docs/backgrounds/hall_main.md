# `hall_main.png` — Main hallway, ground floor

**Priority 1** · Shared rules: [README.md](README.md)

## Where it's used
The hub of the school. Players walk here from the dorm wing and click a door
to enter any room. Seen many times a day, so it must read instantly.

## Mood
A polished, expensive private-school corridor at mid-morning. Spotless,
quiet, and lit like an office. Everything is normal except that **every
window is covered by a bolted steel plate**, and two cameras watch the length
of the hall.

## Camera
* One-point perspective straight down the corridor. **Vanishing point
  (640, 330).**
* Eye level 1.6 m. The corridor is about 3.5 m wide and 3 m tall; the far
  end is about 25 m away.

## Composition, back to front
1. **Far end wall** (centred, roughly x 530–750, y 250–440): cream wall framing
   a pair of **tall auditorium double doors**: dark walnut, two brass push
   bars, a narrow transom above with a blank brass plate.
2. **Ceiling:** off-white acoustic tiles with **recessed rectangular
   fluorescent panels** down the centre line (4–5 visible, getting smaller).
   Pure white light, no colour.
3. **Side walls:** cream `#F3ECE6` upper wall, warm grey `#D5CDBF` wainscot
   below 1 m with a thin wooden rail. Between doors: grey steel student
   lockers (slate `#2D2F2B` doors with vent slits), and one empty cork notice
   board per side.
4. **Windows:** on each wall between doors, a tall window shape completely
   covered by a **grey steel plate**, with four thick hex bolts and a welded
   seam around the edge. At least two visible per side.
5. **Floor:** glossy pale mint-grey linoleum `#CFDCD8` with faint reflections
   of the ceiling lights and the doors, plus thin tile seams converging on the
   vanishing point.
6. **Cameras:** one white dome camera on the ceiling near the top-left corner
   (inside box (110, 40, 90, 60)), one far down the hall on the right. Each
   has a tiny **pink lens**.

## Doors (hotspots, must fit inside these boxes)

| # | Box (x, y, w, h) | Door | Leads to | Must look like |
| --- | --- | --- | --- | --- |
| L1 | (30, 140, 180, 500) | left, nearest | Classroom 1-A | Sliding classroom door, light wood with a tall narrow window (frosted). Blank room plate above it. |
| L2 | (250, 210, 110, 330) | left, middle | Library | Heavier dark-wood door with a brass handle; blank plate above. |
| L3 | (390, 255, 70, 215) | left, far | Stairwell | **Steel roller shutter**, pulled down and padlocked at the floor. Clearly *locked*. |
| R1 | (1070, 140, 180, 500) | right, nearest | Cafeteria | Wide door with a round porthole window; warm light behind the glass. |
| R2 | (920, 210, 110, 330) | right, middle | Gym | Double swing doors, two small porthole windows, push plates. |
| R3 | (820, 255, 70, 215) | right, far | Atrium Garden | **Glass door** with a thin steel frame; **green, leafy light** behind it. |
| END | (560, 270, 160, 170) | far end | Auditorium | The walnut double doors described above. |
| — | bottom edge | behind camera | Dorm hallway | (nothing to draw: the dorm wing is behind the viewer) |

Leave every **room plate blank**: the game writes "1-A", "LIBRARY", etc.

## Avoid
* Pink or coloured lighting. People. Readable signs. Clutter on the floor.
* Doors that cross into each other's boxes. Leave a visible wall gap between doors.

## Variants
* `hall_main_blur`: whole image blurred about 12 px.
* `hall_main_night`: ceiling panels **off**. Deep blue-grey darkness. Light only
  from a green exit sign above the END doors, faint glow through the garden's
  glass door (R3), and the cameras' pink lenses. Floor reflections almost gone.
* `hall_main_close`: cream upper wall with the wooden rail, a strip of the
  wainscot at the bottom, soft vignette.
