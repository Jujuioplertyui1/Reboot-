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
## Rooms come from tools/make_bgs.py, which also writes images/bg/layout.json:
## for each room its horizon, where people can stand, the clickable things and
## the doors. A stand point is [x, y] (feet on the floor, in screen pixels), or
## [x, y, h] for somebody up on the stage, where h is their height on screen.
## Otherwise nobody sets a size: people further back are drawn smaller,
##     height on screen = k * (y - horizon)
## which is the same camera the background was rendered with, so a figure is
## always the size the room says it should be.
##
## The list of stands is in order of preference: the first person in a room
## gets the first spot. "fav" gives someone their own spot in a room and takes
## the generic spots that would overlap them out of use. The hall also has
## "crowd": a row on the stage and a row in front of it, for the prologue.
##
## "seated" is for someone painted into a second version of the background
## (Kaede at the piano: bg hall_kaede). While they're in the room the game
## shows that version, lays their cut-out exactly over them (seated_spot), so
## they can be outlined and dimmed like anyone else, keeps the stands that
## would block them free, and hides the things they're in front of. When you
## walk up to them, the plain background comes back: they've got up to talk.
##
## In developer mode, press Shift+P in a room to drag the stand points around
## and print the new list (see stand_editor below).
##
## In scenes:
##   show kaede figure at stand(*fav_stand("kaede", "hall"))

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
        """horizon, k, stands, spots, exits, fav (and crowd) for a room."""
        base = ROOM_LAYOUT.get(room) or {"horizon": 300, "k": 1.0645, "stands": [[640, 600]]}
        edited = (getattr(store, "stand_edit", None) or { }).get(room) if config.developer else None
        if edited:
            base = dict(base)
            base["stands"] = [list(p) for p in edited]
        return base

    def stand_height(y, room=None, h=None):
        """On-screen height of a standing person whose feet are at y (or h,
        for a stand point that gives its own height)."""
        if h:
            return float(h)
        lay = room_layout(room)
        return max(60.0, lay.get("k", 1.0645) * (y - lay.get("horizon", 300)))

    def stand_zoom(y, room=None, h=None):
        return stand_height(y, room, h) / FIGURE_REF_H

    def _pt(p):
        return (int(p[0]), int(p[1]), (int(p[2]) if len(p) > 2 else None))

    def fav_stand(tag, room):
        """(x, y, room, h): somebody's own spot in a room, for stand()."""
        p = room_layout(room).get("fav", { }).get(tag)
        if p is None:
            p = room_layout(room)["stands"][0]
        x, y, h = _pt(p)
        return (x, y, room, h)

    def place_people(room, tags, avoid=()):
        """[(tag, x, y, h)] for everyone in a room, back to front. Stands whose
        person would cover a box in `avoid` (x0, y0, x1, y1) aren't used."""
        lay = room_layout(room)
        free = [_pt(p) for p in lay.get("stands", [ ])]
        for x0, y0, x1, y1 in avoid:
            for p in list(free):
                ph = stand_height(p[1], room, p[2])
                if p[0] + 0.23 * ph > x0 and p[0] - 0.23 * ph < x1 and p[1] - ph < y1 and p[1] > y0:
                    free.remove(p)
        favs = lay.get("fav", { })
        placed = [ ]
        rest = [ ]
        for t in tags:
            if t in favs:
                x, y, h = _pt(favs[t])
                placed.append((t, x, y, h))
                ## Take out any spot whose person would overlap theirs.
                fh = stand_height(y, room, h)
                for p in list(free):
                    ph = stand_height(p[1], room, p[2])
                    if abs(p[0] - x) < 0.23 * (fh + ph) and p[1] - ph < y and y - fh < p[1]:
                        free.remove(p)
            else:
                rest.append(t)
        for i, t in enumerate(rest):
            if free:
                x, y, h = free.pop(0)
            else:
                x, y, h = 200 + (i * 220) % 880, 560, None
            placed.append((t, x, y, h))
        placed.sort(key=lambda p: (p[2] if p[3] is None else 0))
        return placed

    def crowd_points(room="hall"):
        return [_pt(p) for p in room_layout(room).get("crowd", [ ])]

    def room_rect(room, sid, kind="spots"):
        r = room_layout(room).get(kind, { }).get(sid)
        if r is None:
            return (0, 0, 0, 0)
        if isinstance(r, dict):
            r = r["rect"]
        return tuple(int(v) for v in r)

    def figure_spot(tag, x, y, room, label=None, hint=None, pose=0, shade=None, h=None):
        """A clickable person standing at (x, y) in `room`. `shade` draws them
        as a flat silhouette in that colour (someone you haven't met yet)."""
        return Spot(tag, label or CAST_BY_TAG[tag].name, img=tag, pos=(x, y),
            zoom=stand_zoom(y, room, h), hint=hint, figure=True, pose=pose, shade=shade)

    def solid(color):
        """A matrixcolor that paints everything one flat colour (alpha kept):
        for silhouettes and outlines."""
        return ColorizeMatrix(color, color)

    def figure_art(spot):
        """A figure spot's picture at its zoom, before any hover effect."""
        d = getattr(spot, "art", None) or room_figure(spot.img, spot.pose)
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

    def figure_height(spot):
        """How tall a figure spot is on screen."""
        art = getattr(spot, "art", None)
        if art:
            return renpy.image_size(art)[1] * spot.zoom
        return FIGURE_REF_H * spot.zoom

    def seated_in(room):
        """{tag: {"bg", "art", "pos", "covers"}} for a room (see the top)."""
        return room_layout(room).get("seated", { }) if room else { }

    def seated_spot(tag, room):
        s = seated_in(room)[tag]
        return Spot(tag, CAST_BY_TAG[tag].name, img=tag, pos=tuple(s["pos"]), zoom=1.0,
            figure=True, art=s["art"], baked=True)

    def seated_box(tag, room):
        """(x0, y0, x1, y1) of a seated person on screen."""
        s = seated_in(room)[tag]
        w, h = renpy.image_size(s["art"])
        x, y = s["pos"]
        return (x - w / 2.0, y - h, x + w / 2.0, y)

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
            if not getattr(s, "baked", False):
                parts.append(Transform(contact_shadow(s), pos=s.pos, anchor=(0.5, 0.5)))
            fig = figure_art(s)
            if dim:
                fig = Transform(fig, matrixcolor=BrightnessMatrix(-dim) * SaturationMatrix(1.0 - dim))
            parts.append(Transform(fig, pos=s.pos, anchor=(0.5, 1.0)))
        return Fixed(*parts, xysize=(config.screen_width, config.screen_height))


