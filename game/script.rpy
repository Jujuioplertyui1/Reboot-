## script.rpy ##################################################################
##
## REBOOT: Last Class Standing - splash screen and Prologue.

## Characters live in characters.rpy (h = the player, m/d/n = Mika, Daichi,
## Noa, p = PROCTOR, thought = the player's inner voice).

default looked_at = set()


## Splash ------------------------------------------------------------------------

label splashscreen:

    scene black
    $ renpy.pause(0.4, hard=True)

    ## 1. Fiction disclaimer card.
    show text "{font=fonts/Anton-Regular.ttf}{size=40}{color=#ff2e93}NOTICE{/color}{/size}{/font}\n\n{font=fonts/Barlow-Medium.ttf}{size=24}{color=#f3eee4}This game is a work of fiction and contains depictions of\npsychological horror and violence. Names, places and events are\nfictional. Any resemblance to real persons is coincidental.{/color}{/size}{/font}" as notice:
        align (0.5, 0.5) alpha 0.0
        linear 0.5 alpha 1.0
    $ renpy.pause(3.5)
    hide notice with dissolve

    ## 2. Logo slam.
    play sound sfx_glitch
    show speedlines at speedlines_spin
    show text "{font=fonts/Anton-Regular.ttf}{size=200}{color=#f3eee4}REBOOT{/color}{/size}{/font}" as logo:
        align (0.5, 0.45)
        slam_in(4.0, 0.16)
    with flash_pink
    play audio sfx_slam
    with hpunch
    show text "{font=fonts/Anton-Regular.ttf}{size=46}{color=#ff2e93}LAST CLASS STANDING{/color}{/size}{/font}" as sub:
        align (0.5, 0.68) alpha 0.0 xoffset -80
        pause 0.2
        easeout 0.3 alpha 1.0 xoffset 0
    $ renpy.pause(2.2)

    return


## Prologue ----------------------------------------------------------------------


## The prologue is point-and-click. Rooms are lists of Spot()s (investigate.rpy):
## the player clicks things in the scene instead of picking from a menu.

default cls_announced = False
default met = set()

## Classroom hotspots, placed on images/bg/classroom.png (1280x720).
define CLASSROOM_SPOTS = [
    Spot("windows", _("Left window"), rect=(30, 88, 260, 314)),
    Spot("light", _("Right window"), rect=(990, 88, 260, 314)),
    Spot("board", _("Blackboard"), rect=(376, 116, 528, 230)),
    Spot("camera", _("Security camera"), rect=(286, 24, 92, 62)),
    Spot("monitor", _("Wall monitor"), rect=(924, 34, 152, 92)),
    Spot("desk", _("Your desk"), rect=(672, 600, 190, 120), hint=_("The one you woke up on.")),
]

## The other fifteen classmates, standing around the Auditorium as room figures
## (bgchars.rpy): two rows on the stage, and a group either side of the seats.
## (x, y) is where their feet are. Laid out so nobody hides behind anybody.
define CROWD = [
    ("ibuki", 545, 452), ("hajime", 675, 452), ("sonia", 805, 452), ("toko", 935, 452),
    ("leon", 480, 494), ("sayaka", 610, 494), ("mondo", 740, 494), ("kyoko", 870, 494),
    ("fuyuhiko", 410, 590), ("makoto", 200, 600), ("miu", 90, 640), ("shuichi", 310, 650),
    ("chiaki", 1010, 600), ("maki", 1220, 610), ("kaede", 1120, 650),
]

## People you haven't met yet are silhouettes until you say hello.
define CROWD_SHADE = "#4a4358"

