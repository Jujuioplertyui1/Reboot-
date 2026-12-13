## hangouts.rpy #################################################################
##
## Free Time hangouts: ft_<tag>_<level>. Called by freetime.rpy with the
## partner already on screen under the tag `ft_partner`; change their face with
##     show <tag> <expression> as ft_partner
## Scenes are written so they work in any of the character's favourite rooms.
##
## Writing notes, so new scenes stay in voice:
##   * Short lines. Nobody explains their own feelings in full sentences.
##   * Each scene: they want something, you get in the way of it or help, and
##     one true thing slips out. Then it ends, on them, not on a moral.
##   * No "Deal?"/"Deal." handshakes, no "don't make it weird", no thanking
##     the player for listening.


## Maki -----------------------------------------------------------------------------
label ft_maki_1:
    "Maki had taken the seat with its back to the wall. From there she could see both doors and the camera."
    h "Mind if I sit?"
    maki "I can't stop you."
    "We sat. She didn't fill the silence, so I didn't either. It was easier than I expected."
    h "Child caregiver. How does someone end up with that title?"
    maki "I grew up in an orphanage. The little ones needed feeding, so I fed them."
    show maki sad as ft_partner
    maki "Nobody's making them eat their vegetables right now. Kenta's probably living on rice crackers."
    h "You miss them."
    show maki blush as ft_partner
    maki "Say that to anyone and you won't enjoy what happens next."
    thought "She didn't say I was wrong."
    return

label ft_maki_2:
    "Maki was watching the door. Then the camera. Then the other door. Then back."
    h "You always do that. Check the exits."
    maki "Habit."
    h "From looking after kids?"
    maki "...Sure. From looking after kids."
    show maki neutral as ft_partner
    maki "If someone here tries something, don't play hero. Run. Get the others."
    h "And you?"
    maki "I'll handle it."
    thought "She said it the way other people say they'll get the door."
    return


## Kaede: her five-scene route is in route_kaede.rpy.


## Miu ------------------------------------------------------------------------------
label ft_miu_1:
    show miu smug as ft_partner
    miu "Well, well. Can't keep your eyes off a genius at work, can you? Pervert. Ha!"
    "Screws, a circuit board and half a camera lay across the table. I decided not to ask where the other half was."
    h "What is it?"
    miu "Signal booster. If there's a phone mast within ten kilometres, this baby'll sniff it out."
    h "Seriously? That's amazing."
    show miu blush as ft_partner
    miu "Eh?! O-of course it is! I built my first invention when I was six! A toaster that screamed when the toast was done!"
    h "Why did it scream?"
    show miu smug as ft_partner
    miu "Because toast deserves a fanfare, moron! Keep up!"
    return

label ft_miu_2:
    show miu sad as ft_partner
    "The booster was finished. The screen showed nothing but snow."
    miu "It works. I know it works. I tested it six times. There's just nothing out there."
    h "That's not on you."
    miu "Everybody here has some big flashy talent. Mine's making stuff. And I can't make one stupid way out."
    miu "So what's the point of me?"
    h "You're the only one who's actually tried to build one."
    show miu blush as ft_partner
    miu "Sh-shut up! Don't be nice at me all of a sudden! What're you after?!"
    show miu smug as ft_partner
    miu "...Version two punches through steel. You'll see. You'll all see, and then you'll grovel."
    return


## Chiaki ---------------------------------------------------------------------------
label ft_chiaki_1:
    "Chiaki was curled up around her handheld. Her thumbs were wide awake. The rest of her wasn't."
    chiaki "...Oh. Player two. Want to play?"
    "She unclipped the second controller and gave it to me. A co-op puzzle game. I was awful at it."
    show chiaki happy as ft_partner
    chiaki "You're bad. That's fine. You keep pressing buttons after you fail. That's the part that matters."
    h "Do you always carry a two-player game?"
    chiaki "Mm. You never know when you'll meet someone to play with."
    thought "We played until the battery said ten percent. I forgot about the windows the whole time."
    return

label ft_chiaki_2:
    chiaki "I've been thinking about this place."
    h "And?"
    show chiaki neutral as ft_partner
    chiaki "It's built like a game. Rules up front. A timer. A boss who won't stop talking."
    chiaki "Games are designed. Somebody decided where every door goes. Somebody wants us to play a certain way."
    h "So there's a way to win?"
    chiaki "Maybe. Or maybe it's the kind where you win by not playing how the designer wants."
    show chiaki happy as ft_partner
    chiaki "...That was a lot of words. I'm going to sleep for a minute. Wake me if a boss shows up."
    return


