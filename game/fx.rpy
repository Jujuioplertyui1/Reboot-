## fx.rpy ######################################################################
##
## Shared presentation for REBOOT: images, audio, transitions, ATL transforms,
## one-call effects (shock / splat / glitch) and the story's set-piece screens.
##
## Colours and fonts come from theme.rpy. Sprite placement and the expression
## system live in sprites.rpy.
##
## Cheat sheet
## -----------
##   scene bg hall with pink_slash        # pink diagonal slash wipe
##   scene bg gate with glitch_cut        # RGB-split glitch cut
##   p "WHAT?!" with shock_shake          # shake on a shocking line
##   $ shock()                            # shake + flash + sound, no transition
##   $ splat()   /   call ink_splat       # pink ink / blood flash
##   $ glitch()                           # one-shot glitch of the whole scene

## Audio ---------------------------------------------------------------------
##
## Everything here is made by tools/make_audio.py from real recordings (see
## CREDITS.md for who made them and their licences).

## Sound effects.
define audio.sfx_slam = "audio/sfx_slam.wav"          # the stamp: cards, bond-ups, hits
define audio.sfx_doom = "audio/sfx_doom.wav"          # PROCTOR arrives: slam + low piano
define audio.sfx_hover = "audio/sfx_hover.wav"
define audio.sfx_select = "audio/sfx_select.wav"
define audio.sfx_glitch = "audio/sfx_glitch.wav"
define audio.sfx_chime = "audio/sfx_chime.wav"        # the school PA: "ding-dong, ding-dong"
define audio.sfx_tablets = "audio/sfx_tablets.wav"    # nineteen e-Handbooks at once
define audio.sfx_static = "audio/sfx_static.wav"      # a monitor switching on
define audio.sfx_heartbeat = "audio/sfx_heartbeat.wav"

## Music by Tanner Helland (CC BY 4.0).
define audio.bgm_title = "audio/music/syntheticity.ogg"           # main menu
define audio.bgm_proctor = "audio/music/honky_tonk_villain.ogg"   # the headmaster
define audio.bgm_freetime = "audio/music/daybreak.ogg"            # Free Time
define audio.bgm_motive = "audio/music/ominosity.ogg"             # after the motive

## Accessibility toggles (in Preferences). They are persistent, so they apply
## to every save.
default persistent.fx_shake = True
default persistent.fx_flash = True

## Images --------------------------------------------------------------------

image bg gate = "images/bg/gate.png"
image bg classroom = "images/bg/classroom.png"
image bg hall = "images/bg/hall.png"
image bg hall_kaede = "images/bg/hall_kaede.png"      ## the auditorium with Kaede at the piano
image bg card = "images/bg/card.png"
image bg dorm = "images/bg/dorm.png"
image bg lobby = "images/bg/lobby.png"
image bg cafeteria = "images/bg/cafeteria.png"
image bg library = "images/bg/library.png"
image bg gym = "images/bg/gym.png"
image bg garden = "images/bg/garden.png"
image bg black = Solid("#000")
image bg pink = Solid(PINK)
image bg ink = Solid(INK)

image proctor normal = "images/proctor/normal.png"
image proctor laugh = "images/proctor/laugh.png"
image proctor angry = "images/proctor/angry.png"

image speedlines = "images/fx/speedlines.png"
image slash = "images/fx/slash.png"

image fx slash_band = tinted("images/fx/slash_band.png", PINK)
image fx slash_band_ink = tinted("images/fx/slash_thin.png", INK)
image fx slash_band_paper = tinted("images/fx/slash_thin.png", PAPER)
image fx splat_a = tinted("images/fx/splat_a.png", PINK)
image fx splat_b = tinted("images/fx/splat_b.png", PINK)

## Transitions ---------------------------------------------------------------

define flash_pink = Fade(0.04, 0.0, 0.35, color=PINK)
define flash_white = Fade(0.04, 0.0, 0.5, color=PAPER)
define slow_fade = Fade(1.0, 0.6, 1.2)
define diag_wipe = ImageDissolve("images/fx/wipe_diag.png", 0.45, ramplen=48)
define diag_wipe_rev = ImageDissolve("images/fx/wipe_diag.png", 0.45, ramplen=48, reverse=True)
## "Eyes opening": the centre line of the screen appears first.
define eyes_open = ImageDissolve("images/fx/eyelid.png", 1.6, ramplen=96)
## "Eyes closing": top and bottom go dark first.
define eyes_close = ImageDissolve("images/fx/eyelid.png", 1.6, ramplen=96, reverse=True)
define quick_dissolve = Dissolve(0.15)


