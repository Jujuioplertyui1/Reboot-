## debate.rpy ##################################################################
##
## Class-trial "Truth Bullet" debate scaffold.
##
## Statements scroll through the centre of the screen one after another. Some
## have a weak point (yellow). The player picks a truth bullet from the
## chamber at the bottom and clicks the weak point to fire. Every statement
## seen goes into the transcript panel on the left.
##
## Writing one
## -----------
##     $ trial = Debate(
##         lines=[
##             DebateLine("kyoko", "The door was locked from the inside."),
##             DebateLine("leon",  "So the killer went out |through the window|!", weak="window"),
##             DebateLine("mondo", "Nobody could've climbed that, it's three floors up."),
##         ],
##         bullets=[
##             TruthBullet("bolts", "Bolted Plates", "Steel plates are welded over every window."),
##             TruthBullet("camera", "Hallway Camera", "It turns to follow anyone who moves."),
##         ],
##         answer=("window", "bolts"))
##     call debate(trial)
##     # returns once the right bullet hits the right weak point
##
## In a line, mark the weak point with |pipes|. `weak` is the id you
## check against in `answer` (weak id, bullet id). Keep lines short: one or
## two lines of text at 1280x720.

init python:

    class DebateLine(object):
        def __init__(self, who, text, weak=None):
            self.who = who          ## cast tag, "player", or a plain name
            self.weak = weak
            parts = text.split("|")
            if weak and len(parts) == 3:
                self.pre, self.hot, self.post = parts
            else:
                self.pre, self.hot, self.post = text.replace("|", ""), "", ""

        @property
        def speaker(self):
            e = CAST_BY_TAG.get(self.who)
            if e is not None:
                return e.name, e.color
            if self.who == "player":
                return store.player_name, PLAYER_COLOR
            return self.who, INK_3

    class TruthBullet(object):
        def __init__(self, id, name, desc=""):
            self.id = id
            self.name = name
            self.desc = desc

    class Debate(object):
        def __init__(self, lines, bullets, answer, seconds_per_line=3.6, title=None):
            self.lines = lines
            self.bullets = bullets
            self.answer = tuple(answer)
            self.seconds_per_line = seconds_per_line
            self.title = title or _("NONSTOP DEBATE")
            self.loaded = 0         ## index of the selected bullet

        @property
        def bullet(self):
            return self.bullets[self.loaded % len(self.bullets)]

        def is_hit(self, result):
            return (result is not None and len(result) == 3 and result[0] == "fire"
                and (result[1], result[2]) == self.answer)

    ## The weak point is a hyperlink inside the statement text. These are the
    ## hyperlink_functions (style, clicked, hovered) for it.

    def debate_link_style(target):
        return style.debate_weak_text

    def debate_link_clicked(target):
        trial = store.debate_current
        renpy.sound.play("audio/sfx_slam.wav", channel="audio")
        return ("fire", target, trial.bullet.id)

    def debate_link_hovered(target):
        if target is not None:
            renpy.sound.play("audio/sfx_hover.wav", channel="audio")
        return None

    DEBATE_LINK_FUNCTIONS = (debate_link_style, debate_link_clicked, debate_link_hovered)

    def debate_markup(line):
        """The statement as one text string, weak point as a hyperlink."""
        if not line.hot:
            return line.pre
        return "{}{{a={}}}{}{{/a}}{}".format(line.pre, line.weak, line.hot, line.post)



## call debate(trial) loops until the player hits the right weak point with
## the right bullet; misses play the "misfire" effect and let them retry.
## Returns True. (Use call screen debate(...) directly if you want a single
## shot and want to handle misses yourself.)
default debate_misses = 0

default debate_current = None

label debate(trial):
    $ debate_misses = 0
    $ debate_current = trial
label .round:
    window hide
    call screen debate(trial)
    if trial.is_hit(_return):
        call screen debate_hit(True)
        $ debate_current = None
        return True
    $ debate_misses += 1
    call screen debate_hit(False)
    jump .round


## The screen ----------------------------------------------------------------------

transform debate_line_scroll(t):
    ## slide in from the right, drift, slide out left
    xalign 0.5 yalign 0.5
    alpha 0.0 xoffset 420 zoom 1.06
    easeout 0.35 alpha 1.0 xoffset 30 zoom 1.0
    linear max(0.4, t - 0.75) xoffset -30
    easein 0.4 alpha 0.0 xoffset -460

transform bullet_in(n):
    alpha 0.0 yoffset 40
    pause 0.04 * n
    easeout 0.2 alpha 1.0 yoffset 0

