## freetime.rpy #################################################################
##
## Free Time. You start each slot on the ground floor (bg lobby) and walk
## through a door: classrooms, the auditorium, the cafeteria and so on. In a
## room, the classmates spending their time there stand around (bgchars.rpy);
## click one to walk over. They say hello, and you decide whether to spend the
## time with them. Each hangout raises your bond and unlocks a note about them.
## The dormitory door takes you to your room, where the bed lets you sit the
## slot out.
##
##     call freetime(day=1, slots=2)
##
## Hangout scenes are labels ft_<tag>_<level>: hangouts.rpy for most of the
## cast, route_kaede.rpy for Kaede's route. FT_EVENTS says how many each
## character has this chapter (FT_EVENT_COUNT overrides it per character).
## A label ftgreet_<tag> replaces someone's one-line hello (FT_GREET).
## Room objects are labels ftobj_<location>[_<name>].
##
## Rooms, doors and hotspots come from images/bg/layout.json, which
## tools/make_bgs.py writes along with the backgrounds.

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
        def __init__(self, id, name, bg, props=()):
            self.id = id
            self.name = name
            self.bg = bg            ## image name, e.g. "bg cafeteria"
            ## Clickable objects: (layout spot id, name, prop id). A prop id
            ## "prop" calls ftobj_<room>; "prop_piano" calls ftobj_<room>_piano.
            self.props = list(props)

    FT_LOCATIONS = [
        FTLocation("classroom", _("CLASS 1-A"), "bg classroom",
            [("board", _("Blackboard"), "prop")]),
        FTLocation("hall", _("AUDITORIUM"), "bg hall",
            [("screen", _("Screen"), "prop"), ("piano", _("Grand piano"), "prop_piano")]),
        FTLocation("cafeteria", _("CAFETERIA"), "bg cafeteria",
            [("fridge", _("Fridge"), "prop")]),
        FTLocation("library", _("LIBRARY"), "bg library",
            [("door", _("Chained door"), "prop")]),
        FTLocation("gym", _("GYM"), "bg gym",
            [("scoreboard", _("Scoreboard"), "prop")]),
        FTLocation("garden", _("GARDEN"), "bg garden",
            [("sign", _("Sign"), "prop"), ("fountain", _("Fountain"), "prop_fountain")]),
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
        "maki": [_("Grew up in an orphanage, keeping the younger kids fed and out of trouble."), _("Clocks every exit in a room before she sits down. Won't say where she learned to.")],
        "kaede": [_("Hums when she's nervous. Usually Clair de Lune."), _("Believes everyone can get out. Needs someone else to believe it too.")],
        "miu": [_("Built her first invention at six: a toaster that also yelled."), _("Underneath the noise, she's terrified of being useless.")],
        "chiaki": [_("Carries a two-player handheld everywhere, just in case."), _("Thinks this place is a game whose rules nobody has read out yet.")],
        "toko": [_("Writes romance novels. Bestsellers. Will deny enjoying it."), _("Let you read a page. That's apparently a big deal.")],
        "ibuki": [_("Has written forty-one songs about food."), _("Goes very quiet when she thinks no one is listening.")],
        "sonia": [_("Had never eaten instant noodles before this week. Rated them \"exquisite.\""), _("Feels responsible for everyone here, the way she would for her people.")],
        "sayaka": [_("Runs her stage routine every morning, even here."), _("Would do almost anything to get back to her group.")],
        "kyoko": [_("Never takes off her gloves."), _("Thinks your missing talent is the biggest clue in the building.")],
        "leon": [_("Hates baseball. Is ridiculously good at it."), _("Is quitting the national team to front a band, on the strength of one compliment from a hairdresser.")],
        "mondo": [_("Keeps his word. Always."), _("His gang is waiting for him. He's worried they'll fall apart without him.")],
        "makoto": [_("Got in by lottery. Thinks of himself as the most average person here."), _("Can't stop himself from looking on the bright side. Has tried.")],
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

    def room_seated(loc_id):
        """Who's here painted into the room's other background (Kaede at the
        piano), in a fixed order."""
        here = store.ft_where.get(loc_id, [ ])
        return [t for t in sorted(seated_in(loc_id)) if t in here]

    def room_bg(loc_id, exclude=None):
        """The background for a free-time room: the version with Kaede at the
        piano while she's there, unless she's the one you're talking to (she
        gets up)."""
        for t in room_seated(loc_id):
            if t != exclude:
                return "bg " + seated_in(loc_id)[t]["bg"]
        return FT_LOC[loc_id].bg

    def room_spots(loc_id, people=True):
        """A free-time room: its objects, the people in it, and the way out."""
        loc = FT_LOC[loc_id]
        seated = room_seated(loc_id) if people else [ ]
        covered = set()
        for t in seated:
            covered.update(seated_in(loc_id)[t].get("covers", [ ]))
        spots = [Spot(pid, name, rect=room_rect(loc_id, sid)) for sid, name, pid in loc.props if sid not in covered]
        if people:
            for t in seated:
                spots.append(seated_spot(t, loc_id))
            standing = [t for t in store.ft_where.get(loc_id, [ ]) if t not in seated]
            avoid = [seated_box(t, loc_id) for t in seated]
            for tag, x, y, h in place_people(loc_id, standing, avoid=avoid):
                spots.append(figure_spot(tag, x, y, loc_id, h=h, pose=figure_pose(tag, store.ft_day)))
        return spots + room_exits(loc_id)

    def lobby_spots():
        """The ground floor: a door for every room, each naming who's inside."""
        return room_exits("lobby", who=store.ft_where)

    def ft_time_line():
        return "DAY {}  ·  {}".format(store.ft_day, __(FT_SLOT_NAMES[min(store.ft_slot, len(FT_SLOT_NAMES) - 1)]))

    def maxed_tags():
        return set(t for t in FT_HAUNTS if bond(t) >= ft_events(t))

    def ft_greeting(tag):
        return FT_GREET.get(tag, "...Hey.")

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
    scene bg lobby with quick_dissolve

label ft_lobby:

    $ ft_loc = None
    scene bg lobby
    window hide
    call screen investigate(lobby_spots(), title=_("GROUND FLOOR"), sub=ft_time_line())

    if _return == "go:dorm":
        jump ft_dorm

    $ ft_loc = _return[3:]
    scene expression room_bg(ft_loc) with quick_dissolve

label freetime_room:

    $ ft_here = FT_LOC[ft_loc]
    scene expression room_bg(ft_loc)

    window hide
    call screen investigate(room_spots(ft_loc), title=ft_here.name, sub=ft_time_line(), room=ft_loc)

    if _return.startswith("go:"):
        scene bg lobby with quick_dissolve
        jump ft_lobby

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


## Your room: the bed sits the slot out.
define FT_DORM_SPOTS = [
    Spot("bed", _("Bed"), rect=room_rect("dorm", "bed")),
] + room_exits("dorm", labels={"door": _("Ground floor")})

label ft_dorm:

    scene bg dorm with quick_dissolve
    window hide
    call screen investigate(FT_DORM_SPOTS, title=_("YOUR ROOM"), sub=ft_time_line())

    if _return.startswith("go:"):
        scene bg lobby with quick_dissolve
        jump ft_lobby

    "I lay down on top of the covers and watched the ceiling until the light through the vent changed colour."
    if ft_slot == 0:
        thought "Everyone else is out there getting to know each other. I'm getting to know the ceiling."
    else:
        thought "There'll be another chance. Probably."
    $ ft_slot += 1
    jump freetime_slot


## Walk over to someone you clicked: the rest of the room stays where they are,
## they say hello, and you decide whether to spend the time with them.
## Returns True to hang out.
label ft_approach(tag):

    $ ft_people = room_spots(ft_loc)
    if renpy.has_label("ftgreet_" + tag):
        ## The greeting stages itself (it may keep them where they are).
        show expression room_people(ft_people, exclude=tag, dim=0.25) as room_people
        call expression "ftgreet_" + tag
    else:
        scene expression room_bg(ft_loc, exclude=tag)
        show expression room_people(ft_people, exclude=tag, dim=0.25) as room_people
        show expression tag as ft_partner at pop_in(0.5)
        with quick_dissolve
        $ renpy.say(char_of(tag), ft_greeting(tag))

    window hide
    call screen ft_confirm(tag)
    if _return:
        return True

    ## Not now: everyone back as they were.
    scene expression room_bg(ft_loc)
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
    scene expression room_bg(ft_loc, exclude=tag)
    show expression room_people(room_spots(ft_loc), exclude=tag, dim=0.25) as room_people
    show expression tag as ft_partner at pop_in(0.5)
    with quick_dissolve
    $ renpy.say(char_of(tag), ft_chat_line(tag))
    scene expression room_bg(ft_loc)
    with quick_dissolve
    return

## What people say when you walk up to them (before you decide to hang out).
define FT_GREET = {
    "maki": "...You've been standing there a while. Talk or leave.",
    "miu": "Ohh? Couldn't keep away from the gorgeous genius, huh? Can't say I blame you. Kneel a little, it helps.",
    "chiaki": "...Mm? Oh. Hi. Sorry, I was on a loading screen. In my head.",
    "toko": "Wh-what? Who sent you? ...Nobody. Of course nobody. You just wandered over to gawk.",
    "ibuki": "Wahoo! An audience! Ibuki's halfway through a ballad about the vending machine and she needs a witness!",
    "sonia": "Good afternoon, [player_name]. Do join me. I was admiring how thoroughly cursed this building feels.",
    "sayaka": "You were about to say hi. I'm psychic. ...Okay, you waved. Hi!",
    "kyoko": "[player_name]. You walked straight here. Is there something you want to ask me?",
    "leon": "Yo. If this is about baseball, keep walking. Anything else, I'm all ears.",
    "mondo": "Hah? ...Oh. It's you. Whaddaya need?",
    "makoto": "Oh, hey! I wasn't doing anything. Like, at all. Want company?",
    "hajime": "Hey. If you've figured out what my talent is, now's a great time to tell me.",
    "fuyuhiko": "The hell are you starin' at? ...If you've got business with me, spit it out.",
    "shuichi": "Ah... [player_name]. Sorry, I was thinking. Did you need me?",
    "mika": "You're inside my distance. Back half a step. ...Better. What is it?",
    "daichi": "[player_name]! Perfect timing, I need a taster and you've got the face of a hungry person.",
    "noa": "Network's still dead. You need something or are you idling?",
}

define FT_CHAT = {
    "maki": "...You again. Sit, if you're going to.",
    "kaede": ["Roll call: everyone's still here. {font=DejaVuSans.ttf}♪{/font} ...I'm going to keep doing that. Every day.",
              "If you hear humming through the wall tonight, that's me. Sorry in advance. Not very sorry.",
              "Same time tomorrow? One, two, three, four."],
    "miu": "Back for more? Get in line. The line's just you. Still counts.",
    "chiaki": "...Player two. Hi. I saved your spot.",
    "toko": "I'm w-writing. Stop hovering. ...You can stay. Quietly.",
    "ibuki": "Ibuki saved you a front-row seat at her imaginary concert! Tickets are free! Earplugs are extra!",
    "sonia": "[player_name]. I have been reflecting on our talk. It was most illuminating.",
    "sayaka": "You look tired. Get some sleep tonight, okay? I'll know if you don't.",
    "kyoko": "Nothing new. I'll tell you when there is.",
    "leon": "Still workin' on that song. Got a title. Got the vibe. Missing, like, the song part.",
    "mondo": "Hey. You're alright, y'know that? Don't make me say it twice.",
    "makoto": "We'll get out. I don't know how yet. But we will.",
    "hajime": "Still nothing on my talent. ...Don't look at me like that. Yours is blank too.",
    "fuyuhiko": "Don't you got someone else to bug? ...Tch. Whatever. Stay.",
    "shuichi": "I'm still thinking about what you said. ...Thanks. I think.",
    "mika": "Weight on the back foot, [player_name]. You lean forward when you're nervous.",
    "daichi": "There's leftovers in the fridge with your name on 'em. Literally. Wrote it in marker.",
    "noa": "Loop's still closed. You'll hear when it isn't.",
}


## Things in each room (no time spent) -----------------------------------------------

label ftobj_classroom:
    if ft_day == 1:
        show screen writing(["FREE TIME IS FUN TIME!", "MAKE FRIENDS! {font=DejaVuSans.ttf}♥{/font}"])
    elif ft_day == 2:
        show screen writing(["FRIENDS ARE THE PEOPLE", "WHO KNOW WHERE YOU SLEEP. {font=DejaVuSans.ttf}♥{/font}"])
    else:
        show screen writing(["COUNTDOWN TO THE", "FIRST CLASS REVIEW:  ??"])
    with quick_dissolve
    thought "New writing every morning. The chalk's never moved."
    hide screen writing with quick_dissolve
    return

label ftobj_hall:
    "The screen over the stage is dark. In the black glass, the seats behind me look full."
    "I turned around. Empty."
    return

## The grand piano changes as Kaede's route goes on (route_kaede.rpy).
label ftobj_hall_piano:
    if bond("kaede") < 3:
        "A concert grand, black enough to see my face in, lid propped wide. Inside, strips of grey felt are woven through every string."
        "I pressed a key. {i}Thock.{/i} Wood on felt, and nothing else."
        if bond("kaede") >= 1:
            thought "The felt over middle C is worn shiny. Somebody's been playing it anyway."
        else:
            thought "Who goes to the trouble of muting a piano?"
    else:
        "The felt's gone. Every strip pulled out and stacked on the end of the bench."
        "I pressed one key. Gently."
        play sound piano_a4_soft
        thought "An A. In tune. Somebody's been tuning it at night, and I'd rather not know who."
        if bond("kaede") >= 5:
            "On the music stand: a sheet of staff paper in Kaede's handwriting. ROLL CALL. Nineteen notes."
            "Under the last one, in pencil, very small: my name."
    return

label ftobj_cafeteria:
    "Eggs, rice, cabbage, a jar of pickled plums. All of it full again, though nobody saw it get filled."
    thought "The fridge door doesn't open by itself. Someone's in here at night."
    return

label ftobj_library:
    "A chain as thick as my wrist, padlocked in gold. The plate on the door says STAFF ONLY."
    thought "There are nineteen of us in this building, and none of us are staff."
    return

label ftobj_gym:
    "PINK 00 — CYAN 00. Nobody knows what the teams are, or what scores a point."
    return

label ftobj_garden:
    "A hand-painted sign with a cartoon of the headmaster's mascot grinning in the corner."
    show screen writing(["PLEASE DO NOT PICK THE FLOWERS.", "THEY BITE."])
    with quick_dissolve
    thought "It's a joke. It has to be a joke. I didn't touch the flowers."
    hide screen writing with quick_dissolve
    return

label ftobj_garden_fountain:
    "The water's warm, and it smells faintly of chlorine. Coins at the bottom, every one of them face down."
    thought "Who's been making wishes in here? We've been locked in for days."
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

    timer 0.25 action Play("sound", "audio/sfx_slam.wav")
    key "dismiss" action Return()
    timer 2.4 action Return()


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

    key "dismiss" action Return()