## Pink slash wipe. A slanted pink band sweeps right-to-left; the scene swaps
## while the band covers the whole screen (see tools/make_ui.py for the band's
## geometry: 2200 px wide, 300 px slant, so it covers 1280 px when its left
## edge is between -620 and -300).
transform pink_slash(old_widget=None, new_widget=None):
    delay 0.55
    contains:
        old_widget
        pause 0.275
        new_widget
    contains:
        "fx slash_band_ink"
        xpos 1240 ypos 0
        linear 0.55 xpos -2200
    contains:
        "fx slash_band"
        xpos 1280 ypos 0
        linear 0.55 xpos -2200
    contains:
        "fx slash_band_paper"
        xpos 1700 ypos 0
        linear 0.55 xpos -1800


## Glitch cut: the old scene tears into offset RGB-tinted slices, the new one
## snaps in through the same slices. All steps are instant (no colour
## interpolation), so it is cheap and reliable.
transform glitch_cut(old_widget=None, new_widget=None):
    delay 0.4
    contains:
        old_widget
        xoffset 0
        pause 0.04
        xoffset -26 matrixcolor TintMatrix(CYAN)
        pause 0.05
        xoffset 30 matrixcolor TintMatrix(PINK)
        pause 0.05
        new_widget
        xoffset -18 matrixcolor InvertMatrix(1.0)
        pause 0.04
        xoffset 12 matrixcolor TintMatrix(CYAN)
        pause 0.05
        xoffset -5 matrixcolor IdentityMatrix()
        pause 0.04
        xoffset 0
    contains:
        new_widget
        alpha 0.0
        pause 0.1
        alpha 1.0 crop (0, 160, 1280, 70) pos (34, 160)
        pause 0.04
        crop (0, 420, 1280, 46) pos (-40, 420)
        pause 0.05
        crop (0, 40, 1280, 30) pos (24, 40)
        pause 0.05
        alpha 0.0


## Shake the whole screen (use with `with` on a shocking line).
transform shock_shake(old_widget=None, new_widget=None):
    delay 0.42
    new_widget
    xoffset 0 yoffset 0
    linear 0.03 xoffset 18 yoffset -8
    linear 0.03 xoffset -16 yoffset 6
    linear 0.04 xoffset 12 yoffset -4
    linear 0.04 xoffset -9 yoffset 3
    linear 0.05 xoffset 6 yoffset -2
    linear 0.06 xoffset -3 yoffset 1
    linear 0.07 xoffset 0 yoffset 0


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

## Layer shake used by shock(). Ends at rest, so it can stay applied.
transform screen_shake(power=1.0):
    xoffset 0 yoffset 0
    linear 0.03 xoffset int(20 * power) yoffset int(-9 * power)
    linear 0.03 xoffset int(-17 * power) yoffset int(7 * power)
    linear 0.04 xoffset int(12 * power) yoffset int(-5 * power)
    linear 0.05 xoffset int(-7 * power) yoffset int(3 * power)
    linear 0.06 xoffset int(3 * power) yoffset 0
    linear 0.07 xoffset 0 yoffset 0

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


## One-call effects --------------------------------------------------------------

init python:

    def shock(power=1.0, sound="audio/sfx_slam.wav", flash=True):
        """
        Shake the scene and the dialogue box, with an optional pink flash and
        sound. Call it on the line before a shocking line:  $ shock()
        Respects the Screen Shake / Flashes preferences.
        """
        if sound:
            renpy.sound.play(sound, channel="audio")
        if flash and persistent.fx_flash:
            renpy.show_screen("fx_flash", color=PINK)
        if persistent.fx_shake:
            renpy.show_layer_at([screen_shake(power)], layer="master")
            renpy.show_layer_at([screen_shake(power * 0.6)], layer="screens")

    def splat(variant=None, sound="audio/sfx_slam.wav", hold=0.9, pause=False):
        """
        Pink ink / blood splatter flash over everything.  $ splat()
        variant: "a" or "b" (random if None). pause=True waits until it is done.
        """
        if variant is None:
            variant = renpy.random.choice(("a", "b"))
        if sound:
            renpy.sound.play(sound, channel="audio")
        renpy.show_screen("ink_flash", variant=variant, hold=hold)
        if persistent.fx_shake:
            renpy.show_layer_at([screen_shake(0.6)], layer="master")
        if pause:
            renpy.pause(hold + 0.5, hard=True)

    def glitch(sound="audio/sfx_glitch.wav"):
        """One-shot RGB glitch of the scene layer.  $ glitch()"""
        if sound:
            renpy.sound.play(sound, channel="audio")
        renpy.show_layer_at([glitch_once], layer="master")


## The same effects as labels, for people who prefer `call`:
label ink_splat:
    $ splat(pause=True)
    return

label shock_moment:
    $ shock()
    return


## Effect screens -----------------------------------------------------------------

## A single-frame colour flash that fades out.
screen fx_flash(color=PINK):
    zorder 300
    add Solid(color) at transform:
        alpha 0.85
        linear 0.22 alpha 0.0
    timer 0.25 action Hide("fx_flash")


