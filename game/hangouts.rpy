## hangouts.rpy #################################################################
##
## Free Time hangouts: ft_<tag>_<level>. Called by freetime.rpy with the
## partner already on screen under the tag `ft_partner`; change their face with
##     show <tag> <expression> as ft_partner
## Scenes are written so they work in any of the character's favourite rooms.


## Maki -----------------------------------------------------------------------------
label ft_maki_1:
    "Maki was sitting with her back to the wall, where she could see the whole room."
    h "Mind if I sit?"
    maki "It's a free country. Apparently not, here."
    "We sat in silence for a while. It was weirdly comfortable."
    h "So... child caregiver. How does that happen?"
    maki "I grew up in a children's home. The little ones needed someone. I was there."
    show maki sad as ft_partner
    maki "They'll be wondering where I went. Someone has to make sure they eat their vegetables."
    h "You miss them."
    show maki angry as ft_partner
    maki "I didn't say that."
    thought "She didn't deny it either."
    return

label ft_maki_2:
    "Maki was watching the door again. And the camera. And the other door."
    h "You do that a lot. Checking the exits."
    maki "Habit."
    h "From looking after kids?"
    maki "...Sure. From looking after kids."
    show maki neutral as ft_partner
    maki "[player_name]. If anyone here tries something, don't be a hero. Run. Get the others."
    h "And what would you do?"
    maki "Whatever I have to."
    thought "She said it the way other people say \"I'll grab the snacks.\""
    return


## Kaede ----------------------------------------------------------------------------
label ft_kaede_1:
    "Kaede was humming something soft and slow, her fingers tapping on her knee like it was a keyboard."
    show kaede happy as ft_partner
    kaede "Oh! [player_name]! Sorry, was I loud?"
    h "No, it was nice. What was it?"
    kaede "Clair de Lune. I hum it when I'm nervous. Which is... always, right now."
    h "You seem so calm in front of everyone."
    show kaede sad as ft_partner
    kaede "That's the trick. If I look calm, maybe everyone else will be too. And then maybe I'll believe it."
    show kaede happy as ft_partner
    kaede "Thanks for sitting with me. It's easier when it's two people pretending."
    return

label ft_kaede_2:
    show kaede happy as ft_partner
    kaede "[player_name]! Can I ask you something weird?"
    h "Weirder than \"why is our headmaster a TV\"?"
    kaede "Ha. Okay, maybe not that weird."
    show kaede neutral as ft_partner
    kaede "Do you think we can all get out? All of us. Nobody left behind."
    h "...Yeah. I do. I have to."
    show kaede happy as ft_partner
    kaede "Okay. Good. I needed to hear somebody else say it."
    kaede "Then it's a promise. You and me, we keep everyone together. Deal?"
    h "Deal."
    return


## Miu ------------------------------------------------------------------------------
label ft_miu_1:
    show miu smug as ft_partner
    miu "Oh, look who it is. Come to bask in the presence of genius?"
    h "What are you building?"
    "She had a camera's worth of tiny screws spread out in front of her. I decided not to ask where the camera was."
    miu "A signal booster. If there's a phone tower within ten kilometres, I'll find it."
    h "That's actually amazing."
    show miu blush as ft_partner
    miu "W-well, obviously! I built my first invention at six! A toaster that yelled when the toast was done!"
    h "Why did it yell?"
    show miu smug as ft_partner
    miu "Because toast deserves an announcement, dumbass!"
    return

label ft_miu_2:
    show miu sad as ft_partner
    "Miu was staring at the finished booster. The screen showed nothing but static."
    miu "It works. I know it works. There's just... nothing out there to find."
    h "That's not your fault."
    miu "Everyone here has some big, important talent. Mine's building stuff. And I can't build us a way out."
    miu "So what good am I?"
    h "You're the only one here who even tried, Miu."
    show miu blush as ft_partner
    miu "...Shut up. Don't be nice to me. I'll get weird about it."
    show miu smug as ft_partner
    miu "Next version's gonna punch through steel. Just watch."
    return


## Chiaki ---------------------------------------------------------------------------
label ft_chiaki_1:
    "Chiaki was curled up with her handheld, thumbs moving faster than her eyelids."
    chiaki "...Oh. Player two. Want to play?"
    "She handed me the second controller. It was a co-op puzzle game. I was terrible at it."
    show chiaki happy as ft_partner
    chiaki "You're bad. That's okay. You keep trying, though. That's the important part."
    h "Do you always carry a two-player game?"
    chiaki "Mm. Just in case. You never know when you'll meet someone to play with."
    thought "We played until the battery hit ten percent. I didn't think about the plates on the windows once."
    return

