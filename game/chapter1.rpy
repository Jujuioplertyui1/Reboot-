## chapter1.rpy #################################################################
##
## Chapter 1: EXTRACURRICULAR. Three days of school life. Each day has a short
## story beat, then Free Time (freetime.rpy) on a clickable campus map. Ends
## with the first motive.

default persistent.ch1_clear = False
default dorm_looked = set()

## Dorm room hotspots, placed on images/bg/dorm.png.
define DORM_SPOTS = [
    Spot("handbook", _("e-Handbook"), rect=(590, 320, 120, 72), hint=_("Glowing pink on the desk.")),
    Spot("bed", _("Bed"), rect=(36, 320, 410, 240)),
    Spot("monitor", _("Wall monitor"), rect=(556, 56, 168, 98)),
    Spot("window", _("Window"), rect=(840, 110, 210, 246)),
    Spot("door", _("Door"), rect=(1086, 146, 168, 340), hint=_("There's a nameplate.")),
    Spot("shower", _("Shower"), rect=(466, 146, 78, 198)),
]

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

    p "Gooood morning, students! It is now 7:00 AM. Night hours are over!"

    show proctor laugh
    p "Rise and shine, and get ready for another wonderful day of school life! Ah-hah-hah!"

    hide proctor with flash_pink

    "I'd slept in my clothes. I didn't remember lying down."

    thought "A dorm room with my name on the door. Like they'd been expecting me for years."

    $ dorm_looked = set()

label ch1_dorm:

    window hide
    call screen investigate(DORM_SPOTS, dorm_looked,
        title=_("YOUR ROOM"),
        hint=(_("Look around before you head out.") if "handbook" not in dorm_looked else _("Everyone's meeting in the cafeteria.")),
        exit=(_("GO TO THE CAFETERIA") if "handbook" in dorm_looked else None))

    if _return == "exit":
        jump ch1_day1_meeting

    $ dorm_looked.add(_return)
    call expression "dorm_" + _return
    jump ch1_dorm


label dorm_handbook:
    "A slim pink tablet, already switched on. My name across the top. My talent: a black bar."
    "There's a map of the ground floor, a list of everyone's names, and a page called SCHOOL RULES."
    call screen handbook_rules(CH1_RULES)
    thought "Rule five is new. \"Dealt with.\" Very cosy."
    thought "Okay. Cafeteria. Kyoko said to meet there."
    return

label dorm_bed:
    "The sheets are new. The pillow still has the fold lines from the packet."
    thought "Someone made this bed for me. I'm trying very hard not to think about it."
    return

label dorm_monitor:
    "Every room has its own monitor. So the headmaster can wish each of us good morning personally."
    thought "Or watch us sleep. Probably both."
    return

label dorm_window:
    "Bolted plates again. This time I don't even bother pulling."
    "There's a sticky note on the steel, in the same cheerful handwriting as the blackboard."
    show screen writing(["THE VIEW IS OVERRATED. {font=DejaVuSans.ttf}♥{/font}"])
    with quick_dissolve
    hide screen writing with quick_dissolve
    return

label dorm_door:
    show screen writing(["[player_name!u]", "TALENT: {font=DejaVuSans.ttf}████████{/font}"], PAPER)
    with quick_dissolve
    thought "Even the door doesn't know."
    hide screen writing with quick_dissolve
    return

label dorm_shower:
    "A small shower room. There's a lock on the inside of the door."
    "It's the only lock in this place that's on {i}my{/i} side."
    return


label ch1_day1_meeting:

    scene bg corridor with quick_dissolve
    "The dorm corridor was already busy. Doors opening, people blinking in the pink light."

    scene bg cafeteria with pink_slash

    "Almost everyone was already in the cafeteria. Daichi was at the stove, because of course he was."

    show kaede neutral at spr_left
    show kyoko at spr_right
    with quick_dissolve

    kaede "Okay! Is everyone here? Mondo, sit down, the chair didn't do anything to you. Kyoko, you went the furthest yesterday. What did you find?"

    kyoko "The front entrance is sealed with a vault door. Every window has plates. The stairs to the second floor are shuttered."

    kyoko "What's open: the classrooms, the auditorium, this cafeteria, a library, a gym, and an indoor garden."

    show noa at spr_center
    with quick_dissolve

    n "No signal anywhere. No wi-fi. Nothing."

    show kaede worried
    kaede "So we're really, actually stuck."

    hide noa
    show daichi happy at spr_center
    with quick_dissolve

    d "Hey, hey. Stuck with breakfast, though! Miso soup, rice, grilled fish. Fridge refilled itself overnight. Spooky, but delicious."

    hide kyoko
    show toko angry at spr_right
    with quick_dissolve

    toko "D-don't eat it! What if it's poisoned? What if {i}he{/i} poisoned it?"

    d "Who, me? I'm literally eating it right now."

    toko "That's exactly what a poisoner would do!"

    hide daichi
    hide toko
    with quick_dissolve

    play sound sfx_static
    show proctor laugh at proctor_float, crt_flicker
    with flash_pink

    p "Ah-hah-hah! What a lively breakfast! I'm so proud of you all!"

    show proctor normal
    p "Since you're all being so well-behaved, I'm declaring today an official {b}Free Time{/b} day!"

    p "Wander around! Get to know each other! Make some {i}precious memories{/i}!"

    show proctor laugh
    p "After all, it's {i}so{/i} much more meaningful to rewrite the story of someone you actually know! Ah-hah-hah!"

    hide proctor with flash_pink

    show kaede neutral at spr_left
    with quick_dissolve

    kaede "...Okay. Let's all just ignore that last part."

    show kaede happy
    kaede "But he's right about one thing, and I hate that he is. We should get to know each other. If we actually trust each other, his little game doesn't work."

    kaede "So let's spend some time together today. All of us. Deal?"

    thought "Spend time with people. Learn who they are. I can do that."

    thought "Maybe it's the only thing I {i}can{/i} do."

    hide kaede with quick_dissolve

    call freetime(1, 2)

    jump ch1_day1_night


