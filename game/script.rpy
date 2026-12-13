## script.rpy ##################################################################
##
## REBOOT: Last Class Standing - splash screen and Prologue.

## Characters live in characters.rpy (h = the player, m/d/n = Mika, Daichi,
## Noa, p = PROCTOR, thought = the player's inner voice).

default looked_at = set()

## The content notice is shown once per machine, then the splash is just the logo.
default persistent.seen_notice = False


## Splash ------------------------------------------------------------------------

label splashscreen:

    scene black
    $ renpy.pause(0.3, hard=True)

    if not persistent.seen_notice:
        show text "{font=fonts/Anton-Regular.ttf}{size=34}{color=#ff2e93}CONTENT NOTICE{/color}{/size}{/font}\n\n{font=fonts/Barlow-Medium.ttf}{size=24}{color=#f3eee4}This is a work of fiction with psychological horror and violence.{/color}{/size}{/font}" as notice:
            align (0.5, 0.5) alpha 0.0
            linear 0.4 alpha 1.0
        $ renpy.pause(3.0)
        hide notice with dissolve
        $ persistent.seen_notice = True

    ## Logo: a glitch, a slam, gone. Click skips it.
    play sound sfx_glitch
    show text "{font=fonts/Anton-Regular.ttf}{size=190}{color=#f3eee4}REBOOT{/color}{/size}{/font}" as logo:
        align (0.5, 0.46)
        slam_in(4.0, 0.16)
    with flash_pink
    play audio sfx_slam
    show text "{font=fonts/Anton-Regular.ttf}{size=40}{color=#ff2e93}LAST CLASS STANDING{/color}{/size}{/font}" as sub:
        align (0.5, 0.68) alpha 0.0 xoffset -60
        pause 0.15
        easeout 0.25 alpha 1.0 xoffset 0
    $ renpy.pause(1.6)
    scene black with Dissolve(0.3)

    return


## Prologue ----------------------------------------------------------------------
##
## Point-and-click: rooms are lists of Spot()s (investigate.rpy) built from the
## room layouts (images/bg/layout.json). Doors are how you move on.

default cls_announced = False
default met = set()
default lobby_tried = set()

## Classroom things, placed by the layout of images/bg/classroom.png.
define CLASSROOM_SPOTS = room_things("classroom", {
    "windows": _("Windows"),
    "light": _("Back window"),
    "board": _("Blackboard"),
    "camera": _("Camera"),
    "monitor": _("Monitor"),
    "desk": _("Your desk"),
})

## The fifteen classmates in the Auditorium (the hall's "crowd" points): eight
## up on the stage, Kaede at the piano, then seven on the floor in front of it,
## standing in the gaps. Left to right.
define CROWD_ORDER = [
    "ibuki", "kaede", "leon", "sayaka", "miu", "sonia", "mondo", "fuyuhiko",
    "toko", "maki", "kyoko", "makoto", "hajime", "chiaki", "shuichi",
]

## People you haven't met yet are silhouettes until you say hello.
define CROWD_SHADE = "#4a4358"

init python:

    def crowd_spots():
        spots = [ ]
        for t, (x, y, h) in zip(CROWD_ORDER, crowd_points("hall")):
            known = t in met
            spots.append(figure_spot(t, x, y, "hall", h=h,
                label=(CAST_BY_TAG[t].name if known else "???"),
                shade=(None if known else CROWD_SHADE)))
        return spots

    def char_of(tag):
        """The Character() that speaks for a cast tag."""
        return getattr(store, {"mika": "m", "daichi": "d", "noa": "n"}.get(tag, tag))

label start:

    stop music fadeout 1.0
    scene black with fade

    ## Student registration: the player names their character.
    call name_player

    scene black
    call screen chapter_card("PROLOGUE", "WELCOME TO THE LAST CLASS")

    jump prologue_gate


