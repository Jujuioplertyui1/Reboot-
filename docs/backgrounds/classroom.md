# `classroom.png` — Classroom 1-A

**Priority 2** · Shared rules: [README.md](README.md)

## Where it's used
The first room of the game: the player wakes face-down on a desk here and
clicks around before the headmaster's announcement. Later it's a Free Time
location.

## Mood
An ordinary Japanese high-school classroom at 8 AM, but sealed. Fluorescent
tubes are on; **one tube is a shade darker than the rest** (it flickers in
game). The quiet of a room that should be full of people.

## Camera
Front-on to the **front wall**. The player stands in the centre aisle near the
back of the room, so the **classroom door is behind the camera** and not
visible. Horizon y 330.

## Composition, back to front
1. **Front wall:** pale green-grey `#D8DED6` upper wall, wood skirting.
2. **Blackboard** (box (376, 116, 528, 230)): dark green-slate board in a
   light-wood frame, a chalk tray with two chalk sticks and an eraser.
   **Leave the board surface blank**; the game writes messages on it.
3. **Teacher's lectern** in front of the board, centred, low, simple.
4. **Side windows** at both edges, angled toward camera. Each is covered by
   **two bolted steel plates** with thick hex bolts and welded seams.
   * Left window: box (30, 88, 260, 314).
   * Right window: box (990, 88, 260, 314). Here there's a **hairline gap**
     between the two plates, and a thin line of **cold white light** leaks
     through it.
5. **Security camera** (box (286, 24, 92, 62)): white camera on a ceiling
   bracket in the upper-left corner, angled down at the desks, **pink lens**.
6. **Wall monitor** (box (924, 34, 152, 92)): black flat screen hanging from a
   short ceiling pole in the upper-right, tiny pink standby light.
7. **Ceiling:** fluorescent tube fittings in two rows (white light).
8. **Desks:** standard school desks with steel legs, in **three receding rows**
   filling y 460–720 (5 / 5 / 4 desks), chairs tucked in, all perfectly
   aligned. Light wood tops `#CB9A6A`.
9. **Your desk** (box (672, 600, 190, 120)): the front-row desk nearest the
   camera, right of centre. Its chair is pushed back at an angle (someone was
   slumped here) and the top has a small scuff.

## Hotspots

| Hotspot | Box (x, y, w, h) |
| --- | --- |
| Left window | (30, 88, 260, 314) |
| Right window (light leak) | (990, 88, 260, 314) |
| Blackboard | (376, 116, 528, 230) |
| Security camera | (286, 24, 92, 62) |
| Wall monitor | (924, 34, 152, 92) |
| Your desk | (672, 600, 190, 120) |
| Exit | bottom edge (door behind camera) → Main hallway |

## Avoid
A visible door. Writing on the board. Bags, books or personal items on the
other desks (the room has been emptied). Pink beyond the camera lens and
monitor light.

## Variants
* `classroom_blur`
* `classroom_close`: the pale green-grey wall with a slice of the board's
  wooden frame at one edge.