screen debate(trial):

    modal True
    zorder 120

    default idx = 0
    default seen = [ 0 ]

    on "show" action SetVariable("debate_current", trial)

    $ line = trial.lines[idx]
    $ spk_name, spk_color = line.speaker
    $ sel = trial.loaded % len(trial.bullets)
    $ bullet = trial.bullets[sel]

    ## Backdrop: darkened scene + rotating speed lines + halftone.
    add Solid(INK + "d0")
    add "speedlines" at transform:
        align (0.5, 0.5) alpha 0.18 zoom 1.4
        linear 30.0 rotate 360
        repeat
    add halftone(PINK, 0.08)

    ## Title band.
    frame:
        pos (0, 22)
        background ui_frame("chip", (14, 6, 14, 6), PINK, INK)
        padding (40, 2, 50, 4)
        text trial.title font FONT_DISPLAY size 36 color INK

    ## Transcript panel (left): every statement heard so far.
    frame:
        pos (24, 92)
        xysize (300, 380)
        background ui_frame("slot", (40, 40, 40, 40), INK_2, INK_3, fill_alpha=0.9)
        padding (16, 16, 12, 16)

        viewport:
            yinitial 1.0
            mousewheel True
            draggable True
            scrollbars "vertical"
            side_spacing 4

            vbox:
                spacing 10
                for k in seen:
                    $ l = trial.lines[k]
                    $ ln, lc = l.speaker
                    vbox:
                        spacing 2
                        text ln.upper() font FONT_DISPLAY size 16 color lc
                        text (l.pre + l.hot + l.post):
                            font FONT_BODY size 16 xsize 250
                            color (PAPER if k == idx else PAPER_DIM)

    ## The scrolling statement (centre). An `if` per line, so the ATL restarts
    ## every time the line changes.
    for i, ln_obj in enumerate(trial.lines):
        if i == idx:
            fixed:
                xpos 350 ypos 150 xysize (900, 300)
                at debate_line_scroll(trial.seconds_per_line)

                frame:
                    align (0.0, 0.0)
                    background nameplate(spk_color)
                    padding (30, 2, 34, 4)
                    text spk_name.upper() font FONT_DISPLAY size 24 color text_on(spk_color)

                text debate_markup(ln_obj):
                    style "debate_text"
                    ypos 64
                    xsize 900
                    hyperlink_functions DEBATE_LINK_FUNCTIONS

    ## Bullet chamber (bottom).
    frame:
        xalign 0.5 ypos 500
        xsize 1180
        background None
        padding (0, 0, 0, 0)

        vbox:
            spacing 10
            hbox:
                spacing 10
                xalign 0.5
                for b_i, b in enumerate(trial.bullets):
                    textbutton b.name.upper():
                        style "debate_bullet"
                        action SetField(trial, "loaded", b_i)
                        selected (sel == b_i)
                        at bullet_in(b_i), juice_hover(-2.0, 0)

            frame:
                xalign 0.5
                xsize 900
                background ui_frame("chip", (14, 6, 14, 6), INK, YELLOW, fill_alpha=0.92)
                padding (30, 8, 30, 10)
                hbox:
                    spacing 14
                    text "LOADED:" font FONT_DISPLAY size 20 color YELLOW
                    text bullet.desc font FONT_BODY size 19 color PAPER xmaximum 700

            text _("Click a {color=#ffe14a}yellow weak point{/color} to fire. Switch bullets with {font=DejaVuSans.ttf}←→{/font} or the mouse wheel."):
                font FONT_UI size 16 color PAPER_DIM xalign 0.5

    ## Cycle statements.
    timer trial.seconds_per_line repeat True action [
        SetScreenVariable("idx", (idx + 1) % len(trial.lines)),
        If(((idx + 1) % len(trial.lines)) in seen, NullAction(),
            SetScreenVariable("seen", seen + [ (idx + 1) % len(trial.lines) ])),
        ]

    key "K_LEFT" action SetField(trial, "loaded", (sel - 1) % len(trial.bullets))
    key "K_RIGHT" action SetField(trial, "loaded", (sel + 1) % len(trial.bullets))
    key "mouseup_4" action SetField(trial, "loaded", (sel - 1) % len(trial.bullets))
    key "mouseup_5" action SetField(trial, "loaded", (sel + 1) % len(trial.bullets))


style debate_text is default
style debate_weak_text is debate_text
style debate_bullet is button
style debate_bullet_text is default