label prologue_gate:

    scene bg gate with pink_slash

    "Hollow Spire Academy."

    "No entrance exam. No applications. Every year it picks a handful of students, and every one of them is already famous for something."

    "Champions. Record-holders. Kids whose faces are on cereal boxes."

    thought "And me."

    "[player_name]. Seventeen. Middle of the class in everything, including the class photo."

    "Three weeks ago a black envelope turned up in our mailbox. No stamp. My name in silver ink."

    show screen writing(["HOLLOW SPIRE ACADEMY — LETTER OF ADMISSION", "STUDENT: [player_name!u]", "TALENT: {font=DejaVuSans.ttf}████████{/font} [[REDACTED]"], PAPER)
    with quick_dissolve

    thought "They blacked out my talent. On my own acceptance letter."

    hide screen writing with quick_dissolve

    "Mum framed it anyway. Everyone at school decided I'd been hiding something."

    "I'd been hiding nothing. I still don't know what they saw."

    "The red light at the top of the spire blinked, slow, like it was breathing."

    play sound sfx_heartbeat
    "I stepped through the gate—"

    play sound sfx_glitch
    show layer master at glitch_once
    $ renpy.pause(0.35, hard=True)
    show layer master

    "—and the ground {i}tilted{/i}." with shock_shake

    play sound sfx_static
    show layer master at glitch_once
    "The sky went pink at the edges. The gate stretched away from me, further and further—"

    scene black with eyes_close
    show layer master

    $ renpy.pause(1.0, hard=True)

    jump prologue_classroom


label prologue_classroom:

    play sound sfx_heartbeat
    $ renpy.pause(1.0, hard=True)

    scene bg classroom with eyes_open

    "I woke up with my cheek stuck to a desk."

    "A classroom. Empty. My bag was gone, and so was my phone. My mouth tasted like coins."

    $ shock()
    "Steel plates over the windows. Bolted."

    thought "Okay. Look first. Panic later."

    $ looked_at = set()
    $ cls_announced = False
    jump prologue_investigate


label prologue_investigate:

    ## Look around the classroom. After three things, the morning
    ## announcement plays and the door unlocks.
    window hide
    call screen investigate(CLASSROOM_SPOTS + room_exits("classroom", locked=(() if cls_announced else ("door",))),
        looked_at, title=_("CLASS 1-A"))

    if _return.startswith("go:"):
        if cls_announced:
            jump prologue_lobby
        "I tried the handle. It didn't move."
        thought "Locked. From the outside."
        jump prologue_investigate

    $ looked_at.add(_return)
    call expression "cls_" + _return

    if not cls_announced and len(looked_at) >= 3:
        call prologue_announcement
        $ cls_announced = True

    jump prologue_investigate


label cls_windows:
    "I got my fingers under the edge of a plate and pulled until my nails bent."
    "Nothing. The bolts are welded on this side."
    thought "So it isn't to keep anyone out."
    return

label cls_light:
    "A hairline gap between two plates. Pink light leaks through it, perfectly steady."
    thought "That isn't the sun. Nothing outside is that colour."
    return

label cls_board:
    if "board" in looked_at and cls_announced:
        "Same message. The little heart at the end looks worse every time."
        return
    "Neat, round handwriting. The chalk tray under it is empty."
    show screen writing(["WELCOME, NEW STUDENTS!", "ATTENDANCE IS MANDATORY.", "ABSENCE IS PERMANENT. {font=DejaVuSans.ttf}♥{/font}"])
    with quick_dissolve
    thought "Permanent."
    hide screen writing with quick_dissolve
    return

label cls_camera:
    "A camera in the corner, red light blinking."
    "I stepped left. It turned left."
    $ glitch()
    "I stepped right. It was already there." with shock_shake
    return

label cls_monitor:
    if cls_announced:
        "Black again. I can still see that grin on it if I squint."
        return
    "A wall monitor, switched off. My reflection looks like it slept in a ditch."
    return

