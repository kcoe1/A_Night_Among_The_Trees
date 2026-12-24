# Riding the Midnight Bus

scene midnight_bus
    music midnight_bus loop
    > The bus starts rolling down the road.
    wait 3
    if not marked girlGone
        > After you board you notice there is only you, the driver, and one other passenger about 3 rows ahead of the back.
        > The driver looks normal enough.
        > They're wearing a dark purple button down with a black tie and black pants.
        > They look to be about 50 and have a clean shaven face.
        > The passenger is staring out the window and looks to be a teenage girl.
        > She is wearing a large pale red hoodie.
        > The bus itself is lit by purple lighting and the seats look awfully cozy.
        > Windows line the sides, allowing you to see the dark woods outside as the bus rushes past.
    else
        > After you board you notice there is only you and the driver.
        > The driver looks normal enough.
        > They're wearing a dark purple button down with a black tie and black pants.
        > The bus itself is lit by purple lighting and the seats look awfully cozy.
        > Windows line the sides, allowing you to see the dark woods outside as the bus rushes past.
    wait 16
    > The driver turns to you.
    > "Bus pass please."
    wait 3
    > You stare at him in confusion. You don't know about any 'bus pass'.
    wait 3
    > What do you do?
    choose I would like to...
        * Show him something you have.
            > You check to see what you have.
            list items
            wait 5
            > What would you like to show them?
            > The trees demand that you answer with an item, such as 'employee keycard'.
            offer I would like to show them my...
                when notebook
                    > The driver slowly nods.
                    wait 3
                    > "Welcome. Ride as long as you'd like."
                    wait 3
                    goto on_the_bus
                when anything
                    goto no_bus_pass
                otherwise
                    > You don't have that item in your inventory.
                    wait 3
                    goto stare_at_driver
        * Inform him that you don't have a bus pass.
            > You let them know you don't have a bus pass.
            wait 3
            goto no_bus_pass
        otherwise
            goto stare_at_driver

scene stare_at_driver
    > You stare at them, not moving.
    wait 3
    goto no_bus_pass

scene no_bus_pass
    music bus_brakes once
    > The driver slams on the brakes.
    wait 3
    > "You mean to tell me that you did not bring your pass?"
    wait 3
    > You look around, unsure of what to say.
    wait 3
    > Suddenly you can't see anything.
    > You back up in confusion, but you don't bump into the side of the bus.
    wait 5
    > You try to run but you still make no contact with anything.
    > You scream, but your cries accomplish nothing.
    > You try to feel for the floor, but you feel nothing, as if nothing was there.
    wait 6
    > You are never seen again.
    wait 3
    goto void_ending

scene on_the_bus
    if not marked girlGone
        > What would you like to do?
        choose I would like to...
            * Chat with the bus driver.
                goto driver
            * Strike up a conversation with the other passenger.
                if not marked hug
                    goto passenger
                else
                    > She probably doesn't want to talk to you.
                    wait 3
                    goto on_the_bus
            * Go sit down.
                > You go sit down in an empty seat.
                wait 3
                goto seat
            otherwise
                > You mull over your options.
                goto on_the_bus
    else
        > What would you like to do?
        choose I would like to...
            * Chat with the bus driver.
                goto driver
            * Go sit down.
                > You go sit down in an empty seat.
                wait 3
                goto seat
            otherwise
                > You mull over your options.
                goto on_the_bus

scene driver
    > You walk over to the bus driver.
    wait 3
    > He doesn't look at you.
    > He just keeps driving.
    wait 5
    count annoyed = 0
    goto driver_choice

