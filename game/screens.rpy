################################################################################
## screens.rpy: REBOOT's pop-art-noir interface
##
## Every piece of UI is built from the white masks in gui/ui/ (made by
## tools/make_ui.py) and tinted with the palette in theme.rpy.
##
## Shared building blocks:
##   juice_hover          tilt + colour flash on hover (hover tick is in style)
##   juicy_button(...)    slanted chip button used across the menus
##   game_menu(title)     diagonal pink slab + torn edge frame for all menus
################################################################################

init offset = -1


################################################################################
## Base styles
################################################################################

style default:
    properties gui.text_properties()
    language gui.language

style input:
    properties gui.text_properties("input", accent=True)
    adjust_spacing False

style hyperlink_text:
    properties gui.text_properties("hyperlink", accent=True)
    hover_underline True

style gui_text:
    properties gui.text_properties("interface")

style button:
    hover_sound "audio/sfx_hover.wav"
    activate_sound "audio/sfx_select.wav"

style button_text is gui_text:
    font FONT_UI
    size 26
    idle_color PAPER
    hover_color PINK
    selected_color YELLOW
    insensitive_color INK_3
    yalign 0.5

style label_text is gui_text:
    font FONT_DISPLAY
    size 30
    color PINK

style prompt_text is gui_text:
    font FONT_BODY
    size 26
    color PAPER

style bar:
    ysize 38
    left_bar Frame(tinted("gui/ui/track.png", PINK), 4, 0, 4, 0)
    right_bar Frame(tinted("gui/ui/track.png", INK_3), 4, 0, 4, 0)
    thumb Fixed(tinted("gui/ui/thumb_fill.png", PAPER), "gui/ui/thumb_line.png", xysize=(28, 38))
    hover_thumb Fixed(tinted("gui/ui/thumb_fill.png", YELLOW), "gui/ui/thumb_line.png", xysize=(28, 38))
    thumb_offset 14

style slider is bar

style vbar:
    xsize 10
    top_bar Solid(INK_3)
    bottom_bar Solid(PINK)

style scrollbar:
    ysize 10
    base_bar Solid(INK_3)
    thumb Solid(PINK)
    hover_thumb Solid(YELLOW)

style vscrollbar:
    xsize 10
    base_bar Solid(INK_3)
    thumb Solid(PINK)
    hover_thumb Solid(YELLOW)

style vslider:
    xsize 10
    base_bar Solid(INK_3)
    thumb Solid(PINK)

style frame:
    padding (16, 12, 16, 12)
    background ui_frame("chip", (14, 6, 14, 6), INK_2, INK_3)


################################################################################
## Shared animation + the "juicy" button
################################################################################

## Hover: tilt, a quick bright flash, then settle. The tick sound comes from
## the button style's hover_sound. matrixtransform doesn't change layout size,
## so neighbouring buttons never jitter.
transform juice_hover(tilt=-2.5, push=6):
    matrixanchor (0.5, 0.5)
    on idle, selected_idle, insensitive:
        easein 0.12 xoffset 0 matrixtransform RotateMatrix(0.0, 0.0, 0.0) matrixcolor BrightnessMatrix(0.0)
    on hover, selected_hover:
        matrixcolor BrightnessMatrix(0.55)
        parallel:
            easein 0.09 xoffset push matrixtransform RotateMatrix(0.0, 0.0, tilt)
        parallel:
            linear 0.2 matrixcolor BrightnessMatrix(0.0)

## Staggered slide-in for lists of buttons.
transform slide_in_stagger(delay=0.0, dx=-60):
    alpha 0.0 xoffset dx
    pause delay
    easeout 0.22 alpha 1.0 xoffset 0

## Slow idle pulse for a primary / selected element.
transform idle_pulse:
    alpha 1.0
    block:
        linear 0.9 alpha 0.55
        linear 0.9 alpha 1.0
        repeat

style jb_button:
    padding (30, 8, 30, 10)
    xminimum 140
    background ui_frame("chip", (14, 6, 14, 6), INK, PAPER)
    hover_background ui_frame("chip", (14, 6, 14, 6), PINK, INK, offset=YELLOW, offset_xy=(5, 4))
    selected_background ui_frame("chip", (14, 6, 14, 6), PAPER, INK)
    selected_hover_background ui_frame("chip", (14, 6, 14, 6), PINK, INK, offset=YELLOW, offset_xy=(5, 4))
    insensitive_background ui_frame("chip", (14, 6, 14, 6), INK_2, INK_3)

style jb_button_text:
    font FONT_DISPLAY
    size 26
    xalign 0.5
    idle_color PAPER
    hover_color INK
    selected_color INK
    insensitive_color INK_3

style jb_small_button is jb_button:
    padding (20, 4, 20, 6)
    xminimum 0

