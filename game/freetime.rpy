## freetime.rpy #################################################################
##
## Free Time: pick where to go on a clickable campus map, then click a classmate
## standing in that room (bgchars.rpy) to walk over. They say hello, and you
## decide whether to spend the time with them. Each hangout raises your bond and
## unlocks a note about them. Nothing here is a multiple-choice menu.
##
##     call freetime(day=1, slots=2)
##
## Hangout scenes are labels ft_<tag>_<level>: hangouts.rpy for most of the
## cast, route_kaede.rpy for Kaede's route. FT_EVENTS says how many each
## character has this chapter (FT_EVENT_COUNT overrides it per character).
## A label ftgreet_<tag> replaces someone's one-line hello (FT_GREET).
## Room objects (clickable props) are labels ftobj_<location>[_<name>].

## Bond levels for this save. tag -> number of hangouts seen.
default ft_bond = {}
default ft_day = 1
default ft_slot = 0
default ft_slots = 2
default ft_loc = None
default ft_where = {}

## Best bond ever reached on this machine (shown in Extras > Cast).
default persistent.ft_bond_best = {}

## How many hangout scenes each character has in this chapter, and the hearts
## shown in the UI (the full bond track across the game).
define FT_EVENTS = 2
define FT_HEARTS = 5

## Time-of-day names for each slot of a free-time day.
define FT_SLOT_NAMES = [_("AFTERNOON"), _("EVENING"), _("LATE EVENING")]

