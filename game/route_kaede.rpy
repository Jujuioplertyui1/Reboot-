## route_kaede.rpy #############################################################
##
## Kaede's route. Five Free Time scenes (talk only for now), each in a set room
## (Free Time puts her there, so you find her where her next scene happens),
## plus small beats in Chapter 1's story that change with your bond:
##
##   1  Auditorium  "Air Piano"      the padlocked piano; stage fright
##   2  Garden      "Buddy System"   her colour-coded plan to keep everyone safe
##   3  Auditorium  "The Tuner"      the padlock's gone; someone tuned it overnight
##   4  Garden      "Count Me In"    she's scared she'll be first to stop believing
##   5  Auditorium  "Roll Call"      the piece she wrote: nineteen notes, one each
##
##   kaede_night_1 / kaede_night_2   (Chapter 1 nights)
##   kaede_morning_2                 (Day 2 meeting)
##   kaede_after_motive              (Chapter 1 ending)
##
## Art: kaede neutral (idle), kaede blush (embarrassed), kaede figure (room
## pose). Lines are tagged with the face they *should* have (sad, worried...);
## until that art exists, sprites.rpy shows the closest one she has.
## Music: audio/roll_call*.ogg and audio/piano_a4*.ogg, played on a real
## sampled grand (tools/make_audio.py).

define KAEDE_PIANO = (430, 492)     ## where she stands on stage, by the piano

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
        ## She hasn't noticed you yet: still standing at the piano.
        show kaede figure as ft_partner at stand(KAEDE_PIANO[0], KAEDE_PIANO[1])
        with quick_dissolve
        kaede "{i}Hm hm hmm... hm hm, hmmm...{/i} {font=DejaVuSans.ttf}♪{/font}"
        thought "Kaede, alone on the stage, eyes shut, humming. Her fingers were moving across the closed lid of the piano."
        thought "She hadn't noticed me."
        return

    show kaede neutral as ft_partner at pop_in(0.5)
    with quick_dissolve

    if kaede_lvl == 1:
        kaede "[player_name]! Perfect timing. I need to borrow your brain. Your people brain."
    elif kaede_lvl == 2:
        show kaede worried as ft_partner
        kaede "[player_name]... come here. Quietly. You need to see this."
    elif kaede_lvl == 3:
        show kaede sad as ft_partner
        kaede "Oh. Hi. ...Sorry. I'm a little out of it today."
    else:
        show kaede happy as ft_partner
        kaede "There you are! I was hoping you'd come. Don't ask why. You'll see."
    return


## 1. Air Piano (Auditorium) ----------------------------------------------------------