style jb_small_button_text is jb_button_text:
    size 21

style jb_primary_button is jb_button:
    background ui_frame("chip", (14, 6, 14, 6), PINK, INK, offset=INK, offset_xy=(5, 4))

style jb_primary_button_text is jb_button_text:
    idle_color INK

screen juicy_button(label, action, primary=False, small=False, selected=None, sensitive=None):
    textbutton label:
        style ("jb_primary_button" if primary else ("jb_small_button" if small else "jb_button"))
        action action
        selected (renpy.is_selected(action) if selected is None else selected)
        sensitive (renpy.is_sensitive(action) if sensitive is None else sensitive)
        at juice_hover


################################################################################
## In-game screens
################################################################################

## Say screen ##################################################################
##
## Angular dialogue slab with a nameplate tab. Each Character supplies its own
## namebox_background (its colour) via characters.rpy.

screen say(who, what):
    style_prefix "say"

    window:
        id "window"

        if who is not None:

            window:
                id "namebox"
                style "namebox"
                ## Names are already substituted (and player names are
                ## sanitised), so upper-casing here is safe.
                text who.upper() id "who"

        text what id "what"

    ## If there's a side image, display it above the text. Do not display on the
    ## phone variant - there's no room.
    if not renpy.variant("small"):
        add SideImage() xalign 0.0 yalign 1.0


## Make the namebox available for styling through the Character object.
init python:
    config.character_id_prefixes.append('namebox')

style window is default
style say_label is default
style say_dialogue is default
style say_thought is say_dialogue

style namebox is default
style namebox_label is say_label

style window:
    xalign 0.5
    xfill True
    yalign 1.0
    ysize 210
    background "textbox_slab"

style namebox:
    xpos 52
    ypos 2
    ysize 56
    xminimum 230
    padding (44, 4, 48, 6)
    background nameplate(PLAYER_COLOR)

style say_label:
    font FONT_DISPLAY
    size 31
    color INK
    kerning 1.0
    xalign 0.5
    yalign 0.5
    layout "nobreak"

style say_dialogue:
    font FONT_BODY
    size 27
    color PAPER
    line_spacing 3
    xpos 78
    ypos 68
    xsize 1110
    adjust_spacing False


## Input screen ################################################################
##
## Used by renpy.input(). The naming screen has its own (name_entry.rpy).

screen input(prompt):
    style_prefix "input"

    window:

        vbox:
            xpos 78
            ypos 68
            xsize 1110
            spacing 8

            text prompt style "input_prompt"
            input id "input"

style input_prompt is default

style input_prompt:
    font FONT_UI
    size 24
    color PAPER_DIM

style input:
    font FONT_DISPLAY
    size 38
    color PINK
    xmaximum 1110


## Choice screen ###############################################################
##
## Slanted buttons that slide in one after another and shake on hover.

transform choice_hover:
    matrixanchor (0.5, 0.5)
    on idle, insensitive:
        easein 0.1 xoffset 0 matrixtransform RotateMatrix(0.0, 0.0, 0.0)
    on hover:
        matrixtransform RotateMatrix(0.0, 0.0, -1.2)
        linear 0.03 xoffset 8
        linear 0.03 xoffset -7
        linear 0.03 xoffset 5
        linear 0.03 xoffset -3
        linear 0.04 xoffset 0

screen choice(items):
    style_prefix "choice"

    vbox:
        for n, i in enumerate(items):
            fixed:
                fit_first True
                at slide_in_stagger(n * 0.06, 120)
                textbutton i.caption:
                    action i.action
                    at choice_hover

style choice_vbox is vbox
style choice_button is button
style choice_button_text is button_text

style choice_vbox:
    xalign 0.5
    yalign 0.4
    spacing 18

style choice_button:
    xsize 760
    ysize 66
    padding (60, 0, 60, 2)
    background ui_frame("choice", (40, 10, 40, 10), INK, PAPER, fill_alpha=0.94)
    hover_background ui_frame("choice", (40, 10, 40, 10), PINK, INK, offset=YELLOW, offset_xy=(9, 7))
    insensitive_background ui_frame("choice", (40, 10, 40, 10), INK_2, INK_3, fill_alpha=0.9)

style choice_button_text:
    font FONT_UI
    size 27
    xalign 0.5
    textalign 0.5
    idle_color PAPER
    hover_color INK
    insensitive_color INK_3


## Quick Menu screen ###########################################################
##
## Small slanted tabs sitting above the right end of the dialogue box.