init -1 python:

    class FTLocation(object):
        def __init__(self, id, name, bg, blurb, grid, prop=None):
            self.id = id
            self.name = name
            self.bg = bg            ## image name, e.g. "bg cafeteria"
            self.blurb = blurb      ## one line on the map card
            self.grid = grid        ## (column, row) on the campus map
            ## Spot(s) for clickable objects in the room. Ids start with "prop":
            ## "prop" calls ftobj_<room>, "prop_piano" calls ftobj_<room>_piano.
            if prop is None:
                self.props = [ ]
            elif isinstance(prop, (list, tuple)):
                self.props = list(prop)
            else:
                self.props = [prop]

    FT_LOCATIONS = [
        FTLocation("classroom", _("CLASSROOM 1-A"), "bg classroom", _("Where you woke up."), (0, 0),
            Spot("prop", _("Blackboard"), rect=(376, 116, 528, 230), hint=_("Someone's been writing on it again."))),
        FTLocation("hall", _("AUDITORIUM"), "bg hall", _("The headmaster's stage."), (1, 0),
            [Spot("prop", _("Giant screen"), rect=(430, 110, 420, 250), hint=_("Dark. For now.")),
             Spot("prop_piano", _("Grand piano"), rect=(128, 398, 268, 98), hint=_("Stage left. Very black, very shiny."))]),
        FTLocation("cafeteria", _("CAFETERIA"), "bg cafeteria", _("Restocked every night. By whom?"), (2, 0),
            Spot("prop", _("Fridge"), rect=(1146, 156, 118, 288), hint=_("Humming suspiciously."))),
        FTLocation("library", _("LIBRARY"), "bg library", _("Quiet. Too quiet."), (0, 1),
            Spot("prop", _("Chained door"), rect=(556, 146, 168, 358), hint=_("STAFF ONLY."))),
        FTLocation("gym", _("GYM"), "bg gym", _("Smells like rubber and fear."), (1, 1),
            Spot("prop", _("Scoreboard"), rect=(466, 36, 228, 88), hint=_("PINK vs. CYAN?"))),
        FTLocation("garden", _("ATRIUM GARDEN"), "bg garden", _("Sunlight through a cage."), (2, 1),
            Spot("prop", _("Wooden sign"), rect=(1004, 414, 122, 52), hint=_("Hand-painted."))),
    ]
    FT_LOC = dict((l.id, l) for l in FT_LOCATIONS)

    ## Where each classmate likes to spend free time. Each slot, they're in one
    ## of their two favourite places.
    FT_HAUNTS = {
        "maki": ("garden", "classroom"),
        "kaede": ("hall", "garden"),
        "miu": ("classroom", "hall"),
        "chiaki": ("library", "classroom"),
        "toko": ("library", "garden"),
        "ibuki": ("hall", "gym"),
        "sonia": ("garden", "cafeteria"),
        "sayaka": ("gym", "hall"),
        "kyoko": ("library", "classroom"),
        "leon": ("gym", "cafeteria"),
        "mondo": ("gym", "garden"),
        "makoto": ("cafeteria", "classroom"),
        "hajime": ("garden", "library"),
        "fuyuhiko": ("classroom", "hall"),
        "shuichi": ("library", "cafeteria"),
        "mika": ("gym", "hall"),
        "daichi": ("cafeteria", "garden"),
        "noa": ("library", "classroom"),
    }

    ## What you learn about someone at each bond level (shown on the BOND UP
    ## card and in Extras > Cast once seen).
    FT_NOTES = {
        "maki": [_("Grew up in a children's home and looked after the younger kids."), _("Notices exits and blind spots in every room. Won't say why.")],
        "kaede": [_("Hums when she's nervous. Usually Clair de Lune."), _("Believes everyone can get out. Needs someone else to believe it too.")],
        "miu": [_("Built her first invention at six: a toaster that also yelled."), _("Underneath the noise, she's terrified of being useless.")],
        "chiaki": [_("Carries a two-player handheld everywhere, just in case."), _("Thinks this place is a game with rules nobody's told them yet.")],
        "toko": [_("Writes romance novels. Will deny it if asked."), _("Let you read a page. That's apparently a big deal.")],
        "ibuki": [_("Has written forty-one songs about food."), _("Goes very quiet when she thinks no one is listening.")],
        "sonia": [_("Has never eaten instant noodles. Rated them \"exquisite.\""), _("Feels responsible for everyone here, the way she would for her people.")],
        "sayaka": [_("Practises her stage routine every day, even here."), _("Will do almost anything to get back to her group.")],
        "kyoko": [_("Never takes off her gloves."), _("Thinks your missing talent is the biggest clue in the building.")],
        "leon": [_("Hates baseball. Is ridiculously good at it."), _("His \"lyrics\" are mostly about a hairdresser he met once.")],
        "mondo": [_("Keeps his word. Always."), _("His crew is waiting for him. He's worried they'll fall apart.")],
        "makoto": [_("Won the academy's lottery with a ticket he found on the street."), _("Thinks being ordinary is a kind of superpower here.")],
        "hajime": [_("Can't remember his talent. It eats at him."), _("Would trade almost anything to be sure he belongs here.")],
        "fuyuhiko": [_("Hates being called baby-faced. Really hates it."), _("Has people at home who depend on him. It's why he acts tough.")],
        "shuichi": [_("Pulls his cap down when he's thinking too hard."), _("Thinks hiding something means it matters. Is looking at you.")],
        "mika": [_("Practises footwork with whatever's lying around."), _("Lost one match in her life. Still dreams about it.")],
        "daichi": [_("Can make omurice out of almost nothing."), _("Counts the kitchen knives every night. Old stall habit.")],
        "noa": [_("Has tried eleven ways into the academy network. So far."), _("The network here isn't jammed. It's a closed loop. Built for this.")],
    }

    ## Hangouts per character this chapter, where it isn't FT_EVENTS, and the
    ## room each of a route's scenes happens in (route files fill these in).
    FT_EVENT_COUNT = { }
    FT_ROUTE_ROOMS = { }

    ## Hangout openings that stage themselves (no partner sprite popped in
    ## before the scene starts).
    FT_SELF_STAGED = set()

    def bond(tag):
        return store.ft_bond.get(tag, 0)

    def ft_events(tag):
        return FT_EVENT_COUNT.get(tag, FT_EVENTS)

    def hearts(level, total=None, available=None):
        """Bond track as text: filled hearts, open hearts for this chapter,
        dim hearts for later chapters."""
        total = total or FT_HEARTS
        available = available if available is not None else FT_EVENTS
        s = ""
        for i in range(total):
            if i < level:
                s += "{color=%s}♥{/color}" % PINK
            elif i < available:
                s += "{color=%s}♡{/color}" % PAPER
            else:
                s += "{color=%s}♡{/color}" % INK_3
        return "{font=%s}%s{/font}" % (FONT_SYMBOL, s)

    def freetime_assign(day, slot):
        """Who is where this slot. Seeded by the day and slot, so it's the same
        every time you load the save. Someone on a route waits in the room
        where their next scene happens."""
        rng = renpy.random.Random(day * 31 + slot * 7 + 3)
        where = dict((l.id, [ ]) for l in FT_LOCATIONS)
        pinned = set()
        for tag in sorted(FT_HAUNTS):
            room = rng.choice(FT_HAUNTS[tag])
            rooms = FT_ROUTE_ROOMS.get(tag)
            if rooms and bond(tag) < min(len(rooms), ft_events(tag)):
                room = rooms[bond(tag)]
                pinned.add(tag)
            where[room].append(tag)
        ## Keep rooms readable: at most five people in one place.
        for lid in where:
            while len(where[lid]) > 5:
                movable = [t for t in where[lid] if t not in pinned]
                if not movable:
                    break
                tag = movable[-1]
                where[lid].remove(tag)
                other = [h for h in FT_HAUNTS[tag] if h != lid][0]
                where[other].append(tag)
        return where

    def room_spots(loc_id):
        """The people standing in a room (and its props) you can click."""
        loc = FT_LOC[loc_id]
        spots = list(loc.props)
        for tag, x, y in place_people(loc_id, store.ft_where.get(loc_id, [ ])):
            if bond(tag) >= ft_events(tag):
                hint = _("Bond maxed for now. Click to chat.")
            else:
                hint = CAST_BY_TAG[tag].talent
            spots.append(figure_spot(tag, x, y, loc_id, hint=hint, pose=figure_pose(tag, store.ft_day)))
        return spots

    def maxed_tags():
        return set(t for t in FT_HAUNTS if bond(t) >= ft_events(t))

    def ft_greeting(tag):
        line = FT_GREET.get(tag, "Hey, [player_name].")
        return line

    def ft_chat_line(tag):
        line = FT_CHAT[tag]
        if isinstance(line, (list, tuple)):
            line = line[(store.ft_day * 2 + store.ft_slot) % len(line)]
        return line

    def record_bond(tag):
        lvl = bond(tag)
        best = persistent.ft_bond_best or { }
        if best.get(tag, 0) < lvl:
            best[tag] = lvl
            persistent.ft_bond_best = best