label ft_kaede_1:
    show kaede figure as ft_partner at stand(KAEDE_PIANO[0], KAEDE_PIANO[1])
    with quick_dissolve

    "There's a grand piano at the side of the stage. A padlock as big as my fist hangs through the lid."
    "Kaede was playing it anyway. Silently. Both hands moving over the closed lid, eyes shut, humming every note."

    h "...Is that Debussy?"

    play sound sfx_select
    show kaede blush as ft_partner at pop_in(0.5)
    with hpunch
    kaede "Gah! [player_name]?! How long have you been standing there?!"
    h "Since about the second chorus."
    kaede "Debussy doesn't {i}have{/i} choruses!"
    kaede "...You heard the humming. Didn't you."
    h "I think the whole building heard the humming."
    kaede "Great. Fantastic. The Ultimate Pianist, caught playing a table."
    h "It's a piano."

    show kaede neutral as ft_partner
    kaede "It's a piano with a padlock on it. Which makes it a very expensive table."
    "She knocked on the lid. Somewhere inside, the strings answered: a low, hollow hum."
    kaede "I asked the headmaster for the key. He said instruments are \"for clubs,\" and clubs are \"for students who've earned them.\""
    kaede "Then he laughed for about a minute. I timed it."
    h "So you practise anyway."

    show kaede happy as ft_partner
    kaede "Every day since I was four. If I skip a day, my hands get twitchy. Like they're waiting for something."
    kaede "And when I'm playing, I'm not thinking about the cameras, or the vault door, or... any of it."
    h "Clair de Lune, right? What you were humming."
    kaede "You know it?"
    h "Everyone knows that one."
    show kaede blush as ft_partner
    kaede "Okay, that's a little rude to Debussy, but fine."

    show kaede neutral as ft_partner
    kaede "It was the first piece I ever played in front of people. I was eight. I was so nervous I threw up in a potted plant."
    kaede "Then I walked out and played it anyway. Nobody ever found out about the plant."
    kaede "That's the trick, you know? Stage fright never actually goes away. You just learn to walk out with it."

    thought "She said it lightly. Her fingers had stopped moving."

    h "Is that what the morning meetings are? Walking out with it?"
    "Kaede looked at me for a second too long."
    show kaede blush as ft_partner
    kaede "...Okay, you're way too perceptive. I'm going to need you to stop that immediately."
    show kaede worried as ft_partner
    kaede "But yeah. Maybe. Somebody has to stand up and say it's going to be okay. If I say it like I mean it, people believe it."
    kaede "And if they believe it... maybe I will too."

    show kaede happy as ft_partner
    kaede "So that's my big secret. The fearless leader is faking it. Don't tell anyone?"
    h "My lips are sealed. For what it's worth, you're pretty good at faking it."
    kaede "Thanks. It's easier with two people pretending."
    kaede "And the humming is {i}also{/i} a secret. Everything that happened in this room is classified."

    "She was laughing, though. For the first time since I'd met her, it didn't sound like a performance."
    return


## 2. Buddy System (Garden) ----------------------------------------------------------

label ft_kaede_2:
    "Kaede was sitting on the edge of the fountain, a notebook balanced on her knees, chewing the end of a pen."

    kaede "You're good at people. Did you know that?"
    h "I'm good at people?"
    kaede "You met everyone in one afternoon and nobody yelled at you. Mondo yelled at {i}me{/i}. Twice. Once was about a chair."

    "She turned the notebook around. It was a grid: names down one side, hours across the top, every square filled in."
    show screen writing(["BUDDY SYSTEM  v4", "NOBODY ALONE. EVER."])
    with quick_dissolve
    h "Is this a... timetable?"
    hide screen writing with quick_dissolve

    show kaede blush as ft_partner
    kaede "It's a buddy system! If nobody's ever alone, then nobody ever—"
    "She stopped. Clicked the pen."
    kaede "...Then nobody gets lonely. That's all."
    thought "That wasn't how that sentence was going to end."
    h "You colour-coded it."
    kaede "Colour-coding is a completely valid life choice!"

    show kaede worried as ft_partner
    kaede "Here's my problem, though. Toko won't pair with anyone she hasn't \"vetted.\" Maki said she doesn't need a buddy, then just... left. Mid-sentence."
    kaede "And Mondo keeps going to the vault door at night. By himself. Every night."
    h "So you're worried."
    kaede "I'm the one standing up every morning saying we'll all get out. If something happens to someone because I didn't plan well enough—"
    "Click. Click. Click."

    show kaede neutral as ft_partner
    kaede "[player_name]. Can I ask you something weird?"
    h "Weirder than \"why is our headmaster a TV\"?"
    show kaede happy as ft_partner
    kaede "Ha. Okay. Maybe not {i}that{/i} weird."
    show kaede neutral as ft_partner
    kaede "Do you think we can all get out? All nineteen of us. Nobody left behind."

    "I didn't know if it was true. I knew she needed to hear it. And I knew, saying it, that I wanted it to be true more than almost anything."
    h "Yeah. I do."

    show kaede happy as ft_partner
    kaede "Okay. Good. I needed to hear somebody else say it. Out loud, where I could hear it."
    kaede "Then you're my buddy. Officially. Page one, top line."
    "She wrote my name next to hers in pink, and underlined it twice."
    show screen writing(["1.  KAEDE  +  [player_name!u]"])
    with quick_dissolve
    kaede "You and me. We keep everyone together. Deal?"
    hide screen writing with quick_dissolve
    h "Deal."
    return