label ft_chiaki_2:
    chiaki "[player_name]. I've been thinking. About this place."
    h "Yeah?"
    show chiaki neutral as ft_partner
    chiaki "It feels like a game. Rules. A timer. A boss who talks too much."
    chiaki "And games are designed. Somebody chose where every door goes."
    h "So... there's a way to win?"
    chiaki "Maybe. Or maybe it's the kind of game where the only winning move is to stop playing the way it wants."
    show chiaki happy as ft_partner
    chiaki "...Sorry. That was a lot of words. I need a nap now."
    return


## Toko -----------------------------------------------------------------------------
label ft_toko_1:
    show toko angry as ft_partner
    toko "W-what? Are you following me? I knew it. You're going to steal my manuscript."
    h "I didn't know you had a manuscript."
    toko "...I don't. Forget I said that."
    h "What do you write, anyway?"
    toko "Literature. Serious literature."
    h "What kind of serious literature?"
    show toko blush as ft_partner
    toko "...Romance. Okay? Bestselling romance. Laugh. Go ahead."
    h "Why would I laugh? That's cool."
    show toko shocked as ft_partner
    toko "...You're weird. I'll be watching you."
    return

label ft_toko_2:
    "Toko was scribbling furiously in a notebook. She snapped it shut when she saw me."
    toko "Oh. It's you. The weirdo who didn't laugh."
    toko "...Fine. Here. One page. Read it and tell me it's bad. Everyone always says it's good to be nice."
    "It was a scene about two people trapped in a lighthouse during a storm. It was... really good."
    h "Toko. This is really good."
    show toko angry as ft_partner
    toko "Liar!"
    h "I mean it. The part about the lamp going out? I actually got chills."
    show toko blush as ft_partner
    toko "......"
    toko "D-don't tell anyone I showed you. I'll deny everything."
    return


## Ibuki ----------------------------------------------------------------------------
label ft_ibuki_1:
    show ibuki happy as ft_partner
    ibuki "[player_name]! Perfect timing! Ibuki needs a test audience!"
    "She drummed a beat on the nearest surface and launched into a song about rice balls."
    ibuki "{font=DejaVuSans.ttf}♪{/font} Triangle-shaped and salty-sweet! The only thing I wanna eat! {font=DejaVuSans.ttf}♪{/font}"
    h "Do you write a lot of songs about food?"
    ibuki "Forty-one! Forty-two if you count the one about soy sauce, but that one's more of a ballad."
    show ibuki neutral as ft_partner
    ibuki "Music makes it less quiet in here. Ibuki doesn't like quiet."
    return

label ft_ibuki_2:
    "For once, Ibuki wasn't making any noise. She was just sitting, staring at her hands."
    h "Ibuki? You okay?"
    show ibuki shocked as ft_partner
    ibuki "Wha— oh! [player_name]! Ibuki is totally fine! Super-duper fine!"
    h "You were really quiet."
    show ibuki sad as ft_partner
    ibuki "...Yeah. Sometimes when nobody's listening, Ibuki turns the volume down. Loud is easier when people are watching."
    ibuki "Don't tell, okay? It's a secret track. Hidden at the end of the album."
    h "Your secret's safe."
    show ibuki happy as ft_partner
    ibuki "Then you're officially Ibuki's roadie! No take-backs!"
    return


## Sonia ----------------------------------------------------------------------------
label ft_sonia_1:
    show sonia happy as ft_partner
    sonia "[player_name]! Please, help me. I have discovered something called \"instant noodles.\""
    h "...You've never had instant noodles?"
    sonia "In the palace, noodles take a chef four hours. These take three minutes! It is a miracle of commoner engineering!"
    "We made two cups. She ate hers with the seriousness of a royal banquet."
    sonia "Exquisite. I shall have them served at my coronation."
    h "Please don't."
    sonia "Then you must come and stop me personally. Royal decree."
    return

label ft_sonia_2:
    sonia "[player_name]. May I ask about your family?"
    h "My family? They're pretty normal. Mom, dad, a cousin who thinks I'm a superhero."
    show sonia sad as ft_partner
    sonia "They must be so worried."
    sonia "My people will be worried too. And I cannot do anything for them from here. It is... a strange feeling. Helplessness."
    h "You've been helping here, though. You talk to everyone. Even Toko."
    show sonia happy as ft_partner
    sonia "...Yes. Perhaps a princess does not need a kingdom. Only people who need her."
    sonia "Thank you, [player_name]. You are a very good commoner."
    return