## The free-time loop ---------------------------------------------------------------

label freetime(day=1, slots=2):

    $ ft_day = day
    $ ft_slot = 0
    $ ft_slots = slots

    play music bgm_freetime fadein 2.0
    window hide
    call screen freetime_banner(day)

label freetime_slot:

    if ft_slot >= ft_slots:
        $ ft_loc = None
        stop music fadeout 2.0
        return

    ## Back on after anything that took the music channel (Kaede's piano).
    play music bgm_freetime if_changed fadeout 1.0 fadein 2.0
    $ ft_where = freetime_assign(ft_day, ft_slot)

    scene bg corridor with quick_dissolve
    window hide
    call screen campus_map(ft_where)

    if _return == "rest":
        scene bg dorm with quick_dissolve
        "I went back to my room and lay on the bed, staring at the ceiling, until the time had passed."
        thought "Probably should've talked to someone. Next time."
        $ ft_slot += 1
        jump freetime_slot

    $ ft_loc = _return

label freetime_room:

    $ ft_here = FT_LOC[ft_loc]
    scene expression ft_here.bg with quick_dissolve

    window hide
    call screen investigate(room_spots(ft_loc), maxed_tags(),
        title=ft_here.name,
        hint=_("Click someone to go and talk to them."),
        exit=_("BACK TO MAP"),
        show_count=False, tip_top=True, room=ft_loc)

    if _return == "exit":
        jump freetime_slot

    if _return.startswith("prop"):
        call expression "ftobj_" + ft_loc + _return[4:]
        jump freetime_room

    $ ft_pick = _return

    ## Bond maxed for this chapter: a quick chat, no time spent.
    if bond(ft_pick) >= ft_events(ft_pick):
        call ft_chat(ft_pick)
        jump freetime_room

    call ft_approach(ft_pick)
    if not _return:
        jump freetime_room

    call ft_hangout(ft_pick)

    $ ft_slot += 1
    jump freetime_slot


