# The Lonely Beaver, its back room, and the road beyond

scene walk_to_gift_shop
    > You begin to walk down the road heading east.
    > You recall that the abandoned gift shop is a bit down this way.
    wait 5
    > The lumber factory used to put on a Paul Bunyan festival.
    > They were popular, but the festivals ended years ago because of the disappearances.
    > The gift shop was mainly used to sell merchandise to the festival goers.
    wait 8
    > Before long, the old gift shop comes into view.
    mark shop
    wait 2
    art gift_shop
    wait 2
    > "The Lonely Beaver"
    wait 2
    > You always thought that was a strange name for a gift shop.
    > But that was the name.
    wait 3
    goto gift_shop_outside

scene gift_shop_outside
    mood gift_shop
    backdrop gift_shop
    music forest loop
    > What would you like to do?
    choose I would like to...
        * Look around the area.
            > You take in your surroundings.
            wait 3
            > The Lonely Beaver has long been abandoned. The paint is worn and chipped, and vines and moss have run up the sides of the building.
            > The window is somehow still intact, but the roof seems ready to cave at any moment.
            if marked electricity
                > The letters 'L' and 'v' glow due to the factory's power, but the rest of the letters seem to have stopped working long ago.
            else
                > The sign looms over without any neon glow.
            > The road is empty.
            wait 10
            > You find a note laying next to the road.
            wait 3
            > This is what it reads:
            wait 3
            page margaret torn as road_note
            > I managed to set up my campfire.
            > I seem to find it every time I just keep walking straight after I enter the woods.
            > I needed it to be a path I can actually remember.
            > And as long as I don't keep going right repeatedly I shouldn't run into it.
            > Or if I stay in the woods too long, of course. Then I'd definitely run into it!
            > Have to make sure I return to the road often.
            read Press enter when you're done reading.
            > You feel you have properly surveyed the area.
            wait 3
            goto gift_shop_outside
        * Try to head inside.
            > You approach the door.
            wait 3
            art keycard_door
            > You try the door, but it's locked.
            wait 3
            if marked electricity
                > There is a keycard panel on the door, standard for all factory associated buildings.
                wait 3
                > What would you like to do?
                choose I would like to...
                    * Swipe your keycard.
                        > You swipe your keycard and you hear a click.
                        > You try the door, and it swings open. You head inside.
                        wait 3
                        goto enter_gift_shop
                    * Step back and reconsider.
                        > You step back and reconsider your options.
                        goto gift_shop_outside
            else
                > There is a keycard panel on the door, but without power it's useless.
                wait 3
                > You step back, unable to get inside.
                goto gift_shop_outside
        * Walk further down the road.
            > You decide to walk even further down the road.
            > You don't remember anything being this way except for woods.
            wait 5
            goto down_road
        * Head back to the bus stop.
            > You decide that you don't have time to shop. The bus might come soon after all.
            > You head back to the bus stop.
            wait 4
            > After a short walk, you return to the bus stop.
            wait 3
            goto bus_stop
        otherwise
            > The surrounding trees rustle with menace.
            wait 2
            goto gift_shop_outside

scene enter_gift_shop
    music gift_shop loop
    art gift_shop_inside
    > You step inside The Lonely Beaver.
    wait 3
    > A few of the overhead lights still work, illuminating the store with a soft light.
    > Most of the decorations are in a state of disorder, and the shelves are mostly empty.
    wait 5
    goto gift_shop_inside