screen quick_menu():

    ## Ensure this appears on top of other screens.
    zorder 100

    if quick_menu:

        hbox:
            style_prefix "quick"

            xalign 1.0
            xoffset -22
            ypos 474
            spacing 4

            textbutton _("Back") action Rollback()
            textbutton _("History") action ShowMenu('history')
            textbutton _("Skip") action Skip() alternate Skip(fast=True, confirm=True)
            textbutton _("Auto") action Preference("auto-forward", "toggle")
            textbutton _("Save") action ShowMenu('save')
            textbutton _("Q.Save") action QuickSave()
            textbutton _("Q.Load") action QuickLoad()
            textbutton _("Prefs") action ShowMenu('preferences')


## This code ensures that the quick_menu screen is displayed in-game, whenever
## the player has not explicitly hidden the interface.
init python:
    config.overlay_screens.append("quick_menu")

default quick_menu = True

style quick_button is default
style quick_button_text is button_text

style quick_button:
    hover_sound "audio/sfx_hover.wav"
    activate_sound "audio/sfx_select.wav"
    padding (14, 2, 14, 4)
    background ui_frame("chip", (14, 6, 14, 6), INK, fill_alpha=0.75)
    hover_background ui_frame("chip", (14, 6, 14, 6), PINK)
    selected_background ui_frame("chip", (14, 6, 14, 6), YELLOW)

style quick_button_text:
    font FONT_UI
    size 16
    idle_color PAPER_DIM
    hover_color INK
    selected_color INK


################################################################################
## Main and Game Menu Screens
################################################################################

## Navigation screen ###########################################################
##
## Lives on the pink slab of every game menu. Items slide in, tilt + flash on
## hover; the current page is an ink block with yellow text.

screen nav_item(label, action, n):
    fixed:
        xysize (290, 46)
        at slide_in_stagger(0.04 * n, -80)
        textbutton label:
            style "navigation_button"
            action action
            at juice_hover(-3.0, 10)

screen navigation():

    vbox:
        pos (34, 160)
        spacing 2

        if main_menu:
            use nav_item(_("Start"), Start(), 0)
        else:
            use nav_item(_("History"), ShowMenu("history"), 0)
            use nav_item(_("Save"), ShowMenu("save"), 1)

        use nav_item(_("Load"), ShowMenu("load"), 2)
        use nav_item(_("Preferences"), ShowMenu("preferences"), 3)
        use nav_item(_("Extras"), ShowMenu("extras"), 4)

        if _in_replay:
            use nav_item(_("End Replay"), EndReplay(confirm=True), 5)
        elif not main_menu:
            use nav_item(_("Main Menu"), MainMenu(), 5)

        use nav_item(_("About"), ShowMenu("about"), 6)

        if renpy.variant("pc") or (renpy.variant("web") and not renpy.variant("mobile")):
            ## Help isn't necessary or relevant to mobile devices.
            use nav_item(_("Help"), ShowMenu("help"), 7)

        if renpy.variant("pc"):
            ## The quit button is banned on iOS and unnecessary on Android and
            ## Web.
            use nav_item(_("Quit"), Quit(confirm=not main_menu), 8)


style navigation_button is button
style navigation_button_text is button_text

style navigation_button:
    xsize 290
    ysize 46
    padding (26, 0, 26, 0)
    background None
    hover_background ui_frame("nav", (24, 8, 24, 8), INK, offset=PAPER, offset_xy=(6, 5))
    selected_background ui_frame("nav", (24, 8, 24, 8), INK)
    selected_hover_background ui_frame("nav", (24, 8, 24, 8), INK, offset=YELLOW, offset_xy=(6, 5))

style navigation_button_text:
    font FONT_DISPLAY
    size 30
    yalign 0.5
    idle_color INK
    hover_color PAPER
    selected_color YELLOW
    selected_hover_color YELLOW
    insensitive_color PINK_DEEP


## Main Menu screen ############################################################
##
## The main_menu screen lives in main_menu.rpy (custom REBOOT title screen).


## Game Menu screen ############################################################
##
## Shared frame for every out-of-game menu: diagonal pink slab with a torn
## paper edge on the left (title + navigation), dark halftone on the right
## (content). Called with the title; its children are transcluded.
##
## The scroll parameter can be None, or one of "viewport" or "vpgrid".

transform gm_title_in:
    rotate -5 rotate_pad False transform_anchor True
    alpha 0.0 xoffset -120
    easeout 0.25 alpha 1.0 xoffset 0

transform gm_content_in:
    alpha 0.0 xoffset 40
    easeout 0.22 alpha 1.0 xoffset 0

