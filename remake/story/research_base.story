# The Dendrology Bioengineering Project

scene way_to_research_base
    > What would you like to do?
    choose I would like to...
        * Ask Margaret a question.
            goto way_to_question
        * Walk with her in silence.
            > You keep walking with Margaret through the woods.
            wait 3
            > You keep walking with Margaret through the woods until you reach a clearing with a large, metal building.
            wait 5
            goto research_base_outside
        otherwise
            > You ponder what you should do.
            wait 3
            goto way_to_research_base

scene way_to_question
    > What would you like to ask?
    choose I would like to ask...
        * How does the transmitter work?
            > You ask Margaret how her transmitter works.
            wait 3
            > "Oh, I'm glad you asked!"
            wait 3
            > "So I picked up some unusual electromagnetic waves with my telescopes."
            > "And I deduced this assortment of electromagnetic waves were what was causing insanity."
            wait 9
            > "Or, well... I didn't have a better theory."
            wait 3
            > "I met this dog that lives here and it seemed perfectly sane, which led me to believe that"
            > "insanity only sets upon humans in the area."
            wait 9
            > "Which fell in line with my theory, so that's what cemented it for me."
            wait 3
            > "Anyways, I set up a transmitter that would emit frequencies tuned to my brainwaves that would"
            > "cancel out the effects of the already present electromagnetic waves in the area."
            wait 9
            > "And that's how it works!"
            wait 3
            > You continue walking, fascinated with Margaret's ingenuity.
            wait 3
            goto way_to_research_base
        * Why were your journal pages strewn about the woods?
            > You ask Margaret why her journal pages were strewn about the woods.
            wait 3
            > "They were?"
            wait 3
            > "Well, I still had my journal with me after I got locked out of my research bunker."
            wait 6
            > "I put it in a hole under a trapdoor when I wasn't writing in it."
            wait 3
            > "But I would take it out sometimes to jot down some notes."
            wait 3
            > "I think I finally snapped while I had it out with me. So that's probably why."
            wait 6
            goto way_to_research_base
        * What is the Dendrology Bioengineering Project?
            > You ask Margaret what the Dendrology Bioengineering Project is.
            wait 3
            > "I really don't know that much about it."
            wait 3
            > "All I know is they are some sort of government entity, and their goal was to bioengineer"
            > "trees into being animals. Or people. I'm really not sure."
            wait 8
            > "But we're heading to their research base right now, so we'll soon find out."
            wait 5
            > Margaret seems to ponder for a bit.
            wait 3
            goto way_to_research_base
        * Decide to not ask anything.
            > You continue walking with Margaret.
            wait 3
            goto way_to_research_base

scene research_base_outside
    music forest loop
    > The research base spreads out in front of you.
    wait 3
    art research_base
    wait 3
    > The sign on the fence reads "DO NOT ENTER"
    wait 5
    > Margaret goes up to the fence and kneels down.
    wait 3
    > "Here, I'll give you a lift over the fence."
    wait 3
    > You put your foot into Margaret's hands and get boosted up.
    wait 3
    > You swing over the fence and land on the other side.
    wait 3
    > "Great! Ok, take this."
    wait 3
    > Margaret tosses you a small remote.
    give Flipper Model-M
    wait 3
    > "Try to use this on the door. Keep increasing the dial by one until it works."
    wait 6
    > "I have a lot to organize now that I have my mind back."
    > "So I'm going to return to my bunker for a little bit."
    wait 6
    > "I'll meet you outside The Lonely Beaver once you figure out how to stop this."
    wait 6
    > And with that Margaret disappears back into the woods.
    wait 3
    > You approach the entrance, and start trying different numbers on the remote's dial.
    wait 3
    > After a few minutes, you hear a click, and the doors slide open.
    wait 3
    > You walk inside.
    wait 3
    count lab_starts + 1
    goto research_base_main_room

scene research_base_main_room
    music research_base loop
    > You walk into a large, open room with three corridors going to your left, right, and straight ahead.
    wait 5
    > The walls are clean and white, with bright lights illuminating the whole area.
    wait 5
    > On the floor in front of you is an intricate design with a familiar symbol:
    wait 5
    art research_base_floor
    wait 3
    > You notice large signs over each of the corridors.
    wait 3
    > Above the left corridor a sign reads "MATERIALS MANUFACTURING AND PROCESSING"
    wait 3
    > Above the right corridor a sign reads "RESEARCH AND DEVELOPMENT"
    wait 3
    > And above the corridor directly ahead a sign reads "OPERATIONS"
    wait 3
    goto research_base_main_room_choice