label cls_desk:
    "The desk I woke up on. Inside the drawer: a laminated card."
    show screen writing(["HOLLOW SPIRE ACADEMY — STUDENT ID", "[player_name!u]", "TALENT: {font=DejaVuSans.ttf}████████{/font}"], PAPER)
    with quick_dissolve
    "The photo is me, asleep, on this desk."
    hide screen writing with quick_dissolve
    thought "They took it while I was out. They took it {i}here{/i}."
    return


label prologue_announcement:

    play sound sfx_chime
    "{i}Ding-dong, ding-dong.{/i}"

    play sound sfx_static
    show proctor normal at proctor_float, crt_flicker
    with flash_pink

    p "Good morning! Is this on? Of course it's on. Everything in this building is always on!"

    show proctor laugh
    p "Ah-hah-hah! {i}*bzzt*{/i}"

    show proctor normal
    p "Attention, new students. The entrance ceremony begins in five minutes, in the Auditorium on the ground floor."

    show proctor angry
    p "Attendance will be taken. Lateness goes on your permanent record. And your record is {i}very{/i} permanent."

    play sound sfx_glitch
    hide proctor with flash_pink

    "The screen cut to black. Somewhere in the door, a lock clicked open."

    thought "A cartoon on a TV is ordering me to assembly. Fine. At least assembly means other people."

    return


## The ground floor. Only the Auditorium is open this morning.
define LOBBY_LOCKED_LINES = {
    "library": "Locked. Through the glass: shelves, and a reading lamp left on.",
    "garden": "Frosted glass, glowing green from behind. It doesn't budge.",
    "cafeteria": "Locked. Something behind it smells like rice.",
    "gym": "Double doors, chained on this side.",
    "dorm": "A shutter's down over the corridor. A sticker on it: OPENS AFTER THE CEREMONY.",
    "classroom": "I've seen enough of that room.",
}

label prologue_lobby:

    scene bg lobby with pink_slash

    "A wide hall with a chequered floor, doors all the way round. Pink light strips buzzing overhead."

    "Every door had a camera over it. Every camera turned when I did."

    $ lobby_tried = set()

label prologue_lobby_loop:

    window hide
    call screen investigate(room_exits("lobby", locked=[k for k in LOBBY_LOCKED_LINES]), title=_("GROUND FLOOR"))

    $ go = _return[3:]
    if go == "hall":
        jump prologue_hall
    $ renpy.say(narrator, LOBBY_LOCKED_LINES[go])
    $ lobby_tried.add(go)
    if len(lobby_tried) == 3:
        thought "Everything's locked except the one door they want me through."
    jump prologue_lobby_loop


label prologue_hall:

    scene bg hall with glitch_cut

    "Red curtains, a stage, a grand piano pushed off to one side."

    "And people. More than a dozen of them, up on the stage and down in the aisle, standing around like they'd been dropped there."

    ## --- Mika -----------------------------------------------------------------
    show mika at slide_in_left(0.15)
    unknown "You're staring. Introduce yourself or stop."

    call screen intro_card("Mika Tsuruoka", "Spire Scholar: Fencing Champion", "mika",
        "I don't lose. Not to people, and not to places like this.")

    m "Mika Tsuruoka. Fencing. National champion, three years running."

    h "[player_name]. I woke up on a desk in Class 1-A."

    m "So did all of us. Different rooms, same desk, same headache."

    m "The front doors have the same plates as the windows. I tried them before anyone else was awake."

    ## --- Daichi ----------------------------------------------------------------
    show daichi at slide_in_right(0.85)
    unknown "Another one! That's nineteen! I think. I lost count at the guy with the hair."

    call screen intro_card("Daichi Ogura", "Spire Scholar: Street Food Prodigy", "daichi",
        "If I'm kidnapped, I'm at least making lunch.")

    d "Daichi Ogura! Ran a yakisoba stall that got into the dining guide when I was fourteen."

    d "You eaten? You haven't eaten. Nobody's eaten. If there's a kitchen in this place I'm finding it."

    ## --- Noa --------------------------------------------------------------------
    hide mika with quick_dissolve
    show noa at slide_in_left(0.15)

    unknown "Network's dead."

    call screen intro_card("Noa Fujisaki", "Spire Scholar: Teen Systems Hacker", "noa",
        "Not jammed. Gone. Like it was never there.")

    n "Noa Fujisaki. I get into things."

    n "Grabbed the student list off the school server before the signal died. Talents, photos, the lot."

    n "Yours is blank."

    show noa shocked at char_left
    $ shock(0.6)

    n "Not hidden. Blank. The academy's own database doesn't know what you're for."

    show daichi shocked
    d "Whoa. So [player_name]'s some kind of secret weapon?"

    h "I'm not anything. I don't know why I got the letter."

    show noa neutral
    show daichi neutral
    n "...Hm."

    thought "Fifteen other people had gone quiet to listen. Great."

    show daichi happy
    d "Hey, don't sweat it. Go say hi. Can't start a ceremony with half the class hiding in corners."

    hide noa
    hide daichi
    with quick_dissolve

    $ met = set()
    jump prologue_meet