scene gift_shop_inside
    mood gift_shop
    backdrop gift_shop_inside
    > What would you like to do?
    choose I would like to...
        * Check the cash register.
            if not has notebook
                art cash_register
                > You walk over to the cash register.
                > You open it, and a stream of spiders scatter out.
                wait 3
                > You manage not to get bitten.
                wait 3
                > Inside it is empty, but next to it is a small dark blue notebook.
                > It looks like a notebook you'd use for school.
                wait 3
                > Do you take the notebook?
                choose I decide to...
                    * Take it.
                        give notebook
                        > You take the notebook. There's a few pages ripped out.
                        > It appears to be empty, except for a small note on the last page.
                        wait 5
                        > This is what it reads:
                        wait 3
                        page margaret as entry_eight
                        > Route to cave:
                        > After entering woods, go right, left, left.
                        read Press enter when you're done reading.
                        > You consider your next move.
                        wait 3
                        goto gift_shop_inside
                    * Leave it.
                        > You decide to leave it.
                        wait 3
                        goto gift_shop_inside
            else
                art cash_register_empty
                > You walk back over to the cash register.
                wait 3
                > Inside it is empty.
                wait 3
                goto gift_shop_inside
        * Check the shelves.
            goto shelf
        * Check the backroom.
            > You head towards the backroom.
            mark backdoor
            wait 2
            art backroom_door
            wait 2
            > The door seems to be bolted shut with some pretty serious locks.
            > You definitely can't force it open.
            if has remote control
                wait 3
                > But you do have a remote control now...
                > Could it open this door somehow?
                wait 5
                > What would you like to do?
                > WARNING: YOU WILL NOT BE ABLE TO MOVE ABOUT FREELY AFTER ENTERING THIS ROOM
                > IF YOU HAVE MORE YOU WOULD LIKE TO DO, ENTER '2'
                choose I would like to...
                    * Press the 'Open' button on the remote control.
                        > You press open on the remote control.
                        wait 3
                        music backroom_door once
                        > The door slowly unhatches and creaks open.
                        wait 6
                        > You head inside.
                        wait 3
                        goto backroom
                    * Do nothing.
                        > You decide not to use the remote control.
            wait 3
            > You head back to the main room.
            goto gift_shop_inside
        * Leave The Lonely Beaver.
            if not marked backroom
                > You are unnerved by the eerie atmosphere and decide to get some fresh air.
                > You step back outside.
                wait 5
                goto gift_shop_outside
            else
                > You are unnerved by the eerie atmosphere and decide to get some fresh air.
                > You step back outside.
                wait 5
                goto figure_unmasked

scene shelf
    if not has plushie and not has camera
        > The shelves are nearly empty. Perhaps looters have already taken every valuable.
        wait 3
        > All you manage to find is a Babe the Blue Ox plushie and an old disposable camera.
        wait 2
        art shelf
        wait 2
        > Do you take either of the items?
        choose I would like to take...
            * Take the plushie.
                goto take_plushie
            * Take the camera.
                goto take_camera
            * Don't take either.
                > You decide these dusty old items aren't worth collecting.
                > You step back and consider your next move.
                wait 3
                goto gift_shop_inside
    elif not has plushie and has camera
        > The shelves are nearly empty. Perhaps looters have already taken every valuable.
        wait 3
        > All you manage to find is a Babe the Blue Ox plushie.
        wait 2
        art shelf_plushie
        wait 2
        > Do you take it?
        choose I would like to take...
            * Take the plushie.
                goto take_plushie
            * Don't take it.
                > You decide this dusty old item isn't worth collecting.
                > You step back and consider your next move.
                wait 3
                goto gift_shop_inside
    elif not has camera and has plushie
        > The shelves are nearly empty. Perhaps looters have already taken every valuable.
        wait 3
        > All you manage to find is an old disposable camera.
        wait 2
        art shelf_camera
        wait 2
        > Do you take it?
        choose I would like to take...
            * Take the camera.
                goto take_camera
            * Don't take it.
                > You decide this dusty old item isn't worth collecting.
                > You step back and consider your next move.
                wait 3
                goto gift_shop_inside
    else
        > You have picked the shelves clean.
        wait 3
        goto gift_shop_inside

scene backroom
    art research_room
    mood emergency
    if not marked backroom
        mark backroom
    music backroom loop
    > You can hardly believe what you see before you.
    wait 3
    > In the center of the room, a huge bulletin board hangs from the wall.
    > On it are countless photos of areas within the woods, the factory, the gift shop, the bus stop, a view from the clifftop, and many other photos of the area.
    wait 9
    > There are also photos of your fellow employees, and even one of you.
    > They all seem to have been taken from the edge of the woods.
    wait 6
    > Red string connects the thumbtacks keeping the photos up, linking them together.
    wait 6
    > You also see a sticky note noting something called The Dendrology Bioengineering Project.
    >
    > And another sticky note: "Why did they go missing?"
    wait 6
    > Covering the floor is all manner of scientific equipment and various junk.
    > Empty mugs and random pieces of wood are strewn about amongst portable radars and measurement instruments.
    wait 6
    > On the left wall is a filing cabinet with a coffee maker, a small TV with a VHS player,
    > and what looks like to be a modified radio on it.
    wait 6
    > A small, folded out table stands in the middle of the room with various drawings of maps and diagrams on it.
    > They are spread out in a disorderly manner.
    wait 6
    > On the right side of the room is what seems to be a large cartogram of the area.
    > Various thumbtacks, sticky notes, and string populate the map.
    wait 6
    goto backroom_choice