## Sayaka ---------------------------------------------------------------------------
label ft_sayaka_1:
    "Sayaka was running through a dance routine, counting the beats under her breath."
    show sayaka happy as ft_partner
    sayaka "Oh! Caught me. I practise every day. Even here. Especially here."
    h "You don't take a day off?"
    sayaka "If I stop, I'll start thinking. Dancing's better than thinking."
    show sayaka smug as ft_partner
    sayaka "Also, you were about to ask if you could try. The answer is yes. Come on."
    thought "I was not about to ask that. She taught me eight counts anyway. I can now do eight counts."
    return

label ft_sayaka_2:
    show sayaka sad as ft_partner
    sayaka "Hey, [player_name]. Can I tell you something?"
    sayaka "My group. We had a concert scheduled for next week. If I'm not there, they'll cancel it."
    sayaka "They worked so hard. We all did. Years and years."
    h "They'll understand. You didn't choose to be here."
    sayaka "I know. But I'd do anything to get back to them. Anything at all."
    show sayaka happy as ft_partner
    sayaka "...That sounded dramatic, huh? Forget it. Idol brain. We're trained to make everything a big finale."
    thought "She smiled. It didn't quite reach her eyes."
    return


## Kyoko ----------------------------------------------------------------------------
label ft_kyoko_1:
    "Kyoko was sketching a floor plan in a notebook, marking every camera with a small x."
    kyoko "You can sit, [player_name]. Just don't talk while I'm counting."
    "Twenty-two x's later, she looked up."
    kyoko "What did you notice when you woke up?"
    h "The camera in the classroom. It followed me. Like it was waiting for me specifically."
    show kyoko smug as ft_partner
    kyoko "Good. Most people only notice the plates on the windows."
    h "Can I ask about the gloves?"
    kyoko "You can ask."
    thought "That was all the answer I got."
    return

label ft_kyoko_2:
    kyoko "I've been thinking about you."
    h "...Oh?"
    show kyoko neutral as ft_partner
    kyoko "Not like that. Your talent. Every other file was complete. Birth dates, records, family. Yours is clean, except for one line."
    kyoko "Someone redacted it by hand. That takes effort. People only spend effort hiding something that matters."
    h "So what am I?"
    show kyoko smug as ft_partner
    kyoko "That's the most interesting question in this building. I intend to answer it."
    kyoko "Try not to be a murderer in the meantime. It would be very disappointing."
    return


## Leon -----------------------------------------------------------------------------
label ft_leon_1:
    show leon happy as ft_partner
    leon "Yo, [player_name]! Catch!"
    "Something flew at my face. I caught it by pure panic. A crumpled paper ball."
    leon "Not bad! See, that's what I hate about baseball. Everybody makes it look so serious."
    h "You're the best pitcher in the country, though."
    leon "Yeah, and I never even practise! Which means it doesn't count. Real talent is stuff you choose."
    show leon smug as ft_partner
    leon "Like music. Rock star Leon. Sounds way better, right?"
    return

label ft_leon_2:
    show leon happy as ft_partner
    leon "Okay. Okay okay okay. I wrote lyrics. You're hearing them first."
    leon "{font=DejaVuSans.ttf}♪{/font} Her hair was like a sunset, cut by scissors made of stars {font=DejaVuSans.ttf}♪{/font}"
    leon "{font=DejaVuSans.ttf}♪{/font} She gave me a fade and took my heart, now I'm drivin' cop cars {font=DejaVuSans.ttf}♪{/font}"
    h "...Why are you driving cop cars?"
    leon "It rhymes, man! Don't think about it!"
    show leon blush as ft_partner
    leon "It's about this hairdresser I met once. She said I'd look good with a band. So, y'know. Now I'm gonna have a band."
    thought "He's going to quit baseball for a woman who cut his hair once. That's either very romantic or very stupid."
    return


## Mondo ----------------------------------------------------------------------------
label ft_mondo_1:
    show mondo angry as ft_partner
    mondo "Whaddaya want?"
    h "Just figured I'd hang out. If that's okay."
    mondo "...Huh. You're the only one who walks right up to me. Everybody else acts like I'm gonna bite."
    h "Are you?"
    show mondo happy as ft_partner
    mondo "Ha! Nah. Not unless you deserve it."
    mondo "Listen. I don't do fancy words. But if I say I'll do somethin', I do it. That's how my crew works."
    mondo "So I'm sayin' it now: nobody touches you on my watch. Got it?"
    return