label prologue_meet:

    ## Click a classmate to introduce yourself. Everyone has to be met
    ## before the ceremony starts.
    if len(met) >= len(CROWD_ORDER):
        jump prologue_ceremony

    window hide
    call screen investigate(crowd_spots(), title=_("AUDITORIUM"),
        sub="{} / {}".format(len(met), len(CROWD_ORDER)), room="hall")

    $ meet_tag = _return
    ## Everyone else stays standing in the hall while you talk.
    show expression room_people(crowd_spots(), exclude=meet_tag, dim=0.3) as room_people
    if meet_tag in met:
        call meet_again(meet_tag)
    else:
        $ met.add(meet_tag)
        call expression "meet_" + meet_tag
    hide room_people

    jump prologue_meet


## Introduce a classmate: sprite in, intro card, then their lines.
label meet_intro(tag, quote=""):
    $ ce = CAST_BY_TAG[tag]
    show expression tag as meet_sprite at pop_in(0.5)
    with quick_dissolve
    call screen intro_card(ce.name, ce.talent, tag, quote)
    return

label meet_again(tag):
    $ spk = char_of(tag)
    show expression tag as meet_sprite at pop_in(0.5)
    with quick_dissolve
    $ renpy.say(spk, MEET_AGAIN[tag])
    hide meet_sprite with quick_dissolve
    return

define MEET_AGAIN = {
    "leon": "If anybody asks, I said music first. Baseball's, like, a footnote.",
    "sayaka": "You're counting faces. Me too. It's a stage thing: know where everyone is.",
    "mondo": "We talked already. Go on.",
    "kyoko": "Look at their hands while they talk. People forget about their hands.",
    "ibuki": "Ibuki's still here! Ibuki is always still here!",
    "hajime": "If your talent comes back to you, tell me how.",
    "sonia": "I am committing every name to memory. Mother insisted, for state banquets.",
    "toko": "B-back again? What, are you taking notes on me?",
    "miu": "Couldn't stay away, huh? Ugh, typical. Fine, look all you want.",
    "makoto": "Hang in there. We'll figure it out.",
    "kaede": "Still here! Still all here. I'm counting.",
    "fuyuhiko": "Tch. What now?",
    "chiaki": "...Mm. Still loading.",
    "shuichi": "S-sorry. I'm still... thinking.",
    "maki": "What.",
}

label meet_leon:
    call meet_intro("leon", "Baseball? Nah. I'm gonna be a rock star.")
    leon "Leon Kuwata. Yeah, that one. Fastest pitch in high school ball."
    leon "Which, like, whatever. I'm quitting. Starting a band."
    h "You're quitting? You're the best in the country."
    show leon smug as meet_sprite
    leon "And I never even practise! Imagine how good I'd be at guitar if I actually tried."
    thought "He has never held a guitar. I can tell from here."
    hide meet_sprite with quick_dissolve
    return

