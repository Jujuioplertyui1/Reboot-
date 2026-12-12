# `hall.png` — The Auditorium

**Priority 2** · Shared rules: [README.md](README.md)

## Where it's used
The entrance ceremony, where all 19 students meet and the headmaster PROCTOR
appears on the giant screen. Later, the first motive is announced here. Also
a Free Time location, and the home of Kaede's route (the grand piano). During
the prologue, **15 classmates stand here at once**: two rows on the stage and
a group either side of the seats (`CROWD` in `game/script.rpy`).

## Mood
A theatre built to impress, far too big for 19 people. House lights half on.
Grand, expensive, and hollow: a stage set waiting for its show.

## Camera
Front-on to the stage, from the middle of the seating, eye level. Horizon y 330.

## Composition, back to front
1. **Proscenium arch** framing the stage: cream plaster with simple gilded
   trim.
2. **Curtains:** heavy **deep burgundy / oxblood** velvet `#5C1A22`, gathered
   at both sides of the stage (x 140–360 and 920–1140), with soft fold
   highlights. Not bright red, not pink.
3. **Giant screen** (box (430, 110, 420, 250)): a huge black screen in a thin
   steel frame, hanging centred above the stage. PROCTOR appears on it.
4. **Stage:** polished dark wood floor, front edge at y ≈ 500, a low step at
   the front.
5. **Podium** (box (590, 360, 100, 70)): a dark wood lectern, centre stage,
   with a **small pink light** on its front panel and a short microphone.
6. **Grand piano** (box (128, 398, 268, 98)): a black concert grand at stage
   left, side-on with the keyboard facing centre stage, lid closed, a bench
   in front. Kaede stands just to its right (feet at (430, 492)), so keep
   that patch of stage clear. A padlock through the lid is a nice touch but
   optional: the story unlocks it later, and no second image is needed.
7. **Lighting rig:** two spotlight cones from the ceiling falling on the stage
   (pale, almost invisible during the day).
8. **Seating** (y 520–720): rows of **dark charcoal theatre seats**, drawn as
   simple, low-detail shapes. People stand on the stage and on top of this
   area, so keep it plain.

## Hotspots

| Hotspot | Box (x, y, w, h) |
| --- | --- |
| Giant screen | (430, 110, 420, 250) |
| Podium | (590, 360, 100, 70) |
| Grand piano | (128, 398, 268, 98) |
| Exit | bottom edge (doors behind camera) → Main hallway |

## Avoid
Busy seat detail. Bright red or pink curtains. Banners or text. People.

## Variants
* `hall_blur`
* `hall_dark`: house lights **off**, everything near-black except **one hard
  white spotlight** on the podium. Used for PROCTOR's entrance.
* `hall_close`: the burgundy curtain filling the frame, soft folds.
