## main_menu.rpy ###############################################################
##
## The custom title screen for REBOOT: Last Class Standing.
##
## Layers, back to front:
##   1. dark halftone backdrop
##   2. a huge rotating emblem
##   3. two tilted caution-stripe bands scrolling in opposite directions
##   4. the slanted menu panel on the right
##   5. the glitching REBOOT logo with RGB-split ghost copies
##   6. menu items that slide in one after another, with a hover description
##   7. a scrolling ticker band and footer
##
## This replaces the stock `main_menu` screen from screens.rpy.

default persistent.prologue_clear = False

## Scrolling pieces ------------------------------------------------------------

image mm stripes scroll:
    "images/mm/stripes.png"
    xoffset 0
    linear 14.0 xoffset -1280
    repeat

image mm stripes scroll rev:
    "images/mm/stripes.png"
    xoffset -1280
    linear 14.0 xoffset 0
    repeat

## The ticker image is four copies of an 820 px unit (see tools/make_art.py).
image mm ticker scroll:
    "images/mm/ticker.png"
    xoffset 0
    linear 12.0 xoffset -820
    repeat

## Transforms ------------------------------------------------------------------

transform mm_bg_in:
    alpha 0.0
    linear 0.6 alpha 1.0

transform mm_emblem:
    anchor (0.5, 0.5) pos (360, 330) alpha 0.0 zoom 1.4
    easeout 1.0 alpha 0.18 zoom 1.0
    block:
        linear 60.0 rotate 360
        repeat

transform mm_band(angle, y, delay=0.0):
    rotate angle xalign 0.5 yanchor 0.5 ypos y alpha 0.0
    pause delay
    linear 0.4 alpha 1.0

transform mm_panel_in:
    xoffset 700
    pause 0.2
    easeout 0.45 xoffset 0

transform mm_logo_in:
    alpha 0.0 zoom 2.6
    pause 0.35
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
    alpha 0.0 xoffset -120
    pause 0.65
    easeout 0.3 alpha 1.0 xoffset 0

transform mm_item_in(delay):
    alpha 0.0 xoffset 260
    pause delay
    easeout 0.28 alpha 1.0 xoffset 0

## Applied to each button: nudges left, tilts and flashes while hovered.
transform mm_item_hover:
    matrixanchor (0.5, 0.5)
    on idle:
        easein 0.12 xoffset 0 matrixtransform RotateMatrix(0.0, 0.0, 0.0) matrixcolor BrightnessMatrix(0.0)
    on hover:
        matrixcolor BrightnessMatrix(0.6)
        parallel:
            easein 0.1 xoffset -26 matrixtransform RotateMatrix(0.0, 0.0, -2.5)
        parallel:
            linear 0.22 matrixcolor BrightnessMatrix(0.0)

transform mm_fade_in(delay=1.0):
    alpha 0.0
    pause delay
    linear 0.4 alpha 1.0

transform mm_blink:
    alpha 1.0
    linear 0.6 alpha 0.25
    linear 0.6 alpha 1.0
    repeat

transform mm_stamp:
    rotate -12 alpha 0.0 zoom 2.0
    pause 1.4
    easein 0.15 alpha 1.0 zoom 1.0

## Styles ----------------------------------------------------------------------

style mm_logo_text:
    font FONT_DISPLAY
    size 200
    color PAPER
    outlines [(5, INK, 0, 0)]
    kerning 4

style mm_button:
    xsize 460
    ysize 52
    padding (0, 0, 0, 0)
    hover_background ui_frame("nav", (24, 8, 24, 8), PINK, INK, offset=PAPER, offset_xy=(7, 5))
    hover_sound "audio/sfx_hover.wav"
    activate_sound "audio/sfx_select.wav"

style mm_button_text:
    font FONT_DISPLAY
    size 38
    idle_color PAPER
    hover_color INK
    insensitive_color INK_3

style mm_number_text:
    font FONT_UI
    size 26
    idle_color PINK
    hover_color INK

style mm_small:
    font FONT_UI
    size 22
    color PAPER_DIM

## Helper: one menu row ---------------------------------------------------------