scene research_base_main_room_choice
    backdrop research_base_floor
    > What would you like to do?
    choose I would like to...
        * Head down the left corridor.
            goto manufacture_hallway
        * Head down the right corridor.
            goto research_hallway
        * Head down the corridor in front of you.
            goto ops_hallway
        * Leave the research base.
            > WARNING: DO NOT LEAVE THIS AREA BEFORE YOU ARE READY!
            > YOU WILL NOT BE ABLE TO RETURN!
            > ARE YOU SURE YOU WANT TO LEAVE?
            choose I would like to...
                * Yes.
                    > You head back outside the research base.
                    wait 3
                    goto back_to_margaret
                * I better look around more.
                    > You reconsider.
                    goto research_base_main_room_choice
        * [marked finale note] Say something out loud.
            ask I say...
                when finale
                    goto finale_message
                otherwise
                    > You take in your surroundings.
                    wait 3
                    goto research_base_main_room_choice
        otherwise
            > You take in your surroundings.
            wait 3
            goto research_base_main_room_choice

scene finale_message
    > You say 'finale' out loud.
    wait 3
    > The lights begin to emit a strange, dark color.
    wait 3
    > A message begins to appear on the ground over the intricate design.
    wait 6
    > This is what it says:
    wait 6
    page floor as floor_message
    > Try, I love you.
    > This is our best chance.
    > And to all:
    > The moment after the factory closes, I will trigger an evacuation.
    > Everyone will leave.
    > And then I will set off an explosive to cause a rockslide, blocking off the tunnel entrance.
    > No one will be able to get to this area.
    > The other road ends after that old house.
    > This is not without its casualties.
    > But we will live.
    > I have reason to believe...
    > They will kill us all after December 31.
    > To hide the truth of what happened here.
    >
    > The only ones to remain will be that old woman, and the journalist the factory manager mentioned.
    > Both are insane now.
    > So my message to you... help me make this happen.
    > These woods will never be reached again.
    > The tree will never leave these woods.
    > The department will gladly leave this site to wither away.
    >
    > Let these trees die.
    read Press enter when you're done reading.
    > This doesn't make any sense to you. What was going on here?
    wait 6
    goto research_base_main_room_choice

scene notice
    page report as personnel_notice
    art letterhead
    > 09/20/2004
    > ATTENTION TO ALL DENDROLOGY BIOENGINEERING PROJECT PERSONNEL:
    >
    > THE DENDROLOGY BIOENGINEERING PROJECT IS HEREBY TERMINATED.
    > ALL COLLECTION AND PROCESSING OF MATERIALS MUST BE CEASED BY 30 NOVEMBER 2004.
    > ALL MANUFACTURING OF MATERIALS MUST BE CEASED BY 31 DECEMBER 2004.
    > ANY RESPONSE TO THIS NOTICE MUST BE SUBMITTED TO THE DENDROLOGY BIOENGINEERING PROJECT ASSISTANT SUPERVISOR.
    > CONFIDENTIALITY OF THE DENDROLOGY BIOENGINEERING PROJECT IS REQUIRED INDEFINITELY.
    read Press enter when you're done reading.

scene manufacture_hallway
    art corridor
    > You walk down the corridor to your left.
    wait 3
    > As you walk you notice a screen displaying a message.
    wait 3
    > This is what it reads:
    wait 3
    call notice
    > You keep walking until you reach a set of double doors.
    wait 3
    > You walk through them.
    wait 3
    art materials_room
    > You enter a large room full of machinery not unlike the factory you work at.
    > However, there are also large scientific machines present.
    wait 8
    > The room is quiet.
    wait 3
    goto manufacture_choice

scene manufacture_choice
    backdrop materials_room
    > What would you like to do?
    choose I would like to...
        * Investigate the area.
            goto manufacturing_room
        * Head back to the entrance room.
            goto walk_back_science
        otherwise
            > You take in your surroundings.
            wait 3
            goto manufacture_choice

scene manufacturing_room
    > You begin to walk around the room, seeing if anything catches your eye.
    wait 3
    > A large pile of wood is stacked neatly against the right wall, with yellow tape on the ground neatly around it.
    wait 6
    > Upon closer inspection, it is not like any wood you have ever seen before.
    > There are pale, almost pulsating streaks throughout the planks.
    > The wood almost seems alive.
    wait 9
    > As you walk through the main section of the room you recognize much of the machinery.
    wait 5
    > However, there are a few machines that seem far beyond your understanding.
    wait 4
    > Nearly like something out of a science fiction movie.
    wait 9
    art plasma_gun
    > Against the left wall is an arrangement of what seems to be ray beams, each with their own label.
    wait 3
    > They look like guns with a large coil over the center of it and an exceptionally long barrel.
    wait 6
    > As they are quite large, you can only carry one.
    wait 3
    if has plasma gun
        call plasma_choice_two
    else
        call plasma_choice_one
    > You feel that you have properly investigated the area.
    wait 3
    goto manufacture_choice

