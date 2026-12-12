## chapter1.rpy #################################################################
##
## Chapter 1: EXTRACURRICULAR. Three days of school life. Each day has a short
## story beat, then Free Time (freetime.rpy), walking between rooms from the
## ground floor. Ends with the first motive.

default persistent.ch1_clear = False
default dorm_looked = set()

## Your dorm room, placed by the layout of images/bg/dorm.png.
define DORM_SPOTS = room_things("dorm", {
    "handbook": _("e-Handbook"),
    "bed": _("Bed"),
    "monitor": _("Monitor"),
    "window": _("Window"),
    "shower": _("Shower"),
}) + room_exits("dorm", labels={"door": _("Ground floor")})

define CH1_RULES = [
    _("You live inside the academy now. Leaving is not on the timetable."),
    _("Night hours run from 22:00 to 07:00. The cafeteria and gym lock at night."),
    _("Damaging cameras or monitors is prohibited."),
    _("A student who ends a classmate's story graduates... unless the Class Review exposes them."),
    _("Sleeping anywhere other than your own dorm room counts as \"wandering.\" Wanderers will be dealt with."),
    _("The headmaster may add rules at any time."),
]


label chapter1:

    scene black
    call screen chapter_card("CHAPTER 1", "EXTRACURRICULAR")

    ## --- Day 1: morning ------------------------------------------------------------
    scene bg dorm with eyes_open

    play sound sfx_chime
    "{i}Ding-dong, ding-dong.{/i}"

    show proctor normal at proctor_float, crt_flicker
    with flash_pink

    p "Gooood morning! It is 7:00 AM, and night hours are over!"

    show proctor laugh
    p "Up you get! Another glorious day of school life awaits! Ah-hah-hah!"

    hide proctor with flash_pink

    "I'd slept in my clothes, on top of the covers, with my shoes on."

    "My name on the door, a bed made up with new sheets, a desk, a lamp. A room somebody got ready for me."

    $ dorm_looked = set()

label ch1_dorm:

    window hide
    call screen investigate(DORM_SPOTS, dorm_looked, title=_("YOUR ROOM"))

    if _return.startswith("go:"):
        if "handbook" not in dorm_looked:
            "On my way to the door, the tablet on the desk lit up pink and chimed. I went back for it."
            $ dorm_looked.add("handbook")
            call dorm_handbook
        jump ch1_day1_lobby

    $ dorm_looked.add(_return)
    call expression "dorm_" + _return
    jump ch1_dorm


label dorm_handbook:
    "A thin pink tablet, already on. My name across the top. Under it, a black bar."
    "A map of the ground floor, a class list, and a page headed SCHOOL RULES."
    call screen handbook_rules(CH1_RULES)
    thought "\"Dealt with.\" Nothing in here says by whom."
    return

label dorm_bed:
    "New sheets. The pillowcase still has the fold creases from the packet."
    thought "Somebody made this bed. Somebody stood here and tucked the corners in."
    return

label dorm_monitor:
    "A monitor of my own. So the headmaster can say good morning to each of us personally."
    thought "Or watch us sleep. Same thing, to him."
    return

label dorm_window:
    "More bolted plates. A sticky note on the steel, in the blackboard's handwriting."
    show screen writing(["THE VIEW IS OVERRATED. {font=DejaVuSans.ttf}♥{/font}"])
    with quick_dissolve
    hide screen writing with quick_dissolve
    return

label dorm_shower:
    "A tiny shower room. The door locks from the inside."
    thought "First lock in this building that's on my side."
    return


label ch1_day1_lobby:

    scene bg lobby with quick_dissolve

    "The ground floor was already awake. Doors banging, someone calling a name, footsteps all heading the same way."

label ch1_day1_lobby_loop:

    window hide
    call screen investigate(room_exits("lobby", locked=("library", "garden", "gym", "classroom", "hall")), title=_("GROUND FLOOR"))

    if _return == "go:cafeteria":
        jump ch1_day1_meeting
    if _return == "go:dorm":
        thought "I just got out of there."
    else:
        "Locked. The footsteps were all going the other way, toward the cafeteria."
    jump ch1_day1_lobby_loop


