## sprites.rpy #################################################################
##
## Character sprites: file lookup with a safe placeholder, the expression
## system, placement presets, idle bob and dim-when-not-speaking.
##
## Dropping in art
## ---------------
## Put files at  images/characters/<tag>/<tag>_<expression>.png
##   e.g.        images/characters/maki/maki_angry.png
## and restart the game. Tags are listed in characters.rpy. Expressions:
##   neutral happy sad angry shocked smug blush despair
## A missing expression falls back to that character's neutral art, and
## missing neutral art falls back to a flat silhouette in the character's
## colour with their name on it, so the game never crashes on missing art.
## Sprites are anchored bottom-centre; ~520-620 px wide and ~700-760 px tall
## at 1280x720 looks right. Keep them as trimmed PNGs.
##
## Using them
## ----------
##   show maki angry at spr_left           # show / change expression
##   show maki happy                       # change expression, keep position
##   maki shocked "No way."                # change expression as she speaks
##   hide maki
##
## Placement presets: spr_far_left, spr_left, spr_center, spr_right,
## spr_far_right. Entrances: enter_left(x), enter_right(x), pop_in(x).
## (The older char_left / char_center / char_right / slide_in_* names used by
## the prologue still work.)
##
## The sprite of whoever is speaking stays bright; everyone else dims a little.
## Narration and inner thoughts leave everyone bright.

define EXPRESSIONS = ("neutral", "happy", "sad", "angry", "shocked", "smug", "blush", "despair")

## Who is talking right now (a cast tag, "player", or None). Set by the
## Character callback in characters.rpy. Saved, so rollback restores it.
default speaking = None

## Turn the idle bob off in Preferences (also saves battery on laptops).
default persistent.idle_motion = True

init 1 python:

    def sprite_file(tag, expression):
        """The art file for tag/expression, or None if it isn't there."""
        path = "images/characters/{0}/{0}_{1}.png".format(tag, expression)
        if renpy.loadable(path):
            return path
        return None

    def placeholder_sprite(tag, expression="neutral", labels=True):
        """Flat silhouette in the character's colour, labelled with the name."""
        entry = CAST_BY_TAG.get(tag)
        color = entry.color if entry else PAPER_DIM
        name = entry.short.upper() if entry else tag.upper()
        if not labels:
            return Fixed(tinted("images/characters/_placeholder/silhouette.png", color), xysize=(520, 700))
        return Fixed(
            tinted("images/characters/_placeholder/silhouette.png", color),
            ## Name + expression sit on the face, so they stay visible above
            ## the dialogue box.
            Text(name, font=FONT_DISPLAY, size=46, color=text_on(color),
                outlines=[(4, INK, 0, 0)] if text_on(color) == PAPER else [ ],
                xalign=0.5, ypos=290, layout="nobreak"),
            Fixed(
                Frame(tinted("gui/ui/chip_fill.png", INK), 14, 6, 14, 6),
                Text(expression.upper(), font=FONT_UI, size=20, color=YELLOW, align=(0.5, 0.5)),
                xysize=(150, 34), xalign=0.5, ypos=356),
            xysize=(520, 700))

    def has_sprite_art(tag):
        """True if this cast member has any real art (not the placeholder)."""
        entry = CAST_BY_TAG.get(tag)
        if sprite_file(tag, "neutral"):
            return True
        return bool(entry and entry.legacy and renpy.loadable(entry.legacy))

    def sprite_raw(tag, expression="neutral"):
        """
        The plain sprite (no bob, no dimming) for tag/expression, resolving the
        fallbacks. Also accepts a displayable and returns it unchanged.
        """
        if not isinstance(tag, str):
            return tag
        f = sprite_file(tag, expression) or sprite_file(tag, "neutral")
        if f:
            return f
        entry = CAST_BY_TAG.get(tag)
        if entry is not None and entry.legacy and renpy.loadable(entry.legacy):
            return entry.legacy
        if entry is None and renpy.has_image(tag):
            return tag
        return placeholder_sprite(tag, expression)

    ## Focus (dim when not speaking) + idle bob, driven by one transform
    ## function. It only redraws every frame while something is moving.
    ## (A class, not a closure, so it can be pickled into save files.)

    import math

    _FOCUS_TIME = 0.18      ## seconds to dim / brighten
    _BOB_PERIOD = 4.6       ## seconds per breath
    _BOB_HEIGHT = 4.0       ## pixels

    class SpriteLive(object):

        def __init__(self, tag):
            self.tag = tag
            self.phase = (sum(ord(c) for c in tag) % 23) / 23.0 * _BOB_PERIOD

        def target(self):
            s = store.speaking
            if s is None or s == self.tag:
                return 1.0
            return 0.0

        def __call__(self, trans, st, at):
            target = self.target()
            last_st = getattr(trans, "_rb_st", None)
            level = getattr(trans, "_rb_level", None)
            if level is None or last_st is None or st < last_st:
                level = target
            else:
                step = (st - last_st) / _FOCUS_TIME
                if level < target:
                    level = min(target, level + step)
                elif level > target:
                    level = max(target, level - step)
            trans._rb_st = st
            trans._rb_level = level

            dim = 1.0 - level
            trans.matrixcolor = SaturationMatrix(1.0 - 0.45 * dim) * BrightnessMatrix(-0.22 * dim)

            moving = level != target
            if persistent.idle_motion:
                t = (st + self.phase) / _BOB_PERIOD
                trans.yoffset = int(round(-_BOB_HEIGHT * (0.5 - 0.5 * math.cos(t * 2 * math.pi))))
                moving = True
            else:
                trans.yoffset = 0

            return 0 if moving else 0.1

    def define_sprites(tag):
        """Defines `tag`, `tag neutral`, `tag happy`, ... for one cast member."""
        for e in EXPRESSIONS:
            renpy.image((tag, e), At(sprite_raw(tag, e), Transform(function=SpriteLive(tag))))
        ## `show maki` with no expression = neutral.
        renpy.image(tag, At(sprite_raw(tag, "neutral"), Transform(function=SpriteLive(tag))))

    for _e in CAST:
        define_sprites(_e.tag)


## Placement presets --------------------------------------------------------------

transform spr_at(x=0.5):
    xalign x yalign 1.0 yoffset 40

transform spr_far_left:
    spr_at(0.0)
transform spr_left:
    spr_at(0.18)
transform spr_center:
    spr_at(0.5)
transform spr_right:
    spr_at(0.82)
transform spr_far_right:
    spr_at(1.0)

## Older names used by the prologue.
transform char_left:
    spr_at(0.12)
transform char_center:
    spr_at(0.5)
transform char_right:
    spr_at(0.88)

## Entrances. They slide in with a hint of motion blur (alpha ramp).
transform enter_left(x=0.18):
    spr_at(x)
    xoffset -500 alpha 0.0
    easein 0.3 xoffset 0 alpha 1.0

transform enter_right(x=0.82):
    spr_at(x)
    xoffset 500 alpha 0.0
    easein 0.3 xoffset 0 alpha 1.0

transform pop_in(x=0.5):
    spr_at(x)
    zoom 0.92 alpha 0.0 yoffset 70
    easeout_back 0.25 zoom 1.0 alpha 1.0 yoffset 40

transform slide_in_left(x=0.12):
    enter_left(x)
transform slide_in_right(x=0.88):
    enter_right(x)

## A quick "jolt" for reactions:  show maki shocked at spr_left, jolt
transform jolt:
    yoffset 0
    easeout 0.06 yoffset -24
    easein 0.12 yoffset 0