scene plasma_choice_two
    > You already have one of these.
    >
    > Would you like to put it back?
    choose I would like to...
        * Yes.
            take plasma gun
            forget plasma
            > You put it back and consider taking a different one.
            wait 3
            goto plasma_choice_one
        * No.
            > You decide to keep the one you have.
            wait 3
        otherwise
            > You consider your situation.
            wait 3
            goto plasma_choice_two

scene plasma_choice_one
    > Would you like to take one?
    choose I would like to...
        * Take the one labeled "Ultracold Fully Ionized".
            > You take the device labeled "Ultracold Fully Ionized".
            wait 3
            remember plasma bad
            give plasma gun
        * Take the one labeled "Ultracold Partially Ionized".
            > You take the device labeled "Ultracold Partially Ionized".
            wait 3
            remember plasma bad
            give plasma gun
        * Take the one labeled "Thermal Fully Ionized".
            > You take the device labeled "Thermal Fully Ionized".
            wait 3
            remember plasma good
            give plasma gun
        * Take the one labeled "Thermal Partially Ionized".
            > You take the device labeled "Thermal Partially Ionized".
            wait 3
            remember plasma bad
            give plasma gun
        * Take the one labeled "Non-Thermal Fully Ionized".
            > You take the device labeled "Non-Thermal Fully Ionized".
            wait 3
            remember plasma bad
            give plasma gun
        * Take the one labeled "Non-Thermal Partially Ionized".
            > You take the device labeled "Non-Thermal Partially Ionized".
            wait 3
            remember plasma bad
            give plasma gun
        * Take none of them.
            > You decide not to take any of the devices.
            wait 4
        otherwise
            > Dang, these gadgets are cool.
            wait 3
            goto plasma_choice_one

scene research_hallway
    art corridor
    > You walk down the corridor to your right.
    wait 3
    > As you walk you notice a screen displaying a message.
    wait 3
    > This is what it reads:
    wait 3
    call notice
    > As you walk, you notice a number of doors on either side of the corridor.
    wait 3
    > You soon reach the end of the corridor, which is just a blank white wall.
    wait 6
    goto research_doors

scene research_doors
    backdrop corridor
    > What would you like to do?
    choose I would like to...
        * Investigate the rooms.
            goto search_research_rooms
        * Head back to the entrance room.
            goto walk_back_science
        otherwise
            > You consider your options.
            goto research_doors

scene search_research_rooms
    > You begin trying many of the doors you've passed by, but most are locked.
    wait 5
    > They seem to be mechanical locks too, so the gadget Margaret gave you is no use.
    wait 5
    > Fortunately, the very last door you try clicks open when you turn the handle.
    wait 6
    > You step inside.
    wait 3
    art living_plank
    > Upon entering you notice a plank of wood surrounded by a plethora of machines.
    > There are tubes stuck into it, and monitors buzzing behind it.
    > Most noticeably, the plank is glowing and pulsating with a soft light at irregular intervals.
    > Almost like something struggling to breathe.
    wait 12
    > There is a desk in the back corner of the room.
    wait 3
    > On it are many papers with lines of math you do not understand.
    wait 3
    > However, one paper seems to be text, followed by writing.
    wait 3
    > This is what it says:
    wait 3
    page alexandra as letter_to_try
    art binary
    > Dr. Try, I couldn't agree more.
    > For the sake of urgency I am opting to write out to you instead of encoding my message.
    > There is no hope to undo our mistakes.
    > Details are in the box. Cabinet 306.
    > Our research here will be destroyed by the department after this year.
    > But it is still out there.
    > I have devised a plan.
    > Find it at the design...
    > Code: FINALE
    > It will appear.
    > Pass the code along to any that will aid us.
    read Press enter when you're done reading.
    mark finale note
    > You put the paper back.
    wait 3
    > You feel as though you have properly investigated the area.
    > You head back to the main room.
    wait 6
    goto research_base_main_room_choice

scene ops_hallway
    art corridor
    > You walk down the corridor in front of you.
    wait 3
    > As you walk you notice a screen displaying a message.
    wait 3
    > This is what it reads:
    wait 3
    call notice
    > You keep walking until you reach a set of doors on each side of the corridor.
    wait 3
    > They are at the end of the path, and the wall in front of you is a blank, white wall.
    wait 3
    > Both of the doors have electronic locks, but you can open them with the gadget Margaret gave you.
    wait 4
    goto ops_doors

