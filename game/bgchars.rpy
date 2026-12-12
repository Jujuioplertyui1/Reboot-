## bgchars.rpy #################################################################
##
## Background characters: classmates standing around a room, drawn full-body at
## the right size for where they stand. Hover one and they light up; click and
## you walk over to talk. Used by Free Time rooms and the prologue crowd.
##
## Art
## ---
##   images/characters/<tag>/<tag>_bg.png     room pose (full body, feet at the
##                                            bottom edge, ~640px tall)
##   images/characters/<tag>/<tag>_bg2.png    optional extra poses (bg3, ...);
##                                            the game picks one per day
## Make them from a flat-background drawing with:
##   python3 tools/cutout.py Background_kaede_1.png kaede bg
## Anyone without a room pose stands in as a mannequin in their colour.
##
## Positioning
## -----------
## Each room lists where people stand: (x, y) is where their feet touch the
## floor, in screen pixels (1280x720). You never set a size: people further back
## (smaller y) are drawn smaller, using the room's horizon (eye level):
##     height on screen = PERSON_K * (y - horizon)
## so with the horizon at 330 someone standing at y 600 is ~290px tall.
## The list is in order of preference: the first person in a room gets the
## first spot. STAND_FAVOURITES gives someone their own spot in a room
## (Kaede by the piano), and takes the generic spot nearest to it out of use.
##
## In developer mode, press Shift+P in a Free Time room to drag the stand
## points around and print the new list (see stand_editor below).
##
## In scenes:
##   show kaede figure at stand(430, 492)          # Kaede standing in the room
##   show kaede figure as ft_partner at stand(...)  # (replacing her talk sprite)

define PERSON_K = 1.07

define ROOM_STANDS = {
    "classroom": {"horizon": 300, "stands": [(150, 560), (1130, 560), (395, 640), (890, 640), (640, 482)]},
    "hall":      {"horizon": 331, "stands": [(800, 488), (1010, 494), (300, 650), (1150, 600), (600, 490)]},
    "cafeteria": {"horizon": 330, "stands": [(180, 585), (1100, 585), (640, 588), (450, 690), (850, 690)]},
    "library":   {"horizon": 330, "stands": [(230, 560), (1050, 560), (470, 640), (820, 640), (640, 690)]},
    "gym":       {"horizon": 320, "stands": [(380, 470), (900, 470), (640, 560), (250, 650), (1050, 650)]},
    "garden":    {"horizon": 330, "stands": [(450, 520), (300, 620), (990, 625), (640, 690), (860, 520)]},
    "corridor":  {"horizon": 330, "stands": [(420, 600), (860, 600), (640, 520)]},
}

## Somebody's usual spot in a room.
define STAND_FAVOURITES = {
    ("kaede", "hall"): (430, 492),      ## by the piano
    ("kaede", "garden"): (840, 560),    ## on the fountain's edge
}

## Where a figure's art is less tall than the canvas (e.g. a sitting pose),
## scale it as if it were this many pixels of a standing person.
define FIGURE_REF_H = 640.0


