## route_kaede.rpy #############################################################
##
## Kaede's route. Five Free Time scenes (talk only for now), each in a set room
## (Free Time puts her there, so you find her where her next scene happens),
## plus small beats in Chapter 1's story that change with your bond:
##
##   1  Auditorium  "Air Piano"      the muted piano (felt in the strings); stage fright
##   2  Garden      "Buddy System"   her colour-coded plan to keep everyone safe
##   3  Auditorium  "The Tuner"      the felt's gone; someone tuned it overnight
##   4  Garden      "Count Me In"    she's scared she'll be first to stop believing
##   5  Auditorium  "Roll Call"      the piece she wrote: nineteen notes, one each
##
##   kaede_night_1 / kaede_night_2   (Chapter 1 nights)
##   kaede_morning_2                 (Day 2 meeting)
##   kaede_after_motive              (Chapter 1 ending)
##
## Art: kaede neutral (idle), blush (embarrassed), sad (disappointed; also
## used for "worried"), kaede figure (room pose), and bg hall_kaede: the
## auditorium with her at the piano. Lines are tagged with the face they
## *should* have; sprites.rpy shows the closest one she has.
## In Free Time she sits at the piano whenever she's in the auditorium (the
## hall's "seated" entry in layout.json). Walking up to her, she gets up, so
## talk scenes use the plain bg hall; bg hall_kaede comes back when she plays.
## Music: audio/roll_call*.ogg and audio/piano_a4*.ogg, played on a real
## sampled grand (tools/make_audio.py).

default kaede_lvl = 0
default persistent.kaede_route_clear = False

init python:
    FT_EVENT_COUNT["kaede"] = 5
    FT_ROUTE_ROOMS["kaede"] = ["hall", "garden", "hall", "garden", "hall"]
    FT_SELF_STAGED.add(("kaede", 1))
    FT_NOTES["kaede"] = [
        _("Has played every day since she was four. Hums Clair de Lune when she's nervous, which lately is always."),
        _("Made a colour-coded buddy system so nobody is ever alone. Your name is on page one, top line."),
        _("Won't play on command. Played you the start of a melody she's been writing since the first night."),
        _("Isn't afraid of the headmaster. Is afraid of being the first one to stop believing."),
        _("Wrote \"Roll Call\": nineteen notes, one for each student. Yours is the last one, the one that makes it resolve."),
    ]

## Kaede's music. The piano pieces take over the music channel (the Free Time
## music fades out first and comes back at the next time slot), so they keep
## going while you read.
define audio.piano_a4 = "audio/piano_a4.ogg"              # one key, played firmly
define audio.piano_a4_soft = "audio/piano_a4_soft.ogg"    # one key, very gently
define audio.roll_call = "audio/roll_call.ogg"
define audio.roll_call_fragment = "audio/roll_call_fragment.ogg"
define audio.roll_call_last = "audio/roll_call_last.ogg"  # just the nineteenth note


## Hello (Free Time, before you decide to hang out) ----------------------------------

label ftgreet_kaede:
    $ kaede_lvl = bond("kaede")

    if kaede_lvl == 0:
        ## She hasn't noticed you yet: still at the piano (bg hall_kaede).
        kaede "{i}Hm hm hmm... hm hm, hmmm...{/i} {font=DejaVuSans.ttf}♪{/font}"
        thought "Kaede, alone on the stage, playing a piano that didn't make a sound. Smiling out at the empty seats like they were full."
        return

    ## She gets up from the piano, if she's at it, and comes over.
    scene expression room_bg(ft_loc, exclude="kaede")
    show expression room_people(room_spots(ft_loc), exclude="kaede", dim=0.25) as room_people
    show kaede neutral as ft_partner at pop_in(0.5)
    with quick_dissolve

    if kaede_lvl == 1:
        kaede "[player_name]! Good, you're here. Sit. I need your opinion on something and I need it now."
    elif kaede_lvl == 2:
        show kaede worried as ft_partner
        kaede "[player_name]. C'mere. Quietly. You have to see this."
    elif kaede_lvl == 3:
        show kaede sad as ft_partner
        kaede "Oh. Hey. ...Sorry. I'm a bit out of it today."
    else:
        show kaede happy as ft_partner
        kaede "There you are! Don't ask. Just come with me. Front row."
    return


## 1. Air Piano (Auditorium) ----------------------------------------------------------