label ch1_day1_meeting:

    scene bg cafeteria with pink_slash

    "Most of the class was already there. Daichi was at the stove, obviously."

    show kaede neutral at spr_left
    show kyoko at spr_right
    with quick_dissolve

    kaede "Okay! Is that everyone? Mondo, the chair didn't do anything to you, sit down. Kyoko, you went the furthest last night. Go."

    kyoko "The main entrance is a vault door. Every window is plated. The stairs to the second floor are behind a shutter."

    kyoko "Open to us: our classroom, the auditorium, the cafeteria, the library, the gym and a garden. Plus the dorms."

    show noa at spr_center
    with quick_dissolve

    n "No signal anywhere. Not even a dead network to get into. Just nothing."

    show kaede worried
    kaede "So we're stuck. Like, really stuck."

    hide noa
    show daichi happy at spr_center
    with quick_dissolve

    d "Stuck with breakfast, though! Miso, rice, grilled mackerel. Fridge filled itself overnight. Creepy. Delicious."

    hide kyoko
    show toko angry at spr_right
    with quick_dissolve

    toko "D-don't eat that! It could be poisoned! He could've poisoned it!"

    d "Who, me? I'm eating it. Look. Chewing."

    toko "That's exactly what a poisoner would do!"

    hide daichi
    hide toko
    with quick_dissolve

    play sound sfx_static
    show proctor laugh at proctor_float, crt_flicker
    with flash_pink

    p "What a lively breakfast! Teacher is so proud!"

    show proctor normal
    p "Since everyone's behaving, today is officially a {b}Free Time{/b} day. No lessons! Mingle! Bond!"

    show proctor laugh
    p "After all, a story's so much better when you know the character you're cutting out of it! Ah-hah-hah!"

    hide proctor with flash_pink

    show kaede neutral at spr_left
    with quick_dissolve

    kaede "...We're ignoring that last bit."

    show kaede happy
    kaede "But he's accidentally right about one thing, and it's killing me. We should get to know each other. If we actually trust each other, his game doesn't work."

    kaede "So nobody hides in their room today. That's an order. A friendly order."

    hide kaede with quick_dissolve

    thought "Learn who they are. I can do that much."

    call freetime(1, 2)

    jump ch1_day1_night


label ch1_day1_night:

    scene bg dorm with slow_fade

    play sound sfx_chime
    show proctor normal at proctor_float, crt_flicker
    with flash_pink
    p "It is 10:00 PM! Night hours have begun. The cafeteria and gym are now locked. Sweet dreams! Or the other kind! Ah-hah-hah!"
    hide proctor with flash_pink

    call kaede_night_1

    "I lay in the dark and ran through the names. Matched them to faces. Got two wrong and fixed them."

    scene black with eyes_close
    $ renpy.pause(0.8, hard=True)

    ## --- Day 2 ---------------------------------------------------------------------
    scene bg dorm with eyes_open
    play sound sfx_chime
    "{i}Ding-dong, ding-dong.{/i} Day two."

    scene bg cafeteria with pink_slash

    show kaede at spr_left
    show mondo angry at spr_right
    with quick_dissolve

    mondo "Hit the vault door again last night. Didn't even dent it."

    kaede "Mondo! That was during night hours! What if it had done something to you?"

    mondo "Then it does it to me, and not to someone who can't take it."

    hide mondo
    show chiaki at spr_right
    with quick_dissolve

    chiaki "...There's two more cameras than yesterday. I counted on the way here."

    show kaede sad
    kaede "Two more?"

    chiaki "Mm. Someone's placing them at night. Like a level getting harder while you're on the pause screen."

    thought "Someone. Not something. Someone with a ladder."

    hide chiaki
    show kaede neutral
    kaede "Okay. Same plan as yesterday. Stay in pairs. Keep talking. Nobody disappears."

    call kaede_morning_2

    hide kaede with quick_dissolve

    call freetime(2, 2)

    jump ch1_day2_night