## Walk over to someone you clicked: the rest of the room stays where they are,
## they say hello, and you decide whether to spend the time with them.
## Returns True to hang out.
label ft_approach(tag):

    $ ft_people = room_spots(ft_loc)
    show expression room_people(ft_people, exclude=tag, dim=0.25) as room_people
    if renpy.has_label("ftgreet_" + tag):
        call expression "ftgreet_" + tag
    else:
        show expression tag as ft_partner at pop_in(0.5)
        with quick_dissolve
        $ renpy.say(char_of(tag), ft_greeting(tag))

    window hide
    call screen ft_confirm(tag)
    if _return:
        return True

    hide ft_partner
    hide room_people
    with quick_dissolve
    return False


## Plays the next hangout scene with someone and raises the bond.
label ft_hangout(tag):

    $ ft_level = bond(tag) + 1
    scene expression FT_LOC[ft_loc].bg
    if (tag, ft_level) not in FT_SELF_STAGED:
        show expression tag as ft_partner at pop_in(0.5)
    with pink_slash

    call expression "ft_%s_%d" % (tag, ft_level)

    $ ft_bond[tag] = ft_level
    $ record_bond(tag)

    window hide
    call screen bond_up(tag, ft_level)

    hide ft_partner with quick_dissolve
    return


## One line, for when you've seen everything with someone this chapter.
label ft_chat(tag):
    show expression room_people(room_spots(ft_loc), exclude=tag, dim=0.25) as room_people
    show expression tag as ft_partner at pop_in(0.5)
    with quick_dissolve
    $ renpy.say(char_of(tag), ft_chat_line(tag))
    hide ft_partner
    hide room_people
    with quick_dissolve
    return

## What people say when you walk up to them (before you decide to hang out).
define FT_GREET = {
    "maki": "...What. If you're going to talk, talk.",
    "miu": "Well, well. Come crawling to the genius for an audience? Smart move.",
    "chiaki": "...Oh. Hi. I was just... paused. You can unpause me.",
    "toko": "W-what do you want? I'm busy. With something private. Don't look at it.",
    "ibuki": "[player_name]!! Perfect timing! Ibuki needs an audience for a song about soup!",
    "sonia": "Ah, [player_name]! Do sit with me. I have many questions about ordinary school life.",
    "sayaka": "Oh, hi! You look like you've got something on your mind. Want to talk?",
    "kyoko": "[player_name]. Did you need something, or are you observing too?",
    "leon": "Yo! You got good timing. I need an audience. Or a drummer. You drum?",
    "mondo": "Oi. You lookin' for me?",
    "makoto": "Oh, hey! I was just, uh... standing here. Want to hang out?",
    "hajime": "Hey. You look about as lost as I feel. Want to compare notes?",
    "fuyuhiko": "The hell you lookin' at? ...Fine. Say what you came to say.",
    "shuichi": "Ah— [player_name]. Sorry, I was thinking. Did you need me for something?",
    "mika": "You're standing in my footwork lane. ...Kidding. Mostly.",
    "daichi": "[player_name]! You hungry? Don't answer that. You're hungry.",
    "noa": "Network's still dead. You here to talk, or to stand there?",
}

define FT_CHAT = {
    "maki": "...You again. Fine. Sit if you want.",
    "kaede": ["Roll call: everyone's still here. {font=DejaVuSans.ttf}♪{/font} ...Sorry. I'm going to keep saying that.",
              "If you hear humming through the wall tonight, that's me. Sorry in advance.",
              "Count me in again tomorrow, okay? One, two, three, four."],
    "miu": "Back for more genius? Get in line, there's like zero people in it.",
    "chiaki": "...Mm. Player two. Hi.",
    "toko": "I-I'm writing. Stop hovering. ...You can stay, I suppose.",
    "ibuki": "[player_name]! Ibuki saved you a seat in the front row of her imaginary concert!",
    "sonia": "Ah, [player_name]. I was just thinking about our conversation.",
    "sayaka": "You look tired. Get some sleep tonight, okay?",
    "kyoko": "Nothing new to report. I'll tell you when there is.",
    "leon": "Yo! Still workin' on that song. It's gonna slap.",
    "mondo": "Hey. You're alright, y'know that?",
    "makoto": "We'll get out. I've got a good feeling about it.",
    "hajime": "Still nothing on my talent. Yours?",
    "fuyuhiko": "Don't you have someone else to bug? ...Whatever. Stay.",
    "shuichi": "I'm still thinking about what you said. Thanks.",
    "mika": "Footwork, [player_name]. Always footwork.",
    "daichi": "There's leftovers in the fridge with your name on 'em. Literally. I wrote it on.",
    "noa": "Loop's still closed. Will tell you when it isn't.",
}


