## characters.rpy ##############################################################
##
## The cast: one entry per character (tag, name, talent, colour, blurb), and a
## Character() for each that speaks with a nameplate in their colour.
##
## Each Character also carries:
##     .tag     image tag for sprites (images/characters/<tag>/...)
##     .talent  title / talent string
##     .color   nameplate colour
##     .blurb   short, spoiler-free profile text (Extras > Cast)
## e.g.  $ renpy.notify(kaede.talent)
##
## The speaking character's sprite stays bright; the rest dim (sprites.rpy).

## The player's name. Set by the naming screen at the start of the prologue
## (name_entry.rpy). A normal default, so it is saved with the game.
default player_name = "Kamini"

## Text blips on/off (Preferences > Effects). Off unless the player turns them
## on: the cast speak through voice barks (barks.rpy) once there are clips.
default persistent.text_blips = False

init 1 python:
    ## Builds before the recorded audio had blips on by default; switch them
    ## off once for anyone who played one of those.
    if (persistent.audio_version or 0) < 2:
        persistent.text_blips = False
        persistent.audio_version = 2


init -1 python:

    class CastEntry(object):
        """Static profile data for one cast member. Never changes after init."""

        def __init__(self, tag, name, talent, color, blurb, group, short=None, legacy=None):
            self.tag = tag
            self.name = name
            self.talent = talent
            self.color = color
            self.blurb = blurb
            self.group = group          ## "girls", "boys" or "spire"
            self.short = short or name.split()[0]
            self.legacy = legacy        ## older single-image art, used as neutral

    CAST = [
        ## Girls ------------------------------------------------------------------
        CastEntry("maki", "Maki Harukawa", "Ultimate Child Caregiver", "#c8102e",
            "Quiet, blunt and hard to read. Little kids adore her, and she claims not to know why. She doesn't do small talk.",
            "girls"),
        CastEntry("kaede", "Kaede Akamatsu", "Ultimate Pianist", "#ffc23d",
            "Warm, upbeat and a little headstrong. She hums melodies under her breath and is always the first to say \"let's work together.\"",
            "girls"),
        CastEntry("miu", "Miu Iruma", "Ultimate Inventor", "#e040fb",
            "A loud, crude genius who can build almost anything out of almost nothing. Her mouth runs faster than her machines.",
            "girls"),
        CastEntry("chiaki", "Chiaki Nanami", "Ultimate Gamer", "#8c9eff",
            "Sleepy and soft-spoken, but she reads people the way she reads a boss fight: patterns first, then the opening.",
            "girls"),
        CastEntry("toko", "Toko Fukawa", "Ultimate Writing Prodigy", "#6a4c93",
            "A bestselling novelist with a sharp tongue and very little trust in anyone. Her nerves fray fast. Her prose never does.",
            "girls"),
        CastEntry("ibuki", "Ibuki Mioda", "Ultimate Musician", "#4fc3f7",
            "A hyperactive rock musician who treats every room like a stage. Volume: always maximum.",
            "girls"),
        CastEntry("sonia", "Sonia Nevermind", "Ultimate Princess", "#2ecc71",
            "Gracious royalty from a small European nation. She is endlessly curious about ordinary life, and about the occult.",
            "girls"),
        CastEntry("sayaka", "Sayaka Maizono", "Ultimate Pop Sensation", "#3d5afe",
            "The lead singer of a chart-topping idol group. She's friendly, sharp and sometimes a little too good at guessing what you're thinking.",
            "girls"),
        CastEntry("kyoko", "Kyoko Kirigiri", "Ultimate Detective", "#b39ddb",
            "Cool, composed and sparing with words. She always wears gloves and never shows her hand before she has to.",
            "girls"),

        ## Boys -------------------------------------------------------------------
        CastEntry("leon", "Leon Kuwata", "Ultimate Baseball Star", "#ff5a36",
            "A star pitcher who would rather be a rock star. He's laid-back and flashy, and it's easy to get on his good side.",
            "boys"),
        CastEntry("mondo", "Mondo Owada", "Ultimate Biker Gang Leader", "#8d6e63",
            "The hot-headed leader of a huge biker gang. He has a short fuse and a big pompadour, and he never breaks a promise between men.",
            "boys"),
        CastEntry("makoto", "Makoto Naegi", "Ultimate Lucky Student", "#9ccc65",
            "A painfully ordinary guy who won a lottery to get in. His real talent might be staying hopeful when nobody else can.",
            "boys"),
        CastEntry("hajime", "Hajime Hinata", "Ultimate ???", "#26a69a",
            "Level-headed and a natural straight man. He can't quite remember what his talent is, and it bugs him more than he lets on.",
            "boys"),
        CastEntry("fuyuhiko", "Fuyuhiko Kuzuryu", "Ultimate Yakuza", "#546e7a",
            "The heir to a major crime family. He hates being called baby-faced, and he tries hard to look tougher than he feels.",
            "boys"),
        CastEntry("shuichi", "Shuichi Saihara", "Ultimate Detective", "#283593",
            "A reserved, self-doubting detective who hides under the brim of his cap. When it matters, his deductions cut deep.",
            "boys"),

        ## Hollow Spire originals (the prologue's classmates) --------------------
        CastEntry("mika", "Mika Tsuruoka", "Spire Scholar: Fencing Champion", "#ff8a80",
            "Three-time national fencing champion. She's proud and precise, and she has no patience for people who stare.",
            "spire", legacy="images/char/mika.png"),
        CastEntry("daichi", "Daichi Ogura", "Spire Scholar: Street Food Prodigy", "#c0ca33",
            "He ran a food stall that made the dining guides at fourteen. Loud, friendly and always thinking about the next meal.",
            "spire", legacy="images/char/daichi.png"),
        CastEntry("noa", "Noa Fujisaki", "Spire Scholar: Teen Systems Hacker", "#64ffda",
            "Breaks into things. Legally. Mostly. Speaks in short sentences and trusts the network more than people.",
            "spire", legacy="images/char/noa.png"),
    ]

    CAST_BY_TAG = dict((e.tag, e) for e in CAST)


    ## Speaker callback --------------------------------------------------------------
    ##
    ## Every Character passes cb_name=<tag> (or "player" / None). Before a line
    ## is shown we record who is talking, which the sprites use to dim, and
    ## see whether it has a voice bark (barks.rpy).

    class _LineState(object):
        barked = False

    _line_state = _LineState()

    def speaker_callback(event, interact=True, name=None, what=None, **kwargs):
        if event == "begin":
            store.speaking = name
            _line_state.barked = bool(interact and bark_begin(name, what))
        if not interact:
            return
        ## Text blips: a soft clicking in the speaker's voice while the line
        ## types out (Preferences > Text Blips; volume = Voice Volume). Not
        ## over a bark.
        if event == "show_done":
            v = VOICE_OF.get(name)
            if (v and persistent.text_blips and not _line_state.barked and preferences.text_cps
                    and not renpy.is_skipping() and not preferences.self_voicing):
                renpy.sound.play("audio/blip_%s.ogg" % v, channel="blip", loop=True)
        elif event in ("slow_done", "end"):
            renpy.sound.stop(channel="blip")

    renpy.music.register_channel("blip", "voice", loop=True)

    ## Blip voice for each speaker (files made by tools/make_audio.py).
    ## Narration and inner thoughts are silent.
    VOICE_OF = {
        "kaede": "high", "miu": "high", "ibuki": "high", "sayaka": "high",
        "toko": "mid", "sonia": "mid", "leon": "mid", "makoto": "mid", "mika": "mid",
        "maki": "low", "hajime": "low", "fuyuhiko": "low", "daichi": "low",
        "chiaki": "soft", "kyoko": "soft", "shuichi": "soft", "noa": "soft",
        "mondo": "deep",
        "player": "player",
        "proctor": "robot",
    }


    def cast_character(tag, **kwargs):
        """A Character() for a cast member, with nameplate, colours and profile."""
        e = CAST_BY_TAG[tag]
        c = Character(e.name, kind=char_base,
            image=tag,
            cb_name=tag,
            who_color=text_on(e.color),
            namebox_background=nameplate(e.color),
            **kwargs)
        c.tag = e.tag
        c.talent = e.talent
        c.color = e.color
        c.blurb = e.blurb
        return c


    ## Name-colour lookup for the history screen (keyed by displayed name).
    def name_color(who):
        for e in CAST:
            if e.name == who:
                return e.color
        if who == "PROCTOR":
            return INK
        return PLAYER_COLOR