init -1 python:

    def _scan_figures():
        found = { }
        files = renpy.list_files()
        for e in CAST:
            prefix = "images/characters/{0}/{0}_bg".format(e.tag)
            poses = sorted(f for f in files if f.startswith(prefix) and f.endswith(".png"))
            if poses:
                found[e.tag] = poses
        return found

    def has_figure_art(tag):
        return tag in FIGURE_FILES

    def figure_pose(tag, seed=0):
        """Which pose a character uses (changes from day to day if they have several)."""
        poses = FIGURE_FILES.get(tag)
        if not poses:
            return 0
        return seed % len(poses)

    def room_figure(tag, pose=0):
        """The full-body room figure for a cast tag: their art, or a mannequin
        tinted in their colour."""
        poses = FIGURE_FILES.get(tag)
        if poses:
            return poses[pose % len(poses)]
        e = CAST_BY_TAG.get(tag)
        return tinted("images/characters/_placeholder/figure.png", e.color if e else PAPER_DIM)

    def room_layout(room):
        base = ROOM_STANDS.get(room) or {"horizon": 330, "stands": [(640, 600)]}
        edited = store.stand_edit.get(room) if config.developer else None
        if edited:
            return {"horizon": base.get("horizon", 330), "stands": [tuple(p) for p in edited]}
        return base

    def stand_height(y, room=None):
        """On-screen height of a standing person whose feet are at y."""
        hz = room_layout(room).get("horizon", 330)
        return max(60.0, PERSON_K * (y - hz))

    def stand_zoom(y, room=None):
        return stand_height(y, room) / FIGURE_REF_H

    def place_people(room, tags):
        """[(tag, x, y)] for everyone in a room, back to front."""
        free = list(room_layout(room).get("stands", [ ]))
        placed = [ ]
        rest = [ ]
        for t in tags:
            fav = STAND_FAVOURITES.get((t, room))
            if fav:
                placed.append((t, fav[0], fav[1]))
                if free:
                    near = min(free, key=lambda p: (p[0] - fav[0]) ** 2 + (p[1] - fav[1]) ** 2)
                    free.remove(near)
            else:
                rest.append(t)
        for i, t in enumerate(rest):
            if free:
                x, y = free.pop(0)
            else:
                x, y = 160 + (i * 230) % 960, 600
            placed.append((t, x, y))
        placed.sort(key=lambda p: p[2])
        return placed

    def figure_spot(tag, x, y, room, label=None, hint=None, pose=0, shade=None):
        """A clickable person standing at (x, y) in `room`. `shade` draws them
        as a flat silhouette in that colour (someone you haven't met yet)."""
        return Spot(tag, label or CAST_BY_TAG[tag].name, img=tag, pos=(x, y),
            zoom=stand_zoom(y, room), hint=hint, figure=True, pose=pose, shade=shade)

    def solid(color):
        """A matrixcolor that paints everything one flat colour (alpha kept):
        for silhouettes and outlines."""
        return ColorizeMatrix(color, color)

    def figure_art(spot):
        """A figure spot's picture at its zoom, before any hover effect."""
        d = room_figure(spot.img, spot.pose)
        shade = getattr(spot, "shade", None)
        if shade:
            d = Transform(d, matrixcolor=solid(shade))
        return Transform(d, zoom=spot.zoom)

    def figure_outline(d, color, width=3):
        """d with a solid outline in `color`, for the hover state."""
        flat = Transform(d, matrixcolor=solid(color))
        ring = [ ]
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7), (0.7, 0.7)):
            ring.append(Transform(flat, xoffset=int(round(dx * width)), yoffset=int(round(dy * width))))
        return Fixed(*(ring + [Transform(d, matrixcolor=BrightnessMatrix(0.08))]), fit_first=True)

    def contact_shadow(spot):
        h = FIGURE_REF_H * spot.zoom
        return Transform("images/fx/contact_shadow.png", xysize=(int(h * 0.38), max(6, int(h * 0.075))))

    def spot_figure(spot, hover=False):
        """The displayable for a figure spot at its zoom (idle or hovered)."""
        d = figure_art(spot)
        if hover:
            return figure_outline(d, YELLOW, 3)
        return d

    def figure_phase(tag):
        """Offset for the breathing loop, so a room doesn't breathe in sync."""
        return (sum(ord(c) for c in tag) % 17) / 17.0 * 2.3

    def room_people(spots, exclude=None, dim=0.0):
        """Everyone in `spots` (figure spots) as one picture, to keep a room
        populated behind dialogue. `exclude` leaves someone out (the person
        you're talking to)."""
        parts = [ ]
        for s in spots:
            if not getattr(s, "figure", False) or s.id == exclude:
                continue
            parts.append(Transform(contact_shadow(s), pos=s.pos, anchor=(0.5, 0.5)))
            fig = figure_art(s)
            if dim:
                fig = Transform(fig, matrixcolor=BrightnessMatrix(-dim) * SaturationMatrix(1.0 - dim))
            parts.append(Transform(fig, pos=s.pos, anchor=(0.5, 1.0)))
        return Fixed(*parts, xysize=(config.screen_width, config.screen_height))