## 3. The Tuner (Auditorium) ---------------------------------------------------------

label ft_kaede_3:
    "The padlock was gone."
    "The piano's lid was propped open, and on the music stand sat a sheet of pink paper folded into a heart."

    show kaede neutral as ft_partner
    kaede "Don't touch it. You can read it. Just... don't touch the piano."

    show screen writing(["FOR OUR DARLING PIANIST {font=DejaVuSans.ttf}♥{/font}", "PLAY SOMETHING HAPPY!"])
    with quick_dissolve
    "Big, loopy handwriting. Like a kid's. Or like someone pretending very hard to be one."
    hide screen writing with quick_dissolve

    h "He unlocked it for you."
    show kaede angry as ft_partner
    kaede "He wants me to play. So everyone can hear the Ultimate Pianist doing exactly what she's told."
    kaede "Which is why I'm not going to."
    h "How long have you been standing here?"
    show kaede blush as ft_partner
    kaede "...An hour? Maybe two. It's fine. It's a protest. Protests are supposed to be boring."

    show kaede worried as ft_partner
    kaede "And there's something else."
    "She reached past the heart and pressed a single key."
    play sound piano_a4
    "A. It rang out clean and bright, all the way to the back row."
    kaede "That's perfect. Not close. {i}Perfect.{/i}"
    kaede "A piano this size goes out of tune if you breathe on it. Somebody tuned this one. Recently. Like, last-night recently."

    thought "The fridge restocks itself. The blackboard writes itself. And now somebody tunes pianos in the dark."
    h "So someone in here knows how to tune a piano."
    kaede "Someone in here wanted me to {i}notice{/i} they know how."
    "Neither of us said anything for a while. The note was still humming somewhere in the wood."

    h "You could play anyway, you know. Just not for him."
    show kaede neutral as ft_partner
    kaede "Then who for?"
    h "You. Me. Anyone listening who isn't him."
    "Kaede looked at the keys. Then at me. Then, slowly, she sat down."
    kaede "...Okay. One thing. Short. And if he claps over the speakers, I'm stopping."

    play music roll_call_fragment noloop fadeout 1.5
    "It was only a few bars. Soft, careful, a little sad."
    "Then it stopped, right in the middle of a phrase. Like a question nobody had answered yet."

    h "What was that? It wasn't Debussy."
    show kaede blush as ft_partner
    kaede "No. It's... mine. I started writing it the first night here. I couldn't sleep."
    kaede "It's not finished. I don't know how it ends yet."
    h "It sounded good. Even unfinished."
    kaede "Don't. I'll get weird about it."
    show kaede happy as ft_partner
    kaede "But... thanks. That's the first thing I've played for anyone in this place. I'm glad it was for you and not for him."

    "The speakers stayed silent the whole time. Somehow, that was worse than clapping."
    return


## 4. Count Me In (Garden) -----------------------------------------------------------