init -3 python:
    import json as _json

    def _load_room_layout():
        try:
            f = renpy.open_file("images/bg/layout.json")
            try:
                return _json.loads(f.read().decode("utf-8"))
            finally:
                f.close()
        except Exception:
            return { }

    ## room -> layout, written by tools/make_bgs.py next to the backgrounds.
    ROOM_LAYOUT = _load_room_layout()


init 1 python:
    ## tag -> [file, ...], read once at startup (after the cast is defined).
    FIGURE_FILES = _scan_figures()

    ## `show kaede figure` (and figure2, ... for extra poses) for everyone.
    for _e in CAST:
        renpy.image((_e.tag, "figure"), room_figure(_e.tag, 0))
        for _i in range(1, len(FIGURE_FILES.get(_e.tag, [ ]))):
            renpy.image((_e.tag, "figure%d" % (_i + 1)), room_figure(_e.tag, _i))


## Someone standing in the current room at (x, y): sized by perspective.
transform stand(x=640, y=600, room=None, h=None):
    anchor (0.5, 1.0) pos (x, y)
    zoom stand_zoom(y, room or store.ft_loc, h)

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
## and to game/stand_points.txt; copy it into the room's stand() calls in
## tools/make_bgs.py so the next render keeps it.

default stand_edit = { }

init python:

    def stand_editor_points(room):
        pts = store.stand_edit.get(room)
        if pts is None:
            pts = [list(p) for p in (ROOM_LAYOUT.get(room) or room_layout(room)).get("stands", [ ])]
            store.stand_edit[room] = pts
        return pts

    class StandDragged(object):
        def __init__(self, room, i):
            self.room = room
            self.i = i
        def __call__(self, drags, drop):
            d = drags[0]
            pts = stand_editor_points(self.room)
            pts[self.i] = [int(d.x + d.w / 2), int(d.y + d.h)] + pts[self.i][2:]
            renpy.restart_interaction()
            return None

    def stand_editor_dump(room):
        pts = stand_editor_points(room)
        line = '"{}": {}'.format(room, _json.dumps(pts))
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
                    add Transform("images/characters/_placeholder/figure.png", zoom=stand_zoom(p[1], room, (p[2] if len(p) > 2 else None)), matrixcolor=TintMatrix(PINK)) xalign 0.5 yalign 1.0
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