init 1 python:
    ## tag -> [file, ...], read once at startup (after the cast is defined).
    FIGURE_FILES = _scan_figures()

    ## `show kaede figure` (and figure2, ... for extra poses) for everyone.
    for _e in CAST:
        renpy.image((_e.tag, "figure"), room_figure(_e.tag, 0))
        for _i in range(1, len(FIGURE_FILES.get(_e.tag, [ ]))):
            renpy.image((_e.tag, "figure%d" % (_i + 1)), room_figure(_e.tag, _i))


## Someone standing in the current room at (x, y): sized by perspective.
transform stand(x=640, y=600, room=None):
    anchor (0.5, 1.0) pos (x, y)
    zoom stand_zoom(y, room or store.ft_loc)

## Idle "breathing" for room figures, so a full room doesn't look frozen.
transform figure_breathe(phase=0.0):
    yzoom 1.0
    pause phase
    block:
        ease 2.3 yzoom 1.008
        ease 2.3 yzoom 1.0
        repeat

transform figure_hover_lift:
    on idle:
        easein 0.12 yoffset 0
    on hover:
        easeout 0.12 yoffset -6


## Stand-point editor (developer mode only) -----------------------------------------
##
## In a Free Time room, Shift+P opens it. Drag the numbered markers; each shows
## a figure at the size that spot gives. "PRINT" writes the list to the console
## and to game/stand_points.txt, ready to paste into ROOM_STANDS.

default stand_edit = { }

init python:

    def stand_editor_points(room):
        pts = store.stand_edit.get(room)
        if pts is None:
            pts = [list(p) for p in (ROOM_STANDS.get(room) or room_layout(room)).get("stands", [ ])]
            store.stand_edit[room] = pts
        return pts

    class StandDragged(object):
        def __init__(self, room, i):
            self.room = room
            self.i = i
        def __call__(self, drags, drop):
            d = drags[0]
            pts = stand_editor_points(self.room)
            pts[self.i] = [int(d.x + d.w / 2), int(d.y + d.h)]
            renpy.restart_interaction()
            return None

    def stand_editor_dump(room):
        pts = stand_editor_points(room)
        line = '    "{}": {{"horizon": {}, "stands": [{}]}},'.format(
            room, room_layout(room).get("horizon", 330), ", ".join("({}, {})".format(*p) for p in pts))
        print(line)
        try:
            import os
            with open(os.path.join(config.gamedir, "stand_points.txt"), "a") as f:
                f.write(line + "\n")
        except Exception:
            pass
        renpy.notify(_("Stand points written to the console and stand_points.txt"))

screen stand_editor(room):
    modal True
    zorder 200
    $ pts = stand_editor_points(room)
    add Solid("#0008")
    draggroup:
        for i, p in enumerate(pts):
            drag:
                drag_name str(i)
                xpos p[0] - 60 ypos p[1] - 400
                xysize (120, 400)
                dragged StandDragged(room, i)
                droppable False
                fixed:
                    xysize (120, 400)
                    add Transform("images/characters/_placeholder/figure.png", zoom=stand_zoom(p[1], room), matrixcolor=TintMatrix(PINK)) xalign 0.5 yalign 1.0
                    text str(i + 1) font FONT_DISPLAY size 30 color YELLOW xalign 0.5 yalign 1.0 yoffset 30 outlines [(3, INK, 0, 0)]
    frame:
        xalign 0.5 ypos 20
        background Solid(INK + "ee")
        padding (24, 12, 24, 12)
        hbox:
            spacing 20
            text "STAND POINTS: [room!u]" font FONT_DISPLAY size 28 color PINK yalign 0.5
            textbutton "PRINT" action Function(stand_editor_dump, room) text_color YELLOW yalign 0.5
            textbutton "DONE" action Hide("stand_editor") text_color PAPER yalign 0.5
    key "game_menu" action Hide("stand_editor")