label ft_kaede_4:
    "Kaede was sitting very still on the edge of the fountain, both hands pressed flat on her knees."
    "It took me a second to understand why. She was trying to stop them shaking."

    h "Did you sleep?"
    show kaede blush as ft_partner
    kaede "Define \"sleep.\""
    h "Kaede."
    kaede "I lay down. In a bed. For several hours. With my eyes closed for at least some of them."
    "She tried to smile. It made it about halfway."

    show kaede sad as ft_partner
    kaede "Can I tell you something, and you don't make it a big deal?"
    h "I'll make it the smallest deal in the building."
    kaede "I'm not scared of him. The headmaster. He's a cartoon with a microphone."
    kaede "I'm scared of me."
    kaede "Every morning everyone looks at me. \"What's the plan, Kaede?\" And I say \"stay together,\" and they nod, and it works. For now."
    kaede "But what if one morning I open my mouth and it isn't there anymore? What if I'm the first one who stops believing it?"
    kaede "Then it's not just me giving up. It's everyone who was leaning on me."

    "Her hands had started shaking again. She looked at them like they belonged to someone else."

    h "Can I try something?"
    show kaede worried as ft_partner
    kaede "...What kind of something?"
    h "Count me in. Like you would before a piece."
    "She stared at me. Then she laughed, short and surprised, like it had escaped."
    show kaede happy as ft_partner
    kaede "That's so dumb. Okay. Okay. Ready?"
    kaede "One... {w=0.4}two... {w=0.4}three... {w=0.4}four."

    "We breathed on the count. In for four. Out for four. Again."
    "The fountain dripped. Somewhere above us, a camera whirred and refocused. We kept counting anyway."
    "By the fourth bar, her hands were still."

    show kaede neutral as ft_partner
    kaede "...Huh."
    h "If you ever wake up and it's gone, the believing, come and tell me. I'll believe it for both of us until it comes back."
    kaede "You don't even know what your own talent is."
    h "Then I've got loads of room for other stuff."
    show kaede blush as ft_partner
    kaede "That is the worst logic I've ever heard."
    show kaede happy as ft_partner
    kaede "...Deal, though. Obviously. Deal."
    thought "She kept tapping the count on her knee for a while afterwards. Quietly. Just to be sure."
    return


## 5. Roll Call (Auditorium) ---------------------------------------------------------

label ft_kaede_5:
    "The auditorium was empty except for Kaede, the piano, and three hundred empty seats."

    show kaede happy as ft_partner
    kaede "Okay! Sit. No, front row. Middle. That's the best seat in the house."
    h "Is this a concert?"
    show kaede blush as ft_partner
    kaede "It's a very exclusive concert. Audience of one. Please hold your applause until the end. Actually, hold it forever, or I'll die."

    "She sat at the piano, cracked her knuckles, and then didn't play."
    show kaede neutral as ft_partner
    kaede "...I finished it. The thing from before. I figured out how it ends."
    kaede "But I have to explain it first, or it's just a tune."
    kaede "It's nineteen notes. That's the whole melody. Nineteen."
    h "One for each of us."
    show kaede happy as ft_partner
    kaede "One for each of us. Mondo's is low and stubborn. Ibuki's is way too high. Toko's comes in late and then refuses to leave."
    show kaede worried as ft_partner
    kaede "And it only works if they're all there. Take one away, any one, and it doesn't resolve. It just... hangs there. Waiting."
    kaede "I tried. Believe me. I sat here for hours trying to make it work with eighteen."
    kaede "It doesn't."

    show kaede neutral as ft_partner
    "She put her hands on the keys."
    kaede "Okay. Here it is. It's called \"Roll Call.\""

    play music roll_call noloop fadeout 1.5
    "It started small. A few careful notes, like someone walking into a room full of strangers."
    "Then more, crowding in, tripping over each other, not quite fitting. Climbing, and climbing, and never landing."
    "And then one last note. Low and warm."
    "And everything that had been hanging in the air just... settled."

    "For a moment, neither of us moved."
    h "That last note."
    show kaede blush as ft_partner
    kaede "...Yeah. That one's yours."
    kaede "I couldn't find it for ages. Everything I tried there sounded wrong. Too bright, too sad, too much like somebody else."
    kaede "Then I stopped trying to guess what your talent is, and just thought about you. Sitting on the edge of the fountain, counting me in."
    show kaede happy as ft_partner
    kaede "And there it was."
    h "I'm the note that makes it resolve?"
    kaede "Don't let it go to your head. It's a very small note."

    show kaede neutral as ft_partner
    kaede "[player_name]. Whatever that black bar on your file is hiding, I don't care. You're the last note. That's what I know about you."
    kaede "So you have to make it out of here. All of us do. Otherwise the song doesn't work."
    h "Then I guess we'd better all make it out."
    show kaede happy as ft_partner
    kaede "Deal?"
    h "Deal."

    play sound roll_call_last
    "She played the last note one more time, just that one, and let it ring until it faded into the dark."
    $ persistent.kaede_route_clear = True
    return