## Base character: shared look for every speaker ----------------------------------------

define char_base = Character(None,
    callback=speaker_callback,
    ctc="ctc_arrow", ctc_position="nestled",
    who_font=FONT_DISPLAY,
    what_color=PAPER)

## Narrator and the player's inner voice: no nameplate, nobody dims.
define narrator = Character(None, kind=char_base, cb_name=None)
define thought = Character(None, kind=char_base, cb_name=None,
    what_color="#ffb8d9", what_prefix="(", what_suffix=")")

## The player: neutral off-white plate, name chosen in name_entry.rpy.
define h = Character("[player_name]", kind=char_base, cb_name="player",
    who_color=INK, namebox_background=nameplate(PLAYER_COLOR))
define pc = h

## Unseen speakers.
define unknown = Character("???", kind=char_base, cb_name=None,
    who_color=PAPER, namebox_background=nameplate(INK_3))

## The headmaster: black plate, pink name.
define p = Character("PROCTOR", kind=char_base, cb_name="proctor",
    who_color=PINK, what_color="#ffd6e8", namebox_background=nameplate(INK))


## Girls ---------------------------------------------------------------------------------
define maki = cast_character("maki")
define kaede = cast_character("kaede")
define miu = cast_character("miu")
define chiaki = cast_character("chiaki")
define toko = cast_character("toko")
define ibuki = cast_character("ibuki")
define sonia = cast_character("sonia")
define sayaka = cast_character("sayaka")
define kyoko = cast_character("kyoko")

## Boys ----------------------------------------------------------------------------------
define leon = cast_character("leon")
define mondo = cast_character("mondo")
define makoto = cast_character("makoto")
define hajime = cast_character("hajime")
define fuyuhiko = cast_character("fuyuhiko")
define shuichi = cast_character("shuichi")

## Hollow Spire classmates (short names kept from the prologue) --------------------------
define m = cast_character("mika")
define d = cast_character("daichi")
define n = cast_character("noa")
