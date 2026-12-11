## fx.rpy ######################################################################
##
## Shared look-and-feel for REBOOT: images, colours, transitions and the ATL
## transforms that give the game its high-contrast, glitchy "trial thriller"
## presentation.
##
## All art is placeholder output from tools/make_art.py. Replace any PNG with
## real art of the same size and everything here keeps working.

## Palette -------------------------------------------------------------------

define PINK = "#ff1f6b"
define PINK_SOFT = "#ff78a6"
define CYAN = "#28e6ff"
define INK = "#0b0b0f"

## Fonts (all SIL Open Font License - see game/fonts/OFL-*.txt) --------------

define FONT_DISPLAY = "fonts/Anton-Regular.ttf"
define FONT_UI = "fonts/BebasNeue-Regular.ttf"
define FONT_BODY = "fonts/Oswald.ttf"

## Audio ---------------------------------------------------------------------

define audio.bgm_lastclass = "audio/bgm_lastclass.wav"
define audio.sfx_slam = "audio/sfx_slam.wav"
define audio.sfx_hover = "audio/sfx_hover.wav"
define audio.sfx_select = "audio/sfx_select.wav"
define audio.sfx_glitch = "audio/sfx_glitch.wav"
define audio.sfx_chime = "audio/sfx_chime.wav"
define audio.sfx_static = "audio/sfx_static.wav"
define audio.sfx_heartbeat = "audio/sfx_heartbeat.wav"

## Images --------------------------------------------------------------------

image bg gate = "images/bg/gate.png"
image bg classroom = "images/bg/classroom.png"
image bg hall = "images/bg/hall.png"
image bg card = "images/bg/card.png"
image bg black = Solid("#000")
image bg pink = Solid(PINK)

image mika = "images/char/mika.png"
image daichi = "images/char/daichi.png"
image noa = "images/char/noa.png"

image proctor normal = "images/proctor/normal.png"
image proctor laugh = "images/proctor/laugh.png"
image proctor angry = "images/proctor/angry.png"

image speedlines = "images/fx/speedlines.png"
image slash = "images/fx/slash.png"

## Transitions ---------------------------------------------------------------

define flash_pink = Fade(0.04, 0.0, 0.35, color=PINK)
define flash_white = Fade(0.04, 0.0, 0.5, color="#fff")
define slow_fade = Fade(1.0, 0.6, 1.2)
define diag_wipe = ImageDissolve("images/fx/wipe_diag.png", 0.45, ramplen=48)
define diag_wipe_rev = ImageDissolve("images/fx/wipe_diag.png", 0.45, ramplen=48, reverse=True)
## "Eyes opening" - the centre line of the screen appears first.
define eyes_open = ImageDissolve("images/fx/eyelid.png", 1.6, ramplen=96)
## "Eyes closing" - top and bottom go dark first.
define eyes_close = ImageDissolve("images/fx/eyelid.png", 1.6, ramplen=96, reverse=True)
define quick_dissolve = Dissolve(0.15)

## Transforms ----------------------------------------------------------------

## A text or sprite that slams in from huge to normal size.
transform slam_in(start_zoom=3.0, t=0.18):
    alpha 0.0 zoom start_zoom
    easein t alpha 1.0 zoom 1.0
    ## tiny recoil
    linear 0.04 zoom 1.04
    linear 0.06 zoom 1.0

## Random-feeling horizontal jitter with an RGB tint stutter. Loops forever.
transform glitch_loop(rest=2.6):
    xoffset 0 matrixcolor IdentityMatrix()
    pause rest
    xoffset -10 matrixcolor TintMatrix(CYAN)
    pause 0.04
    xoffset 12 matrixcolor TintMatrix(PINK)
    pause 0.05
    xoffset -4 matrixcolor IdentityMatrix()
    pause 0.03
    xoffset 0
    pause rest * 0.4
    xoffset 6
    pause 0.03
    xoffset 0
    repeat

## A one-shot glitch for a whole layer (use with `show layer master at ...`).
transform glitch_once:
    xoffset 0 yoffset 0
    xoffset -18 matrixcolor TintMatrix(CYAN)
    pause 0.05
    xoffset 22 yoffset 4 matrixcolor TintMatrix(PINK)
    pause 0.05
    xoffset -8 yoffset -3 matrixcolor IdentityMatrix()
    pause 0.04
    xoffset 14
    pause 0.03
    xoffset 0 yoffset 0

## Gentle up-and-down float for the PROCTOR's monitor body.
transform proctor_float(x=0.5):
    xalign x yalign 0.42 zoom 0.9
    block:
        ease 1.6 yoffset -14
        ease 1.6 yoffset 0
        repeat

## PROCTOR popping up from behind the podium.
transform proctor_popup:
    xalign 0.5 yalign 0.42 zoom 0.9
    yoffset 500
    easein_back 0.45 yoffset 0
    block:
        ease 1.6 yoffset -14
        ease 1.6 yoffset 0
        repeat

## A CRT-ish flicker for something seen "on a screen".
transform crt_flicker:
    alpha 1.0
    block:
        pause 0.9
        alpha 0.7
        pause 0.05
        alpha 1.0
        pause 1.3
        alpha 0.85
        pause 0.03
        alpha 1.0
        repeat