init python:

    def crowd_spots():
        spots = [ ]
        for t, x, y in CROWD:
            known = t in met
            spots.append(figure_spot(t, x, y, "hall",
                label=(CAST_BY_TAG[t].name if known else "???"),
                hint=(CAST_BY_TAG[t].talent if known else _("Haven't met yet.")),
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
    ## (the chapter card dismisses itself on click)

    jump prologue_gate


label prologue_gate:

    scene bg gate with pink_slash

    "Hollow Spire Academy."

    "The most exclusive school in the country. It doesn't hold entrance exams. It doesn't take applications."

    "It just {i}chooses{/i}."

    "Every student here is a Spire Scholar - a once-in-a-generation prodigy. Champions, record-breakers, kids with their faces on magazine covers."

    thought "And then there's me."

    "My name is [player_name]. Seventeen. Average grades. Average height. Average {i}everything{/i}."

    "Three weeks ago, a black envelope showed up in my mailbox. No stamp. No return address. Just my name, in silver ink, and a smell like burnt sugar."

    show screen writing(["HOLLOW SPIRE ACADEMY — LETTER OF ADMISSION", "STUDENT: [player_name!u]", "TALENT: {font=DejaVuSans.ttf}████████{/font} [[REDACTED]"], PAPER)
    with quick_dissolve

    thought "Redacted. Like even they don't know why they picked me."

    hide screen writing with quick_dissolve

    "My parents framed the envelope. My little cousin asked if I was secretly a superhero."

    "I'd told them all it was probably a mistake. Nobody believed me. I'm not sure I did either."

    "The spire's red light stared down at me like an eye."

    thought "Okay. Deep breath. It's just a school."

    thought "First step through the gate, and I'm a Spire Scholar too. Whatever that means."

    play sound sfx_heartbeat
    "I took that first step—"

    play sound sfx_glitch
    show layer master at glitch_once
    $ renpy.pause(0.35, hard=True)
    show layer master

    "—and the ground {i}tilted{/i}." with shock_shake

    play sound sfx_static
    show layer master at glitch_once
    "The sky smeared pink. The gate stretched away from me, further and further—"

    scene black with eyes_close
    show layer master

    $ renpy.pause(1.0, hard=True)

    "Then, nothing at all."

    jump prologue_classroom


label prologue_classroom:

    play sound sfx_heartbeat
    $ renpy.pause(1.2, hard=True)

    scene bg classroom with eyes_open

    "..."

    "I woke up face-down on a desk."

    thought "Where... am I? A classroom?"

    "My head was pounding. My phone was gone. My bag was gone. My mouth tasted like pennies."

    "And the windows—"

    $ shock()
    thought "What the...?"

    "Steel plates. Bolted over every window. Not boarded up. {i}Armoured{/i}."

    thought "Don't panic. Panicking is for people who've run out of things to look at."

    $ looked_at = set()
    $ cls_announced = False
    jump prologue_investigate


label prologue_investigate:

    ## Click around the classroom. After three things, the morning
    ## announcement interrupts; then the way out opens up.
    window hide
    call screen investigate(CLASSROOM_SPOTS, looked_at,
        hint=(_("Something's wrong with this room. Click to examine.") if not cls_announced else _("The Auditorium is on the first floor.")),
        exit=(_("GO TO THE AUDITORIUM") if cls_announced else None))

    if _return == "exit":
        jump prologue_corridor

    $ looked_at.add(_return)
    call expression "cls_" + _return

    if not cls_announced and len(looked_at) >= 3:
        call prologue_announcement
        $ cls_announced = True

    jump prologue_investigate


label cls_windows:
    "I grabbed the edge of one of the plates and pulled until my fingers went white."
    "Nothing. The bolts are as thick as my thumb, and they're welded on the inside."
    thought "Whatever's out there, someone really, really doesn't want us seeing it."
    return

label cls_light:
    "The right-hand window has the same plates. But there's a hairline gap between the top and bottom ones."
    "A thin line of pink light leaks through it. Not sunlight. Something steadier. Electric."
    thought "Either it's sunset, or there's a giant neon sign out there. I don't love either option."
    return

label cls_board:
    if "board" in looked_at and cls_announced:
        "The message is still there. The little heart has started to look less cute and more like a threat."
        return
    "Something was written on the board in neat, cheerful handwriting."
    show screen writing(["WELCOME, NEW STUDENTS!", "ATTENDANCE IS MANDATORY.", "ABSENCE IS PERMANENT. {font=DejaVuSans.ttf}♥{/font}"])
    with quick_dissolve
    thought "...Permanent?"
    hide screen writing with quick_dissolve
    return

label cls_camera:
    "A security camera was mounted in the corner. Its little light blinked pink."
    "When I stepped left, it turned left."
    "When I stepped right—"
    $ glitch()
    thought "It's {i}watching{/i} me." with shock_shake
    return

label cls_monitor:
    if cls_announced:
        "The monitor's dead again. But I can still see that grin, burned into the back of my eyes."
        thought "Headmaster. Sure. And I'm the Queen of England."
        return
    "A flat monitor hung on the wall above the board. Dead black."
    "I could see my own reflection in it. I looked terrible."
    thought "No power light. Maybe it's just... decoration?"
    return

label cls_desk:
    "My desk. There's a dent in the wood where my forehead was. Classy."
    "Inside the drawer: a laminated card I've never seen before."
    show screen writing(["HOLLOW SPIRE ACADEMY — STUDENT ID", "[player_name!u]", "TALENT: {font=DejaVuSans.ttf}████████{/font}"], PAPER)
    with quick_dissolve
    "The photo is me. I don't remember anyone taking it. I'm asleep in it."
    hide screen writing with quick_dissolve
    thought "Okay. That's the creepiest thing I've ever held."
    return


label prologue_announcement:

    play sound sfx_chime
    "{i}Ding-dong, ding-dong.{/i}"

    thought "A school chime? Then there {i}are{/i} other people here—"

    play sound sfx_static
    show proctor normal at proctor_float, crt_flicker
    with flash_pink

    p "Ahem! Testing, testing! Is this thing on?"

    show proctor laugh
    p "Of course it's on! Everything here is {i}always{/i} on! Ah-hah-hah! {i}*bzzt*{/i}"

    show proctor normal
    p "Good morning, students of Hollow Spire Academy! It is now 8:00 AM, and your entrance ceremony is about to begin!"

    p "All new students, please report to the Auditorium on the first floor immediately."

    show proctor angry
    p "Tardiness will be {i}remembered{/i}."

    play sound sfx_glitch
    hide proctor with flash_pink

    "The screen cut to black."

    thought "...What the hell was that?"

    thought "A cartoon on a TV, telling me to go to an assembly. Sure. Fine. Why not."

    return


label prologue_corridor:

    scene bg corridor with pink_slash

    "The hallway outside was long and quiet. Every door I tried was locked."

    "Pink strip lights hummed overhead. At the far end, the dark just... kept going."

    "The camera above the classroom door swivelled to follow me all the way to the stairs."

    thought "Okay. Ignore it. Eyes forward. Find people."

    jump prologue_hall


label prologue_hall:

    scene bg hall with glitch_cut

    "The Auditorium was bigger than my entire old school."

    "And I wasn't the first one here. Not even close."

    ## --- Mika -----------------------------------------------------------------
    show mika at slide_in_left(0.15)
    unknown "If you're going to stare, at least introduce yourself."

    call screen intro_card("Mika Tsuruoka", "Spire Scholar: Fencing Champion", "mika",
        "I don't lose. Not to people, not to places like this.")

    m "Mika Tsuruoka. National fencing champion, three years running."

    h "I'm [player_name]. I just woke up face-down in a classroom upstairs."

    show mika happy
    m "Same story as the rest of us, then. Welcome to the club, [player_name]."

    show mika neutral
    m "And before you ask: no, I don't know where we are either. The front doors are sealed with the same plates as the windows."

    ## --- Daichi ----------------------------------------------------------------
    show daichi at slide_in_right(0.85)
    unknown "Yo! Another one! That makes... uh. Nineteen? I lost count at the guy with the hair."

    call screen intro_card("Daichi Ogura", "Spire Scholar: Street Food Prodigy", "daichi",
        "If I'm getting kidnapped, I'm at least cooking dinner.")

    d "Daichi Ogura! Ran a food stall that made it into a dining guide when I was fourteen."

    d "And you're [player_name], right? Heard you from across the hall. Nice to meetcha!"

    d "You hungry? ...No, course you're not. Nobody's hungry when they've been kidnapped. Rookie question, my bad."

    ## --- Noa --------------------------------------------------------------------
    hide mika with quick_dissolve
    show noa at slide_in_left(0.15)

    unknown "...The network's dead."

    call screen intro_card("Noa Fujisaki", "Spire Scholar: Teen Systems Hacker", "noa",
        "No signal. Not jammed. Gone. Like it was never there.")

    n "Noa. Fujisaki. I break into things. Legally. Mostly."

    n "I pulled the student files before the signal died. Everyone's talent is listed."

    n "Except yours."

    show noa shocked at char_left
    $ shock(0.6)

    n "[player_name]. Talent: redacted. Even the academy's own database didn't have it."

    show daichi shocked
    d "Whoa, whoa. So [player_name]'s, like, a secret agent?"

    h "I'm— no. I really don't know why I'm here."

    show noa neutral
    show daichi neutral
    n "...Hm. Then we have that in common, [player_name]."

    thought "Everyone was looking at me now. I'd never wanted to disappear so badly in my life."

    show daichi happy
    d "Hey, don't let it get to you. Go say hi to everybody. Ceremony can't start till we're all here, right?"

    hide noa
    hide daichi
    with quick_dissolve

    "The others had drifted across the Auditorium in little islands: some in the seats, some pacing near the stage."

    thought "Fifteen strangers. All of them famous. All of them as trapped as I am."

    thought "Might as well learn their names."

    $ met = set()
    jump prologue_meet


label prologue_meet:

    ## Click a classmate to introduce yourself. Everyone must be met before
    ## the ceremony begins.
    if len(met) >= len(CROWD):
        jump prologue_ceremony

    window hide
    call screen investigate(crowd_spots(), met,
        title=_("MEET YOUR CLASSMATES"),
        hint=_("Click someone to introduce yourself."), tip_top=True, count_label=_("MET"))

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
    "leon": "Don't tell anyone I said the baseball thing, okay? Image is everything.",
    "sayaka": "You look like you're memorising everyone. That's smart. I'd do the same.",
    "mondo": "We're done talkin'. Go bug somebody else.",
    "kyoko": "Keep looking around. Faces are evidence too.",
    "ibuki": "Ibuki's still here! Ibuki is {i}always{/i} still here!",
    "hajime": "If you figure out your talent, tell me how you did it.",
    "sonia": "I am trying to memorise everyone's name. It is a royal habit.",
    "toko": "W-what? Back again? Are you writing a biography?",
    "miu": "What, couldn't get enough of me? Can't blame ya.",
    "makoto": "Hang in there. Seriously. We'll figure it out.",
    "kaede": "Still here! Still sticking together. That's honestly the whole plan.",
    "fuyuhiko": "Tch. What now?",
    "chiaki": "...Mm. Still here. Still on the same save file.",
    "shuichi": "S-sorry. I'm still thinking.",
    "maki": "...What.",
}

label meet_leon:
    call meet_intro("leon", "Baseball? Nah. I'm gonna be a rock star.")
    leon "Leon Kuwata. Yeah, {i}that{/i} Leon. Fastest pitch in high-school history."
    leon "Don't make it weird, though. I'm retiring. Gonna start a band."
    h "You're... retiring from baseball? At seventeen?"
    show leon smug as meet_sprite
    leon "Gotta go out on top, man. Hey, you got a cool face. You play bass?"
    hide meet_sprite with quick_dissolve
    return

label meet_sayaka:
    call meet_intro("sayaka", "I always know when someone's lying. ...Just kidding!")
    sayaka "Hi! I'm Sayaka Maizono. I sing with a group. Maybe you've heard of us?"
    h "I think my whole school has your poster up."
    show sayaka happy as meet_sprite
    sayaka "Ahaha, that's sweet. And you're [player_name]. You were thinking \"she's smaller in person,\" right?"
    thought "...I was, actually."
    hide meet_sprite with quick_dissolve
    return

label meet_mondo:
    call meet_intro("mondo", "Whoever pulled this better pray I don't find 'em.")
    show mondo angry as meet_sprite
    mondo "What're you lookin' at?"
    h "Uh. Hi. I'm [player_name]."
    show mondo neutral as meet_sprite
    mondo "...Mondo Owada. Leader of the biggest bike gang in the region."
    mondo "You got guts walkin' up to me like that. Most people cross the street."
    hide meet_sprite with quick_dissolve
    return

label meet_kyoko:
    call meet_intro("kyoko", "...")
    kyoko "Kyoko Kirigiri."
    h "And your talent is...?"
    kyoko "I'd rather not say yet."
    h "Huh. I don't know mine either. We should start a club."
    show kyoko smug as meet_sprite
    kyoko "I didn't say I don't know it. I said I'd rather not say. There's a difference, [player_name]."
    thought "She knows my name. I never told her my name."
    hide meet_sprite with quick_dissolve
    return

label meet_ibuki:
    call meet_intro("ibuki", "Kidnapped?! That's so metal!")
    show ibuki happy as meet_sprite
    ibuki "Hiya hiya! Ibuki Mioda, lead guitar, lead vocals, lead {i}everything{/i}!"
    ibuki "This place has {i}insane{/i} acoustics. Listen— HELLOOOOO!"
    "The echo came back three times. Someone in the seats yelled at her to shut up."
    ibuki "See?! Insane!"
    hide meet_sprite with quick_dissolve
    return

label meet_hajime:
    call meet_intro("hajime", "Everyone here has a talent. So why can't I remember mine?")
    hajime "Hajime Hinata. My talent's... uh. I'm drawing a blank."
    h "Mine's redacted. Apparently."
    show hajime shocked as meet_sprite
    hajime "Wait, seriously? So it's not just me?"
    show hajime happy as meet_sprite
    hajime "Okay. That's weirdly a relief. Talentless solidarity, [player_name]."
    hide meet_sprite with quick_dissolve
    return

label meet_sonia:
    call meet_intro("sonia", "How thrilling. I have never been abducted before.")
    sonia "Good morning. I am Sonia Nevermind, princess of Novoselic. It is a pleasure."
    h "A real princess? Like, with a castle?"
    show sonia happy as meet_sprite
    sonia "Three castles. One is mostly a ruin. It is said to be haunted, which I find delightful."
    sonia "Is this how commoners usually begin school? With a sinister puppet on a screen?"
    hide meet_sprite with quick_dissolve
    return

label meet_toko:
    call meet_intro("toko", "D-don't look at me. I can tell what you're thinking.")
    show toko angry as meet_sprite
    toko "What do you want? Did someone send you?"
    h "No. I'm [player_name]. I'm just saying hi."
    toko "Toko Fukawa. You've probably read my books. Everyone pretends they haven't."
    show toko smug as meet_sprite
    toko "Go on, then. Say it's an honour. That's what people say before they stab you in the back."
    hide meet_sprite with quick_dissolve
    return

label meet_miu:
    call meet_intro("miu", "Gaze upon the greatest mind of the century!")
    show miu smug as meet_sprite
    miu "Miu Iruma! Inventor, genius, the most gorgeous brain you'll ever meet!"
    miu "You're the nobody with the blacked-out talent, right? Ha! Don't worry, I'll carry you."
    h "...Thanks?"
    show miu blush as meet_sprite
    miu "D-don't just say thanks like that! Argue back or something, jeez!"
    hide meet_sprite with quick_dissolve
    return

label meet_makoto:
    call meet_intro("makoto", "I'm only here because I won a raffle. Honest.")
    makoto "Hey. Makoto Naegi. I'm... the lucky one, I guess. They picked me by lottery."
    h "Hey, me too. Sort of. Nobody told me why they picked me at all."
    show makoto happy as meet_sprite
    makoto "Really? Okay. Then us two normal people should stick together."
    makoto "Everyone else here is kind of terrifying."
    hide meet_sprite with quick_dissolve
    return

label meet_kaede:
    call meet_intro("kaede", "Let's work together. That's how we get out.")
    show kaede happy as meet_sprite
    kaede "Hi! I'm Kaede Akamatsu. I play piano. Like, a {i}lot{/i} of piano."
    kaede "And you're [player_name], right? I'm trying to learn everybody's name. I'm writing them all down."
    h "You're writing them down?"
    show kaede blush as meet_sprite
    kaede "...In a notebook. It's colour-coded. Please don't make it weird."
    show kaede neutral as meet_sprite
    kaede "I know this is scary. But if we all stay calm and keep talking to each other, I really think we'll be okay."
    thought "She sounds like she actually believes it. I want to believe it too."
    hide meet_sprite with quick_dissolve
    return

label meet_fuyuhiko:
    call meet_intro("fuyuhiko", "Call me baby-faced and I'll bury you.")
    show fuyuhiko angry as meet_sprite
    fuyuhiko "Fuyuhiko Kuzuryu. Heir to the Kuzuryu clan. You heard of us, you keep your distance."
    h "I've... heard of you."
    show fuyuhiko smug as meet_sprite
    fuyuhiko "Good. Then we understand each other."
    hide meet_sprite with quick_dissolve
    return

label meet_chiaki:
    call meet_intro("chiaki", "This feels like a tutorial level. Hm.")
    chiaki "...Oh. Hi. Chiaki Nanami. I play games."
    h "Is that a handheld? They took my phone."
    show chiaki happy as meet_sprite
    chiaki "They missed my pocket. Want to play later? It's two-player."
    chiaki "...Sorry. I might fall asleep standing up. It's been a long loading screen."
    hide meet_sprite with quick_dissolve
    return

label meet_shuichi:
    call meet_intro("shuichi", "I'm not really a detective. I just... notice things.")
    show shuichi sad as meet_sprite
    shuichi "Um. Shuichi Saihara. They wrote \"detective\" on my file, but I mostly helped my uncle."
    h "That still sounds useful. Somebody here has to figure this out."
    shuichi "...I'll try. Just don't expect too much."
    hide meet_sprite with quick_dissolve
    return

label meet_maki:
    call meet_intro("maki", "...")
    maki "Maki Harukawa. Child caregiver."
    h "Oh, that's nice. Kids must love—"
    show maki angry as meet_sprite
    maki "Is there something else?"
    h "...No. Nope. Nice meeting you."
    thought "She didn't blink once that whole time."
    hide meet_sprite with quick_dissolve
    return


label prologue_ceremony:

    "That's everyone."

    thought "Eighteen prodigies, and me. Nobody knows where we are. Nobody remembers getting here."

    ## --- The headmaster -----------------------------------------------------------
    play sound sfx_static
    scene bg hall
    show bg black as dim:
        alpha 0.0
        linear 0.4 alpha 0.6
    "The lights cut out."

    "A single spotlight snapped on, aimed at the podium."

    play sound sfx_slam
    show proctor laugh at proctor_popup
    with flash_white

    p "Ah-hah-hah! Welcome, welcome, {i}welcome{/i} to Hollow Spire Academy!"

    show proctor normal
    p "I am your headmaster! Your homeroom teacher! Your guidance counsellor and your lunch lady!"

    p "You may call me... {b}PROCTOR{/b}!"

    play music bgm_lastclass fadein 2.0

    d "The headmaster's a... TV?"

    show proctor angry
    $ shock()
    p "A {b}MONITOR{/b}! A state-of-the-art, high-definition monitor! Show some respect, or I'll have you writing lines until your fingers fall off!"

    show proctor normal
    p "Now then! Allow me to explain your new school life."

    p "Rule number one: from today on, you will live here. Eat here. Sleep here. Forever!"

    m "Forever? You can't be serious."

    show proctor laugh
    p "Oh, but I'm {i}always{/i} serious! Mostly. Sometimes."

    show proctor normal
    p "Buuut! I'm a generous headmaster. So there {i}is{/i} one way to graduate early."

    p "Just one."

    play sound sfx_heartbeat
    p "Rewrite the ending of someone else's story."

    n "...Meaning what, exactly?"

    show proctor angry
    $ splat()
    p "Meaning: take a classmate out of the picture. Permanently." with shock_shake

    p "And then fool everyone else at the Class Review that follows."

    show proctor laugh
    p "Do that, and the front gate opens - for you, and only you!"

    call screen big_statement("THE LAST CLASS", "HAS BEGUN")

    show proctor normal
    thought "This had to be a joke. Some sick reality show. Any second now, someone would jump out with a camera."

    "But nobody laughed."

    "Nobody except the monitor."

    mondo "Screw this!"

    "Mondo vaulted onto the stage and grabbed the monitor by its frame."

    show proctor angry
    $ shock(1.2)
    p "Violence against the headmaster is {b}strictly prohibited{/b}!" with shock_shake

    play sound sfx_glitch
    "Every speaker in the room screamed at once. Mondo let go and stumbled back, clutching his ears."

    show proctor normal
    p "Consider that a {i}friendly{/i} warning. The next one won't be!"

    p "Your e-Handbooks are waiting in your dorm rooms. All the rules are inside. Read them! Memorise them! Love them!"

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

    "For a long moment, nobody moved."

    show toko despair at spr_left
    show fuyuhiko angry at spr_right
    with quick_dissolve

    toko "S-so that's it. One of you is going to kill me. I knew it. I {i}knew{/i} it."

    fuyuhiko "Nobody's killing anybody. That thing's a cheap puppet. Somebody's pulling the strings."

    hide toko
    show kaede neutral at enter_left(0.18)
    with quick_dissolve

    kaede "Okay. Everybody. Listen to me for one second."

    kaede "Ten minutes ago we were strangers, and now we're already scared of each other. That's exactly what it wants."

    show kaede happy
    kaede "So let's not give it that. We look around, we compare notes, and we find the way out. Together. All of us."

    hide fuyuhiko
    show kyoko at enter_right(0.82)
    with quick_dissolve

    kyoko "Agreed. Split up, cover the building, and meet in the cafeteria tomorrow morning."

    kyoko "And [player_name]..."

    h "Yeah?"

    show kyoko smug
    kyoko "Try to remember anything you can about that redacted talent. I suspect it matters more than you think."

    hide kaede
    hide kyoko
    with quick_dissolve

    "People broke off in twos and threes. Nobody went anywhere alone."

    thought "Rewrite someone's ending. Like we're characters in a story."

    thought "Fine. Then I'll be the one who makes sure this story ends with all of us walking out that gate."

    jump prologue_end


label prologue_end:

    stop music fadeout 1.0
    scene black with slow_fade

    $ persistent.prologue_clear = True

    call screen chapter_card("PROLOGUE END", "WELCOME TO THE LAST CLASS")

    jump chapter1