screen game_menu(title, scroll=None, yinitial=0.0):

    style_prefix "game_menu"

    add "menu_backdrop"

    ## Title, tilted on the slab.
    fixed:
        pos (26, 30)
        xysize (390, 130)
        text title.upper():
            style "game_menu_title"
            at gm_title_in
        frame:
            pos (8, 98)
            background ui_frame("chip", (14, 6, 14, 6), INK)
            padding (18, 0, 18, 2)
            at slide_in_stagger(0.15, -40)
            text "REBOOT // LAST CLASS" font FONT_UI size 16 color YELLOW

    frame:
        style "game_menu_content_frame"
        at gm_content_in

        if scroll == "viewport":

            viewport:
                yinitial yinitial
                scrollbars "vertical"
                mousewheel True
                draggable True
                pagekeys True

                side_yfill True

                vbox:
                    spacing 10
                    transclude

        elif scroll == "vpgrid":

            vpgrid:
                cols 1
                yinitial yinitial

                scrollbars "vertical"
                mousewheel True
                draggable True
                pagekeys True

                side_yfill True

                transclude

        else:

            transclude

    use navigation

    textbutton _("Return"):
        style "return_button"
        action Return()
        at juice_hover(-3.0, 10)

    if main_menu:
        key "game_menu" action ShowMenu("main_menu")


style game_menu_content_frame is empty
style game_menu_viewport is default
style game_menu_side is default
style game_menu_vscrollbar is vscrollbar
style game_menu_label is default
style game_menu_label_text is label_text
style game_menu_title is default

style return_button is navigation_button
style return_button_text is navigation_button_text

style game_menu_title:
    font FONT_DISPLAY
    size 66
    color INK
    layout "nobreak"

style game_menu_content_frame:
    xpos 452
    ypos 46
    xsize 790
    ysize 636
    background None
    padding (0, 0, 0, 0)

style game_menu_viewport:
    xsize 770

style game_menu_vscrollbar:
    unscrollable gui.unscrollable

style game_menu_side:
    spacing 10

style return_button:
    xpos 26
    yalign 1.0
    yoffset -22
    xsize 220
    ysize 50
    background ui_frame("nav", (24, 8, 24, 8), INK)
    hover_background ui_frame("nav", (24, 8, 24, 8), PAPER, INK, offset=YELLOW, offset_xy=(6, 5))

style return_button_text:
    idle_color PAPER
    hover_color INK
    size 30


## Section header used inside menus ----------------------------------------------

screen section(title, color=PINK):
    frame:
        background ui_frame("chip", (14, 6, 14, 6), color)
        padding (22, 1, 26, 3)
        text title font FONT_DISPLAY size 24 color text_on(color)


## About screen ################################################################

screen about():

    tag menu

    use game_menu(_("About"), scroll="viewport"):

        style_prefix "about"

        vbox:
            spacing 14

            use section("[config.name!t]")
            text _("Version [config.version!t]")

            ## gui.about is usually set in options.rpy.
            if gui.about:
                text "[gui.about!t]"

            use section(_("ENGINE"), PAPER)
            text _("Made with {a=https://www.renpy.org/}Ren'Py{/a} [renpy.version_only].\n\n[renpy.license!t]")


style about_label is gui_label
style about_label_text is label_text
style about_text is gui_text

style about_text:
    font FONT_BODY
    size 22
    color PAPER


## Load and Save screens #######################################################

screen save():

    tag menu

    use file_slots(_("Save"))


screen load():

    tag menu

    use file_slots(_("Load"))


screen file_slots(title):

    default page_name_value = FilePageNameInputValue(pattern=_("Page {}"), auto=_("Automatic saves"), quick=_("Quick saves"))

    use game_menu(title):

        fixed:

            ## This ensures the input will get the enter event before any of the
            ## buttons do.
            order_reverse True

            ## The page name, which can be edited by clicking on a button.
            button:
                style "page_label"

                key_events True
                xalign 0.0
                action page_name_value.Toggle()

                input:
                    style "page_label_text"
                    value page_name_value

            ## The grid of file slots.
            grid gui.file_slot_cols gui.file_slot_rows:
                style_prefix "slot"

                xalign 0.0
                ypos 70

                spacing gui.slot_spacing

                for i in range(gui.file_slot_cols * gui.file_slot_rows):

                    $ slot = i + 1

                    button:
                        action FileAction(slot)
                        at juice_hover(-2.0, 0)

                        has fixed:
                            xysize (230, 214)

                        add FileScreenshot(slot, empty=Solid(INK)):
                            pos (10, 12) zoom 0.82

                        frame:
                            pos (0, 0)
                            background ui_frame("chip", (14, 6, 14, 6), YELLOW)
                            padding (12, 0, 14, 1)
                            text "{:02d}".format(slot):
                                style "slot_number_text"

                        text FileTime(slot, format=_("{#file_time}%a %b %d  %H:%M"), empty=_("— EMPTY —")):
                            style "slot_time_text"
                            pos (12, 138)

                        text FileSaveName(slot):
                            style "slot_name_text"
                            pos (12, 166)

                        key "save_delete" action FileDelete(slot)

            ## Buttons to access other pages.
            vbox:
                style_prefix "page"

                xalign 0.0
                yalign 1.0
                spacing 8

                hbox:
                    spacing gui.page_spacing

                    textbutton _("<") action FilePagePrevious()

                    if config.has_autosave:
                        textbutton _("{#auto_page}A") action FilePage("auto")

                    if config.has_quicksave:
                        textbutton _("{#quick_page}Q") action FilePage("quick")

                    ## range(1, 10) gives the numbers from 1 to 9.
                    for page in range(1, 10):
                        textbutton "[page]" action FilePage(page)

                    textbutton _(">") action FilePageNext()

                if config.has_sync:
                    if CurrentScreenName() == "save":
                        textbutton _("Upload Sync"):
                            action UploadSync()
                    else:
                        textbutton _("Download Sync"):
                            action DownloadSync()