label meet_sayaka:
    call meet_intro("sayaka", "I can always tell what people are thinking. ...Kidding!")
    sayaka "Hi! Sayaka Maizono. I sing in a group. You might've seen us on TV?"
    h "My little sister has your poster on her ceiling."
    show sayaka happy as meet_sprite
    sayaka "Aw. Tell her thank you from me. And you were just thinking I'm shorter than on TV, right?"
    h "How did you—"
    sayaka "I'm psychic. ...No. Everybody thinks it."
    hide meet_sprite with quick_dissolve
    return

label meet_mondo:
    call meet_intro("mondo", "Whoever set this up better hope I don't find 'em first.")
    show mondo angry as meet_sprite
    mondo "Got a problem?"
    h "No. Hi. I'm [player_name]."
    show mondo neutral as meet_sprite
    mondo "...Mondo Owada. I lead the Crazy Diamonds. Biggest gang in the country."
    mondo "You walked right up to me. Most people cross the road. I respect that."
    hide meet_sprite with quick_dissolve
    return

label meet_kyoko:
    call meet_intro("kyoko", "...")
    kyoko "Kyoko Kirigiri."
    h "And your talent?"
    kyoko "I'll keep that to myself for now."
    h "Mine's a black bar on a letter, if that helps."
    show kyoko smug as meet_sprite
    kyoko "It does, [player_name]. More than you'd think."
    thought "I hadn't told her my name."
    hide meet_sprite with quick_dissolve
    return

label meet_ibuki:
    call meet_intro("ibuki", "Kidnapped?! That's so punk!")
    show ibuki happy as meet_sprite
    ibuki "Hiya hiya! Ibuki Mioda! Guitar, vocals, screaming, Ibuki does it all!"
    ibuki "Listen to the reverb in here! HELLOOOOOO!"
    "It came back three times. From the far side of the room, somebody told her to shut up."
    ibuki "Ibuki's making a song about this. Working title: \"Kidnapped and Loving It.\""
    hide meet_sprite with quick_dissolve
    return

label meet_hajime:
    call meet_intro("hajime", "Everyone here's got a talent. So what's mine?")
    hajime "Hajime Hinata. My talent's... I'll get back to you on that."
    h "Mine's redacted."
    show hajime shocked as meet_sprite
    hajime "Wait, seriously? You too?"
    show hajime neutral as meet_sprite
    hajime "Okay. Good. Not good. But I was starting to think I'd just forgotten something everybody else remembers."
    hide meet_sprite with quick_dissolve
    return

label meet_sonia:
    call meet_intro("sonia", "Abducted! How very like a novel.")
    sonia "Good morning. I am Sonia Nevermind, Princess of Novoselic. Charmed."
    h "A princess. Like, a real one."
    show sonia happy as meet_sprite
    sonia "Quite real. And this building is splendidly sinister, don't you think? I sensed a presence on the stairs."
    h "That was probably a camera."
    sonia "Cameras can be possessed, [player_name]."
    hide meet_sprite with quick_dissolve
    return

label meet_toko:
    call meet_intro("toko", "D-don't look at me. I know what you're thinking.")
    show toko angry as meet_sprite
    toko "What? Who sent you over here?"
    h "Nobody. I'm [player_name]. Just saying hi."
    toko "Toko Fukawa. The novelist. Not that you've read anything. People like you don't read."
    show toko smug as meet_sprite
    toko "Go on, say it's an honour. Everyone says it's an honour right before they laugh behind my back."
    hide meet_sprite with quick_dissolve
    return

label meet_miu:
    call meet_intro("miu", "Bow before the greatest mind of the century!")
    show miu smug as meet_sprite
    miu "Miu Iruma! Inventor, genius, and the hottest thing in this dump. You're welcome."
    miu "You're the nobody with the blank talent, right? Don't worry, I'll carry you out of here. On my back. Like a sack."
    h "That's... nice of you?"
    show miu blush as meet_sprite
    miu "D-don't just say thanks like that! Fight back a little, it's no fun otherwise!"
    hide meet_sprite with quick_dissolve
    return