screen mm_item(num, label, action, desc, delay):
    button:
        style "mm_button"
        action action
        hovered SetScreenVariable("mm_desc", desc)
        unhovered SetScreenVariable("mm_desc", "")
        at mm_item_in(delay), mm_item_hover

        hbox:
            yalign 0.5
            xoffset 0
            spacing 18
            text num style "mm_number_text" yalign 0.6 xminimum 50 textalign 1.0
            text label style "mm_button_text" yalign 0.5


## The screen ---------------------------------------------------------------------

screen main_menu():

    tag menu

    ## Text the hovered item puts in the description bar.
    default mm_desc = ""

    add "images/mm/bg.png" at mm_bg_in
    add "images/mm/emblem.png" at mm_emblem

    ## Caution bands.
    add "mm stripes scroll" at mm_band(-7, 70, 0.1)
    add "mm stripes scroll rev" at mm_band(-7, 655, 0.2)

    add "images/mm/panel.png" at mm_panel_in

    ## Logo --------------------------------------------------------------------
    fixed:
        pos (60, 150)
        xysize (700, 250)

        fixed:
            at mm_logo_in
            text "REBOOT" style "mm_logo_text" color CYAN at mm_ghost(-10, 2.8)
            text "REBOOT" style "mm_logo_text" color PINK at mm_ghost(10, 2.8)
            text "REBOOT" style "mm_logo_text" at glitch_loop(3.4)

        frame:
            pos (8, 238)
            background Solid(PINK)
            padding (16, 2, 22, 2)
            at mm_subtitle_in
            text "LAST CLASS STANDING" font FONT_DISPLAY size 40 color INK

        text "— A TRIAL THRILLER —":
            pos (12, 302)
            font FONT_UI size 22 color PAPER_DIM kerning 6
            at mm_fade_in(1.0)

    ## Menu items --------------------------------------------------------------
    $ last = renpy.newest_slot(r"\d+-\d+")

    $ mm_items = [ (_("NEW GAME"), Start(), _("Enroll at Hollow Spire Academy. Attendance is mandatory.")) ]
    if last is not None:
        $ mm_items.append((_("CONTINUE"), FileLoad(last, slot=True), _("Pick up where your last save left off.")))
    $ mm_items.append((_("LOAD"), ShowMenu("load"), _("Open the save files.")))
    $ mm_items.append((_("OPTIONS"), ShowMenu("preferences"), _("Text speed, volume, display, effects.")))
    $ mm_items.append((_("EXTRAS"), ShowMenu("extras"), _("Cast profiles and the truth bullet demo.")))
    $ mm_items.append((_("ABOUT"), ShowMenu("about"), _("Credits and licences.")))
    if renpy.variant("pc"):
        $ mm_items.append((_("QUIT"), Quit(confirm=False), _("Leave the academy. If only it were that easy.")))

    vbox:
        pos (790, 160)
        spacing 2

        for mm_i, mm_it in enumerate(mm_items):
            use mm_item("{:02d}".format(mm_i + 1), mm_it[0], mm_it[1], mm_it[2], 0.55 + 0.07 * mm_i)

    ## Hover description -------------------------------------------------------
    frame:
        pos (740, 560)
        xsize 520
        background None
        at mm_fade_in(1.0)
        if mm_desc:
            text mm_desc:
                font FONT_BODY size 22 color PAPER
                at transform:
                    alpha 0.0 xoffset 20
                    easeout 0.15 alpha 1.0 xoffset 0
        else:
            text _("// SELECT AN OPTION"):
                font FONT_DISPLAY size 24 color PINK
                at mm_blink

    ## "Prologue clear" stamp once the player has finished the intro.
    if persistent.prologue_clear:
        frame:
            pos (470, 440)
            background Solid("#00000000")
            at mm_stamp
            frame:
                background Frame(Solid(PINK), 0, 0)
                padding (14, 4, 14, 4)
                text ("CHAPTER 1 CLEAR" if persistent.ch1_clear else "PROLOGUE CLEAR") font FONT_DISPLAY size 34 color INK

    ## Ticker + footer ------------------------------------------------------------
    frame:
        ypos 690
        xsize 1280 ysize 30
        background Solid(INK + "d0")
        padding (0, 0, 0, 0)
        at mm_fade_in(0.8)
        add "mm ticker scroll" ypos 1 alpha 0.6

    text "v[config.version]  //  PLACEHOLDER ART & AUDIO":
        pos (20, 14)
        font FONT_UI size 18 color PAPER_DIM
        at mm_fade_in(1.2)