scene driver_choice
    count annoyed + 1
    > What would you like to do?
    choose I would like to...
        * Say hello.
            > You say hello to the driver.
            wait 3
            > They don't respond.
            wait 3
            goto driver_choice
        * Ask him what this bus is.
            > You ask the driver what this bus is.
            wait 3
            > They don't respond.
            wait 3
            goto driver_choice
        * Tell him you'd like to get off.
            > You tell the driver you'd like to get off.
            wait 3
            > The driver slowly nods.
            wait 3
            > The bus rolls to a stop, and you get off the bus.
            > You are back at the bus stop you got on at.
            wait 3
            > The Midnight Bus drives down the road, leaving you alone.
            wait 3
            music forest loop
            goto bus_stop
        * Decide to do something else.
            > You decide to do something else.
            wait 3
            goto on_the_bus
        * [annoyed > 2 and not has bus compass] Say something specific.
            > Type a sentence of what you'd like to say.
            > The trees demand you do not include any punctuation.
            ask I would like to say...
            > The bus driver slowly nods.
            wait 3
            > They pull out a small, round compass and hand it to you.
            wait 3
            > "This will always point you to the nearest bus stop."
            > "And if you are in need of it, the Midnight Bus will come."
            wait 6
            music compass_found once
            > You have gotten the midnight compass!
            > Now you will be able to always find your way back to the bus stop.
            > No matter how lost you are.
            give bus compass
            count compass_starts + 1
            wait 9
            music midnight_bus loop
            goto driver_choice
        otherwise
            > This sure is one reserved bus driver...
            goto driver_choice

scene passenger
    > You walk over to the other passenger.
    wait 3
    > She doesn't look at you.
    > She just stares out the window.
    wait 5
    > What do you do?
    choose I would like to...
        * Say hello.
            > You say hello to her.
            wait 3
            > She looks at you.
            > It looks like she's been crying.
            wait 3
            > "Hi."
            wait 3
            > What do you say?
            choose I say...
                * "Buses, am I right?"
                    goto buses_am_i_right
                * "Why were you crying?"
                    > You ask her why she's been crying.
                    wait 3
                    goto crying
                * "What is this bus?"
                    > You ask her what this bus is.
                    wait 3
                    goto girl_bus
                * Decide to do something else.
                    > You decide you don't really know what to say.
                    wait 3
                    goto on_the_bus
                otherwise
                    > You decide you don't really know what to say.
                    wait 3
                    goto on_the_bus
        * Sit next to her and say nothing.
            > You go sit down next to her without saying anything.
            wait 3
            > She seems uncomfortable.
            wait 3
            > She gets up and moves to a different seat.
            wait 3
            > Clearly that was not the best way to start a conversation.
            > You get up and reconsider your options.
            wait 3
            goto on_the_bus
        * Decide to do something else.
            > You decide to do something else.
            wait 3
            goto on_the_bus
        otherwise
            > It's tough striking up a conversation with a stranger.
            goto passenger

scene girl_convo
    > What do you say to her?
    choose I say...
        * "Buses, am I right?"
            goto buses_am_i_right
        * "Why were you crying?"
            > You ask her why she's been crying.
            wait 3
            goto crying
        * "What is this bus?"
            > You ask her what this bus is.
            wait 3
            goto girl_bus
        * Decide to do something else.
            > You decide you don't really know what to say.
            wait 3
            goto on_the_bus
        otherwise
            > You decide you don't really know what to say.
            wait 3
            goto on_the_bus

scene crying
    > "I don't really want to talk about it."
    wait 3
    > What would you like to do?
    choose I would like to...
        * Tell her it's ok to talk about it.
            > You tell her it's ok to talk about it.
            wait 3
            > She shakes her head and looks away.
            wait 3
            goto girl_convo
        * Tell her you understand.
            > You tell her you understand.
            wait 3
            > She looks away from you and starts crying.
            wait 3
            goto her_story
        * Give her a hug.
            > You give her a h-
            >
            > "WHAT THE HECK! GET OFF OF ME!"
            wait 5
            > She gets up and moves to another seat.
            wait 3
            > Clearly it was not the best decision to suddenly hug a stranger.
            mark hug
            wait 3
            goto on_the_bus
        * Give up talking to her and do something else.
            > You decide to talk about something else.
            wait 3
            goto girl_convo
        otherwise
            > It's tough knowing what to say in this situation.
            goto crying

