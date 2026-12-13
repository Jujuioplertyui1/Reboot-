## investigate.rpy ##############################################################
##
## Point-and-click rooms. Everything you can do in a room is something in the
## picture: a thing to look at, a person to walk up to, or a door.
##
## A room is a list of Spot()s laid over the current scene:
##   * a thing:   Spot("board", "Blackboard", rect=(x, y, w, h))
##   * a person:  figure_spot("kaede", x, y, "hall")           (bgchars.rpy)
##                or seated_spot("kaede", "hall"): someone painted into the
##                background (Kaede at the piano), outlined on hover
##   * a door:    Spot("hall", "Auditorium", rect=..., exit=True)
##                exits return "go:<id>"; edge="bottom" draws the way out as
##                an arrow along the bottom of the screen instead of a door.
## room_spots_from_layout() builds things and doors straight from the room's
## entry in images/bg/layout.json, so they always match the background.
##
## Typical loop (see script.rpy):
##
##     label room_loop:
##         call screen investigate(MY_SPOTS, looked_at, title="CLASS 1-A")
##         if _return.startswith("go:"):
##             jump next_scene
##         $ looked_at.add(_return)
##         call expression "room_" + _return
##         jump room_loop

init -2 python:

    class Spot(object):
        """One clickable thing in a room. Static data, safe to keep in saves."""

        def __init__(self, id, label, rect=None, img=None, pos=None, zoom=1.0, hint=None, hidden=False,
                figure=False, pose=0, shade=None, exit=False, edge=None, who=None, locked=False,
                art=None, baked=False):
            self.id = id
            self.label = label
            self.rect = rect        ## (x, y, w, h) for an area hotspot
            self.img = img          ## or a displayable (or a cast tag) drawn and clicked directly
            self.pos = pos          ## bottom-centre position for img spots
            self.zoom = zoom
            self.hint = hint        ## a second line under the name, rarely needed
            self.hidden = hidden    ## not shown (e.g. unlocked later)
            self.figure = figure    ## a classmate standing in the room (bgchars.rpy)
            self.pose = pose        ## which of their room poses
            self.shade = shade      ## draw the figure as a flat silhouette in this colour
            self.exit = exit        ## a door or a way out: returns "go:<id>"
            self.edge = edge        ## "bottom": the way back, drawn as an arrow at the screen edge
            self.who = who or [ ]   ## for doors: cast tags in the room behind it
            self.locked = locked    ## for doors: shut (still clickable, for a line about it)
            self.art = art          ## for figures: this picture instead of their room pose
            self.baked = baked      ## for figures: already painted into the background

    def visible_spots(spots):
        return [s for s in spots if not s.hidden]

    def spots_seen(spots, seen):
        return len([s for s in visible_spots(spots) if s.id in seen and not s.exit and not s.figure])

    def spot_result(s):
        return ("go:" + s.id) if s.exit else s.id

    def room_things(room, labels, hidden=()):
        """Spots for the things listed in a room's layout. `labels` maps a
        layout id to its name; anything not named is left out."""
        out = [ ]
        for sid, name in labels.items():
            out.append(Spot(sid, name, rect=room_rect(room, sid), hidden=(sid in hidden)))
        return out

    def room_exits(room, labels=None, locked=(), who=None):
        """Door spots from a room's layout. `labels` overrides the names
        painted in the layout; `who` maps an exit id to the people inside."""
        out = [ ]
        for sid, ex in sorted(room_layout(room).get("exits", { }).items()):
            out.append(Spot(sid, (labels or { }).get(sid, ex.get("label", sid.upper())),
                rect=tuple(ex["rect"]), exit=True, edge=ex.get("edge"),
                who=(who or { }).get(sid), locked=(sid in locked)))
        return out

    def spot_image(spot):
        """The displayable for an img spot. A cast tag becomes its sprite."""
        img = spot.img
        if isinstance(img, str) and img in CAST_BY_TAG:
            if has_sprite_art(img):
                img = sprite_raw(img, "neutral")
            else:
                img = placeholder_sprite(img, labels=False)
        return img

    def tip_position(spot):
        """Where the name tag for a hovered spot goes: over a person's head,
        above a door, or beside a thing."""
        if spot.figure:
            top = spot.pos[1] - int(figure_height(spot)) - 12
            return (min(max(spot.pos[0], 140), 1140), max(12, top)), (0.5, 1.0 if top > 80 else 0.0)
        if spot.rect is None:
            return (640, 24), (0.5, 0.0)
        x, y, w, h = spot.rect
        cx = min(max(x + w // 2, 160), 1120)
        if spot.edge == "bottom":
            return (cx, y - 6), (0.5, 1.0)
        if spot.exit or y + h // 2 >= 360:
            if y > 90:
                return (cx, y - 10), (0.5, 1.0)
        return (cx, y + h + 12), (0.5, 0.0)

    def who_line(spot):
        names = [CAST_BY_TAG[t].name.split(" ")[0] for t in spot.who if t in CAST_BY_TAG]
        if not names:
            return None
        return ", ".join(names)

    def reticle(color=PINK, thickness=4, arm=24):
        """Corner brackets that frame a hotspot, with a faint fill."""
        c = color
        bars = [
            Solid(c + "1c"),
            Transform(Solid(c), xysize=(arm, thickness), align=(0.0, 0.0)),
            Transform(Solid(c), xysize=(thickness, arm), align=(0.0, 0.0)),
            Transform(Solid(c), xysize=(arm, thickness), align=(1.0, 0.0)),
            Transform(Solid(c), xysize=(thickness, arm), align=(1.0, 0.0)),
            Transform(Solid(c), xysize=(arm, thickness), align=(0.0, 1.0)),
            Transform(Solid(c), xysize=(thickness, arm), align=(0.0, 1.0)),
            Transform(Solid(c), xysize=(arm, thickness), align=(1.0, 1.0)),
            Transform(Solid(c), xysize=(thickness, arm), align=(1.0, 1.0)),
        ]
        return Fixed(*bars)

    def door_glow(color):
        """A door's hover: a soft wash over the doorway and a bright sill."""
        return Fixed(
            Solid(color + "22"),
            Transform(Solid(color), xysize=(1.0, 4), yalign=1.0),
            Transform(Solid(color + "aa"), xysize=(4, 1.0), xalign=0.0),
            Transform(Solid(color + "aa"), xysize=(4, 1.0), xalign=1.0),
        )


## Hover pulse for the brackets: they snap in slightly larger, then breathe.
transform reticle_pulse:
    zoom 1.06 alpha 0.0
    easeout 0.12 zoom 1.0 alpha 1.0
    block:
        linear 0.5 alpha 0.75
        linear 0.5 alpha 1.0
        repeat

## Clickable images: lift and brighten on hover.
transform spot_img_hover:
    on idle:
        easein 0.12 yoffset 0 matrixcolor BrightnessMatrix(0.0)
    on hover:
        easeout 0.12 yoffset -10 matrixcolor BrightnessMatrix(0.12)

transform hud_in:
    alpha 0.0 xoffset -30
    easeout 0.2 alpha 1.0 xoffset 0

transform spot_tag_in:
    alpha 0.0 yoffset 6
    easeout 0.1 alpha 1.0 yoffset 0

## The small arrow on every way out: it drifts the way you'd walk.
transform exit_marker(dy=-1):
    alpha 0.55
    block:
        ease 0.8 yoffset 5 * dy alpha 0.9
        ease 0.8 yoffset 0 alpha 0.55
        repeat


screen investigate(spots, seen=(), title=None, sub=None, room=None, show_count=False, count_label=_("CHECKED")):

    modal True
    zorder 20

    default tip = None

    ## The spots ---------------------------------------------------------------
    for s in visible_spots(spots):

        if s.figure and getattr(s, "baked", False):
            ## Someone painted into the background (Kaede at the piano): their
            ## cut-out sits exactly on top of them, so hovering outlines them.
            imagebutton:
                idle spot_figure(s)
                hover spot_figure(s, True)
                pos s.pos anchor (0.5, 1.0)
                focus_mask True
                hovered SetScreenVariable("tip", s)
                unhovered SetScreenVariable("tip", None)
                hover_sound "audio/sfx_hover.wav"
                activate_sound "audio/sfx_select.wav"
                action Return(s.id)

        elif s.figure:
            ## A classmate standing in the room (bgchars.rpy): a soft shadow at
            ## their feet, an outline when hovered.
            add contact_shadow(s) pos s.pos anchor (0.5, 0.5)
            imagebutton:
                idle At(spot_figure(s), figure_breathe(figure_phase(s.id)))
                hover At(spot_figure(s, True), figure_breathe(figure_phase(s.id)))
                pos s.pos anchor (0.5, 1.0)
                focus_mask True
                hovered SetScreenVariable("tip", s)
                unhovered SetScreenVariable("tip", None)
                hover_sound "audio/sfx_hover.wav"
                activate_sound "audio/sfx_select.wav"
                action Return(s.id)
                at figure_hover_lift

        elif s.img is not None:
            imagebutton:
                idle Transform(spot_image(s), zoom=s.zoom)
                hover Transform(spot_image(s), zoom=s.zoom)
                pos s.pos anchor (0.5, 1.0)
                focus_mask True
                hovered SetScreenVariable("tip", s)
                unhovered SetScreenVariable("tip", None)
                hover_sound "audio/sfx_hover.wav"
                activate_sound "audio/sfx_select.wav"
                action Return(s.id)
                at spot_img_hover

        elif s.exit and s.edge == "bottom":
            ## The way back: an arrow along the bottom edge, always visible.
            $ x, y, w, h = s.rect
            button:
                pos (x, y) xysize (w, h)
                background None
                hover_background Fixed(Transform(Solid(CYAN + "30"), yalign=1.0, ysize=6))
                hovered SetScreenVariable("tip", s)
                unhovered SetScreenVariable("tip", None)
                hover_sound "audio/sfx_hover.wav"
                activate_sound "audio/sfx_select.wav"
                action Return(spot_result(s))
                vbox:
                    align (0.5, 1.0) yoffset -10
                    spacing -6
                    text "{font=[FONT_SYMBOL]}▼{/font}" size 26 color CYAN xalign 0.5 outlines [(2, INK, 0, 0)] substitute True at exit_marker(1)

        elif s.exit:
            ## A door: its sign is painted on the background; a small arrow
            ## at the sill says you can go through.
            $ x, y, w, h = s.rect
            $ col = PAPER_DIM if s.locked else CYAN
            button:
                pos (x, y) xysize (w, h)
                background None
                hover_background door_glow(col)
                hovered SetScreenVariable("tip", s)
                unhovered SetScreenVariable("tip", None)
                hover_sound "audio/sfx_hover.wav"
                activate_sound "audio/sfx_select.wav"
                action Return(spot_result(s))
            if not s.locked:
                text "{font=[FONT_SYMBOL]}▲{/font}" size 20 color CYAN outlines [(2, INK, 0, 0)] substitute True:
                    pos (x + w // 2, y + h - 8) anchor (0.5, 1.0)
                    at exit_marker(-1)

        else:
            $ x, y, w, h = s.rect
            button:
                pos (x, y) xysize (w, h)
                background None
                hover_background At(reticle(YELLOW if s.id in seen else PINK), reticle_pulse)
                hovered SetScreenVariable("tip", s)
                unhovered SetScreenVariable("tip", None)
                hover_sound "audio/sfx_hover.wav"
                activate_sound "audio/sfx_select.wav"
                action Return(spot_result(s))

            if s.id in seen:
                text "{font=[FONT_SYMBOL]}✓{/font}" size 16 color YELLOW outlines [(2, INK, 0, 0)] substitute True:
                    pos (x + 8, y + 6)

    ## HUD: where you are, and a way into the menu ------------------------------
    if title:
        frame:
            style "inv_hud"
            at hud_in
            hbox:
                spacing 18
                text title style "inv_hud_title"
                if sub:
                    text sub style "inv_hud_hint" substitute False

    if show_count:
        frame:
            style "inv_count"
            at hud_in
            text "{} {}/{}".format(__(count_label), spots_seen(spots, seen), len([s for s in visible_spots(spots) if not s.exit and not s.figure])) style "inv_count_text" substitute False

    use hud_menu_chip

    ## What's under the cursor.
    if tip is not None:
        $ tip_xy, tip_anchor = tip_position(tip)
        $ tip_who = who_line(tip) if tip.exit else None
        frame:
            style ("inv_tip_exit" if tip.exit else "inv_tip")
            pos tip_xy anchor tip_anchor
            at spot_tag_in
            vbox:
                xalign 0.5
                if tip.exit and not tip.locked:
                    text ("{font=" + FONT_SYMBOL + "}" + ("▼" if tip.edge == "bottom" else "▲") + "{/font}  " + tip.label.upper()) style "inv_tip_title" substitute False
                else:
                    text tip.label.upper() style "inv_tip_title" substitute False
                if tip.exit and tip.locked:
                    text _("Locked") style "inv_tip_hint"
                elif tip_who:
                    text tip_who style "inv_tip_hint" substitute False
                elif tip.hint:
                    text tip.hint style "inv_tip_hint" substitute False

    ## Developer mode: drag where people stand in this room (bgchars.rpy).
    if room and config.developer:
        key "shift_K_p" action Show("stand_editor", room=room)


## A small menu button for screens where the dialogue box (and its quick menu)
## is hidden: exploring a room, picking a door.
screen hud_menu_chip():
    button:
        style "hud_menu_chip"
        action ShowMenu("save")
        hover_sound "audio/sfx_hover.wav"
        text "MENU" style "hud_menu_chip_text"


style spot_tag is frame
style spot_tag_text is default
style inv_hud is frame
style inv_hud_title is default
style inv_hud_hint is default
style inv_count is frame
style inv_count_text is default
style inv_tip is frame
style inv_tip_exit is inv_tip
style inv_tip_title is default
style inv_tip_hint is default
style hud_menu_chip is button
style hud_menu_chip_text is default

style spot_tag:
    background ui_frame("chip", (20, 6, 20, 6), YELLOW, INK)
    padding (12, 2, 14, 4)

style spot_tag_text:
    font FONT_UI
    size 17
    color INK

style inv_hud:
    xpos 0 ypos 22
    background ui_frame("chip", (20, 6, 20, 6), INK, None, fill_alpha=0.82)
    padding (26, 6, 30, 8)

style inv_hud_title:
    font FONT_DISPLAY
    size 26
    color PAPER
    kerning 1.5

style inv_hud_hint:
    font FONT_UI
    size 17
    kerning 1
    color PAPER_DIM
    yalign 0.6

style inv_count:
    xpos 0 ypos 72
    background ui_frame("chip", (20, 6, 20, 6), PAPER, None, fill_alpha=0.92)
    padding (24, 3, 22, 5)

style inv_count_text:
    font FONT_UI
    size 17
    color INK

style inv_tip:
    background ui_frame("chip", (20, 6, 20, 6), PINK, INK, offset=INK, offset_xy=(6, 5))
    padding (26, 6, 30, 9)

style inv_tip_exit:
    background ui_frame("chip", (20, 6, 20, 6), CYAN, INK, offset=INK, offset_xy=(6, 5))

style inv_tip_title:
    font FONT_DISPLAY
    size 30
    color INK
    xalign 0.5

style inv_tip_hint:
    font FONT_UI
    size 18
    color INK
    xalign 0.5

style hud_menu_chip:
    xalign 1.0 ypos 22
    background ui_frame("chip", (20, 6, 20, 6), INK, None, fill_alpha=0.82)
    hover_background ui_frame("chip", (20, 6, 20, 6), PINK, None)
    padding (26, 6, 26, 8)

style hud_menu_chip_text:
    font FONT_UI
    size 18
    kerning 2
    color PAPER_DIM
    hover_color INK