## Chapter 1 story beats --------------------------------------------------------------

## Night 1: a note under the door.
label kaede_night_1:
    if bond("kaede") < 1:
        return
    "A soft scrape at the door. A page torn from a notebook slid underneath, folded into a neat square."
    if bond("kaede") >= 2:
        show screen writing(["BUDDY CHECK: STILL ALIVE?", "GOOD. SEE YOU AT BREAKFAST. —K {font=DejaVuSans.ttf}♪{/font}"])
    else:
        show screen writing(["THANKS FOR TODAY.", "(THE HUMMING IS STILL CLASSIFIED.) —K {font=DejaVuSans.ttf}♪{/font}"])
    with quick_dissolve
    thought "I read it three times. Then I put it under my pillow, which is a thing I apparently do now."
    hide screen writing with quick_dissolve
    return

## Night 2: if you're close, she knocks. Night hours, so the door stays shut.
label kaede_night_2:
    if bond("kaede") < 3:
        return
    "{i}Knock. Knock-knock.{/i}"
    kaede "It's me. Don't open it. Rule five, wandering, et cetera."
    h "Kaede? It's past ten."
    kaede "I know. I just wanted to say goodnight to somebody and hear them say it back."
    kaede "That sounds so dumb out loud."
    h "Goodnight, Kaede."
    "A pause on the other side of the door. I could hear her smiling. I don't know how, but I could."
    if bond("kaede") >= 4:
        kaede "Goodnight, [player_name]. ...One, two, three, four."
        h "One, two, three, four."
    else:
        kaede "Goodnight, [player_name]. Same time tomorrow. Page one, top line."
    "Footsteps, going away. Then her door, very quietly."
    return

## Day 2 meeting: after the cafeteria briefing.
label kaede_morning_2:
    if bond("kaede") < 2:
        return
    "Across the table, Kaede caught my eye and tapped her notebook twice. Page one. Top line."
    thought "Buddy check. Still alive."
    return

## Chapter 1 ending: after the report cards.
label kaede_after_motive:
    $ kaede_lvl = bond("kaede")
    if kaede_lvl < 1:
        return

    if kaede_lvl < 3:
        show kaede worried at spr_left
        with quick_dissolve
        "Kaede was watching me from across the hall. She didn't come over. She just gave me a small, tight nod: {i}you okay?{/i}"
        thought "I nodded back. I don't think either of us believed it."
        hide kaede with quick_dissolve
        return

    show kaede worried at enter_left(0.3)
    with quick_dissolve
    kaede "Hey. Hey. Look at me."
    kaede "I'm not going to ask what it says. I don't care what it says."

    if kaede_lvl < 5:
        kaede "Whatever it is, we deal with it together. Buddy system. Page one, top line."
        show kaede happy
        kaede "Deal?"
        h "...Deal."
        hide kaede with quick_dissolve
        return

    "She took my tablet out of my hands, turned it face down on the seat, and left it there."
    show kaede neutral
    kaede "Nineteen notes, remember? Doesn't matter what's written on any of them."
    kaede "You're still the last one. You're still the one that makes it resolve."
    "She hummed it. Under her breath, right there in the middle of the shouting. Eighteen notes that never land."
    "And then the nineteenth."
    show kaede happy
    kaede "See? Still works."
    thought "For the first time since the screen lit up, I could breathe."
    hide kaede with quick_dissolve
    return