## Ink splatter: white pop, then the splat slams in, holds, and drips away.
screen ink_flash(variant="a", hold=0.9):
    zorder 310
    if persistent.fx_flash:
        add Solid(PAPER) at transform:
            alpha 0.9
            linear 0.12 alpha 0.0
    add ("fx splat_" + variant):
        at transform:
            align (0.5, 0.45)
            alpha 0.0 zoom 1.6 rotate renpy.random.randint(-25, 25)
            easein 0.09 alpha 1.0 zoom 1.0
            pause hold
            parallel:
                linear 0.4 alpha 0.0
            parallel:
                linear 0.4 yoffset 40
    timer (hold + 0.55) action Hide("ink_flash")


## Screens used during the story ---------------------------------------------

## Chapter title card: a pink slash wipes in, then the chapter name slams down.
screen chapter_card(number, title):
    zorder 100
    modal True

    add Solid(INK)
    add halftone(PINK, 0.10)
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
            font FONT_DISPLAY size 150 color PAPER xalign 0.5
            outlines [(6, INK, 0, 0)]
            at transform:
                alpha 0.0
                pause 0.35
                slam_in(4.0, 0.16)

        frame:
            xalign 0.5
            background ui_frame("chip", (20, 6, 20, 6), INK, PINK)
            padding (40, 6, 40, 8)
            at transform:
                alpha 0.0 xoffset 300
                pause 0.6
                easein 0.25 alpha 1.0 xoffset 0
            text title font FONT_DISPLAY size 40 color PINK

    timer 0.35 action Play("sound", "audio/sfx_slam.wav")
    key "dismiss" action Return()
    timer 3.5 action Return()


## Classmate introduction card. Shown over the scene, freezes the moment and
## introduces the character with their name and talent. `img` is a cast tag
## (see characters.rpy) or any displayable.
screen intro_card(name, talent, img, quote=""):
    zorder 100
    modal True

    add "bg card" at transform:
        alpha 0.0
        linear 0.1 alpha 1.0

    add sprite_raw(img) at transform:
        xalign 0.08 yalign 1.0 yoffset 40 zoom 1.05
        xoffset -400 alpha 0.0
        easein 0.25 xoffset 0 alpha 1.0
        ## very slow push-in while the card is up
        linear 3.0 zoom 1.1

    fixed:
        xpos 640 ypos 170 xsize 620 ysize 400

        text talent.upper():
            font FONT_DISPLAY size 34 color INK
            at transform:
                alpha 0.0 xoffset 200
                pause 0.25
                easein 0.2 alpha 1.0 xoffset 0

        text name.upper():
            font FONT_DISPLAY size 84 color PAPER ypos 46 layout "nobreak"
            outlines [(5, INK, 0, 0)]
            at transform:
                alpha 0.0
                pause 0.15
                slam_in(3.0, 0.15)

        if quote:
            frame:
                ypos 180
                background Solid(INK)
                padding (18, 8, 18, 8)
                at transform:
                    alpha 0.0
                    pause 0.6
                    linear 0.3 alpha 1.0
                text "“[quote]”" font FONT_BODY size 26 color PAPER

    timer 0.15 action Play("sound", "audio/sfx_slam.wav")
    ## click (or wait) to continue
    key "dismiss" action Return()
    timer 4.0 action Return()


## Huge single-line statement that takes over the screen.
screen big_statement(line1, line2=""):
    zorder 100
    modal True
    add Solid(INK + "cc")
    add "speedlines" at speedlines_spin
    vbox:
        align (0.5, 0.5)
        spacing -10
        text line1:
            font FONT_DISPLAY size 110 color PAPER xalign 0.5
            outlines [(6, PINK, 0, 0)]
            at slam_in(3.5, 0.16), glitch_loop(1.2)
        if line2:
            text line2:
                font FONT_DISPLAY size 110 color PINK xalign 0.5
                outlines [(6, INK, 0, 0)]
                at transform:
                    alpha 0.0
                    pause 0.35
                    slam_in(3.5, 0.16)
    timer 0.01 action Play("sound", "audio/sfx_slam.wav")
    timer 0.35 action Play("audio", "audio/sfx_slam.wav")
    key "dismiss" action Return()


## Something written on a surface (blackboard, note, screen).
screen writing(lines, color=PAPER, font=None):
    zorder 90
    frame:
        align (0.5, 0.38)
        background ui_frame("chip", (20, 6, 20, 6), INK, PAPER, fill_alpha=0.9)
        padding (56, 24, 56, 28)
        vbox:
            spacing 6
            for l in lines:
                text l:
                    font (font or FONT_DISPLAY) size 40 color color xalign 0.5
                    at transform:
                        alpha 0.0
                        linear 0.4 alpha 1.0
