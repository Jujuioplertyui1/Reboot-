## name_entry.rpy ##############################################################
##
## "Student registration": the player names their character.
##
##     call name_player       # sets player_name, with a confirm / redo step
##
## Rules: whitespace is trimmed and collapsed, at most NAME_MAX characters,
## and characters that would break Ren'Py text ([ ] { } \ < >) are removed.
## An empty name falls back to NAME_DEFAULT.

define NAME_DEFAULT = "Kamini"
define NAME_MAX = 16
define NAME_EXCLUDE = "[]{}\\<>"

init python:

    def sanitize_name(raw, default=None, limit=None):
        default = NAME_DEFAULT if default is None else default
        limit = NAME_MAX if limit is None else limit
        s = "" if raw is None else str(raw)
        s = "".join(c for c in s if c not in NAME_EXCLUDE and c.isprintable())
        s = " ".join(s.split())
        s = s[:limit].strip()
        return s or default


default name_draft = ""

label name_player:

    $ name_draft = player_name or NAME_DEFAULT

label .ask:

    window hide
    call screen name_entry(name_draft)
    $ player_name = sanitize_name(_return)
    $ name_draft = player_name

    ## Clickable confirm card (no multiple-choice menu).
    call screen name_confirm(player_name)
    if not _return:
        jump .ask

    return


## The registration card -------------------------------------------------------------

transform reg_slab_in:
    xoffset -900
    easeout 0.35 xoffset 0

transform reg_card_in:
    alpha 0.0 xoffset 160 rotate 4
    pause 0.15
    easeout 0.3 alpha 1.0 xoffset 0 rotate -2

transform reg_caret:
    alpha 1.0
    pause 0.45
    alpha 0.0
    pause 0.35
    repeat

screen name_entry(initial):

    modal True
    zorder 150

    default name_value = VariableInputValue("name_draft", returnable=True)

    on "show" action SetVariable("name_draft", initial)

    add "menu_backdrop"
    add halftone(PAPER, 0.05)

    ## Big diagonal title on the pink slab.
    fixed:
        at reg_slab_in
        text "ENROLL":
            font FONT_DISPLAY size 150 color INK
            at transform:
                pos (180, 360) anchor (0.5, 0.5) rotate -82

    ## The form card.
    frame:
        at reg_card_in
        pos (470, 130)
        xsize 720
        padding (56, 40, 56, 44)
        background ui_frame("slot", (40, 40, 40, 40), INK_2, PAPER, offset=PINK, offset_xy=(12, 10))

        vbox:
            spacing 14

            hbox:
                spacing 14
                frame:
                    background ui_frame("chip", (14, 6, 14, 6), YELLOW)
                    padding (22, 2, 22, 4)
                    text "FORM 00-A" font FONT_UI size 20 color INK
                text "HOLLOW SPIRE ACADEMY // STUDENT REGISTRATION":
                    font FONT_UI size 20 color PAPER_DIM yalign 0.5

            text "WHAT'S YOUR NAME?" font FONT_DISPLAY size 64 color PAPER

            ## Input field: an off-white slanted bar.
            button:
                xfill True ysize 84
                padding (34, 0, 34, 0)
                background ui_frame("nav", (24, 8, 24, 8), PAPER, INK)
                key_events True
                action name_value.Enable()

                hbox:
                    yalign 0.5
                    input:
                        value name_value
                        length NAME_MAX
                        exclude NAME_EXCLUDE
                        font FONT_DISPLAY size 48 color INK
                        caret At(Solid(PINK, xysize=(5, 46)), reg_caret)
                        copypaste True

            hbox:
                xfill True
                text "Letters, numbers and spaces. Up to [NAME_MAX] characters. Leave it empty to use \"[NAME_DEFAULT]\".":
                    font FONT_BODY size 19 color PAPER_DIM
                    xmaximum 470
                text "{}/{}".format(len(name_draft), NAME_MAX):
                    font FONT_DISPLAY size 28 xalign 1.0
                    color (PINK if len(name_draft) >= NAME_MAX else PAPER)

            null height 6

            hbox:
                spacing 22
                xalign 1.0
                use juicy_button(_("RESET"), SetVariable("name_draft", NAME_DEFAULT), small=True)
                use juicy_button(_("CONFIRM"), Return(name_draft), primary=True)

    key "K_RETURN" action Return(name_draft)
    key "K_KP_ENTER" action Return(name_draft)


## "Is [player_name] right?" -- the stamped confirmation card.
transform reg_stamp_in:
    alpha 0.0 zoom 2.2 rotate -18
    pause 0.15
    easein 0.14 alpha 1.0 zoom 1.0 rotate -8

screen name_confirm(name):

    modal True
    zorder 150

    add "menu_backdrop"
    add Solid(INK + "99")

    frame:
        at reg_card_in
        align (0.5, 0.45)
        xsize 760
        padding (56, 40, 56, 44)
        background ui_frame("slot", (40, 40, 40, 40), INK_2, PAPER, offset=PINK, offset_xy=(12, 10))

        vbox:
            spacing 10
            xfill True

            text _("IS THIS RIGHT?") font FONT_UI size 24 color PAPER_DIM

            fixed:
                xfill True ysize 120
                text name.upper():
                    substitute False
                    font FONT_DISPLAY size 92 color PAPER yalign 0.5
                    outlines [(5, INK, 0, 0)]
                frame:
                    align (1.0, 0.5)
                    background ui_frame("chip", (14, 6, 14, 6), PINK, INK)
                    padding (24, 4, 26, 6)
                    at reg_stamp_in
                    text _("ENROLLED") font FONT_DISPLAY size 40 color INK

            text _("Classmates will call you by this name.") font FONT_BODY size 21 color PAPER_DIM

            null height 10

            hbox:
                spacing 22
                xalign 1.0
                use juicy_button(_("REDO"), Return(False), small=True)
                use juicy_button(_("YES, THAT'S ME"), Return(True), primary=True)

    timer 0.3 action Play("sound", "audio/sfx_slam.wav")
    key "K_RETURN" action Return(True)
    key "K_KP_ENTER" action Return(True)
    key "K_ESCAPE" action Return(False)
