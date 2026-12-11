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

## Applied to the inside of each button: nudges left while hovered.
transform mm_item_hover:
    on idle:
        easein 0.12 xoffset 0
    on hover:
        easein 0.12 xoffset -26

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
    color "#ffffff"
    outlines [(5, "#000000", 0, 0)]
    kerning 4

style mm_button:
    xsize 460
    ysize 58
    padding (0, 0, 0, 0)
    hover_background "images/mm/button_hover.png"
    hover_sound "audio/sfx_hover.wav"
    activate_sound "audio/sfx_select.wav"

style mm_button_text:
    font FONT_DISPLAY
    size 40
    idle_color "#ffffff"
    hover_color "#000000"
    insensitive_color "#555555"

style mm_number_text:
    font FONT_UI
    size 26
    idle_color PINK
    hover_color "#ffffff"

style mm_small:
    font FONT_UI
    size 24
    color "#bbbbbb"

## Helper: one menu row ---------------------------------------------------------

screen mm_item(num, label, action, desc, delay):
    button:
        style "mm_button"
        action action
        hovered SetScreenVariable("mm_desc", desc)
        unhovered SetScreenVariable("mm_desc", "")
        at mm_item_in(delay)

        hbox:
            at mm_item_hover
            yalign 0.5
            xoffset 0
            spacing 18
            text num style "mm_number_text" yalign 0.6 xminimum 50 text_align 1.0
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
            text "LAST CLASS STANDING" font FONT_UI size 44 color "#000"

        text "— A TRIAL THRILLER —":
            pos (12, 302)
            font FONT_UI size 26 color "#ffffffaa" kerning 6
            at mm_fade_in(1.0)

    ## Menu items --------------------------------------------------------------
    $ last = renpy.newest_slot(r"\d+-\d+")

    vbox:
        pos (790, 175)
        spacing 6

        use mm_item("01", _("NEW GAME"), Start(),
            _("Enroll at Hollow Spire Academy. Attendance is mandatory."), 0.55)

        if last is not None:
            use mm_item("02", _("CONTINUE"), FileLoad(last, slot=True),
                _("Pick up where your last save left off."), 0.62)

        use mm_item("03" if last is not None else "02", _("LOAD"), ShowMenu("load"),
            _("Open the save files."), 0.69)
        use mm_item("04" if last is not None else "03", _("OPTIONS"), ShowMenu("preferences"),
            _("Text speed, volume, display."), 0.76)
        use mm_item("05" if last is not None else "04", _("ABOUT"), ShowMenu("about"),
            _("Credits and licences."), 0.83)
        if renpy.variant("pc"):
            use mm_item("06" if last is not None else "05", _("QUIT"), Quit(confirm=False),
                _("Leave the academy. If only it were that easy."), 0.90)

    ## Hover description -------------------------------------------------------
    frame:
        pos (740, 560)
        xsize 520
        background None
        at mm_fade_in(1.0)
        if mm_desc:
            text mm_desc:
                font FONT_BODY size 22 color "#ffffffdd"
                at transform:
                    alpha 0.0 xoffset 20
                    easeout 0.15 alpha 1.0 xoffset 0
        else:
            text _("// SELECT AN OPTION"):
                font FONT_UI size 26 color PINK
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
                text "PROLOGUE CLEAR" font FONT_DISPLAY size 34 color "#000"

    ## Ticker + footer ------------------------------------------------------------
    frame:
        ypos 690
        xsize 1280 ysize 30
        background Solid("#000000d0")
        padding (0, 0, 0, 0)
        at mm_fade_in(0.8)
        add "mm ticker scroll" ypos 1 alpha 0.6

    text "v[config.version]  //  PLACEHOLDER ART & AUDIO":
        pos (20, 14)
        font FONT_UI size 20 color "#ffffff66"
        at mm_fade_in(1.2)