## Clickable props in each room (no time spent) -------------------------------------

label ftobj_classroom:
    if ft_day == 1:
        show screen writing(["FREE TIME IS FUN TIME!", "MAKE FRIENDS! {font=DejaVuSans.ttf}♥{/font}"])
    elif ft_day == 2:
        show screen writing(["FRIENDS ARE THE PEOPLE", "WHO KNOW WHERE YOU SLEEP. {font=DejaVuSans.ttf}♥{/font}"])
    else:
        show screen writing(["COUNTDOWN TO THE", "FIRST CLASS REVIEW:  ??"])
    with quick_dissolve
    thought "Somebody updates this every day. Nobody's ever seen them do it."
    hide screen writing with quick_dissolve
    return

label ftobj_hall:
    "The giant screen above the stage is dark. In the reflection, the seats look full."
    "I turned around. They were empty."
    return

## The grand piano changes as Kaede's route goes on (route_kaede.rpy).
label ftobj_hall_piano:
    if bond("kaede") < 3:
        "A concert grand, black and polished enough to see my face in. A padlock as big as my fist hangs through the lid."
        if bond("kaede") >= 1:
            thought "Kaede's very expensive table. There are faint fingerprints all along the lid, in two neat rows."
        else:
            thought "Who locks a piano?"
    else:
        "The padlock is gone. The lid stays propped open now, like the piano is waiting for someone."
        "I pressed one key, very gently."
        play sound piano_a4_soft
        thought "A. Perfect. Somebody's still tuning it at night. I tried not to think about who."
        if bond("kaede") >= 5:
            "On the music stand: a sheet of staff paper in Kaede's handwriting. ROLL CALL. Nineteen notes."
            "Under the last one, in pencil, very small: my name."
    return

label ftobj_cafeteria:
    "The fridge is full again. Eggs, rice, cabbage, a single suspicious jar of pickled plums."
    "Somebody restocks it every night. The door never opens. The food just... appears."
    return

label ftobj_library:
    "A chain as thick as my wrist, padlocked in gold. A little brass sign: STAFF ONLY."
    thought "We're the only people here. Who's the staff?"
    return

label ftobj_gym:
    "The scoreboard reads PINK 00 - CYAN 00. Nobody knows what the teams are."
    thought "Something tells me we'll find out."
    return

label ftobj_garden:
    "The sign is hand-painted, with a little cartoon of the headmaster on it."
    show screen writing(["PLEASE DO NOT PICK THE FLOWERS.", "THEY BITE."])
    with quick_dissolve
    thought "...That's a joke. Right?"
    hide screen writing with quick_dissolve
    return


## Screens --------------------------------------------------------------------------

transform ft_banner_in:
    xoffset -1400
    easein 0.3 xoffset 0

## "FREE TIME" title slam at the start of each free-time day.
screen freetime_banner(day):
    modal True
    zorder 100

    add Solid(INK + "dd")
    add "slash" at ft_banner_in

    vbox:
        align (0.5, 0.5)
        spacing 0
        text _("DAY [day]") font FONT_DISPLAY size 44 color YELLOW xalign 0.5:
            at transform:
                alpha 0.0
                pause 0.2
                linear 0.2 alpha 1.0
        text _("FREE TIME") font FONT_DISPLAY size 150 color PAPER xalign 0.5:
            outlines [(6, INK, 0, 0)]
            at transform:
                alpha 0.0
                pause 0.25
                slam_in(3.5, 0.16)
        text _("Spend it with someone. Or don't.") font FONT_BODY size 26 color PAPER xalign 0.5:
            at transform:
                alpha 0.0
                pause 0.6
                linear 0.3 alpha 1.0

    timer 0.25 action Play("sound", "audio/sfx_slam.wav")
    key "dismiss" action Return()
    timer 3.0 action Return()