label meet_makoto:
    call meet_intro("makoto", "I'm only here because of a lottery. Seriously.")
    makoto "Hi, I'm Makoto Naegi. They picked me in a raffle. That's my whole talent."
    h "At least you know why you're here. My letter just has a black bar on it."
    show makoto happy as meet_sprite
    makoto "Then we're both kind of the odd ones out. That's something, right?"
    makoto "...Honestly, everyone else here is pretty intimidating."
    hide meet_sprite with quick_dissolve
    return

label meet_kaede:
    call meet_intro("kaede", "Let's get out of here. All of us.")
    show kaede happy as meet_sprite
    kaede "Hi! Kaede Akamatsu, pianist. You're [player_name], right? Number seventeen."
    h "Number...?"
    kaede "I'm counting everybody. Names and faces. Somebody has to know who's here."
    show kaede blush as meet_sprite
    kaede "It sounds dumb out loud. It helps, though. Keeps my hands busy."
    show kaede neutral as meet_sprite
    kaede "Whoever did this wants us scared of each other. So we don't let them. Okay?"
    hide meet_sprite with quick_dissolve
    return

label meet_fuyuhiko:
    call meet_intro("fuyuhiko", "Call me baby-faced and see what happens.")
    show fuyuhiko angry as meet_sprite
    fuyuhiko "Fuyuhiko Kuzuryu. The Kuzuryu clan. If you know the name, you know to keep your distance."
    h "I know the name."
    show fuyuhiko smug as meet_sprite
    fuyuhiko "Then we're gonna get along fine."
    thought "He's shorter than me. I am not going to mention that."
    hide meet_sprite with quick_dissolve
    return

label meet_chiaki:
    call meet_intro("chiaki", "This feels like a tutorial level.")
    chiaki "...Oh. Hi. Chiaki Nanami. I play games."
    h "They let you keep that? They took my phone."
    show chiaki happy as meet_sprite
    chiaki "They didn't check my hoodie. It's a two-player. If we're stuck here, we might as well play."
    chiaki "Sorry if I nod off. Waking up on a desk is a bad save point."
    hide meet_sprite with quick_dissolve
    return

label meet_shuichi:
    call meet_intro("shuichi", "I'm not really a detective. I just... notice things.")
    show shuichi sad as meet_sprite
    shuichi "Um. Shuichi Saihara. My file says detective. I just help out at my uncle's agency."
    h "That's more than the rest of us have."
    shuichi "I'll... try. Just don't count on me too much."
    thought "He's been watching the exits this whole time."
    hide meet_sprite with quick_dissolve
    return

label meet_maki:
    call meet_intro("maki", "...")
    maki "Maki Harukawa. Child caregiver."
    h "Oh, cool. So you look after—"
    show maki angry as meet_sprite
    maki "Was there something else?"
    h "No."
    thought "She didn't blink once."
    hide meet_sprite with quick_dissolve
    return


