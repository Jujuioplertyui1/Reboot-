## theme.rpy ###################################################################
##
## The single source of truth for REBOOT's look: palette, fonts and the helpers
## that turn the white UI masks in gui/ui/ (made by tools/make_ui.py) into
## coloured pieces. Change a colour here and every tinted piece of UI follows.
##
## Pop-art noir: hot pink, near-black and off-white do the work. Yellow and cyan
## are accents only. Use them for a stripe or a highlight, never for a panel.
##
## This file runs before gui.rpy (init offset -10) so gui.rpy can use it.

init offset = -10

## Palette ---------------------------------------------------------------------

define PINK = "#ff2e93"          ## the brand colour
define PINK_DEEP = "#a8105f"     ## pressed / shadowed pink
define INK = "#0e0b12"           ## near-black
define INK_2 = "#1b1621"         ## raised near-black (cards, panels)
define INK_3 = "#2c2533"         ## borders on dark, disabled
define PAPER = "#f3eee4"         ## off-white
define PAPER_DIM = "#a59e93"     ## secondary text on dark
define YELLOW = "#ffe14a"        ## accent only
define CYAN = "#2ee6e6"          ## accent only

## Text colour used on top of the player's neutral nameplate.
define PLAYER_COLOR = "#d6d0c4"

## Fonts (SIL Open Font License 1.1, see game/fonts/OFL-*.txt) ----------------
##
## One heavy display face for names and titles, one clean face for reading.

define FONT_DISPLAY = "fonts/Anton-Regular.ttf"
define FONT_BODY = "fonts/Barlow-Medium.ttf"
define FONT_BODY_ITALIC = "fonts/Barlow-MediumItalic.ttf"
define FONT_UI = "fonts/Barlow-Bold.ttf"
## Ren'Py ships DejaVu Sans. Use it for symbols the two faces lack (█ ♥ ▸).
define FONT_SYMBOL = "DejaVuSans.ttf"

init python:
    ## {i} and {b} inside dialogue use the real italic / bold cuts.
    config.font_replacement_map[FONT_BODY, False, True] = (FONT_BODY_ITALIC, False, False)
    config.font_replacement_map[FONT_BODY, True, False] = (FONT_UI, False, False)
    config.font_replacement_map[FONT_BODY, True, True] = (FONT_UI, False, False)


## Tinting helpers ---------------------------------------------------------------

init python:

    def tinted(path, color, alpha=1.0):
        """A white mask from gui/ui/ (or anywhere) recoloured to `color`."""
        m = TintMatrix(color)
        if alpha < 1.0:
            m = OpacityMatrix(alpha) * m
        return Transform(path, matrixcolor=m)

    def ui_frame(name, borders, fill, line=None, offset=None, offset_xy=(7, 6), fill_alpha=1.0, tile=False):
        """
        A resizable piece of UI built from `gui/ui/<name>_fill.png` and
        `gui/ui/<name>_line.png`. `offset` is a hard, flat "misprint" block
        behind the shape. It is not a blurred drop shadow.
        """
        l, t, r, b = borders
        layers = [ ]
        if offset is not None:
            layers.append(Transform(Frame(tinted("gui/ui/%s_fill.png" % name, offset), l, t, r, b, tile=tile),
                xoffset=offset_xy[0], yoffset=offset_xy[1]))
        layers.append(Frame(tinted("gui/ui/%s_fill.png" % name, fill, fill_alpha), l, t, r, b, tile=tile))
        if line is not None:
            layers.append(Frame(tinted("gui/ui/%s_line.png" % name, line), l, t, r, b, tile=tile))
        return Fixed(*layers)

    def text_on(color):
        """INK or PAPER, whichever reads better on top of `color`."""
        c = Color(color)
        r, g, b = c.rgb
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        return INK if lum > 0.55 else PAPER

    def nameplate(color):
        """The slanted name tab used in the say screen, in `color`."""
        return Fixed(
            Frame(tinted("gui/ui/nb_fill.png", color), 40, 8, 40, 8),
            Frame("gui/ui/nb_line.png", 40, 8, 40, 8),
        )

    def halftone(color, alpha=0.12):
        """A tiled halftone dot field."""
        return Frame(tinted("gui/ui/halftone_tile.png", color, alpha), 0, 0, tile=True)


## Shared UI images -----------------------------------------------------------------

## Dialogue box layers (1280x210). The halftone dots give it the print texture.
image textbox_slab = Fixed(
    tinted("gui/ui/tb_shadow.png", PINK),
    tinted("gui/ui/tb_fill.png", INK, 0.94),
    tinted("gui/ui/tb_dots.png", PINK, 0.32),
    tinted("gui/ui/tb_line.png", PAPER),
    tinted("gui/ui/tb_accent.png", YELLOW),
    xysize=(1280, 210))

## Click-to-continue arrow.
image ctc_arrow:
    tinted("gui/ui/ctc_fill.png", PINK)
    zoom 0.6 yoffset 4
    block:
        ease 0.35 yoffset 10
        ease 0.35 yoffset 4
        repeat

## Game-menu backdrop: diagonal pink slab, torn paper edge, halftone dark side.
image menu_backdrop = Fixed(
    Solid(INK),
    tinted("gui/ui/menu_dots.png", PINK, 0.28),
    tinted("gui/ui/menu_rule.png", YELLOW, 0.35),
    tinted("gui/ui/menu_torn.png", PAPER),
    tinted("gui/ui/menu_slab.png", PINK),
    xysize=(1280, 720))