label ft_kaede_1:
    scene bg hall_kaede
    with quick_dissolve

    "Somebody had threaded strips of grey felt through every string in the piano. The keys went down with a dull wooden {i}thock{/i}, and that was all."
    "Kaede was playing it anyway. Both hands moving, humming every note under her breath."

    h "...Is that Debussy?"

    play sound sfx_select
    scene bg hall
    show kaede blush as ft_partner at pop_in(0.5)
    with hpunch
    kaede "Gah! [player_name]! How long have you been there?!"
    h "Since the second verse."
    kaede "Debussy doesn't {i}have{/i} verses!"
    kaede "...You heard the humming."
    h "Pretty sure the whole building heard the humming."
    kaede "Perfect. Great. The Ultimate Pianist, caught giving a recital on a piano with no sound."

    show kaede neutral as ft_partner
    "She reached back and pressed a key without looking. {i}Thock.{/i}"
    kaede "I asked him to take the felt out. He said instruments are for clubs, and clubs are for students who've earned them."
    kaede "Then he laughed for fifty-eight seconds. I timed it."
    h "So you play it silent."

    show kaede happy as ft_partner
    kaede "Every day since I was four. If I skip one, my hands get itchy. Like they're waiting for a cue."
    kaede "I can hear it in my head anyway. And while I'm playing, I'm not thinking about the cameras. Or the door. Or any of it."

    show kaede neutral as ft_partner
    kaede "First time I played this piece for an audience, I was eight. I threw up in a potted plant in the wings."
    kaede "Then I went out and played it. Nobody ever found out about the plant."
    kaede "Stage fright doesn't go away. You just get used to walking out with it."

    thought "Her fingers had stopped moving."

    h "Is that what the morning meetings are? Walking out with it?"
    "She looked at me a second too long."
    show kaede blush as ft_partner
    kaede "Okay, rude. You're not allowed to be that perceptive on the first day."
    show kaede worried as ft_partner
    kaede "...Yeah. Somebody has to stand up and say it'll be fine. If I say it like I mean it, people believe me."
    kaede "And if they believe me, I start believing it too. That's the plan. That's the whole plan."

    show kaede happy as ft_partner
    kaede "So now you know. Fearless leader, completely faking it. You're sworn to secrecy."
    h "Your secret's safe. The humming, though..."
    kaede "The humming is {i}also{/i} classified! Everything on this stage is classified!"

    "She was laughing. It was the first time since I'd met her that it didn't sound like she was doing it for the room."
    return


## 2. Buddy System (Garden) ----------------------------------------------------------

label ft_kaede_2:
    "Kaede was on the edge of the fountain with a notebook on her knees, chewing the end of a pen."

    kaede "You're good with people. Did you know that?"
    h "Am I?"
    kaede "You met everyone in one afternoon and nobody yelled at you. Mondo yelled at {i}me{/i}. Twice. Once was about a chair."

    "She turned the notebook round. A grid: names down the side, hours across the top, every square filled in, in four colours."
    show screen writing(["BUDDY SYSTEM  v4", "NOBODY ALONE. EVER."])
    with quick_dissolve
    h "You made a timetable."
    hide screen writing with quick_dissolve

    show kaede blush as ft_partner
    kaede "It's a buddy system! If nobody's ever on their own, then nobody ever—"
    "She stopped. Clicked the pen."
    kaede "...Then nobody gets lonely. That's all."
    thought "That isn't where that sentence was going."
    h "Version four?"
    kaede "One through three had flaws! Colour-coding is a valid way to cope!"

    show kaede worried as ft_partner
    kaede "Toko won't pair with anyone she hasn't \"vetted.\" Maki said she doesn't need a buddy and walked off in the middle of my sentence."
    kaede "And Mondo goes to the vault door every night. By himself. Every single night."
    kaede "If something happens to someone because my plan had a hole in it—"
    "Click. Click. Click."

    show kaede neutral as ft_partner
    kaede "Can I ask you something? Honest answer."
    h "Sure."
    kaede "Do you think all of us can get out? All nineteen. Nobody left."

    "I didn't know. I knew she'd ask someone else if I didn't answer, and I wanted it to be me."
    h "Yeah. I do."

    show kaede happy as ft_partner
    kaede "Okay. Good. I needed somebody besides me to say it."
    kaede "Then you're my buddy. Officially. Page one, top line."
    "She wrote my name next to hers in pink, and underlined it twice."
    show screen writing(["1.  KAEDE  +  [player_name!u]"])
    with quick_dissolve
    kaede "You and me keep everyone together. No backing out, I wrote it in pen."
    hide screen writing with quick_dissolve
    return


## 3. The Tuner (Auditorium) ---------------------------------------------------------