scene her_story
    > After some time she speaks again.
    wait 3
    > "I killed my boyfriend."
    > "Every time I think about it I start crying."
    > "I know once I go back my life is over."
    > "That's why I've been here so long."
    wait 12
    > She lets out a slight laugh.
    wait 3
    > "I am so dumb."
    > "It's just that he cheated on me and..."
    wait 6
    > "He told me while we were on the literal edge of a cliff!"
    wait 3
    > "So I pushed him. And he fell."
    wait 3
    > "I know I did mean to kill him in that moment but I would never..."
    wait 3
    > She lets out a deep breath.
    > She shakes her head.
    wait 5
    > "You have to believe me! I would never, ever do that normally."
    > "It was just in the heat of the moment, you know?"
    wait 9
    > She closes her eyes and takes a deep breath.
    wait 3
    > You let her reflect for a bit.
    wait 12
    > "You're the first person I've told."
    > "No one else has ridden since I've got on."
    wait 6
    > She lets out another laugh.
    wait 3
    > "However long that's been."
    wait 9
    > "I'm human garbage."
    wait 6
    > She looks at you again.
    wait 3
    > "It's about time I face what I've done..."
    wait 3
    > She closes her eyes and takes a deep breath.
    wait 9
    > She stands up and walks up to the bus driver.
    wait 3
    > She says something to him and he nods.
    wait 3
    > The bus slowly comes to a stop, and she walks off.
    wait 3
    > You take a moment to take in what she just told you.
    mark girlGone
    wait 3
    goto on_the_bus

scene girl_bus
    > She shrugs.
    wait 3
    > "I don't really know."
    > "My friend told me there's this bus where time doesn't pass."
    > "You can just ride as long as you like."
    wait 9
    > "All you need is a notebook. She told me that was important."
    wait 3
    > What do you say?
    choose I say...
        * "What's important about the notebook?"
            > "I guess that you're supposed to journal your feelings."
            wait 3
            > "And anything you write here you can only read in here."
            > "The lights in here or something makes what you write down appear."
            mark notebookRealize
            wait 6
            > "I haven't put much in mine. This is all I've done."
            wait 3
            > She shows you the first page of her notebook.
            wait 2
            art girls_drawing
            wait 3
            goto girl_convo
        * "How long have you been riding?"
            > She tears up, and turns away from you and looks out the window.
            wait 3
            goto girl_convo
        * "What do you mean by 'time doesn't pass'?"
            > "I don't really know."
            > "I guess that time pauses or something while you're here."
            wait 5
            goto girl_convo
        otherwise
            > You consider what you should say next.
            goto girl_convo

scene seat
    > What would you like to do?
    choose I would like to...
        * Reflect on your current situation.
            goto reflect
        * Check out the notebook.
            if marked notebookRealize
                > Just as she told you, the notebook now shows writing under the purple glow.
            else
                > Somehow, the notebook now has writing in it.
            > There are 7 entries.
            wait 5
            goto notebook
        * [endings > 0] Turn to the pages in your own handwriting.
            goto own_pages
        * Stand up and do something else.
            > You have had enough sitting and decide to do something else.
            wait 3
            goto on_the_bus
        otherwise
            > You consider what to do.
            goto seat

