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

    "Three weeks ago, a black envelope showed up in my mailbox. No stamp. No return address."

    show screen writing(["HOLLOW SPIRE ACADEMY — LETTER OF ADMISSION", "STUDENT: [player_name!u]", "TALENT: {font=DejaVuSans.ttf}████████{/font} [[REDACTED]"], PAPER)
    with quick_dissolve

    thought "Redacted. Like even they don't know why they picked me."

    hide screen writing with quick_dissolve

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

    "My head was pounding. My phone was gone. My bag was gone. The clock above the blackboard said 7:56."

    "And the windows—"

    $ shock()
    thought "What the...?"

    "Steel plates. Bolted over every window. Not boarded up. {i}Armoured{/i}."

    $ looked_at = set()
    jump prologue_investigate


label prologue_investigate:

    ## A tiny free-investigation loop. After looking at two things the
    ## morning announcement interrupts.
    if len(looked_at) >= 2:
        jump prologue_announcement

    menu:
        thought "I should look around before I panic."

        "Check the windows" if "windows" not in looked_at:
            $ looked_at.add("windows")
            "I grabbed the edge of one of the plates and pulled until my fingers went white."
            "Nothing. The bolts are as thick as my thumb, and they're welded on the inside."
            thought "Whatever's out there, someone really, really doesn't want us seeing it."

        "Check the blackboard" if "board" not in looked_at:
            $ looked_at.add("board")
            "Something was written on the board in neat, cheerful handwriting."
            show screen writing(["WELCOME, NEW STUDENTS!", "ATTENDANCE IS MANDATORY.", "ABSENCE IS PERMANENT. {font=DejaVuSans.ttf}♥{/font}"])
            with quick_dissolve
            thought "...Permanent?"
            hide screen writing with quick_dissolve

        "Check the camera" if "camera" not in looked_at:
            $ looked_at.add("camera")
            "A security camera was mounted in the corner. Its little light blinked pink."
            "When I stepped left, it turned left."
            "When I stepped right—"
            $ glitch()
            thought "It's {i}watching{/i} me." with shock_shake

        "Check the monitor" if "monitor" not in looked_at:
            $ looked_at.add("monitor")
            "A flat monitor hung on the wall above the board. Dead black."
            "I could see my own reflection in it. I looked terrible."
            thought "No power light. Maybe it's just... decoration?"

    jump prologue_investigate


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

    "I didn't have a better idea. So I went."

    jump prologue_hall


label prologue_hall:

    scene bg hall with glitch_cut

    "The Auditorium was bigger than my entire old school."

    "And I wasn't the first one here."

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
    unknown "Yo! Another one! That makes four!"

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

    show proctor laugh
    p "Ah-hah-hah! {i}*bzzt*{/i} Class dismissed!"

    play sound sfx_glitch
    hide proctor with flash_pink

    jump prologue_end


label prologue_end:

    stop music fadeout 1.0
    scene black with slow_fade

    $ persistent.prologue_clear = True

    call screen chapter_card("PROLOGUE END", "CHAPTER 1 — COMING SOON")

    return
