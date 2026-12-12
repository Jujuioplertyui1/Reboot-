## main_menu.rpy ###############################################################
##
## The title screen for REBOOT: Last Class Standing.
##
## The academy at night, in layers that drift with the mouse (images/title/,
## made by tools/make_bgs.py): sky, the academy with its glowing eye, fog, and
## the gate up close. The logo and a plain menu column sit on the left.
##
## This replaces the stock `main_menu` screen from screens.rpy.

default persistent.prologue_clear = False

init python:

    class MouseParallax(object):
        """Drifts a layer against the mouse, eased, `depth` px at the screen
        edge. Nearer layers get a bigger depth."""

        def __init__(self, depth):
            self.depth = depth

        def __call__(self, trans, st, at):
            x, y = renpy.get_mouse_pos()
            tx = -(x - 640) / 640.0 * self.depth
            ty = -(y - 360) / 360.0 * self.depth * 0.45
            cx = getattr(trans, "_px", tx)
            cy = getattr(trans, "_py", ty)
            cx += (tx - cx) * 0.06
            cy += (ty - cy) * 0.06
            trans._px, trans._py = cx, cy
            trans.xoffset = cx
            trans.yoffset = cy
            return 0


## Moving pieces -------------------------------------------------------------------

image title fog near:
    "images/title/fog.png"
    xoffset 0
    linear 46.0 xoffset -1280
    repeat

image title fog far:
    "images/title/fog.png"
    xoffset -1280
    linear 80.0 xoffset 0
    repeat

## The spire's eye: a slow pulse, and now and then a blink.
transform title_eye:
    anchor (0.5, 0.5) pos (640, 185) alpha 0.55 zoom 0.9
    block:
        ease 2.2 alpha 0.85 zoom 1.05
        ease 2.2 alpha 0.55 zoom 0.9
        repeat

transform title_layer(depth, z=1.04):
    anchor (0.5, 0.5) pos (640, 360) zoom z
    function MouseParallax(depth)

transform title_in:
    alpha 0.0
    linear 0.8 alpha 1.0

transform mm_logo_in:
    alpha 0.0 zoom 2.4
    pause 0.3
    easein 0.18 alpha 1.0 zoom 1.0
    linear 0.04 zoom 1.03
    linear 0.06 zoom 1.0

transform mm_ghost(dx, rest):
    alpha 0.0 xoffset 0
    pause rest
    alpha 0.75 xoffset dx
    pause 0.05
    xoffset -dx
    pause 0.04
    alpha 0.0 xoffset 0
    pause rest * 0.5
    alpha 0.5 xoffset dx * 0.5
    pause 0.03
    alpha 0.0 xoffset 0
    repeat

transform mm_subtitle_in:
    alpha 0.0 xoffset -80
    pause 0.55
    easeout 0.25 alpha 1.0 xoffset 0

transform mm_item_in(delay):
    alpha 0.0 xoffset -40
    pause delay
    easeout 0.22 alpha 1.0 xoffset 0

transform mm_item_hover:
    on idle:
        easein 0.12 xoffset 0
    on hover:
        easeout 0.1 xoffset 12

transform mm_fade_in(delay=1.0):
    alpha 0.0
    pause delay
    linear 0.4 alpha 1.0

transform mm_stamp:
    rotate -6 alpha 0.0 zoom 1.6
    pause 1.2
    easein 0.15 alpha 1.0 zoom 1.0


## Styles ----------------------------------------------------------------------

style mm_logo_text:
    font FONT_DISPLAY
    size 132
    color PAPER
    outlines [(4, INK, 0, 0)]
    kerning 3

style mm_button:
    xsize 330
    ysize 50
    padding (22, 0, 22, 0)
    background None
    hover_background ui_frame("nav", (24, 8, 24, 8), PINK, INK, offset=INK, offset_xy=(6, 5))
    hover_sound "audio/sfx_hover.wav"
    activate_sound "audio/sfx_select.wav"

style mm_button_text:
    font FONT_DISPLAY
    size 34
    kerning 1.5
    idle_color PAPER
    hover_color INK
    insensitive_color INK_3
    yalign 0.5

style mm_small:
    font FONT_UI
    size 16
    kerning 1
    color "#a59e93aa"


## The screen ---------------------------------------------------------------------

screen main_menu():

    tag menu

    ## The academy ---------------------------------------------------------------
    fixed:
        at title_in
        add "images/title/sky.png" at title_layer(5)
        add "images/title/glow.png" at title_layer(10), title_eye
        add "images/title/academy.png" at title_layer(10)
        fixed:
            at title_layer(16)
            add "title fog far" ypos 430 alpha 0.6
        add "images/title/gate.png" at title_layer(26, 1.06)
        fixed:
            at title_layer(30, 1.06)
            add "title fog near" ypos 500 alpha 0.9

    add "images/title/shade.png"

    ## Logo ----------------------------------------------------------------------
    fixed:
        pos (70, 64)
        xysize (620, 220)

        fixed:
            at mm_logo_in
            text "REBOOT" style "mm_logo_text" color CYAN at mm_ghost(-8, 3.2)
            text "REBOOT" style "mm_logo_text" color PINK at mm_ghost(8, 3.2)
            text "REBOOT" style "mm_logo_text" at glitch_loop(4.0)

        frame:
            pos (6, 174)
            background Solid(PINK)
            padding (14, 0, 18, 2)
            at mm_subtitle_in
            text "LAST CLASS STANDING" font FONT_DISPLAY size 32 color INK kerning 1.5

    ## Menu -------------------------------------------------------------------------
    $ last = renpy.newest_slot(r"\d+-\d+")

    $ mm_items = [ ]
    if last is not None:
        $ mm_items.append((_("CONTINUE"), FileLoad(last, slot=True)))
    $ mm_items.append((_("NEW GAME"), Start()))
    $ mm_items.append((_("LOAD"), ShowMenu("load")))
    $ mm_items.append((_("SETTINGS"), ShowMenu("preferences")))
    $ mm_items.append((_("EXTRAS"), ShowMenu("extras")))
    $ mm_items.append((_("ABOUT"), ShowMenu("about")))
    if renpy.variant("pc"):
        $ mm_items.append((_("QUIT"), Quit(confirm=False)))

    vbox:
        pos (62, 310)
        spacing 4

        for mm_i, mm_it in enumerate(mm_items):
            textbutton mm_it[0]:
                style "mm_button"
                text_style "mm_button_text"
                action mm_it[1]
                at mm_item_in(0.45 + 0.05 * mm_i), mm_item_hover

    ## Footer --------------------------------------------------------------------
    hbox:
        pos (72, 690) yanchor 1.0
        spacing 18
        at mm_fade_in(1.0)
        text "v[config.version]" style "mm_small"
        if persistent.prologue_clear:
            text ("CHAPTER 1 CLEAR" if persistent.ch1_clear else "PROLOGUE CLEAR") style "mm_small" color YELLOW