scene backroom_choice
    backdrop research_room
    > What would you like to do?
    choose I would like to...
        * Investigate the bulletin board.
            mark bulletin board
            art bulletin_board
            > You study the bulletin board.
            wait 3
            > You still can't believe someone managed to photograph all of these places and people.
            > A few things stand out to you.
            > One photo of something on the road seems to be unnaturally blurry and distorted. You've never seen anything like it.
            > Another photo shows some sort of building in the woods you've never seen before.
            > A blank photo with a question mark is displayed, with string connecting it to all your coworkers.
            > There is also a string connecting it to The Dendrology Bioengineering Project.
            wait 15
            > This is all so mysterious.
            wait 3
            goto backroom_choice
        * Investigate the filing cabinet.
            art filing_cabinet
            > You go check out the filing cabinet.
            wait 3
            > There are three drawers on the cabinet.
            wait 3
            > Their labels read, "Paul Bunyan Festival 1995", "Paul Bunyan Festival 1996", and "Paul Bunyan Festival 1997".
            wait 5
            goto filing_cabinet
        * [not marked transmitter on] Investigate the radio.
            mark transmitter on
            art transmitter
            > You check out the radio.
            wait 3
            > Upon a closer inspection, it's not really a radio.
            wait 3
            > It has a small screen and two buttons labeled with tape, 'On/Off' and 'Reset'.
            wait 3
            > The screen shows the words 'UNEXPECTED SHUTDOWN. RESET NEEDED.'
            wait 3
            art transmitter_on
            > You press the reset button and the message disappears. Nothing else seems to have changed.
            wait 3
            > You decide to leave it alone.
            wait 3
            goto backroom_choice
        * [marked transmitter on] Investigate the radio.
            art transmitter_on
            > You've already checked that out. There's more important things to do.
            wait 3
            goto backroom_choice
        * Investigate the table.
            mark table
            > The table has various diagrams and drawing of different areas of the factory, street, and woods.
            > Random notes and calculations also populate the table.
            > Many of the papers have coffee stains, sticky notes, and markings on them.
            wait 9
            > You can't make sense out of any of it.
            wait 3
            goto backroom_choice
        * Investigate the cartogram.
            mark cartogram
            > The cartogram takes up what seems to be 70% of the whole right wall.
            wait 5
            > It shows the geography of the whole area, and many thumbtacks and sticky notes populate the map.
            wait 5
            > There is far too much to fully investigate, but you manage to make a rough sketch using the back of one of the papers on the table.
            wait 7
            page sketch as map
            art map
            read Press enter when you're done reading.
            art map
            wait 3
            > You can see the gift shop, the factory, and the bus station coming from the main road.
            > And there is a third building further down the road to the east.
            > In the northern woods, there is a building a bit to the west, a creek, and a cave.
            > And deep in the southern woods, there is a building noted, but you've never heard of any building out there.
            wait 15
            > You collect your thoughts and think about what to do next.
            wait 3
            goto backroom_choice
        * Investigate the equipment on the floor.
            mark floor
            > You kneel down and start sifting through the junk on the floor.
            wait 3
            > Bizarre scientific equipment, candy wrappers, crunched up paper and other random junk is strewn about.
            > Included in this are all forms of wood, from woodchips to whole tree slices.
            wait 6
            > For the most part, though, it seems that it's all discarded trash.
            wait 3
            goto backroom_choice
        * Leave the room.
            if not marked bulletin board or not marked filing cabinet or not marked transmitter on or not marked table or not marked cartogram or not marked floor
                > This room is clearly important.
                > You should investigate everything you can.
                wait 6
                goto backroom_choice
            else
                > You take a moment to process all that you have discovered here.
                wait 3
                > You head back to the gift shop's main room, using the remote to close the door behind you.
                wait 3
                > You are back in the gift shop main room.
                wait 3
                goto gift_shop_inside
        otherwise
            > You try to process what it is you're looking at.
            wait 3
            goto backroom_choice