scene reflect
    > This night has definitely turned into something else.
    wait 3
    > First off, you already had to close up the factory by yourself.
    > No one stuck around to help you.
    wait 5
    > And then the bus wasn't showing up.
    if marked rockslide
        > That rockslide has completely cut you off any chance of it coming.
    else
        > Why hasn't the bus come?
    wait 3
    if marked figure
        > And that figure was very unnerving.
        > It's a miracle you were able to escape him.
        wait 6
    if marked shop
        > At least it was nice to see the old gift shop.
        > Even though there wasn't much to do there.
        wait 6
    if marked backdoor
        > But what was with that backdoor? Its security was insane.
        > And for a gift shop backdoor?
        wait 6
    if marked woods
        > These woods are unnerving. It's so easy to get lost.
        > You wonder if you've gone straight, right, left, right, back yet.
        wait 6
    if marked girlGone
        > You look over at the seat where the girl was sitting. You hope she's going to be okay.
        wait 5
    if marked cabin
        > You can still taste that slop. Whoever they were, they set a place for you at the table.
        > When was the last time anyone sat across from them?
        wait 6
    if marked factory and marked electricity
        > You left the power on at the factory. Somebody is going to notice. You almost hope they do.
        wait 5
    if marked keypad
        > You've worked there for years. You have never once seen who sits in the manager's office.
        wait 5
    if has Ms. Ravenlock's gift
        > You turn Ms. Ravenlock's key over in your hand. She said she found it in the woods.
        > You wonder who dropped it. And whether they were running.
        wait 6
    if has camera and not has film
        > You wind the empty camera, just to hear it click. Someone at the factory must have some film.
        wait 5
    if has huge diamond
        > The diamond is heavy in your pocket. It would buy a very different life than the one waiting for you.
        wait 5
    if marked friend
        > You smile, thinking of that dog. You hope it has somewhere warm to sleep.
        wait 5
    if has grappling hook
        > From the top of the rockslide you could see everything. Everything but a way out.
        wait 5
    if marked compassHint
        > The page from the tree said these exact words brought someone home. You practice them under your breath.
        wait 5
    if deaths > 0
        > And there is something else. You keep remembering things that haven't happened.
        wait 5
    if reached 1
        > Cold water closing over your face.
        wait 3
    if reached 8
        > A switch in your hand, and then a white light.
        wait 3
    if reached 13
        > Wood creaking, much too close.
        wait 3
    if deaths > 0
        > Only dreams. You must have nodded off on that bench.
        wait 5
    > And to top it all off you are now riding a mysterious bus.
    wait 3
    > You stare out the window sprinkled with rain, contemplating the night's events.
    wait 2
    art bus_window
    wait 6
    > At least this is peaceful.
    wait 3
    goto seat

scene notebook
    > What would you like to do?
    choose I would like to...
        * Read the first entry.
            > This is what it reads:
            wait 3
            goto entry_one
        * Read the second entry.
            > This is what it reads:
            wait 3
            goto entry_two
        * Read the third entry.
            > This is what it reads:
            wait 3
            goto entry_three
        * Read the fourth entry.
            > This is what it reads:
            wait 3
            goto entry_four
        * Read the fifth entry.
            > This is what it reads:
            wait 3
            goto entry_five
        * Read the sixth entry.
            > This is what it reads:
            wait 3
            goto entry_six
        * Read the seventh entry.
            > This is what it reads:
            wait 3
            goto entry_seven
        * Read the last page entry.
            > This is what it reads:
            wait 3
            goto entry_eight
        * Do something else.
            > You decide to do something else.
            goto seat
        otherwise
            > This is all so wild.
            goto notebook