## Toko -----------------------------------------------------------------------------
label ft_toko_1:
    show toko angry as ft_partner
    toko "Wh-what? You followed me. You want my manuscript. Everybody wants my manuscript."
    h "I didn't know you had one."
    toko "I don't. Forget I said that. Forget my face."
    h "What do you write?"
    toko "Literature. Serious literature."
    h "What kind?"
    show toko blush as ft_partner
    toko "...Romance. There. Bestselling romance. Go on, laugh, I can see it building up."
    h "Why would I laugh?"
    show toko shocked as ft_partner
    toko "...Because people do. You're strange. I'm watching you."
    return

label ft_toko_2:
    "Toko was writing fast enough to tear the page. She slapped the notebook shut when she saw me."
    toko "Oh. It's you. The one who didn't laugh."
    toko "...Fine. One page. Read it and tell me it's rubbish. Don't you dare be nice."
    "Two people trapped in a lighthouse in a storm, and the lamp going out, and neither of them saying the thing. It was very good."
    h "Toko. This is really good."
    show toko angry as ft_partner
    toko "Liar! You're lying, you're smiling, liars always smile!"
    h "The bit where the lamp goes out. I got goosebumps."
    show toko blush as ft_partner
    toko "......"
    toko "If you t-tell anyone I let you read it, I'll put you in a book. As the corpse."
    return


## Ibuki ----------------------------------------------------------------------------
label ft_ibuki_1:
    show ibuki happy as ft_partner
    ibuki "[player_name]! Ibuki needs a test audience! Sit! Clap on two and four!"
    "She drummed a beat on the nearest surface and tore into a song about rice balls."
    ibuki "{font=DejaVuSans.ttf}♪{/font} Triangle-shaped and salty-sweet! Seaweed jacket, can't be beat! {font=DejaVuSans.ttf}♪{/font}"
    h "Do you write a lot of songs about food?"
    ibuki "Forty-one! Forty-two with the soy sauce one, but that's more of a power ballad. You have to sway."
    show ibuki neutral as ft_partner
    ibuki "Music makes the quiet go away. Ibuki hates the quiet in here. It's the wrong kind."
    return

label ft_ibuki_2:
    "For once, Ibuki wasn't making a sound. She was sitting on her hands, looking at nothing."
    h "Ibuki?"
    show ibuki shocked as ft_partner
    ibuki "Wha— [player_name]! Ibuki is fine! Super-duper fine! Fine to the max!"
    h "You were really quiet."
    show ibuki sad as ft_partner
    ibuki "...When nobody's watching, Ibuki turns the volume down. Loud's easier with an audience."
    ibuki "It's a hidden track. You only hear it if you let the album keep playing after the last song."
    h "I won't tell anyone the tracklist."
    show ibuki happy as ft_partner
    ibuki "Then you're Ibuki's roadie now! Official! You carry the amps! There are no amps! You carry the vibes!"
    return


## Sonia ----------------------------------------------------------------------------
label ft_sonia_1:
    show sonia happy as ft_partner
    sonia "[player_name]! You are just in time. I have discovered a foodstuff called \"instant noodles.\""
    h "You've never had instant noodles?"
    sonia "At the palace, noodles require a chef and four hours. These require a kettle and three minutes! It is sorcery!"
    "We made two cups. She ate hers like it was a state banquet, sitting up very straight."
    sonia "Exquisite. I shall serve them at my coronation."
    h "Please don't."
    sonia "Then you must come to Novoselic and stop me in person. I am told that is how commoners settle a bet."
    return

label ft_sonia_2:
    sonia "[player_name]. May I ask after your family?"
    h "They're normal. Mum, Dad, a cousin who thinks I'm secretly a superhero."
    show sonia sad as ft_partner
    sonia "They must be frantic."
    sonia "My people will be too. A princess who cannot reach her own country. There is a curse like that in an old Novoselic tale. It ends poorly."
    h "You've been looking after people here, though. You check on everyone. Even Toko."
    show sonia happy as ft_partner
    sonia "...Perhaps a ruler needs no kingdom. Only people to be responsible for."
    sonia "You would make an adequate royal advisor. That is a very high compliment. Do not let it go to your head."
    return


