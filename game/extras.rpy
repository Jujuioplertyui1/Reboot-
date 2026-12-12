## extras.rpy ##################################################################
##
## Extras menu: the Cast profile gallery and the class-trial debate demo.
## Reached from the main menu (EXTRAS) and from the game-menu navigation.

screen extras():

    tag menu

    use game_menu(_("Extras")):

        vbox:
            spacing 22

            use extras_card(_("CAST PROFILES"), _("Everyone enrolled at Hollow Spire, with talents and short, spoiler-free profiles. Shows your Free Time bonds and previews each character's expressions."),
                ShowMenu("cast"), 0)

            if main_menu:
                use extras_card(_("TRUTH BULLET DEMO"), _("Try the class-trial debate UI: aim a truth bullet at the weak point in a scrolling argument."),
                    Start("debate_demo"), 1)
            else:
                use extras_card(_("TRUTH BULLET DEMO"), _("Available from the main menu."), None, 1)


screen extras_card(title, desc, action, n):
    button:
        style "extras_card"
        action action
        at slide_in_stagger(0.05 * n, 60), juice_hover(-1.5, 8)

        vbox:
            spacing 6
            text title style "extras_card_title"
            text desc style "extras_card_desc"

style extras_card is button
style extras_card_title is default
style extras_card_desc is default

style extras_card:
    xsize 720
    padding (40, 18, 48, 22)
    background ui_frame("slot", (40, 40, 40, 40), INK_2, PAPER)
    hover_background ui_frame("slot", (40, 40, 40, 40), PINK, INK, offset=YELLOW, offset_xy=(9, 7))
    insensitive_background ui_frame("slot", (40, 40, 40, 40), INK_2, INK_3)

style extras_card_title:
    font FONT_DISPLAY
    size 44
    idle_color PAPER
    hover_color INK
    insensitive_color INK_3

style extras_card_desc:
    font FONT_BODY
    size 21
    idle_color PAPER_DIM
    hover_color INK
    insensitive_color INK_3


## Cast profiles ---------------------------------------------------------------------

## Head-and-shoulders crop of a sprite for the portrait grid.
init python:

    def cast_portrait(tag, size=110):
        """Head-and-shoulders crop. Real art: top 42% of the sprite.
        Placeholder: the known head area of the silhouette, without labels."""
        if has_sprite_art(tag):
            d, crop = sprite_raw(tag, "neutral"), (0.2, 0.0, 0.6, 0.42)
        else:
            d, crop = placeholder_sprite(tag, labels=False), (0.16, 0.16, 0.68, 0.5)
        return Transform(d, crop=crop, crop_relative=True, xysize=(size, size), fit="cover")

    CAST_GROUPS = [("all", _("ALL")), ("girls", _("GIRLS")), ("boys", _("BOYS")), ("spire", _("HOLLOW SPIRE"))]

transform cast_preview_in:
    alpha 0.0 xoffset 60
    easeout 0.2 alpha 1.0 xoffset 0

transform cast_tile_in(delay):
    alpha 0.0 yoffset 20
    pause delay
    easeout 0.18 alpha 1.0 yoffset 0