transform map_card_in(delay):
    alpha 0.0 yoffset 30 rotate 3
    pause delay
    easeout 0.22 alpha 1.0 yoffset 0 rotate 0

## The campus map: one slanted card per room, showing who's there.
screen campus_map(where):

    modal True
    zorder 20

    add "menu_backdrop"
    add Solid(INK + "88")

    ## Header.
    frame:
        style "inv_hud"
        at hud_in
        hbox:
            spacing 24
            text _("CAMPUS MAP") style "inv_hud_title"
            text "DAY {}  //  {}".format(ft_day, __(FT_SLOT_NAMES[min(ft_slot, len(FT_SLOT_NAMES) - 1)])):
                substitute False font FONT_UI size 22 color PAPER yalign 0.5

    frame:
        style "inv_count"
        at hud_in
        hbox:
            spacing 10
            text _("FREE TIME LEFT") style "inv_count_text" yalign 0.5
            text "{font=[FONT_SYMBOL]}" + ("●" * (ft_slots - ft_slot)) + ("○" * ft_slot) + "{/font}":
                size 22 color PINK yalign 0.5

    ## Rooms.
    for i, loc in enumerate(FT_LOCATIONS):
        $ col, row = loc.grid
        button:
            style "map_card"
            pos (60 + col * 392, 120 + row * 262)
            action Return(loc.id)
            hover_sound "audio/sfx_hover.wav"
            activate_sound "audio/sfx_select.wav"
            at map_card_in(0.04 * i), juice_hover(-1.5, 6)

            vbox:
                spacing 4
                text loc.name style "map_card_title"
                text loc.blurb style "map_card_blurb"
                null height 8
                hbox:
                    spacing 6
                    for tag in where.get(loc.id, [ ]):
                        frame:
                            background Solid(CAST_BY_TAG[tag].color)
                            padding (3, 3, 3, 3)
                            add cast_portrait(tag, 52)
                    if not where.get(loc.id):
                        text _("Nobody here.") style "map_card_blurb"
                null height 4
                text (", ".join(CAST_BY_TAG[t].short for t in where.get(loc.id, [ ]))) style "map_card_names"

    ## Rest in your room: skips this slot.
    frame:
        style "inv_exit_frame"
        at transform:
            alpha 0.0 xoffset 80
            easeout 0.25 alpha 1.0 xoffset 0
        use juicy_button(_("REST IN YOUR ROOM"), Return("rest"), small=True)


style map_card is button
style map_card_title is default
style map_card_blurb is default
style map_card_names is default

style map_card:
    xsize 370 ysize 232
    padding (30, 18, 30, 16)
    background ui_frame("slot", (40, 40, 40, 40), INK_2, PAPER)
    hover_background ui_frame("slot", (40, 40, 40, 40), PINK, INK, offset=YELLOW, offset_xy=(9, 7))

style map_card_title:
    font FONT_DISPLAY
    size 38
    idle_color PAPER
    hover_color INK

style map_card_blurb:
    font FONT_BODY
    size 19
    idle_color PAPER_DIM
    hover_color INK

style map_card_names:
    font FONT_UI
    size 17
    idle_color YELLOW
    hover_color INK
    layout "subtitle"