label ch1_day2_night:

    scene bg dorm with slow_fade

    play sound sfx_chime
    show proctor normal at proctor_float, crt_flicker
    with flash_pink
    p "Night hours! Lights out! And remember: wandering is {i}strictly{/i} prohibited!"
    hide proctor with flash_pink

    "Down the corridor, a door clicked shut. Then another. Then all of them."

    call kaede_night_2

    scene black with eyes_close
    $ renpy.pause(0.8, hard=True)

    ## --- Day 3 ---------------------------------------------------------------------
    scene bg dorm with eyes_open
    play sound sfx_chime
    "{i}Ding-dong, ding-dong.{/i} Day three."

    scene bg cafeteria with pink_slash

    show sonia at spr_left
    show leon at spr_right
    with quick_dissolve

    sonia "Has anyone noticed? The headmaster has not said a word since yesterday morning."

    leon "Dude. Don't jinx it. Quiet's the best thing that's happened all week."

    hide leon
    show shuichi sad at spr_right
    with quick_dissolve

    shuichi "...When someone goes quiet, it's usually because they're getting something ready."

    sonia "How ominous. I am terrified, and also a tiny bit thrilled."

    hide sonia
    hide shuichi
    with quick_dissolve

    call freetime(3, 2)

    jump ch1_motive


label ch1_motive:

    scene bg dorm with slow_fade

    play sound sfx_static
    show proctor angry at proctor_float, crt_flicker
    with flash_pink

    p "Attention! All students to the Auditorium. {b}Now{/b}."

    show proctor laugh
    p "Time for a little {i}extracurricular activity{/i}!"

    hide proctor with flash_pink

    scene bg hall with glitch_cut

    "Everyone came. Nobody wanted to find out what happened to the ones who didn't."

    play sound sfx_doom
    play music bgm_proctor fadein 1.0
    show proctor laugh at proctor_popup
    with flash_white

    p "Three whole days, and not one graduate! I've never been so disappointed in a class!"

    show proctor normal
    p "I've had a think, and I know the problem. Motivation! You've got none!"

    p "So I've prepared a little gift for each of you. Check your e-Handbooks!"

    play sound sfx_tablets
    "Nineteen tablets chimed at once. A new page: REPORT CARD."

    show proctor laugh
    p "Inside each one, a secret. The thing about you that you'd least like anybody to know."

    play music bgm_motive fadeout 0.3
    show proctor angry
    $ splat()
    p "In forty-eight hours, every one of them goes out. To your families, your fans, your whole wide world." with shock_shake

    p "Unless somebody graduates first. Ah-hah-hah!"

    play sound sfx_glitch
    hide proctor with flash_pink

    "The room came apart. Shouting. Someone crying. Most people holding their tablets face-down against their chests."

    show sayaka sad at spr_left
    show fuyuhiko angry at spr_right
    with quick_dissolve

    "Sayaka had gone white to the lips. Fuyuhiko was gripping his tablet so hard the case cracked."

    hide sayaka
    hide fuyuhiko
    with quick_dissolve

    thought "I wasn't going to look."

    call screen big_statement("REPORT CARD", "[player_name!u]")

    show screen writing(["STUDENT: [player_name!u]", "TALENT: {font=DejaVuSans.ttf}████████{/font}", "THIS STUDENT IS NOT WHO THEY THINK THEY ARE."], PAPER)
    with quick_dissolve

    $ shock(1.2)
    thought "...What?" with shock_shake

    hide screen writing with quick_dissolve

    show kyoko at spr_right
    with quick_dissolve

    kyoko "[player_name]. You've gone pale."

    h "It's nothing. It doesn't even make sense."

    show kyoko smug
    kyoko "The parts that don't make sense are where I'd start."

    hide kyoko with quick_dissolve

    call kaede_after_motive

    thought "Forty-eight hours. Nineteen secrets. One way out."

    thought "And now somebody in this building has a reason to take it."

    stop music fadeout 1.5
    scene black with slow_fade

    $ persistent.ch1_clear = True

    call screen chapter_card("CHAPTER 1", "TO BE CONTINUED")

    return