scene entry_one
    > I CAN'T BELIEVE ITS REAL!!!!!
    > oh my god i am literally sitting on THE MIDNIGHT BUS rght now!
    > like literally like i cannot stop hypervenilating
    > ok ok ok im good
    > im goooooood
    > but like this is literally SO COOL
    > what do i even write
    > thinkinggggggg g g   g
    >
    > This is Maggie, Senier reporter for rumor news
    > The Midnight Bus: bedtime story or a secret method of travel?
    >
    > forget it this is so dumb
    > imma just write my thoghts i think
    >
    > my mom's really pissing me off
    > she's like 'do youre homework!' 'you will never be an detective!'
    > like shut up mom i am literally on the midnight bus right now, god
    > i knew it was real even though no one believed me
    > like i am literaly sitting here writing this RIGHT NOW like all the haters can skrew themslves
    > i knew the stories were true and thats like what counts
    > this is so awesome
    >
    > ok so basicaly like i got a notebook for the bus
    > cuz like you need a notebook in order to ride. thats the rule
    > and then like i read that you need to be abondoned. like SERIOUSLY abonded
    > and then if you wait by a bus stop for long enough the midnight bus comes
    >
    > honestly this was probably my last attempt before i gave up
    > but like I KNOW this real and i knew it was real like it has to be
    >
    > i cant believe mom said i was a failre
    > like leave me alone i literally am proving you wrong right now
    > shes always on me about believing in stories and stuff but i know its true
    >
    > i don't realy know what to write :/
    >
    > This is Maggie, senier report for rumor news signing off!
    > Until next time when i discover a never before seen cryptid!
    read Press enter when you're done reading.
    goto notebook

scene entry_two
    > reporter Maggie, signing back in for the scoop of a lifetime
    > the midnight bus!! what is it? where is it? is it free?
    > dear reader, all in due time
    >
    > it is said that a mysterious bus travels the roads of the night
    > but to ride it you need to know how to find it
    > and how, may you ask?
    > first you need a notebook
    > and then, and this is the hardest part, you need to be abandoned at a bus stop
    > pretty specific, i know, but like how else can a bus like this operate
    > with no where else to turn, and nobody around, in the dead of night...
    > that is when the midnight bus comes
    > this bus is special dear reader, very special
    > you see, when you board this bus you travel to another dimension!!!
    > time does not happen here. you can stay as long as you like
    > and do what? you may ask
    > its simple. you can journal your thoughts
    > this bus is for the lost and the lonely, and it sure is nice to journal for us
    > or just stare out the window
    > maybe you'll meet someone cool!
    > the possibilities on the midnight bus are endless
    > unlike a normal bus this bus picks you up and drops you off at the same stop
    > a retreat for the weary this bus is
    > so next time you're alone at a bus stop, grab a notebook and wait for the midnight bus!
    read Press enter when you're done reading.
    goto notebook

scene entry_three
    > 7/4/85
    > I just needed some time to think.
    > I really messed up.
    > I never meant to go to freaking jail.
    > One tiny tiny slip and you're done. That's how this world is.
    > This is so dumb.
    read Press enter when you're done reading.
    goto notebook

scene entry_four
    > February 11, 2003
    > I need to organize my thoughts.
    > Reflecting on it, it's remarkable that I came across this bus.
    > I consider myself fortunate.
    > In the event that someone comes across this, my name is Margaret Glover.
    > I am a paranormal researcher.
    > The recent anomaly I've encountered has left me concerned.
    > Deep in the northern woods of Maine lies a place filled with numerous legends and tales.
    > During my interviews with the locals, most seemed skeptical about the stories associated with this area.
    > However, they all declined on-site interviews.
    > This situation strongly suggests a paranormal connection to me, and my instincts have often proven reliable.
    > It appears that the regular buses aren't operational today, as this is the first time the midnight bus has made a stop here.
    > My first paranormal discovery. It's what solidified my interest in the paranormal.
    > I am immensely grateful for this bus.
    > I haven't ridden it since my college days, I believe.
    > I was apprehended for trespassing.
    > All to get a better view of some fireworks.
    > The property owner must have had surveillance cameras, as the next thing I knew,
    > I was being placed in the back of a police car.
    > My friends distanced themselves from me for a while, as if I had some sort of arrest-related stigma.
    > As for my parents... well, I won't delve into that tonight.
    > I suppose I haven't been 'completely abandoned' since that incident.
    > The rules of the paranormal are always a challenge to decipher.
    > But that's precisely why I'm drawn to it!
    > In any case, it's been said that these woods bear a curse.
    > Those who stay here are said to go insane.
    > A bit challenging to confirm.
    > Hence, I've committed to living here for a full four months.
    > Test Subject 001: Margaret Glover.
    > I can't quite put my finger on it, but these woods give me the creeps like no other anomaly I've encountered.
    > I just struggle to find the right words to describe it.
    > Even though I've explored the most unusual places and witnessed some extraordinary phenomena.
    > So, what is it about these woods that leaves me so uneasy?
    > Well, that's precisely what I'm here to uncover.
    read Press enter when you've finished reading.
    goto notebook