scene filing_cabinet
    backdrop filing_cabinet
    > What would you like to do?
    choose I would like to...
        * Look in "Paul Bunyan Festival 1995".
            > You open up the first drawer.
            goto festival_folders
        * Look in "Paul Bunyan Festival 1996".
            > You open up the second drawer.
            goto festival_folders
        * Look in "Paul Bunyan Festival 1997".
            > You open up the third drawer.
            wait 3
            > There are a number of different folders.
            wait 3
            > "Festival Photos"
            > "Merchandise Sales"
            > "Ticket Sales"
            > "Vendor Contracts"
            > "Workshop Instructor Contracts"
            > "Promotions"
            > "Feedback Survey Results"
            > "Waiver and Liability Forms"
            > "Equipment Manuals"
            > "PUBLICATIONS"
            wait 6
            > One of the files catches your eye.
            wait 3
            > The folder "PUBLICATIONS" is all capitalized.
            wait 3
            > You open the folder.
            > There is a newspaper article and a VHS tape inside.
            wait 3
            goto cabinet_three
        * Do something else.
            > You decide to do something else.
            wait 3
            goto backroom_choice

scene cabinet_three
    backdrop filing_cabinet
    > What would you like to do?
    choose I would like to...
        * Read the newspaper article.
            mark filing cabinet
            > You read the newspaper article. This is what it reads:
            wait 3
            page newspaper as newspaper
            > SEVEN MISSING FROM LOCAL PAUL BUNYAN FESTIVAL
            >
            > This is the third year our town's local lumber industry has put on a festival celebrating the legend Paul Bunyan.
            > Every year they have games, rides, and events that bring life to our community.
            > But 1997 has not panned out the way the event planners hoped.
            > Five adults and two children have been missing since Friday and have yet to be found.
            > Federal officials have launched an investigation, but urge residents to stay away from the area, as they are unsure of what or who has caused this tragedy.
            > We reached out to the event planners for an official statement on this, but did not receive a reply.
            > Our community is heartbroken and pray that these seven are found without harm.
            > If you desire to support the search, or have any information as to the whereabouts of these missing individuals, please contact your local police department or sheriff.
            > We here at Mountain Gazette send our thoughts and prayers to those lost, and pray they are soon found.
            read Press enter when you are done reading.
            > You put the newspaper back in the folder.
            wait 3
            goto cabinet_three
        * Watch the VHS tape on the TV.
            art television
            > You put the VHS tape into the TV.
            wait 3
            > You press play.
            wait 3
            call vhs_tape
            wait 3
            > You put the VHS tape back in the folder.
            wait 3
            goto cabinet_three
        * Put these things back and do something else.
            > You put the folder back and close the drawer.
            wait 3
            goto filing_cabinet

scene vhs_tape
    music missing_persons once
    video missing_persons
    music backroom loop

scene figure_unmasked
    music backroom loop
    > You are back outside The Lonely Beaver.
    wait 2
    mood danger
    art gift_shop_figure
    wait 2
    if marked figure
        > The strange figure stands in the road next to the gift shop!
    else
        > A strange figure stands in the road next to the gift shop.
    wait 3
    art figure_unmasked_1
    wait 2
    art figure_unmasked_2
    wait 2
    art figure_unmasked_3
    wait 2
    art figure_unmasked_4
    wait 2
    art figure_unmasked_5
    wait 2
    art figure_unmasked_6
    wait 4
    art figure_unmasked_7
    wait 6
    > The figure has taken off their hood. They're a person.
    wait 3
    > They speak to you.
    wait 3
    > "Did you turn the transmitter on?"
    wait 3
    > What do you say?
    choose I would like to...
        * Yes.
            > As soon as you say yes, they wrap around you and give you a long hug.
            wait 3
            > They're lightly crying.
            wait 3
            goto maggie_story
        * No.
            > You tell them no. They look slightly confused, but relieved nonetheless.
            wait 3
            goto maggie_story

