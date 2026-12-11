# `gym.png` — Gym

**Priority 3** · Shared rules: [README.md](README.md)

## Where it's used
Free Time location (Mondo, Mika, Leon, Ibuki and Sayaka). The scoreboard's
two teams, pink and cyan, become important later.

## Mood
Big, echoing and a little cold. Harsh white overhead lights, the squeak of a
sprung floor, nobody playing.

## Camera
Front-on, standing at the edge of the court near the half-way line.
Horizon y 330.

## Composition, back to front
1. **Back wall:** pale grey-blue painted block wall `#B8C0C6`, padded blue-grey
   mats along the bottom metre.
2. **Scoreboard** (box (466, 36, 228, 88)): a black scoreboard high on the
   centre of the back wall. **Two team panels: left pink `#FF2E93`, right cyan
   `#2EE6E6`**, both showing a blank score (the game can write numbers). This
   is the only pink and cyan in the room.
3. **Basketball hoop** (box (820, 110, 190, 320)): white backboard, orange rim,
   white net, on a wall-mounted arm.
4. **Bleachers** (box (20, 250, 360, 180)): pulled-out **wooden bleachers** on
   the left side, four or five rows.
5. **Weights rack** at the far right: dumbbells on a black rack.
6. **Floor:** honey-coloured **sprung wood court** from y 430 down, glossy, with
   white court lines: the **centre circle** visible at about (640, 610) and the
   half-way line running toward the camera.
7. **Ceiling:** exposed steel trusses with caged industrial lamps (white).

## Hotspots

| Hotspot | Box (x, y, w, h) |
| --- | --- |
| Scoreboard | (466, 36, 228, 88) |
| Hoop | (820, 110, 190, 320) |
| Bleachers | (20, 250, 360, 180) |
| Exit | bottom edge → Main hallway |

## Avoid
Balls scattered everywhere (one ball by the bleachers is fine). Any pink or
cyan except the scoreboard panels.

## Variants
* `gym_blur`
* `gym_close`: the padded wall mats and block wall.