## Sayaka ---------------------------------------------------------------------------
label ft_sayaka_1:
    "Sayaka was running a dance routine, mouthing the counts, hitting every mark on an empty floor."
    show sayaka happy as ft_partner
    sayaka "Oh! You caught me. I do this every morning. Even here."
    h "You never take a day off?"
    sayaka "If I stop, I start thinking. Dancing's better than thinking."
    show sayaka smug as ft_partner
    sayaka "And you were about to ask if you could try. Yes. Get over here. Five, six, seven, eight."
    thought "I hadn't been about to ask. I learned eight counts anyway. I can now do exactly eight counts."
    return

label ft_sayaka_2:
    show sayaka sad as ft_partner
    sayaka "Can I tell you something?"
    sayaka "We had a concert next week. Our biggest. If I'm not there, they'll cancel it."
    sayaka "We worked for that stage since we were twelve. All five of us."
    h "They'll understand. You didn't choose this."
    sayaka "I know. But I'd do anything to get back to them. Anything."
    show sayaka happy as ft_partner
    sayaka "...That sounded dramatic, huh? Idol habit. We're trained to end every song on a big note."
    thought "She smiled. It stopped a little short of her eyes."
    return


## Kyoko ----------------------------------------------------------------------------
label ft_kyoko_1:
    "Kyoko was drawing a floor plan in a notebook, marking every camera with a small x."
    kyoko "Sit if you want. Don't talk while I'm counting."
    "Twenty-two x's later, she looked up."
    kyoko "When you woke up. What did you notice first?"
    h "The camera in the classroom. It turned to follow me."
    show kyoko smug as ft_partner
    kyoko "Good. Most people say the windows."
    h "Can I ask about the gloves?"
    kyoko "You can."
    thought "That was the whole answer."
    return

label ft_kyoko_2:
    kyoko "I've been thinking about you."
    h "...Oh."
    show kyoko blush as ft_partner
    kyoko "Your file. I meant your file."
    show kyoko neutral as ft_partner
    kyoko "Every other one is complete. Birthday, records, family. Yours is complete too, except for one line."
    kyoko "That line was redacted by hand. People only spend that kind of effort on something that matters."
    h "So what am I?"
    show kyoko smug as ft_partner
    kyoko "That's the most interesting question in the building. I intend to answer it."
    kyoko "Try not to turn out to be the culprit in the meantime. I'd find that disappointing."
    return


## Leon -----------------------------------------------------------------------------
label ft_leon_1:
    show leon happy as ft_partner
    leon "Yo, [player_name]! Think fast!"
    "Something came at my face. I caught it out of pure panic. A crumpled paper ball."
    leon "Not bad! See, that's what's lame about baseball. Everyone acts like it's life and death."
    h "You're the best pitcher in the country."
    leon "And I never practise! So it doesn't count. Real talent's the stuff you pick for yourself."
    show leon smug as ft_partner
    leon "Leon Kuwata, guitar and vocals. Sounds way cooler, right? Right?"
    return

label ft_leon_2:
    show leon happy as ft_partner
    leon "Okay. Okay okay okay. I wrote lyrics. You're hearing 'em first. Don't laugh."
    leon "{font=DejaVuSans.ttf}♪{/font} Her hair was like a sunset, cut by scissors made of stars {font=DejaVuSans.ttf}♪{/font}"
    leon "{font=DejaVuSans.ttf}♪{/font} She gave me a fade and took my heart, now I'm stealin' cop cars {font=DejaVuSans.ttf}♪{/font}"
    h "...Why are you stealing cop cars?"
    leon "It rhymes, dude! You're not supposed to think about it!"
    show leon blush as ft_partner
    leon "It's about this girl at the hair salon by the station. She said I'd look good fronting a band. So. I'm fronting a band."
    thought "He's walking away from the national team because a hairdresser said one nice thing to him."
    return


## Mondo ----------------------------------------------------------------------------
label ft_mondo_1:
    show mondo angry as ft_partner
    mondo "Whaddaya want?"
    h "Nothing. Figured I'd hang out."
    mondo "...Huh. You keep walkin' right up to me. Everybody else goes the long way round."
    h "Should I be going the long way round?"
    show mondo happy as ft_partner
    mondo "Ha! Nah. Not unless you got it comin'."
    mondo "I ain't good with words. But when I give my word, I keep it. That's how my guys run."
    mondo "So here it is: anybody lays a finger on you, they deal with me. That's a promise between men. Or whatever. You know what I mean."
    return