scene maggie_story
    solve 11
    mood gift_shop
    > "Sorry, hi. I'm Margaret."
    wait 3
    > "I came to investigate these woods about, um, well I don't know how long ago."
    wait 3
    > Margaret winces and shakes her head.
    wait 3
    > "Anyways, I discovered that there is some sort of electromagnetic wave emanated throughout the area that causes insanity. I know that sounds crazy, but it's true."
    wait 6
    > "I created a transmitter that would cancel out the radio waves, hopefully keeping me sane."
    wait 3
    > "But I got locked out of that room, and then the power went out, and then the bus wouldn't come..."
    > "And that's how I went insane. And why I'm wearing this right now."
    wait 6
    > "I'm sorry, I'm probably not making any sense."
    wait 3
    > "It's been a long time since I've really talked to anyone..."
    wait 3
    > "But I'm good now! I have my mind back! Oh, I cannot tell you how relieving this feels."
    wait 9
    > Margaret leans back and stretches for a bit.
    wait 3
    > "Ok, so, I know this is going to sound weird, but I already know who you are."
    wait 3
    > "You work at the factory, right?"
    wait 3
    > You nod your head.
    wait 3
    > "Listen. That factory processes wood for only one entity. The Dendrology Bioengineering Project."
    wait 6
    > "I wasn't able to uncover all the details before I, uh, went insane."
    wait 3
    > "But I do know some of what's going on here."
    wait 3
    > Margaret leans in and expresses a serious look.
    wait 3
    > "A research lab was built here about ten years ago, and they were trying to create, basically, tree-people."
    wait 6
    > "I never managed to get in, but I suppose they discovered that I was researching them."
    wait 3
    > "They locked me out of my base and turned off the power. And I bet they stopped the busses too."
    wait 3
    > "They had the manager of your factory steal my remote for getting into my research base, probably so I couldn't take my transmitter and power it elsewhere. They were out to get me."
    wait 6
    > "I was hopeless. Not even the Midnight Bus could counteract, oh, wait, I guess I should explain that too..."
    wait 3
    > You cut in and tell her about your night, about the Midnight Bus, about the research room, and everything else.
    wait 6
    > "Wow, you've really put the legwork in tonight! I'm impressed, maybe you should do paranormal research too!"
    wait 4
    > Margaret lets out a short laugh.
    wait 3
    > "Well it seems you're caught up already."
    wait 3
    > "And this would mean you also know we have to somehow put a stop to this."
    wait 3
    > "Wait here. I'm going to grab something from my research base."
    wait 3
    > You give Margaret the remote and she heads inside The Lonely Beaver.
    if has remote control
        take remote control
    wait 3
    > After only a moment she comes back outside with a determined look on her face.
    wait 3
    > "I know the way to their research base. Come with me."
    wait 8
    > Before you can respond, Margaret grabs your hand.
    wait 3
    > You follow Margaret as she leads you through the woods.
    wait 6
    goto way_to_research_base

scene down_road
    > The trees around you seem to grow closer to the road.
    wait 4
    > And the trees seem to consume the road ahead.
    wait 4
    > Before you're about to turn back, you notice a gravel path leading into the woods to your left.
    wait 4
    goto down_road_choice

scene down_road_choice
    backdrop road
    > What would you like to do?
    choose I would like to...
        * Keep walking down the road.
            > You keep walking down the road.
            wait 3
            > It seems to get darker, and the trees seem to close in on you.
            wait 3
            > It's so dark that you wander off the road.
            wait 3
            > You look around, and can't see the road.
            wait 3
            > You are lost in the woods.
            wait 3
            goto woods
        * Go down the gravel path.
            > You walk down the gravel path, into the woods.
            wait 3
            goto gravel_path
        * Turn back and go back to the gift shop.
            > You decide to head back towards the gift shop.
            wait 3
            > The gift shop soon comes back into view.
            wait 2
            art gift_shop
            wait 2
            goto gift_shop_outside

scene festival_folders
    wait 3
    > There are a number of different folders.
    wait 3
    > "Festival Photos"
    > "Merchandise Sales"
    > "Ticket Sales"
    > "Vendor Contracts"
    > "Workshop Instructor Contracts"
    > "Promotions"
    > "Feedback Survey Results"
    > "Waiver and Liability Forms"
    > "Equipment Manuals"
    wait 6
    > None of the files interest you.
    wait 3
    goto filing_cabinet

scene take_camera
    > You take the camera.
    wait 3
    if has film
        > You now have a camera to use your film in!
        > But you should wait until there's something worth taking a picture of.
        wait 5
    else
        > It doesn't have any film.
        wait 3
    give camera
    goto gift_shop_inside

scene take_plushie
    > You take the plushie.
    give plushie
    wait 3
    > You spend a moment admiring your newfound treasure.
    wait 3
    goto gift_shop_inside