label ft_mondo_2:
    mondo "Hey. You ever lead anything?"
    h "Not really. I was class treasurer once. I lost the receipts."
    show mondo happy as ft_partner
    mondo "Pfft. Yeah, that tracks."
    show mondo sad as ft_partner
    mondo "My crew's got like a hundred guys. And without me there, they're gonna start fightin' each other. Fallin' apart."
    mondo "I promised I'd hold 'em together. And now I'm stuck in here."
    h "Then we'll get you out. And you can go yell at them."
    show mondo happy as ft_partner
    mondo "...Yeah. Yeah, I'd like that. You're alright, [player_name]."
    return


## Makoto ---------------------------------------------------------------------------
label ft_makoto_1:
    show makoto happy as ft_partner
    makoto "Hey, fellow normal person!"
    h "Hey. How'd you actually win the lottery?"
    makoto "Honestly? I found the ticket on the street. Stepped on it, picked it up, dropped it in the mail."
    h "That's ridiculous."
    makoto "Right? Lucky Student. I think the luck's mostly bad, though. I mean, look where we ended up."
    makoto "But I also met all these people. So maybe it evens out."
    return

label ft_makoto_2:
    makoto "Can I tell you a theory?"
    h "Sure."
    show makoto neutral as ft_partner
    makoto "Everyone here is the best at something. And the best people... they've got a lot to lose. Records. Fans. Families that expect stuff."
    makoto "But we're just normal. We don't have a reputation to protect. So we can talk to anybody. Trust anybody."
    h "That sounds like a superpower when you put it like that."
    show makoto happy as ft_partner
    makoto "Right? Ordinary people: secret weapon. Let's use it."
    return


## Hajime ---------------------------------------------------------------------------
label ft_hajime_1:
    hajime "Hey. Talentless solidarity meeting?"
    h "I didn't know we had meetings."
    show hajime happy as ft_partner
    hajime "We do now. Agenda item one: complaining."
    hajime "Seriously, though. I've tried everything. Did I play a sport? Write? Code? Nothing rings a bell."
    show hajime sad as ft_partner
    hajime "Everyone here walks around so sure of who they are. And I'm just... blank."
    h "For what it's worth, you seem like a solid person. Even without a label."
    hajime "...Thanks. That actually helps more than it should."
    return

label ft_hajime_2:
    show hajime neutral as ft_partner
    hajime "Can I be honest with you?"
    hajime "Being here... part of me is glad. This school is all I ever wanted. To be one of them."
    h "Even with the killing-game headmaster?"
    hajime "I know. I know how it sounds."
    show hajime sad as ft_partner
    hajime "I'd give almost anything to know for sure I belong here. That I'm not a mistake."
    h "Hey. If you're a mistake, so am I. And I don't feel like one when I talk to you."
    show hajime happy as ft_partner
    hajime "...Yeah. Same here. Thanks, [player_name]."
    return


## Fuyuhiko -------------------------------------------------------------------------
label ft_fuyuhiko_1:
    show fuyuhiko angry as ft_partner
    fuyuhiko "What're you smiling at?"
    h "Nothing. You just look a lot younger when you're not scowling."
    show fuyuhiko shocked as ft_partner
    fuyuhiko "Did— did you just call me baby-faced?"
    h "I said younger!"
    show fuyuhiko angry as ft_partner
    fuyuhiko "Same thing! You know how many guys I've had to put in their place over that word?!"
    h "...Do you want me to scowl with you? For solidarity?"
    show fuyuhiko smug as ft_partner
    fuyuhiko "...Tch. You're a weird one. Fine. Sit. Don't say anything stupid."
    return

label ft_fuyuhiko_2:
    fuyuhiko "You ever have people depend on you? Like, really depend?"
    h "Not really. Do you?"
    show fuyuhiko sad as ft_partner
    fuyuhiko "Family. The clan. People who need me to be tough enough to take over one day."
    fuyuhiko "If I look scared, even for a second, someone sees it. And then they think the whole family's weak."
    h "Nobody from your family can see you right now."
    fuyuhiko "...Yeah. I guess they can't."
    show fuyuhiko neutral as ft_partner
    fuyuhiko "Don't let this get around. But... I'm glad it's you I'm stuck in here with. Some of you, anyway."
    return