label ft_mondo_2:
    mondo "You ever lead anything?"
    h "I was class treasurer once. I lost the receipts."
    show mondo happy as ft_partner
    mondo "Pfft. Yeah. Figures."
    show mondo sad as ft_partner
    mondo "I got a hundred guys back home. Without me there, they're gonna start swingin' at each other."
    mondo "I swore I'd keep 'em together. Now I'm stuck in a box with a TV yellin' at me."
    h "Then we get you out, and you go yell at them yourself."
    show mondo happy as ft_partner
    mondo "...Heh. Yeah. Kick the door in and everything."
    return


## Makoto ---------------------------------------------------------------------------
label ft_makoto_1:
    show makoto happy as ft_partner
    makoto "Hey! The other normal one!"
    h "How did you actually win the lottery?"
    makoto "Found the entry form on the pavement. Stepped on it, picked it up, figured why not."
    h "That's ridiculous."
    makoto "I know! \"Lucky Student.\" Except most of my luck's been bad. I mean. Look around."
    makoto "Then again, I got to meet everyone. So maybe it comes out even."
    return

label ft_makoto_2:
    makoto "Can I tell you a theory? It's probably dumb."
    h "Go on."
    show makoto neutral as ft_partner
    makoto "Everyone else here is the best at something. So they've got stuff to lose. Records. Fans. People expecting things."
    makoto "We don't. Nobody expects anything from us. So we can just... talk to anyone. Trust anyone."
    h "You make it sound like an advantage."
    show makoto happy as ft_partner
    makoto "Maybe it is! Or I'm just really good at looking on the bright side. My sister says it's annoying."
    return


## Hajime ---------------------------------------------------------------------------
label ft_hajime_1:
    hajime "Hey. Here to compare blank spaces?"
    h "Is that a club now?"
    show hajime happy as ft_partner
    hajime "Two members. Agenda: complaining. Minutes: also complaining."
    hajime "I've tried everything. Sports? Writing? Code? Nothing rings a bell. It's like reaching for a word that won't come."
    show hajime sad as ft_partner
    hajime "Everyone else walks around like they know exactly who they are. I don't even know what to put on a name tag."
    h "You can put \"Hajime.\" That's been working for me."
    hajime "...Okay, that's annoyingly reasonable."
    return

label ft_hajime_2:
    show hajime neutral as ft_partner
    hajime "Can I be honest about something stupid?"
    hajime "Part of me is glad to be here. This school was all I ever wanted. To be one of them."
    h "With the murder headmaster and everything?"
    hajime "Yeah. I heard it too. I know how it sounds."
    show hajime sad as ft_partner
    hajime "I'd give almost anything to know I actually belong. That I'm not some filing error."
    h "If you're a filing error, then so am I. Which means there's at least two of us."
    show hajime happy as ft_partner
    hajime "...That's not how that works. But fine. I'll take it."
    return


## Fuyuhiko -------------------------------------------------------------------------
label ft_fuyuhiko_1:
    show fuyuhiko angry as ft_partner
    fuyuhiko "What're you smilin' at?"
    h "Nothing. You just look younger when you're not scowling."
    show fuyuhiko shocked as ft_partner
    fuyuhiko "Did— did you just call me baby-faced?"
    h "I said younger."
    show fuyuhiko angry as ft_partner
    fuyuhiko "Same damn thing! You know how many guys I've put through a wall over that word?!"
    h "Do you want me to scowl too? So you're not doing it alone?"
    show fuyuhiko smug as ft_partner
    fuyuhiko "...Tch. You're a weirdo. Fine. Sit. Don't say anything stupid."
    return

label ft_fuyuhiko_2:
    fuyuhiko "You ever have people countin' on you? Really countin'?"
    h "Not really. You?"
    show fuyuhiko sad as ft_partner
    fuyuhiko "The family. A whole clan that needs me hard enough to run it someday. And my little sister, who's tougher than me and knows it."
    fuyuhiko "If I look scared for one second, somebody sees. Then the whole family looks weak."
    h "Nobody from your family can see you in here."
    fuyuhiko "...Yeah. Guess not."
    show fuyuhiko neutral as ft_partner
    fuyuhiko "This conversation didn't happen. But... if I gotta be stuck with somebody, you're not the worst pick."
    return