label ft_kaede_3:
    "The felt was gone. Every strip pulled out of the strings and stacked in a neat pile on the end of the bench."
    "On the music stand sat a sheet of pink paper folded into a heart."

    show kaede neutral as ft_partner
    kaede "Don't touch it. Read it if you want. Don't touch the piano."

    show screen writing(["FOR OUR DARLING PIANIST {font=DejaVuSans.ttf}♥{/font}", "PLAY SOMETHING HAPPY!"])
    with quick_dissolve
    "Big loopy handwriting. A grown-up doing an impression of a kid."
    hide screen writing with quick_dissolve

    h "He took the felt out for you."
    show kaede angry as ft_partner
    kaede "He wants me to play. So everyone hears the pianist doing exactly what she's told."
    kaede "So I'm not."
    h "How long have you been sitting up here not playing it?"
    show kaede blush as ft_partner
    kaede "An hour. Maybe two. It's a protest. Protests are meant to be boring."

    show kaede worried as ft_partner
    kaede "There's something else."
    "She reached past the paper heart and pressed one key."
    play sound piano_a4
    "An A. Clean, bright, all the way to the back of the hall."
    kaede "That's perfect. Not close. {i}Perfect.{/i} A grand this size drifts if you breathe on it."
    kaede "Somebody tuned it. Last night."

    h "So someone in here knows how to tune a piano."
    kaede "Someone in here wanted me to {i}know{/i} they know how."
    "Neither of us said anything for a while. The note was still going somewhere in the wood."

    h "You could play anyway. Just not for him."
    show kaede neutral as ft_partner
    kaede "Then who for?"
    h "You. Me. Anybody listening who isn't him."
    "She looked at the keys. At me. Then she sat back down at the bench."
    kaede "...One thing. Short. If he claps over the speakers, I'm stopping."

    scene bg hall_kaede
    with dissolve
    play music roll_call_fragment noloop fadeout 1.5
    "A few bars. Soft, careful, a little sad."
    "Then it stopped in the middle of a phrase, like a question left hanging."

    h "That wasn't Debussy."
    kaede "No. It's mine. I started it the first night here, when I couldn't sleep."
    kaede "I don't know how it ends yet."
    h "It sounded good. Even without one."
    kaede "Stop. I'll get weird about it."
    kaede "...First thing I've played for anyone in this place. I'm glad it was you and not him."

    "The speakers stayed silent the whole time. Somehow that was worse than clapping."
    return


## 4. Count Me In (Garden) -----------------------------------------------------------

label ft_kaede_4:
    "Kaede was sitting very still on the edge of the fountain, both hands pressed flat on her knees."
    "It took me a second to see why. She was keeping them from shaking."

    h "Did you sleep?"
    show kaede blush as ft_partner
    kaede "Define sleep."
    h "Kaede."
    kaede "I lay down. In a bed. With my eyes shut. For some of it."
    "She tried to smile. It got about halfway."

    show kaede sad as ft_partner
    kaede "Can I tell you something without you making a face?"
    h "No face. Promise."
    kaede "I'm not scared of him. He's a cartoon with a microphone."
    kaede "I'm scared of me."
    kaede "Every morning everyone looks at me. \"What's the plan, Kaede?\" I say stay together, and they nod, and it holds."
    kaede "What if one morning I open my mouth and it isn't there? What if I'm the first one who stops believing it?"
    kaede "Then it isn't just me giving up. It's everyone who was leaning on me."

    "Her hands had started again. She looked at them like they belonged to someone else."

    h "Can I try something?"
    show kaede worried as ft_partner
    kaede "...What kind of something?"
    h "Count me in. Like before a piece."
    "She stared. Then a laugh got out of her before she could stop it."
    show kaede happy as ft_partner
    kaede "That's so dumb. Okay. Okay. Ready?"
    kaede "One... {w=0.4}two... {w=0.4}three... {w=0.4}four."

    "We breathed on the count. In for four, out for four. Again."
    "The fountain dripped. Above us a camera whirred and refocused. We kept counting."
    "By the fourth bar her hands were still."

    show kaede neutral as ft_partner
    kaede "...Huh."
    h "If you ever wake up and it's gone, the believing, come and get me. I'll do it for both of us until it's back."
    kaede "You don't even know your own talent."
    h "So I've got plenty of room."
    show kaede blush as ft_partner
    kaede "That's terrible logic."
    show kaede happy as ft_partner
    kaede "...I'm holding you to it, though. Page one, top line."
    thought "She kept tapping the count on her knee for a long time afterwards. Quietly. Just checking."
    return


## 5. Roll Call (Auditorium) ---------------------------------------------------------