## "Spend time with X?" card.
screen ft_confirm(tag):

    modal True
    zorder 120

    $ ce = CAST_BY_TAG[tag]

    add Solid(INK + "aa")

    frame:
        at reg_card_in
        align (0.5, 0.5)
        xsize 800
        padding (40, 34, 48, 40)
        background ui_frame("slot", (40, 40, 40, 40), INK_2, PAPER, offset=ce.color, offset_xy=(12, 10))

        hbox:
            spacing 30

            frame:
                background Solid(ce.color)
                padding (5, 5, 5, 5)
                yalign 0.0
                add cast_portrait(tag, 170)

            vbox:
                spacing 8
                xsize 520
                text _("SPEND TIME WITH") font FONT_UI size 22 color PAPER_DIM
                text ce.name.upper() font FONT_DISPLAY size 56 color PAPER
                text ce.talent font FONT_UI size 21 color ce.color
                hbox:
                    spacing 12
                    text hearts(bond(tag), available=ft_events(tag)) size 32
                    text _("BOND") font FONT_UI size 18 color PAPER_DIM yalign 0.5
                null height 12
                hbox:
                    spacing 22
                    xalign 1.0
                    use juicy_button(_("NOT NOW"), Return(False), small=True)
                    use juicy_button(_("HANG OUT"), Return(True), primary=True)

    key "K_RETURN" action Return(True)
    key "game_menu" action Return(False)


## Bond level up: hearts fill in and you learn something about them.
transform bond_heart_pop:
    zoom 2.0 alpha 0.0
    pause 0.3
    easein 0.18 zoom 1.0 alpha 1.0

screen bond_up(tag, level):

    modal True
    zorder 120

    $ ce = CAST_BY_TAG[tag]

    add Solid(INK + "bb")
    add "speedlines" at transform:
        alpha 0.25
        speedlines_spin

    frame:
        at reg_card_in
        align (0.5, 0.48)
        xsize 760
        padding (48, 34, 48, 40)
        background ui_frame("slot", (40, 40, 40, 40), INK_2, PAPER, offset=PINK, offset_xy=(12, 10))

        vbox:
            spacing 10
            xfill True

            text _("BOND UP!") font FONT_DISPLAY size 76 color PINK xalign 0.5:
                outlines [(4, INK, 0, 0)]
                at slam_in(3.0, 0.15)

            text ce.name.upper() font FONT_DISPLAY size 40 color PAPER xalign 0.5
            text hearts(level, available=ft_events(tag)) size 46 xalign 0.5 at bond_heart_pop

            if FT_ROUTE_ROOMS.get(tag) and level >= ft_events(tag):
                frame:
                    xalign 0.5
                    background ui_frame("chip", (14, 6, 14, 6), YELLOW)
                    padding (24, 2, 24, 4)
                    at slide_in_stagger(0.5, 0)
                    text _("ROUTE COMPLETE") font FONT_UI size 20 color INK

            null height 6
            frame:
                xfill True
                background ui_frame("chip", (20, 6, 20, 6), INK, ce.color)
                padding (26, 12, 26, 14)
                vbox:
                    spacing 4
                    text _("YOU LEARNED") font FONT_UI size 18 color YELLOW
                    text FT_NOTES[tag][level - 1] font FONT_BODY size 24 color PAPER

            text _("Click to continue") font FONT_UI size 18 color PAPER_DIM xalign 1.0

    timer 0.3 action Play("sound", "audio/sfx_slam.wav")
    key "dismiss" action Return()


## e-Handbook rules page.
screen handbook_rules(rules):

    modal True
    zorder 100

    add Solid(INK + "cc")

    frame:
        at reg_card_in
        align (0.5, 0.5)
        xsize 860
        padding (52, 36, 52, 40)
        background ui_frame("slot", (40, 40, 40, 40), INK_2, PINK, offset=YELLOW, offset_xy=(12, 10))

        vbox:
            spacing 12
            hbox:
                spacing 16
                frame:
                    background ui_frame("chip", (14, 6, 14, 6), PINK)
                    padding (22, 2, 22, 4)
                    text "e-HANDBOOK" font FONT_UI size 20 color INK
                text _("SCHOOL RULES") font FONT_DISPLAY size 46 color PAPER yalign 0.5

            for i, r in enumerate(rules):
                hbox:
                    spacing 16
                    at slide_in_stagger(0.08 * i, 40)
                    text "{:02d}".format(i + 1) font FONT_DISPLAY size 34 color PINK
                    text r font FONT_BODY size 24 color PAPER yalign 0.5 xsize 680

            null height 4
            text _("Click to continue") font FONT_UI size 18 color PAPER_DIM xalign 1.0

    key "dismiss" action Return()