style debate_text:
    font FONT_DISPLAY
    size 46
    color PAPER
    outlines [ (4, INK, 0, 0) ]

style debate_weak_text:
    color YELLOW
    hover_color PINK
    underline True

style debate_bullet:
    padding (26, 6, 30, 8)
    background ui_frame("chip", (14, 6, 14, 6), INK, PAPER)
    hover_background ui_frame("chip", (14, 6, 14, 6), PINK, INK)
    selected_background ui_frame("chip", (14, 6, 14, 6), YELLOW, INK, offset=PINK, offset_xy=(5, 4))

style debate_bullet_text:
    font FONT_DISPLAY
    size 22
    idle_color PAPER
    hover_color INK
    selected_color INK


## Hit / miss effect -------------------------------------------------------------------
##
## call screen debate_hit(True)   -> pink flash, crack lines, ink splat, slam text
## call screen debate_hit(False)  -> glitch + "MISFIRE"

transform hit_text_in:
    alpha 0.0 zoom 3.2 rotate -12
    easein 0.14 alpha 1.0 zoom 1.0 rotate -6
    linear 0.04 zoom 1.06
    linear 0.06 zoom 1.0

transform hit_shake:
    xoffset 0 yoffset 0
    linear 0.03 xoffset 22 yoffset -10
    linear 0.03 xoffset -20 yoffset 8
    linear 0.04 xoffset 12 yoffset -5
    linear 0.05 xoffset -6 yoffset 2
    linear 0.06 xoffset 0 yoffset 0

screen debate_hit(good=True):

    modal True
    zorder 320

    fixed:
        at hit_shake

        if good:
            add Solid(PAPER) at transform:
                alpha 1.0
                linear 0.18 alpha 0.0
            add "fx splat_a" at transform:
                align (0.5, 0.5) zoom 1.6 alpha 0.0 rotate 10
                easein 0.08 alpha 1.0 zoom 1.25
            add "fx slash_band" at transform:
                rotate -8 transform_anchor True
                xpos 1400 ypos -80 alpha 0.9
                easein 0.18 xpos -2600
            text _("TRUTH HIT!"):
                font FONT_DISPLAY size 150 color PAPER
                outlines [ (8, INK, 0, 0), (16, PINK, 0, 0) ]
                align (0.5, 0.48)
                at hit_text_in
        else:
            add Solid(INK + "b0")
            text _("MISFIRE"):
                font FONT_DISPLAY size 140 color INK
                outlines [ (8, PAPER, 0, 0) ]
                align (0.5, 0.48)
                at hit_text_in, glitch_loop(0.4)
            text _("That bullet doesn't cut it. Try again."):
                font FONT_UI size 26 color PAPER
                xalign 0.5 ypos 470

    timer 0.01 action Play("audio", "audio/sfx_slam.wav" if good else "audio/sfx_glitch.wav")
    key "dismiss" action Return()
    timer (1.3 if good else 1.6) action Return()


## A playable demo (Extras > Truth Bullet Demo) --------------------------------------

label debate_demo:

    scene bg hall with pink_slash
    $ quick_menu = False

    show kyoko at spr_left
    show leon at spr_right

    narrator "{b}TRUTH BULLET DEMO{/b}. Find the contradiction and shoot it down."

    $ demo_trial = Debate(
        lines=[
            DebateLine("kyoko", "The classroom door was locked from the inside."),
            DebateLine("leon", "So the culprit got out |through the window|, easy!", weak="window"),
            DebateLine("mondo", "Through the window? It's three floors up, man."),
            DebateLine("leon", "Then they |climbed down a rope| or somethin'!", weak="rope"),
            DebateLine("kaede", "Let's not jump to conclusions yet..."),
        ],
        bullets=[
            TruthBullet("bolts", "Bolted Plates", "Steel plates are welded over every window, from the inside."),
            TruthBullet("camera", "Hallway Camera", "It turns to follow anyone who moves in the corridor."),
            TruthBullet("clock", "Classroom Clock", "It read 7:56 when everyone woke up."),
        ],
        answer=("window", "bolts"))

    call debate(demo_trial)

    show kyoko happy
    kyoko "Exactly. The windows are sealed with bolted steel plates. Nobody left that way."
    show leon shocked
    leon "Wh-what?! Okay, okay, my bad!"

    $ splat()
    "{b}DEMO COMPLETE.{/b} Build your own with Debate(), DebateLine() and TruthBullet(). See debate.rpy."

    $ quick_menu = True
    return