style page_label is default
style page_label_text is default
style page_button is button
style page_button_text is button_text

style slot_button is button
style slot_button_text is button_text
style slot_time_text is slot_button_text
style slot_name_text is slot_button_text
style slot_number_text is default

style page_label:
    padding (24, 2, 30, 4)
    background ui_frame("chip", (14, 6, 14, 6), PINK)

style page_label_text:
    font FONT_DISPLAY
    size 34
    color INK
    hover_color PAPER
    layout "nobreak"

style page_button:
    xminimum 52
    padding (12, 2, 12, 4)
    background ui_frame("chip", (14, 6, 14, 6), INK_2, INK_3)
    hover_background ui_frame("chip", (14, 6, 14, 6), PINK, INK)
    selected_background ui_frame("chip", (14, 6, 14, 6), PAPER, INK)

style page_button_text:
    font FONT_DISPLAY
    size 24
    xalign 0.5
    idle_color PAPER
    hover_color INK
    selected_color INK

style slot_button:
    xysize (230, 214)
    padding (0, 0, 0, 0)
    background ui_frame("slot", (40, 40, 40, 40), INK_2, INK_3)
    hover_background ui_frame("slot", (40, 40, 40, 40), INK_2, PINK, offset=PINK, offset_xy=(7, 6))

style slot_time_text:
    font FONT_UI
    size 18
    idle_color PAPER
    hover_color YELLOW

style slot_name_text:
    font FONT_BODY
    size 16
    color PAPER_DIM
    xmaximum 206

style slot_number_text:
    font FONT_DISPLAY
    size 20
    color INK


## Preferences screen ##########################################################

screen preferences():

    tag menu

    use game_menu(_("Preferences"), scroll="viewport"):

        hbox:
            spacing 40

            ## Left: toggles ------------------------------------------------------
            vbox:
                xsize 340
                spacing 12

                if renpy.variant("pc") or renpy.variant("web"):
                    use section(_("DISPLAY"))
                    hbox:
                        spacing 8
                        use juicy_button(_("Window"), Preference("display", "window"), small=True)
                        use juicy_button(_("Fullscreen"), Preference("display", "fullscreen"), small=True)
                    null height 6

                use section(_("SKIP"))
                hbox:
                    spacing 8
                    box_wrap True
                    box_wrap_spacing 8
                    use juicy_button(_("Unseen Text"), Preference("skip", "toggle"), small=True)
                    use juicy_button(_("After Choices"), Preference("after choices", "toggle"), small=True)
                    use juicy_button(_("Transitions"), InvertSelected(Preference("transitions", "toggle")), small=True)
                null height 6

                use section(_("EFFECTS"))
                hbox:
                    spacing 8
                    box_wrap True
                    box_wrap_spacing 8
                    use juicy_button(_("Screen Shake"), ToggleField(persistent, "fx_shake"), small=True)
                    use juicy_button(_("Flashes"), ToggleField(persistent, "fx_flash"), small=True)
                    use juicy_button(_("Idle Motion"), ToggleField(persistent, "idle_motion"), small=True)
                    use juicy_button(_("Text Blips"), ToggleField(persistent, "text_blips"), small=True)
                    if BARKS:
                        use juicy_button(_("Voice Barks"), ToggleField(persistent, "voice_barks"), small=True)
                text _("Lit = on. Turn off Shake / Flashes if they bother you. Blips and voices follow Voice Volume."):
                    style "pref_hint"

            ## Right: sliders -------------------------------------------------------
            vbox:
                xsize 380
                spacing 6
                style_prefix "slider"

                use section(_("TEXT"), PAPER)
                label _("Text Speed")
                bar value Preference("text speed")
                label _("Auto-Forward Time")
                bar value Preference("auto-forward time")

                null height 10
                use section(_("AUDIO"), PAPER)

                if config.has_music:
                    label _("Music Volume")
                    bar value Preference("music volume")

                if config.has_sound:
                    label _("Sound Volume")
                    hbox:
                        spacing 10
                        bar value Preference("sound volume")
                        if config.sample_sound:
                            use juicy_button(_("Test"), Play("sound", config.sample_sound), small=True)

                if config.has_voice:
                    label _("Voice Volume")
                    hbox:
                        spacing 10
                        bar value Preference("voice volume")
                        if config.sample_voice:
                            use juicy_button(_("Test"), Play("voice", config.sample_voice), small=True)

                if config.has_music or config.has_sound or config.has_voice:
                    null height 8
                    use juicy_button(_("Mute All"), Preference("all mute", "toggle"), small=True)