scene entry_five
    > December 3, 2003
    > They shut down the factory today.
    > And I guess that turns off electricity for the whole area.
    > Like that makes sense.
    > Now I can't even get into the research bunker I set up.
    > I guess I'll have to make do with my other research spots.
    > And I set up a campfire too. At least I have that.
    > I just keep going straight north in the woods.
    >
    > Oh my god. The transmitter.
    > It doesn't have power.
    > Maybe if I ride the midnight bus every night my time in the woods will reset?
    > And I won't risk going insane?
    > Will I end up like that old woman living in that mansion?
    > I might be royally screwed.
    read Press enter when you're done reading.
    goto notebook

scene entry_six
    > M a rch
    > I kno w im l  osing m y min d
    > i veb eeen in the wOOds fo r too long
    > Im n ot sl i PPing in he re
    > butim n o  t       rega ing my m i nd eiteer
    > i thinkit isssssss beca use t h isis a difffffe re n t wo r ld
    > i don t los e but i don  t gain
    > an d if ii am h e r e
    > t hen i can t be saveeeD
    >  am abo nded
    read Press enter when you're done reading.
    goto notebook

scene entry_seven
    art the_trees_are_a_street
    read Press enter when you're done reading.
    goto notebook

scene entry_eight
    > Route to cave:
    > After entering woods, go right, left, left.
    read Press enter when you're done reading.
    goto notebook

scene own_pages
    > You turn past the other entries, to pages you don't remember filling.
    > It's your handwriting.
    wait 3
    > The ink only shows under the purple light. This is what it reads:
    wait 3
    if reached 1
        > The rocks in the creek are slick. The water is shallow. Why didn't I just run through it?
    if reached 2
        > It only wanted me to be polite.
    if reached 3
        > One bite. ONE. Never a second spoonful.
    if reached 4
        > I took the hatchet once. I think I was happy. That's the part that scares me.
    if reached 5
        > The window in the cabin sticks, but it opens if you force it. Don't sit there and wait.
    if reached 6
        > You can't climb the rockslide with your bare hands. You'd need a rope. And something to put on the end of it.
    if reached 7
        > I waited for the bus until I couldn't stand. It never came. It was never going to come.
    if reached 8
        > The floor in the power room is wet. Wear the rubber gloves.
    if reached 9
        > The driver wants to see a pass. This notebook IS the pass.
    if reached 10
        > Yellow eyes in the woods. If you see them there's no use running.
    if reached 11
        > He remembers when you run from him. He doesn't forgive it.
    if reached 12
        > The cave goes two ways. Only one of them breathes.
    if reached 13
        > The trees go quiet first. Then the creaking starts. It hates the light. IT HATES THE LIGHT.
    if reached 14 or reached 15 or reached 16 or reached 17
        > I made it home. I know I made it home. So why am I back on this bus?
    if reached 18
        > Read the rules on her door. All ten of them. She means every one.
    if reached 19
        > We went to fight it with nothing but an axe. Never again. There has to be something in that lab.
    if reached 20
        > Margaret, if you're reading this: thank you.
    if endings < 5
        > The rest of the pages are blank. For now.
    read Press enter when you're done reading.
    goto seat

scene buses_am_i_right
    > She rolls her eyes.
    wait 3
    > "Uh, sure."
    wait 3
    > She stares out the window.
    wait 3
    goto girl_convo