label prologue_ceremony:

    thought "Eighteen of them. Nineteen with me. Nobody remembers getting here."

    ## --- The headmaster -----------------------------------------------------------
    play sound sfx_static
    scene bg hall
    show bg black as dim:
        alpha 0.0
        linear 0.4 alpha 0.6
    "The lights cut out."

    "One spotlight snapped on, aimed at the empty podium."

    play sound sfx_doom
    show proctor laugh at proctor_popup
    with flash_white

    p "Ah-hah-hah! Welcome, welcome, {i}welcome{/i}, to Hollow Spire Academy!"

    show proctor normal
    p "I'm your headmaster! Your homeroom teacher! Your counsellor and your lunch lady!"

    p "You may call me... {b}PROCTOR{/b}!"

    play music bgm_proctor fadein 2.0

    d "The headmaster's a TV."

    show proctor angry
    $ shock()
    p "A {b}MONITOR{/b}! High definition! Say \"TV\" again and you'll be writing lines until your fingers come off!"

    show proctor normal
    p "Now. Your timetable."

    p "Item one: you live here now. You eat here, sleep here, and study here, for the rest of your lives."

    m "That's not a timetable. That's a sentence."

    show proctor laugh
    p "Correct! Full marks!"

    show proctor normal
    p "But I'm a fair headmaster. So there {i}is{/i} early graduation. One route. Very competitive."

    play sound sfx_heartbeat
    p "Rewrite the ending of someone else's story."

    n "Meaning what."

    show proctor angry
    $ splat()
    p "Meaning: take a classmate out of the story. For good." with shock_shake

    p "Then sit through the Class Review afterwards, and fool everyone who's left."

    show proctor laugh
    p "Pull that off, and the gate opens. For you. Only you!"

    call screen big_statement("THE LAST CLASS", "HAS BEGUN")

    show proctor normal
    "Nobody laughed."

    "Nobody except the monitor."

    mondo "The hell with this!"

    "Mondo was up on the stage in two strides. He grabbed the monitor by its frame."

    show proctor angry
    $ shock(1.2)
    p "Assaulting the headmaster is {b}strictly prohibited{/b}!" with shock_shake

    play sound sfx_glitch
    "Every speaker in the hall shrieked at once. Mondo let go and staggered back, hands over his ears."

    show proctor normal
    p "That was a warning. You only get the one."

    p "Your e-Handbooks are in your rooms. The rules are inside. Read them, learn them, and learn to love them."

    call screen handbook_rules(PROLOGUE_RULES)

    show proctor laugh
    p "Ah-hah-hah! {i}*bzzt*{/i} Class dismissed!"

    play sound sfx_glitch
    hide proctor with flash_pink
    hide dim

    jump prologue_aftermath


define PROLOGUE_RULES = [
    _("You live inside the academy now. Leaving is not on the timetable."),
    _("Night hours run from 22:00 to 07:00. Some rooms lock at night."),
    _("Damaging cameras or monitors is prohibited."),
    _("A student who ends a classmate's story graduates... unless the Class Review exposes them."),
    _("The headmaster may add rules at any time."),
]


label prologue_aftermath:

    scene bg hall with quick_dissolve

    "For a long moment nobody moved."

    show toko despair at spr_left
    show fuyuhiko angry at spr_right
    with quick_dissolve

    toko "So one of you is going to kill me. Of course. Of course it's me. It's always me."

    fuyuhiko "Nobody's killing anybody. That's a cheap puppet on a stick, and someone's got their hand up it."

    hide toko
    show kaede neutral at enter_left(0.18)
    with quick_dissolve

    kaede "Hey. Everyone? Just— one second."

    kaede "An hour ago we were strangers. Now we're already looking at each other like that. That's what it wants."

    show kaede happy
    kaede "So we don't do it. We look around, we share what we find, and we walk out of here. All nineteen."

    hide fuyuhiko
    show kyoko at enter_right(0.82)
    with quick_dissolve

    kyoko "Fine. Split up, cover every floor, and report in the cafeteria in the morning."

    kyoko "[player_name]."

    h "...Yeah?"

    show kyoko smug
    kyoko "Think hard about that blank talent tonight. I doubt it's an accident."

    hide kaede
    hide kyoko
    with quick_dissolve

    "People went off in twos and threes. Nobody went anywhere alone."

    thought "Rewrite someone's ending. Like we're characters in a book."

    thought "Then I'm reading to the last page. And everyone's in it."

    jump prologue_end


label prologue_end:

    stop music fadeout 1.0
    scene black with slow_fade

    $ persistent.prologue_clear = True

    call screen chapter_card("PROLOGUE END", "WELCOME TO THE LAST CLASS")

    jump chapter1