style pref_hint is default
style slider_label is default
style slider_label_text is default
style slider_bar is bar
style slider_slider is slider

style pref_hint:
    font FONT_BODY
    size 18
    color PAPER_DIM

style slider_label:
    top_margin 4

style slider_label_text:
    font FONT_UI
    size 20
    color PAPER

style slider_bar:
    xsize 370

style slider_slider:
    xsize 370


## History screen ##############################################################
##
## Every line with a nameplate chip in the speaker's colour.

screen history():

    tag menu

    ## Avoid predicting this screen, as it can be very large.
    predict False

    use game_menu(_("History"), scroll="viewport", yinitial=1.0):

        style_prefix "history"

        for h in _history_list:

            hbox:
                spacing 16

                fixed:
                    xsize 210
                    yfit True

                    if h.who:
                        $ hc = name_color(h.who)
                        frame:
                            xalign 1.0
                            background nameplate(hc)
                            padding (30, 2, 32, 4)
                            text h.who.upper():
                                substitute False
                                style "history_name_text"
                                color text_on(hc)

                $ what = renpy.filter_text_tags(h.what, allow=gui.history_allow_tags)
                text what:
                    substitute False
                    color (PAPER if h.who else PAPER_DIM)

        if not _history_list:
            use section(_("The dialogue history is empty."), INK_3)


## This determines what tags are allowed to be displayed on the history screen.

define gui.history_allow_tags = { "alt", "noalt", "rt", "rb", "art" }


style history_text is default
style history_name_text is default

style history_text:
    font FONT_BODY
    size 22
    xsize 530
    line_spacing 2

style history_name_text:
    font FONT_DISPLAY
    size 22
    layout "nobreak"


## Help screen #################################################################

screen help():

    tag menu

    default device = "keyboard"

    use game_menu(_("Help"), scroll="viewport"):

        style_prefix "help"

        vbox:
            spacing 12

            hbox:
                spacing 8

                use juicy_button(_("Keyboard"), SetScreenVariable("device", "keyboard"), small=True)
                use juicy_button(_("Mouse"), SetScreenVariable("device", "mouse"), small=True)

                if GamepadExists():
                    use juicy_button(_("Gamepad"), SetScreenVariable("device", "gamepad"), small=True)

            if device == "keyboard":
                use keyboard_help
            elif device == "mouse":
                use mouse_help
            elif device == "gamepad":
                use gamepad_help


screen keyboard_help():

    hbox:
        label _("Enter")
        text _("Advances dialogue and activates the interface.")

    hbox:
        label _("Space")
        text _("Advances dialogue without selecting choices.")

    hbox:
        label _("Arrow Keys")
        text _("Navigate the interface.")

    hbox:
        label _("Escape")
        text _("Accesses the game menu.")

    hbox:
        label _("Ctrl")
        text _("Skips dialogue while held down.")

    hbox:
        label _("Tab")
        text _("Toggles dialogue skipping.")

    hbox:
        label _("Page Up")
        text _("Rolls back to earlier dialogue.")

    hbox:
        label _("Page Down")
        text _("Rolls forward to later dialogue.")

    hbox:
        label "H"
        text _("Hides the user interface.")

    hbox:
        label "S"
        text _("Takes a screenshot.")

    hbox:
        label "V"
        text _("Toggles assistive {a=https://www.renpy.org/l/voicing}self-voicing{/a}.")

    hbox:
        label "Shift+A"
        text _("Opens the accessibility menu.")


screen mouse_help():

    hbox:
        label _("Left Click")
        text _("Advances dialogue and activates the interface.")

    hbox:
        label _("Middle Click")
        text _("Hides the user interface.")

    hbox:
        label _("Right Click")
        text _("Accesses the game menu.")

    hbox:
        label _("Mouse Wheel Up\nClick Rollback Side")
        text _("Rolls back to earlier dialogue.")

    hbox:
        label _("Mouse Wheel Down")
        text _("Rolls forward to later dialogue.")