## Shuichi --------------------------------------------------------------------------
label ft_shuichi_1:
    show shuichi sad as ft_partner
    shuichi "Oh. [player_name]. Hi."
    h "What are you looking at?"
    shuichi "The air vents. They're too small to crawl through, but the screws are new. Someone serviced them recently."
    h "That's a really sharp thing to notice."
    shuichi "It's nothing. My uncle would've noticed it in half the time."
    "He tugged his cap down until I could barely see his eyes."
    h "You know, you don't have to hide under that thing."
    shuichi "...It's easier to think when nobody's looking at me."
    return

label ft_shuichi_2:
    shuichi "[player_name]. Can I ask you something? You don't have to answer."
    h "Go for it."
    show shuichi neutral as ft_partner
    shuichi "Your talent. Is there really nothing? No memory at all?"
    h "Nothing. I wish there was."
    shuichi "In my experience, people only hide things that matter. And someone hid that line in your file very carefully."
    shuichi "I'm not saying I suspect you. I'm saying... I think the truth about you might be the truth about this place."
    show shuichi happy as ft_partner
    shuichi "Sorry. That was intense. Thanks for letting me say it out loud."
    return


## Mika -----------------------------------------------------------------------------
label ft_mika_1:
    "Mika was lunging back and forth with a mop handle, footwork precise as a metronome."
    m "Don't stand there. You're in my lane."
    h "Sorry. Can I watch?"
    show mika happy as ft_partner
    m "You can try it. Feet like this. Weight on the back leg. No— the {i}back{/i} leg, [player_name]."
    "Twenty minutes later my thighs were on fire, and I'd learned exactly one lunge."
    m "Not bad for an amateur. Again tomorrow."
    return

label ft_mika_2:
    m "Three-time national champion. You know what that means?"
    h "That you're really good?"
    show mika sad as ft_partner
    m "That I lost once. Before the first title. A girl I'd never heard of, in the quarterfinals."
    m "I still dream about it. The scoreboard. The silence."
    h "One loss, in your whole life?"
    show mika angry as ft_partner
    m "One is enough. I'm not losing to this place, [player_name]. Not to the monitor, not to anyone."
    show mika neutral as ft_partner
    m "...Thanks for listening. Don't make it a thing."
    return


## Daichi ---------------------------------------------------------------------------
label ft_daichi_1:
    show daichi happy as ft_partner
    d "[player_name]! Just in time! Sit, sit!"
    "He slid a plate across the table: a perfect, glossy omelette over rice, with a ketchup heart on top."
    d "Omurice! Made it out of basically nothing. Two eggs, yesterday's rice, and love."
    h "Daichi, this is incredible."
    d "Right?! At the stall, I'd do two hundred of these a night. People'd line up around the block."
    d "Food makes people chill out. Hard to stab somebody when you've just had a good meal, y'know?"
    thought "I couldn't tell if that was a joke. I decided it was."
    return

label ft_daichi_2:
    d "Hey, can I tell you something kinda weird?"
    h "Sure."
    show daichi neutral as ft_partner
    d "At the stall, I counted my knives every night before closing. Old habit. My mom drilled it into me."
    d "So I've been doing it here, too. In the kitchen. Every night."
    h "And?"
    show daichi shocked as ft_partner
    d "...They're all there. All good. Just—"
    d "Just making sure, y'know? You can't be too careful in a place like this."
    show daichi happy as ft_partner
    d "Anyway! Leftovers in the fridge. I wrote your name on 'em."
    return


## Noa ------------------------------------------------------------------------------
label ft_noa_1:
    "Noa had the back panel off a wall monitor and her fingers buried in the wiring."
    n "Don't touch. Live current."
    h "Isn't that... against the rules? Damaging monitors?"
    n "Not damaging. Visiting."
    h "Find anything?"
    n "Eleven ways in. Eleven walls. Whoever built this is good."
    show noa smug as ft_partner
    n "...Better than me. For now."
    return

label ft_noa_2:
    n "[player_name]. Come here. Look."
    "She turned a cracked tablet toward me. Lines of text scrolled too fast to read."
    show noa neutral as ft_partner
    n "The network isn't jammed. I thought it was jammed. It isn't."
    n "It's a closed loop. Every camera, every monitor, every door. Talking only to each other. And to one more thing."
    h "One more thing?"
    show noa shocked as ft_partner
    n "Something in the building. Big. Off the floor plan."
    show noa neutral as ft_partner
    n "...Don't tell the others yet. I trust you more than them. Not much more. But more."
    return
