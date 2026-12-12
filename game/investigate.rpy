## investigate.rpy ##############################################################
##
## Point-and-click investigation. It replaces multiple-choice "look at X" menus.
##
## A room is a list of Spot()s laid over the current scene:
##   * an area hotspot:  Spot("board", "Blackboard", rect=(x, y, w, h))
##   * a clickable image (a classmate in a crowd, a prop):
##                       Spot("kaede", "???", img=some_displayable, pos=(x, y))
##
## Hovering a spot draws pink corner brackets and names it; examined spots get
## a check tag. The screen returns the id of the spot that was clicked, or
## "exit" from the MOVE ON button (shown only when `exit` is a label string).
##
## Typical loop (see script.rpy):
##
##     label room_loop:
##         window hide
##         call screen investigate(MY_SPOTS, looked_at, exit=("LEAVE" if ok else None))
##         if _return == "exit":
##             jump next_scene
##         $ looked_at.add(_return)
##         call expression "room_" + _return
##         jump room_loop

init -2 python:

    class Spot(object):
        """One clickable thing in a room. Static data, safe to keep in saves."""

        def __init__(self, id, label, rect=None, img=None, pos=None, zoom=1.0, hint=None, hidden=False,
                figure=False, pose=0, shade=None):
            self.id = id
            self.label = label
            self.rect = rect        ## (x, y, w, h) for an area hotspot
            self.img = img          ## or a displayable (or a cast tag) drawn and clicked directly
            self.pos = pos          ## bottom-centre position for img spots
            self.zoom = zoom
            self.hint = hint        ## short line shown under the name on hover
            self.hidden = hidden    ## not shown or counted (e.g. unlocked later)
            self.figure = figure    ## a classmate standing in the room (bgchars.rpy)
            self.pose = pose        ## which of their room poses
            self.shade = shade      ## draw the figure as a flat silhouette in this colour

    def visible_spots(spots):
        return [s for s in spots if not s.hidden]

    def spots_seen(spots, seen):
        return len([s for s in visible_spots(spots) if s.id in seen])

    def spot_image(spot):
        """The displayable for an img spot. A cast tag becomes its sprite."""
        img = spot.img
        if isinstance(img, str) and img in CAST_BY_TAG:
            ## Real art if it exists, else the silhouette without its labels
            ## (the hover tag names them).
            if has_sprite_art(img):
                img = sprite_raw(img, "neutral")
            else:
                img = placeholder_sprite(img, labels=False)
        return img

    def tip_position(spot, top=False):
        """Where the name tag for a hovered spot goes: next to an area hotspot
        (below it if it's high on the screen, above it otherwise), or at the
        top centre for clickable people."""
        if top or spot.rect is None:
            return (640, 24), (0.5, 0.0)
        x, y, w, h = spot.rect
        cx = min(max(x + w // 2, 220), 1060)
        if y + h // 2 < 360:
            return (cx, y + h + 14), (0.5, 0.0)
        return (cx, y - 14), (0.5, 1.0)

    def reticle(color=PINK, thickness=5, arm=28):
        """Corner brackets that frame a hotspot, with a faint fill."""
        c = color
        bars = [
            Solid(c + "26"),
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


## Hover pulse for the brackets: they snap in slightly larger, then breathe.
transform reticle_pulse:
    zoom 1.08 alpha 0.0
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
    alpha 0.0 xoffset -40
    easeout 0.2 alpha 1.0 xoffset 0

transform spot_tag_in:
    alpha 0.0 yoffset 8
    easeout 0.12 alpha 1.0 yoffset 0


screen investigate(spots, seen, title=_("INVESTIGATION"), hint=_("Click anything that looks worth a closer look."), exit=None, show_count=True, tip_top=False, count_label=_("EXAMINED"), room=None):

    modal True
    zorder 20

    default tip = None

    ## The spots ---------------------------------------------------------------
    for s in visible_spots(spots):

        if getattr(s, "figure", False):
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

            ## Just a tick over their head (their name is on hover): rooms can
            ## be crowded, and full name tags would pile up.
            if s.id in seen:
                frame:
                    style "spot_tag"
                    pos (s.pos[0], max(70, s.pos[1] - int(FIGURE_REF_H * s.zoom) - 8)) anchor (0.5, 1.0)
                    text "{font=[FONT_SYMBOL]}✓{/font}" style "spot_tag_text" substitute True

        elif s.img is not None:
            ## A clickable picture (a classmate, a prop), anchored bottom-centre.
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

            if s.id in seen:
                frame:
                    style "spot_tag"
                    ## Above the head (sprites are ~700px tall before zoom).
                    pos (s.pos[0], max(70, s.pos[1] - int(700 * s.zoom) + 30)) anchor (0.5, 1.0)
                    text "{font=[FONT_SYMBOL]}✓{/font} [s.label!u]" style "spot_tag_text" substitute True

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
                action Return(s.id)

            if s.id in seen:
                frame:
                    style "spot_tag"
                    pos (x + 6, y + 6)
                    text "{font=[FONT_SYMBOL]}✓{/font}" style "spot_tag_text" substitute True

    ## HUD ----------------------------------------------------------------------
    frame:
        style "inv_hud"
        at hud_in
        vbox:
            spacing 2
            text title style "inv_hud_title"
            text hint style "inv_hud_hint"

    if show_count:
        frame:
            style "inv_count"
            at hud_in
            text "{} {}/{}".format(__(count_label), spots_seen(spots, seen), len(visible_spots(spots))) style "inv_count_text" substitute False

    ## What's under the cursor.
    if tip is not None:
        $ tip_xy, tip_anchor = tip_position(tip, tip_top)
        frame:
            style "inv_tip"
            pos tip_xy anchor tip_anchor
            at spot_tag_in
            vbox:
                text tip.label.upper() style "inv_tip_title" substitute False
                if tip.hint:
                    text tip.hint style "inv_tip_hint" substitute False
                elif tip.id in seen:
                    text _("Already checked. Click to look again.") style "inv_tip_hint"

    if exit:
        frame:
            style "inv_exit_frame"
            at transform:
                alpha 0.0 xoffset 80
                easeout 0.25 alpha 1.0 xoffset 0
            use juicy_button(exit, Return("exit"), primary=True)

    ## Developer mode: drag where people stand in this room (bgchars.rpy).
    if room and config.developer:
        key "shift_K_p" action Show("stand_editor", room=room)


style spot_tag is frame
style spot_tag_text is default
style inv_hud is frame
style inv_hud_title is default
style inv_hud_hint is default
style inv_count is frame
style inv_count_text is default
style inv_tip is frame
style inv_tip_title is default
style inv_tip_hint is default
style inv_exit_frame is frame

style spot_tag:
    background ui_frame("chip", (20, 6, 20, 6), YELLOW, INK)
    padding (12, 2, 14, 4)

style spot_tag_text:
    font FONT_UI
    size 17
    color INK

style inv_hud:
    xpos 24 yalign 1.0 yoffset -24
    background ui_frame("chip", (20, 6, 20, 6), INK, PINK, offset=PINK, offset_xy=(6, 5))
    padding (26, 10, 34, 12)

style inv_hud_title:
    font FONT_DISPLAY
    size 34
    color PINK

style inv_hud_hint:
    font FONT_BODY
    size 20
    color PAPER

style inv_count:
    xalign 1.0 xoffset -24 ypos 24
    background ui_frame("chip", (20, 6, 20, 6), PAPER, INK)
    padding (22, 6, 26, 8)

style inv_count_text:
    font FONT_UI
    size 20
    color INK

style inv_tip:
    background ui_frame("chip", (20, 6, 20, 6), PINK, INK, offset=INK, offset_xy=(7, 6))
    padding (34, 8, 40, 12)

style inv_tip_title:
    font FONT_DISPLAY
    size 38
    color INK
    xalign 0.5

style inv_tip_hint:
    font FONT_BODY
    size 20
    color INK
    xalign 0.5

style inv_exit_frame:
    background None
    xalign 1.0 yalign 1.0 xoffset -30 yoffset -30
