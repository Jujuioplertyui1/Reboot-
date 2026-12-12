# `dorm.png` — Your dorm room

**Priority 1** · Shared rules: [README.md](README.md)
**Direct model:** [`reference/Room.png`](reference/Room.png): same walls, door, lockers and bed style.

## Where it's used
The player wakes up here every morning of Chapter 1, explores it on Day 1,
and returns at night. During Free Time, clicking the bed lets them rest.

## Mood
Clean, institutional, anonymous: a business hotel crossed with a nice prison
cell. Someone prepared it for the player in advance, and it shows: the sheets
still have packet creases.

## Camera
Front-on to the back wall, like `Room.png`. Horizon y 330. The player is
standing just inside the room, near the far end of the bed.

## Composition, left to right
1. **Lockers** (far left, x 0–150, y 40–720): a tall **dark green-grey double
   locker** `#3B3F3A`, vent slits at the top, two long handles. Exactly as in
   `Room.png`.
2. **Bed** (x 36–446, y 320–560): **black metal-frame single bed** with a
   barred headboard against the left wall, white sheets pulled tight, two
   white pillows. Packet creases visible on the sheet.
3. **Shower door** (x 466–544, y 146–344): a narrow **frosted-glass** door
   with a thin steel frame, set into the back wall.
4. **Desk** (centre, x 560–760, top surface at y ≈ 390): small light-wood desk
   and a plain chair pushed in. On it, a slim **tablet (the e-Handbook)** whose
   screen **glows pink**, inside box (590, 320, 120, 72). This is the only
   bright pink in the room.
5. **Wall monitor** (box (556, 56, 168, 98)): a black flat screen mounted high
   on the back wall above the desk, with a tiny pink standby light.
6. **Window** (box (840, 110, 210, 246)): window-shaped recess on the back
   wall, completely covered by **two bolted steel plates** (thick hex bolts at
   the corners, welded seam).
7. **Door** (box (1086, 146, 168, 340)): **beige steel door with two vent
   grilles and a lever handle**, exactly like `Room.png`. A **blank white
   nameplate** at (1112, 176, 116, 44); the game writes the player's name.
8. **Floor:** glossy pale mint-grey `#CFDCD8` vinyl. Walls cream `#F3ECE6`
   with a warm-grey skirting board.

## Hotspots

| Hotspot | Box (x, y, w, h) | Does |
| --- | --- | --- |
| Door | (1086, 146, 168, 340) | → Dorm hallway |
| Nameplate | (1112, 176, 116, 44) | look (shows your name) |
| e-Handbook on desk | (590, 320, 120, 72) | look (rules) |
| Bed | (36, 320, 410, 240) | look / rest |
| Wall monitor | (556, 56, 168, 98) | look |
| Window | (840, 110, 210, 246) | look |
| Shower door | (466, 146, 78, 198) | look |

## Avoid
Personal items (posters, clothes, photos): the room is deliberately
anonymous. Pink anywhere except the tablet and monitor light.

## Variants
* `dorm_blur`
* `dorm_night`: room lights off; cool blue-grey darkness; the monitor's
  standby light and the tablet glow are the only light sources, plus a thin
  line of corridor light under the door.
* `dorm_close`: the cream wall alone, like [`RoomBG.png`](reference/RoomBG.png).
* `dorm_memory`: the [`Roomglass.png`](reference/Roomglass.png) treatment
  (pale pastel wash, cream paper border).