scene ops_doors
    backdrop corridor
    > What would you like to do?
    choose I would like to...
        * Enter the door to your left.
            > You head into the door to your left.
            wait 3
            goto ops_office
        * Enter the door to your right.
            > You head into the door to your right.
            wait 3
            goto cabinet_room
        * Head back to the entrance room.
            goto walk_back_science
        otherwise
            > What on Earth is going on here?
            goto ops_doors

scene ops_office
    art ops_office
    > Before you is a room with rows of computers, with a large monitor on the wall across from you.
    wait 3
    > What would you like to do?
    choose I would like to...
        * Investigate the room.
            goto search_ops_office
        * Head back outside the room.
            goto leave_ops_room
        otherwise
            > You consider your options.
            goto ops_office

scene search_ops_office
    > You begin to look around the room.
    wait 3
    > It seems to be the base of operations for this building.
    > There are tons of desks. It is overwhelming.
    wait 7
    > Unfortunately, it seems that it has, for the most part, been cleared out.
    > There is hardly a single document left in the room.
    wait 6
    > As you are about to finish your search, you find one document bunched up in a wastebasket.
    wait 4
    call ops_message_one
    > You decide to head back outside the room, as you feel as though you have properly investigated the room.
    wait 5
    > You are now back outside the room.
    wait 3
    goto ops_doors

scene ops_message_one
    > This is what it reads:
    page report as letter_to_mary
    art letterhead
    > 11/03/2004
    > Director Mary,
    > Alexandra G. has been writing secret messages to Dr. Try more frequently.
    > I believe that G. has somehow been led to believe that she will be killed.
    > I do not know more details yet.
    > I am working to discover more. Will report back soon.
    > And as far as Dr. Try is concerned, I believe he is not in agreement with G.
    >
    > ~Dr. Goznel
    > DENDROLOGY BIOENGINEERING PROJECT ASSISTANT SUPERVISOR
    >
    > P.S. It may be possible that they are aware of how to destroy our accomplishment.
    > This would prove most problematic.
    > I have hidden that file in cabinet No. 094.
    read Press enter when you're done reading.

scene cabinet_room
    art cabinets
    > Before you are rows upon rows of filing cabinets.
    wait 3
    goto advanced_cabinet

scene advanced_cabinet
    backdrop cabinets
    > The rows of cabinets seem endless. They are numbered 001 to 500.
    wait 3
    > What would you like to do?
    choose I would like to...
        * Check a cabinet.
            goto choose_cabinet
        * Do something else.
            goto leave_ops_room
        otherwise
            goto advanced_cabinet

scene choose_cabinet
    > Which cabinet would you like to check?
    > (Input the cabinet number, such as '001')
    ask I would like to check...
        when 306
            > You approach the filing cabinet.
            wait 3
            goto cabinet_306
        when 094
            > You approach the filing cabinet.
            wait 3
            goto cabinet_094
        when blank
            goto choose_cabinet
        when odd
            > The cabinet is locked.
            wait 3
            goto advanced_cabinet
        otherwise
            > Nothing inside interests you.
            wait 3
            goto advanced_cabinet

scene cabinet_306
    > The cabinet contains a single memo.
    >
    > This is what it says:
    wait 6
    page report as memo
    > Mrs. G.,
    > I have looked into your request.
    > I regret to inform you that it is impossible to destroy it.
    > Excluding methods that are beyond reason.
    > We will quarantine the area post-shutdown.
    read Press enter when you're done reading.
    > You put the memo back and consider your next move.
    wait 3
    goto advanced_cabinet

scene cabinet_094
    > The cabinet contains a ripped document.
    > It seems to be an excerpt from a larger report.
    >
    > This is what it says:
    wait 8
    page report torn as ripped_report
    > The transition between a fully ionized plasma and a partially ionized plasma, and vice versa, is often discontinuous. When the input energy to the plasma increases gradually, the degree of ionization jumps suddenly from a fraction of 1 percent to full ionization.
    > Under certain conditions, the border between a fully ionized and a weakly ionized plasma is very sharp.
    > Therefore, an exposure to the fully ionized plasma would result in significant decay.
    > Within fifty seconds, complete destruction is to be expected of a partially ionized target, which would include X443F1.
    > To this end, we have newly developed a thermal plasma based on the forced constricted type plasma jet generator.
    > Fully ionized, this plasma will result in the eradication of the target.
    read Press enter when you're done reading.
    > You put the document back and consider your next move.
    wait 3
    goto advanced_cabinet

scene walk_back_science
    > You head back to the main area of the building.
    wait 3
    > You soon make it back.
    wait 3
    goto research_base_main_room_choice

scene leave_ops_room
    > You decide to walk out of the room.
    wait 3
    > You are now back outside the room.
    wait 3
    goto ops_doors