screen gamepad_help():

    hbox:
        label _("Right Trigger\nA/Bottom Button")
        text _("Advances dialogue and activates the interface.")

    hbox:
        label _("Left Trigger\nLeft Shoulder")
        text _("Rolls back to earlier dialogue.")

    hbox:
        label _("Right Shoulder")
        text _("Rolls forward to later dialogue.")

    hbox:
        label _("D-Pad, Sticks")
        text _("Navigate the interface.")

    hbox:
        label _("Start, Guide")
        text _("Accesses the game menu.")

    hbox:
        label _("Y/Top Button")
        text _("Hides the user interface.")

    use juicy_button(_("Calibrate"), GamepadCalibrate(), small=True)


style help_label is default
style help_label_text is label_text
style help_text is default

style help_label:
    xsize 230
    right_padding 20

style help_label_text:
    font FONT_DISPLAY
    size 22
    color PINK
    xalign 1.0
    textalign 1.0

style help_text:
    font FONT_BODY
    size 22
    color PAPER
    xsize 500


################################################################################
## Additional screens
################################################################################


## Confirm screen ##############################################################
##
## A torn paper card slapped over a darkened screen.

transform confirm_card_in:
    alpha 0.0 zoom 1.25 rotate -6
    easein 0.14 alpha 1.0 zoom 1.0 rotate -2

screen confirm(message, yes_action, no_action):

    ## Ensure other screens do not get input while this screen is displayed.
    modal True

    zorder 200

    style_prefix "confirm"

    add Solid(INK + "d8")
    add halftone(PINK, 0.08)

    frame:
        at confirm_card_in

        vbox:
            xalign .5
            yalign .5
            spacing 26

            label _(message):
                style "confirm_prompt"
                xalign 0.5

            hbox:
                xalign 0.5
                spacing 30

                use juicy_button(_("Yes"), yes_action, primary=True)
                use juicy_button(_("No"), no_action)

    ## Right-click and escape answer "no".
    key "game_menu" action no_action


style confirm_frame is default
style confirm_prompt is default
style confirm_prompt_text is default

style confirm_frame:
    background Frame(tinted("gui/ui/paper_card.png", PAPER), 40, 40, 40, 40)
    padding (70, 60, 70, 60)
    xalign .5
    yalign .5
    xmaximum 760

style confirm_prompt_text:
    font FONT_DISPLAY
    size 34
    color INK
    textalign 0.5
    layout "subtitle"


## Skip indicator screen #######################################################

screen skip_indicator():

    zorder 100
    style_prefix "skip"

    frame:

        hbox:
            spacing 6

            text _("SKIPPING")

            text "▸" at delayed_blink(0.0, 1.0) style "skip_triangle"
            text "▸" at delayed_blink(0.2, 1.0) style "skip_triangle"
            text "▸" at delayed_blink(0.4, 1.0) style "skip_triangle"


## This transform is used to blink the arrows one after another.
transform delayed_blink(delay, cycle):
    alpha .5

    pause delay

    block:
        linear .2 alpha 1.0
        pause .2
        linear .2 alpha 0.5
        pause (cycle - .4)
        repeat


style skip_frame is empty
style skip_text is default
style skip_triangle is skip_text

style skip_frame:
    ypos 16
    xpos -6
    background ui_frame("chip", (14, 6, 14, 6), INK, PINK)
    padding (28, 4, 30, 6)

style skip_text:
    font FONT_DISPLAY
    size 22
    color PAPER

style skip_triangle:
    ## DejaVu Sans has the BLACK RIGHT-POINTING SMALL TRIANGLE glyph.
    font FONT_SYMBOL
    color PINK


## Notify screen ###############################################################

screen notify(message):

    zorder 100
    style_prefix "notify"

    frame at notify_appear:
        text "[message!tq]"

    timer 3.25 action Hide('notify')


transform notify_appear:
    on show:
        alpha 0 xoffset -60
        easeout .2 alpha 1.0 xoffset 0
    on hide:
        linear .4 alpha 0.0


style notify_frame is empty
style notify_text is default

style notify_frame:
    ypos 64
    xpos -6
    background ui_frame("chip", (14, 6, 14, 6), PINK, INK, offset=INK, offset_xy=(5, 4))
    padding (28, 4, 34, 6)

style notify_text:
    font FONT_UI
    size 20
    color INK


## NVL screen ##################################################################
##
## Not used by the prologue; kept working and on-palette.

screen nvl(dialogue, items=None):

    window:
        style "nvl_window"

        has vbox:
            spacing gui.nvl_spacing

        ## Displays dialogue in either a vpgrid or the vbox.
        if gui.nvl_height:

            vpgrid:
                cols 1
                yinitial 1.0

                use nvl_dialogue(dialogue)

        else:

            use nvl_dialogue(dialogue)

        ## Displays the menu, if given. The menu may be displayed incorrectly if
        ## config.narrator_menu is set to True.
        for i in items:

            textbutton i.caption:
                action i.action
                style "nvl_button"

    add SideImage() xalign 0.0 yalign 1.0