## Shuichi --------------------------------------------------------------------------
label ft_shuichi_1:
    show shuichi sad as ft_partner
    shuichi "Oh. [player_name]. Hi."
    h "What are you looking at?"
    shuichi "The vent covers. Too small to climb through. But the screws are new. Someone's been working on them."
    h "That's a sharp thing to spot."
    shuichi "It's not. My uncle would have seen it from the door."
    "He pulled his cap down until I could barely see his eyes."
    h "You don't have to hide under that."
    shuichi "...It's easier to think when nobody can see my face."
    return

label ft_shuichi_2:
    shuichi "[player_name]. Can I ask you something? You don't have to answer."
    h "Go ahead."
    show shuichi neutral as ft_partner
    shuichi "Your talent. There's really nothing? Not even a feeling?"
    h "Nothing. I wish there was."
    shuichi "In my experience, people only hide what matters. And someone hid that line in your file very carefully."
    shuichi "I'm not saying I suspect you. I'm saying... I think whatever's true about you is true about this place."
    show shuichi blush as ft_partner
    shuichi "S-sorry. That came out more dramatic than I meant."
    return


## Mika -----------------------------------------------------------------------------
label ft_mika_1:
    "Mika was lunging up and down with a mop handle, her feet landing on the same boards every time."
    m "Don't stand there. That's my line."
    h "Sorry. Can I watch?"
    show mika happy as ft_partner
    m "You can try. Feet like this. Weight on the back leg. The {i}back{/i} leg, [player_name]."
    "Twenty minutes later my thighs were on fire, and I had learned exactly one lunge."
    m "Passable. For someone with no training. Again tomorrow, same time."
    return

label ft_mika_2:
    m "Three-time national champion. Know what that means?"
    h "That you're really good?"
    show mika sad as ft_partner
    m "That I lost once. Before the first title. Quarterfinal, to a girl I'd never heard of."
    m "I still dream about it. The light on her mask going green, and the whole hall going quiet."
    h "One loss. In your whole career."
    show mika angry as ft_partner
    m "One is plenty. I'm not losing to this place. Not to the monitor, not to anyone in it."
    show mika neutral as ft_partner
    m "...Back foot, [player_name]. You're leaning in again."
    return


## Daichi ---------------------------------------------------------------------------
label ft_daichi_1:
    show daichi happy as ft_partner
    d "[player_name]! Sit sit sit sit!"
    "He slid a plate over: a glossy omelette over rice, with a ketchup heart on top."
    d "Omurice! Two eggs, yesterday's rice, and a bit of soul. Eat while it's hot!"
    h "Daichi. This is incredible."
    d "Right?! I used to do two hundred of these a night at the stall. Queue went round the block."
    d "Food calms people down. Hard to stab somebody right after a good meal, y'know?"
    thought "I decided that was a joke."
    return

label ft_daichi_2:
    d "Hey. Can I tell you something kinda weird?"
    h "Sure."
    show daichi neutral as ft_partner
    d "At the stall, I counted my knives every night before I closed up. My mum drilled it into me."
    d "I've been doing it here. In the kitchen. Every night."
    h "And?"
    show daichi shocked as ft_partner
    d "...They're all there. All good. I just—"
    d "You can't be too careful. Not in here."
    show daichi happy as ft_partner
    d "Anyway! There's leftovers in the fridge with your name on. In marker. Don't let Leon eat 'em."
    return


## Noa ------------------------------------------------------------------------------
label ft_noa_1:
    "Noa had the back panel off a wall monitor and both hands inside it."
    n "Don't touch. It's live."
    h "Isn't that against the rules? Damaging monitors?"
    n "Not damaging. Visiting."
    h "Find anything?"
    n "Eleven ways in. Eleven walls. Whoever set this up is good."
    show noa smug as ft_partner
    n "Better than me. For now."
    return

label ft_noa_2:
    n "[player_name]. Here. Look."
    "She turned a cracked tablet toward me. Text scrolled too fast to read."
    show noa neutral as ft_partner
    n "Network's not jammed. I was wrong. It's not jammed."
    n "It's a closed loop. Every camera, every monitor, every lock. Talking to each other. And to one more thing."
    h "What thing?"
    show noa shocked as ft_partner
    n "Something in the building. Big. Not on the floor plan."
    show noa neutral as ft_partner
    n "Don't tell the others yet. I trust you more than them. Not a lot more. Some."
    return