label ft_kaede_5:
    "The auditorium was empty except for Kaede, the piano, and a few hundred empty seats."

    show kaede happy as ft_partner
    kaede "Sit. No, front row. Middle. Best seat in the house."
    h "Is this a concert?"
    show kaede blush as ft_partner
    kaede "A very exclusive one. Audience of one. Hold your applause until the end. Actually hold it forever, I'll die."

    show kaede neutral as ft_partner
    kaede "I finished it. The thing from before. I worked out how it ends."
    kaede "I have to explain it first, though, or it's just a tune."
    kaede "The melody's nineteen notes. That's all of it. Nineteen."
    h "One each."
    show kaede happy as ft_partner
    kaede "One each. Mondo's is low and stubborn. Ibuki's is way too high. Toko's comes in late and then won't leave."
    show kaede worried as ft_partner
    kaede "And it only works if they're all there. Take one out, any one, and it doesn't resolve. It just hangs."
    kaede "I spent hours trying to make it work with eighteen. It won't."

    scene bg hall_kaede
    with dissolve
    "She sat down at the piano, cracked her knuckles, and put her hands on the keys."
    kaede "It's called \"Roll Call.\""

    play music roll_call noloop fadeout 1.5
    "It started small. A few careful notes, like somebody walking into a room full of strangers."
    "Then more, crowding in, tripping over each other, climbing and climbing and never landing."
    "Then one last note. Low and warm."
    "And everything that had been hanging in the air settled."

    "Neither of us moved."
    h "That last note."
    kaede "...Yeah. That one's yours."
    kaede "It took forever. Everything I put there sounded wrong. Too bright, too sad, too much like somebody else."
    kaede "Then I stopped trying to guess your talent and just thought about you on the edge of that fountain, counting me in."
    kaede "And there it was."
    h "I'm the note that makes it resolve."
    kaede "Don't let it go to your head. It's a very small note."

    kaede "Whatever that black bar's hiding, I don't care. You're the last note. That's what I know about you."
    kaede "So you're getting out of here. All of us are. Otherwise the song doesn't work."
    h "Then all nineteen of us had better make it."
    kaede "Roll call, every morning. I'm not skipping a single name."

    play sound roll_call_last
    "She played the last note once more, just that one, and let it ring until it was gone."
    $ persistent.kaede_route_clear = True
    return


## Chapter 1 story beats --------------------------------------------------------------

## Night 1: a note under the door.
label kaede_night_1:
    if bond("kaede") < 1:
        return
    "A scrape at the door. A notebook page slid under it, folded into a tight square."
    if bond("kaede") >= 2:
        show screen writing(["BUDDY CHECK: STILL ALIVE?", "GOOD. BREAKFAST. 7:30. —K {font=DejaVuSans.ttf}♪{/font}"])
    else:
        show screen writing(["THANKS FOR TODAY.", "(THE HUMMING IS STILL CLASSIFIED.) —K {font=DejaVuSans.ttf}♪{/font}"])
    with quick_dissolve
    thought "I read it three times and put it under my pillow. Apparently that's a thing I do now."
    hide screen writing with quick_dissolve
    return

## Night 2: if you're close, she knocks. Night hours, so the door stays shut.
label kaede_night_2:
    if bond("kaede") < 3:
        return
    "{i}Knock. Knock-knock.{/i}"
    kaede "It's me. Don't open it. Rule five, wandering, blah blah."
    h "Kaede? It's past ten."
    kaede "I know. I just wanted to say goodnight to someone and hear it back."
    h "Goodnight, Kaede."
    "Silence on the other side of the door. I could hear her smiling. I don't know how."
    if bond("kaede") >= 4:
        kaede "Night, [player_name]. ...One, two, three, four."
        h "One, two, three, four."
    else:
        kaede "Night, [player_name]. Page one, top line."
    "Footsteps going away. Then her door, very quietly."
    return

## Day 2 meeting: after the cafeteria briefing.
label kaede_morning_2:
    if bond("kaede") < 2:
        return
    "Across the table Kaede caught my eye and tapped her notebook twice. Page one. Top line."
    return

## Chapter 1 ending: after the report cards.
label kaede_after_motive:
    $ kaede_lvl = bond("kaede")
    if kaede_lvl < 1:
        return

    if kaede_lvl < 3:
        show kaede worried at spr_left
        with quick_dissolve
        "Across the hall, Kaede was looking at me. She didn't come over. Just a small, tight nod: {i}okay?{/i}"
        "I nodded back. Neither of us was."
        hide kaede with quick_dissolve
        return

    show kaede worried at enter_left(0.3)
    with quick_dissolve
    kaede "Hey. Look at me. Not at that. Me."
    kaede "I'm not going to ask what it says. I don't care what it says."

    if kaede_lvl < 5:
        kaede "Whatever it is, you're on page one. That doesn't get crossed out."
        show kaede happy
        kaede "Breakfast. 7:30. Be there, or I'm coming to get you."
        hide kaede with quick_dissolve
        return

    "She took the tablet out of my hands, turned it face down on the seat, and left it there."
    show kaede neutral
    kaede "Nineteen notes. Doesn't matter what's written on any of them."
    kaede "You're still the last one. Still the one that makes it land."
    "She hummed it, right there in the middle of the shouting. Eighteen notes that never settle."
    "Then the nineteenth."
    show kaede happy
    kaede "See? Still works."
    thought "For the first time since the screen lit up, I could breathe."
    hide kaede with quick_dissolve
    return
