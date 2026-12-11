# `hall_dorm.png` — Dorm hallway

**Priority 1** · Shared rules: [README.md](README.md)

## Where it's used
Every morning and every night. The player steps out of their own room into
this corridor. Six classmates' doors line it, and the far double doors lead
to the main school building.

## Mood
A quiet, upscale **hotel corridor**: carpet, warm downlights, identical
doors. Comfortable, but too identical, too silent, and the doors only lock
from the inside.

## Camera
* One-point perspective. **Vanishing point (640, 330).**
* The player stands just outside their own door (behind the camera), looking
  down the corridor. About 2.8 m wide and 2.7 m tall; far end about 20 m away.

## Composition, back to front
1. **Far end** (centred, roughly x 540–740, y 250–440): **double doors** in
   cream-painted steel, each with a small square **wired-glass window** showing
   the brighter main hallway beyond. A green exit sign above them, unlit
   during the day.
2. **Ceiling:** warm-white **round recessed downlights** every 3 m (4–5
   visible), each casting a soft pool of light on the carpet below. Light
   colour: warm white `#FFF4E0`, not orange.
3. **Side walls:** cream `#F3ECE6` with a slightly darker band at the bottom
   (skirting). Small identical **wall sconces** between doors.
4. **Doors:** identical warm-grey `#D5CDBF` steel doors with two vent grilles
   near the top and a lever handle, matching the door in `Room.png`. Each has
   a **blank white nameplate** at eye level; the game writes the names.
5. **Floor:** a **dark burgundy-brown carpet runner** `#5E3A3C` with a thin
   lighter border down the middle, over a pale floor at the edges.
6. **Camera:** one white dome camera on the ceiling near the top-left (inside
   box (110, 40, 90, 60)), **pink lens**.

## Doors (hotspots, must fit inside these boxes)

| # | Box (x, y, w, h) | Whose room | Result |
| --- | --- | --- | --- |
| L1 | (30, 140, 180, 500) | Kaede | locked |
| L2 | (250, 210, 110, 330) | Kyoko | locked |
| L3 | (390, 255, 70, 215) | Mondo | locked |
| R1 | (1070, 140, 180, 500) | Daichi | locked |
| R2 | (920, 210, 110, 330) | Toko | locked |
| R3 | (820, 255, 70, 215) | Leon | locked |
| END | (560, 270, 160, 170) | double doors | → Main hallway |
| — | bottom edge | behind camera | → Your dorm room |

These boxes are **the same as in `hall_main`** on purpose: both hallways
share one layout, so you can reuse the perspective grid.

## Avoid
* Different-looking room doors (they must be identical; the nameplates are
  the only difference). Pink. People. Readable text.

## Variants
* `hall_dorm_blur`
* `hall_dorm_night`: downlights **off**. Near-black blue-grey. The green exit
  sign over the END doors is lit. A thin warm line of light under two or three
  of the doors (some people are still awake). Camera lens pink.
* `hall_dorm_close`: cream wall with one sconce, soft warm light.