screen nvl_dialogue(dialogue):

    for d in dialogue:

        window:
            id d.window_id

            fixed:
                yfit gui.nvl_height is None

                if d.who is not None:

                    text d.who:
                        id d.who_id

                text d.what:
                    id d.what_id


## This controls the maximum number of NVL-mode entries that can be displayed at
## once.
define config.nvl_list_length = gui.nvl_list_length

style nvl_window is default
style nvl_entry is default

style nvl_label is say_label
style nvl_dialogue is say_dialogue

style nvl_button is button
style nvl_button_text is button_text

style nvl_window:
    xfill True
    yfill True

    background Fixed(Solid(INK + "e6"), halftone(PINK, 0.08))
    padding (0, 10, 0, 20)

style nvl_entry:
    xfill True
    ysize gui.nvl_height

style nvl_label:
    xpos gui.nvl_name_xpos
    xanchor gui.nvl_name_xalign
    ypos gui.nvl_name_ypos
    yanchor 0.0
    xsize gui.nvl_name_width
    min_width gui.nvl_name_width
    textalign gui.nvl_name_xalign
    color PINK

style nvl_dialogue:
    xpos gui.nvl_text_xpos
    xanchor gui.nvl_text_xalign
    ypos gui.nvl_text_ypos
    xsize gui.nvl_text_width
    min_width gui.nvl_text_width
    textalign gui.nvl_text_xalign
    layout ("subtitle" if gui.nvl_text_xalign else "tex")

style nvl_thought:
    xpos gui.nvl_thought_xpos
    xanchor gui.nvl_thought_xalign
    ypos gui.nvl_thought_ypos
    xsize gui.nvl_thought_width
    min_width gui.nvl_thought_width
    textalign gui.nvl_thought_xalign
    layout ("subtitle" if gui.nvl_text_xalign else "tex")

style nvl_button:
    xpos gui.nvl_button_xpos
    xanchor gui.nvl_button_xalign

style nvl_button_text:
    font FONT_UI
    size 24


## Bubble screen ###############################################################
##
## Speech bubbles (optional Ren'Py feature, unused by the prologue).
##
## https://www.renpy.org/doc/html/bubble.html#bubble-screen

screen bubble(who, what):
    style_prefix "bubble"

    window:
        id "window"

        if who is not None:

            window:
                id "namebox"
                style "bubble_namebox"

                text who:
                    id "who"

        text what:
            id "what"

style bubble_window is empty
style bubble_namebox is empty
style bubble_who is default
style bubble_what is default

style bubble_window:
    xpadding 30
    top_padding 5
    bottom_padding 5

style bubble_namebox:
    xalign 0.5

style bubble_who:
    xalign 0.5
    textalign 0.5
    font FONT_DISPLAY
    color INK

style bubble_what:
    align (0.5, 0.5)
    textalign 0.5
    layout "subtitle"
    color INK

define bubble.frame = Frame("gui/bubble.png", 55, 55, 55, 95)
define bubble.thoughtframe = Frame("gui/thoughtbubble.png", 55, 55, 55, 55)

define bubble.properties = {
    "bottom_left" : {
        "window_background" : Transform(bubble.frame, xzoom=1, yzoom=1),
        "window_bottom_padding" : 27,
    },

    "bottom_right" : {
        "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=1),
        "window_bottom_padding" : 27,
    },

    "top_left" : {
        "window_background" : Transform(bubble.frame, xzoom=1, yzoom=-1),
        "window_top_padding" : 27,
    },

    "top_right" : {
        "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=-1),
        "window_top_padding" : 27,
    },

    "thought" : {
        "window_background" : bubble.thoughtframe,
    }
}

define bubble.expand_area = {
    "bottom_left" : (0, 0, 0, 22),
    "bottom_right" : (0, 0, 0, 22),
    "top_left" : (0, 22, 0, 0),
    "top_right" : (0, 22, 0, 0),
    "thought" : (0, 0, 0, 0),
}


################################################################################
## Mobile Variants
################################################################################

## Since a mouse may not be present, we replace the quick menu with a version
## that uses fewer and bigger buttons that are easier to touch.
screen quick_menu():
    variant "touch"

    zorder 100

    if quick_menu:

        hbox:
            style_prefix "quick"

            xalign 1.0
            xoffset -22
            ypos 466
            spacing 6

            textbutton _("Back") action Rollback()
            textbutton _("Skip") action Skip() alternate Skip(fast=True, confirm=True)
            textbutton _("Auto") action Preference("auto-forward", "toggle")
            textbutton _("Menu") action ShowMenu()

style quick_button_text:
    variant "touch"
    size 24

style say_dialogue:
    variant "small"
    size 30