screen cast():

    tag menu

    default group = "all"
    default sel = CAST[0].tag
    default expr = "neutral"

    $ members = [ e for e in CAST if group == "all" or e.group == group ]
    $ cur = CAST_BY_TAG[sel]

    use game_menu(_("Cast")):

        ## Filter tabs.
        hbox:
            spacing 8
            for g, gl in CAST_GROUPS:
                use juicy_button(gl, SetScreenVariable("group", g), small=True, selected=(group == g))

        ## Portrait grid (left).
        viewport:
            pos (0, 56)
            xysize (380, 580)
            mousewheel True
            draggable True
            scrollbars "vertical"
            side_spacing 6

            vpgrid:
                cols 3
                spacing 10
                for i, e in enumerate(members):
                    button:
                        style "cast_tile"
                        action [ SetScreenVariable("sel", e.tag), SetScreenVariable("expr", "neutral") ]
                        selected (sel == e.tag)
                        at cast_tile_in(0.02 * i), juice_hover(-3.0, 0)

                        fixed:
                            xysize (110, 136)
                            add Solid(INK_2) xysize (110, 110)
                            add cast_portrait(e.tag)
                            add Solid(e.color) ypos 106 xysize (110, 6)
                            text e.short.upper():
                                style "cast_tile_name"
                                ypos 114
                    ## keep the grid rectangular
                    for _k in range((-len(members)) % 3):
                        null

        ## Detail panel (right).
        fixed:
            pos (400, 56)
            xysize (370, 580)
            at cast_preview_in

            ## Big sprite preview behind the text.
            add Solid(INK_2 + "cc") xysize (370, 580)
            add halftone(cur.color, 0.18) xysize (370, 580)
            add sprite_raw(cur.tag, expr):
                xalign 0.5 yalign 1.0 zoom 0.55 yoffset -64

            vbox:
                pos (16, 16)
                spacing 4
                xsize 340

                frame:
                    background nameplate(cur.color)
                    padding (34, 2, 38, 4)
                    text cur.name.upper():
                        font FONT_DISPLAY size 30 color text_on(cur.color) layout "nobreak"

                frame:
                    background ui_frame("chip", (14, 6, 14, 6), INK)
                    padding (22, 0, 24, 2)
                    text cur.talent.upper() font FONT_UI size 18 color YELLOW

            $ best = (persistent.ft_bond_best or { }).get(cur.tag, 0)

            vbox:
                pos (12, 100)
                spacing 8

                frame:
                    xsize 346
                    background ui_frame("chip", (14, 6, 14, 6), INK, PAPER, fill_alpha=0.92)
                    padding (24, 12, 24, 14)
                    text cur.blurb font FONT_BODY size 19 color PAPER

                ## Free Time bond (best on this machine) and what you've learned.
                frame:
                    xsize 346
                    background ui_frame("chip", (14, 6, 14, 6), INK, cur.color, fill_alpha=0.92)
                    padding (24, 8, 24, 10)
                    vbox:
                        spacing 4
                        hbox:
                            spacing 10
                            text _("BOND") font FONT_UI size 17 color YELLOW yalign 0.5
                            text hearts(best, available=ft_events(cur.tag)) size 24
                        for note in FT_NOTES.get(cur.tag, [ ])[:best]:
                            text "· " + note font FONT_BODY size 17 color PAPER substitute False
                        if not best:
                            text _("Spend Free Time together to learn more.") font FONT_BODY size 17 color PAPER_DIM

            ## Expression preview: 4 x 2 grid.
            grid 4 2:
                pos (10, 500)
                spacing 4
                for ex in EXPRESSIONS:
                    textbutton ex.upper():
                        style "cast_expr_button"
                        action SetScreenVariable("expr", ex)
                        selected (expr == ex)
                        tooltip ex

style cast_tile is button
style cast_tile_name is default
style cast_expr_button is button
style cast_expr_button_text is button_text

style cast_tile:
    padding (4, 4, 4, 4)
    background ui_frame("chip", (14, 6, 14, 6), INK, INK_3)
    hover_background ui_frame("chip", (14, 6, 14, 6), PINK, INK)
    selected_background ui_frame("chip", (14, 6, 14, 6), YELLOW, INK)
    selected_hover_background ui_frame("chip", (14, 6, 14, 6), PINK, INK)

style cast_tile_name:
    font FONT_DISPLAY
    size 17
    xalign 0.5
    idle_color PAPER
    hover_color INK
    selected_color INK
    layout "nobreak"

style cast_expr_button:
    xsize 84
    padding (10, 2, 10, 4)
    background ui_frame("chip", (14, 6, 14, 6), INK, INK_3)
    hover_background ui_frame("chip", (14, 6, 14, 6), PINK)
    selected_background ui_frame("chip", (14, 6, 14, 6), PAPER)

style cast_expr_button_text:
    font FONT_DISPLAY
    size 16
    xalign 0.5
    idle_color PAPER
    hover_color INK
    selected_color INK