## Classmate sprites ----------------------------------------------------------

transform char_left:
    xalign 0.12 yalign 1.0 yoffset 40
transform char_center:
    xalign 0.5 yalign 1.0 yoffset 40
transform char_right:
    xalign 0.88 yalign 1.0 yoffset 40

## Slide in from the side with a hint of motion blur (alpha ramp).
transform slide_in_left(x=0.12):
    xalign x yalign 1.0 yoffset 40 xoffset -500 alpha 0.0
    easein 0.3 xoffset 0 alpha 1.0
transform slide_in_right(x=0.88):
    xalign x yalign 1.0 yoffset 40 xoffset 500 alpha 0.0
    easein 0.3 xoffset 0 alpha 1.0

## Speed lines rotating slowly behind a dramatic moment.
transform speedlines_spin:
    align (0.5, 0.5) alpha 0.0 zoom 1.4
    linear 0.15 alpha 1.0
    parallel:
        linear 6.0 rotate 25
    parallel:
        linear 0.3 zoom 1.5
        linear 0.3 zoom 1.4
        repeat

## Screens used during the story ---------------------------------------------

## Chapter title card: a pink slash wipes in, then the chapter name slams down.
screen chapter_card(number, title):
    zorder 100
    modal True

    add Solid("#000")
    add "slash" at transform:
        xoffset -1400
        easein 0.35 xoffset 0
    add "speedlines" at transform:
        alpha 0.0
        pause 0.3
        linear 0.2 alpha 0.25

    vbox:
        align (0.5, 0.5)
        spacing 6

        text number:
            font FONT_DISPLAY size 150 color "#fff" xalign 0.5
            outlines [(6, "#000", 0, 0)]
            at transform:
                alpha 0.0
                pause 0.35
                slam_in(4.0, 0.16)

        frame:
            xalign 0.5
            background Solid("#000")
            padding (28, 6, 28, 6)
            at transform:
                alpha 0.0 xoffset 300
                pause 0.6
                easein 0.25 alpha 1.0 xoffset 0
            text title font FONT_UI size 46 color PINK

    timer 0.35 action Play("sound", "audio/sfx_slam.wav")
    key "dismiss" action Return()
    timer 3.5 action Return()


## Classmate introduction card. Shown over the scene, freezes the moment and
## introduces the character with their name and talent.
screen intro_card(name, talent, img, quote=""):
    zorder 100
    modal True

    add "bg card" at transform:
        alpha 0.0
        linear 0.1 alpha 1.0

    add img at transform:
        xalign 0.08 yalign 1.0 yoffset 40 zoom 1.05
        xoffset -400 alpha 0.0
        easein 0.25 xoffset 0 alpha 1.0
        ## very slow push-in while the card is up
        linear 3.0 zoom 1.1

    fixed:
        xpos 640 ypos 170 xsize 620 ysize 400

        text talent.upper():
            font FONT_UI size 40 color "#000"
            at transform:
                alpha 0.0 xoffset 200
                pause 0.25
                easein 0.2 alpha 1.0 xoffset 0

        text name.upper():
            font FONT_DISPLAY size 84 color "#fff" ypos 46 layout "nobreak"
            outlines [(5, "#000", 0, 0)]
            at transform:
                alpha 0.0
                pause 0.15
                slam_in(3.0, 0.15)

        if quote:
            frame:
                ypos 180
                background Solid("#000")
                padding (18, 8, 18, 8)
                at transform:
                    alpha 0.0
                    pause 0.6
                    linear 0.3 alpha 1.0
                text "“[quote]”" font FONT_BODY size 26 color "#fff"

    timer 0.15 action Play("sound", "audio/sfx_slam.wav")
    ## click (or wait) to continue
    key "dismiss" action Return()
    timer 4.0 action Return()


## Huge single-line statement that takes over the screen.
screen big_statement(line1, line2=""):
    zorder 100
    modal True
    add Solid("#000c")
    add "speedlines" at speedlines_spin
    vbox:
        align (0.5, 0.5)
        spacing -10
        text line1:
            font FONT_DISPLAY size 110 color "#fff" xalign 0.5
            outlines [(6, PINK, 0, 0)]
            at slam_in(3.5, 0.16), glitch_loop(1.2)
        if line2:
            text line2:
                font FONT_DISPLAY size 110 color PINK xalign 0.5
                outlines [(6, "#000", 0, 0)]
                at transform:
                    alpha 0.0
                    pause 0.35
                    slam_in(3.5, 0.16)
    timer 0.01 action Play("sound", "audio/sfx_slam.wav")
    timer 0.35 action Play("audio", "audio/sfx_slam.wav")
    key "dismiss" action Return()


## Something written on a surface (blackboard, note, screen).
screen writing(lines, color="#e6f2ea", font=None):
    zorder 90
    frame:
        align (0.5, 0.38)
        background Solid("#000000cc")
        padding (40, 24, 40, 24)
        vbox:
            spacing 6
            for l in lines:
                text l:
                    font (font or FONT_UI) size 44 color color xalign 0.5
                    at transform:
                        alpha 0.0
                        linear 0.4 alpha 1.0