label ch1_day1_night:

    scene bg dorm with slow_fade

    play sound sfx_chime
    show proctor normal at proctor_float, crt_flicker
    with flash_pink
    p "It is now 10:00 PM! Night hours have begun. The cafeteria and gym are now locked. Sweet dreams! Or not! Ah-hah-hah!"
    hide proctor with flash_pink

    call kaede_night_1

    "I lay in the dark and replayed the day. The names. The faces. The jokes that didn't quite land."

    thought "It's been one day. It already feels like a month."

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

    mondo "I tried the vault door again last night. Didn't even scratch it."

    kaede "Mondo! That was during night hours! You could've gotten hurt!"

    mondo "Better me than somebody who can't take a hit."

    hide mondo
    show chiaki at spr_right
    with quick_dissolve

    chiaki "...I counted the cameras on my way here. There's two more than yesterday."

    show kaede sad
    kaede "Two more?"

    chiaki "Mm. Someone's adding them. At night. While we sleep."

    thought "Someone. Not something. Someone."

    hide chiaki
    show kaede neutral
    kaede "Okay. Same as yesterday. Stay in pairs, keep talking to each other. We're stronger together."

    call kaede_morning_2

    hide kaede with quick_dissolve

    call freetime(2, 2)

    jump ch1_day2_night


label ch1_day2_night:

    scene bg dorm with slow_fade

    play sound sfx_chime
    show proctor normal at proctor_float, crt_flicker
    with flash_pink
    p "Night hours! Lights out! Remember: wandering is {i}strictly{/i} prohibited!"
    hide proctor with flash_pink

    "Somewhere down the corridor, a door clicked shut. Then another."

    thought "Everyone's locking up. Good. ...Right?"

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

    sonia "Has anyone else noticed? The headmaster has been very quiet since yesterday."

    leon "Dude, don't jinx it. Quiet is good. Quiet is the best thing that's happened all week."

    hide leon
    show shuichi sad at spr_right
    with quick_dissolve

    shuichi "...Quiet usually means someone's preparing something."

    sonia "How ominous. I am both frightened and slightly thrilled."

    hide sonia
    hide shuichi
    with quick_dissolve

    thought "Whatever's coming, I want to spend today with people. Not hiding."

    call freetime(3, 2)

    jump ch1_motive


label ch1_motive:

    scene bg dorm with slow_fade

    play sound sfx_static
    show proctor angry at proctor_float, crt_flicker
    with flash_pink

    p "Attention! Attention! All students report to the Auditorium {b}immediately{/b}!"

    show proctor laugh
    p "It's time for a little... {i}extracurricular activity{/i}!"

    hide proctor with flash_pink

    scene bg hall with glitch_cut

    "Everyone came. Nobody wanted to find out what happened if they didn't."

    play sound sfx_doom
    play music bgm_proctor fadein 1.0
    show proctor laugh at proctor_popup
    with flash_white

    p "Three whole days and nobody's graduated! I'm {i}so{/i} disappointed in you all!"

    show proctor normal
    p "You know what I think the problem is? Motivation! You don't have any!"

    p "So I've prepared a little gift for each of you. Check your e-Handbooks!"

    play sound sfx_tablets
    "Nineteen tablets chimed at once. A new page had appeared. REPORT CARD."

    show proctor laugh
    p "Inside: one secret. The one thing about you that you'd least like the world to know!"

    play music bgm_motive fadeout 0.3
    show proctor angry
    $ splat()
    p "In forty-eight hours, every single one of them gets broadcast. To your families. To your fans. To {i}everyone{/i}." with shock_shake

    p "Unless... someone graduates first. Ah-hah-hah!"

    play sound sfx_glitch
    hide proctor with flash_pink

    "The room erupted. People shouting, people crying, people very carefully not looking at their screens."

    show sayaka sad at spr_left
    show fuyuhiko angry at spr_right
    with quick_dissolve

    "Sayaka had gone completely white. Fuyuhiko was gripping his tablet so hard the case cracked."

    hide sayaka
    hide fuyuhiko
    with quick_dissolve

    thought "I didn't want to look. I looked."

    call screen big_statement("REPORT CARD", "[player_name!u]")

    show screen writing(["STUDENT: [player_name!u]", "TALENT: {font=DejaVuSans.ttf}████████{/font}", "THIS STUDENT IS NOT WHO THEY THINK THEY ARE."], PAPER)
    with quick_dissolve

    $ shock(1.2)
    thought "...What?" with shock_shake

    hide screen writing with quick_dissolve

    show kyoko at spr_right
    with quick_dissolve

    kyoko "[player_name]. You've gone pale."

    h "I— it's nothing. It doesn't make any sense."

    show kyoko smug
    kyoko "Things that don't make sense are usually the most important ones. Keep that in mind."

    hide kyoko with quick_dissolve

    call kaede_after_motive

    thought "Forty-eight hours."

    thought "Nineteen secrets. One way out. And a classmate who now has a very good reason to rewrite someone's ending."

    stop music fadeout 1.5
    scene black with slow_fade

    $ persistent.ch1_clear = True

    call screen chapter_card("CHAPTER 1", "TO BE CONTINUED")

    return
