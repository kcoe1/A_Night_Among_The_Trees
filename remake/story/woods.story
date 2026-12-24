# Finding your way through the woods

scene arrive_in_woods
    mood woods
    > You find yourself in the middle of the woods.
    wait 2
    art woods
    wait 2

scene go_left
    > You head to your left.
    music footsteps loop
    wait 3

scene go_right
    > You head to your right.
    music footsteps loop
    wait 3

scene go_straight
    > You venture straight into the woods.
    music footsteps loop
    wait 3

scene go_back
    > You try to walk back the way you came.
    music footsteps loop
    wait 3

scene follow_compass
    art compass
    > You take out your compass and it points you straight back to the bus stop.
    wait 3
    > You reach the bus stop safely.
    wait 3
    goto bus_stop

scene woods
    if not marked woods
        mark woods
    music forest loop volume 0.6
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto lost_4
        * Walk to the right.
            call go_right
            goto lost_2
        * Walk straight ahead.
            call go_straight
            goto lost_3
        * Go back the way you came.
            call go_back
            goto lost_1
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto woods

scene lost_1
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto lost_3
        * Walk to the right.
            call go_right
            goto wolves
        * Walk straight ahead.
            call go_straight
            goto lost_8
        * Go back the way you came.
            call go_back
            goto lost_7
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_1

scene lost_2
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto lost_7
        * Walk to the right.
            call go_right
            goto lost_3
        * Walk straight ahead.
            call go_straight
            goto lost_1
        * Go back the way you came.
            call go_back
            goto wolves
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_2

scene lost_3
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto figure_in_woods
        * Walk to the right.
            call go_right
            goto lost_5
        * Walk straight ahead.
            call go_straight
            goto campfire
        * Go back the way you came.
            call go_back
            goto wolves
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_3

scene lost_4
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto lost_8
        * Walk to the right.
            call go_right
            goto lost_3
        * Walk straight ahead.
            call go_straight
            goto lost_2
        * Go back the way you came.
            call go_back
            goto lost_10
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_4

scene lost_5
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto lost_10
        * Walk to the right.
            call go_right
            goto lost_6
        * Walk straight ahead.
            call go_straight
            goto figure_in_woods
        * Go back the way you came.
            call go_back
            goto wolves
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_5

scene lost_6
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto lost_5
        * Walk to the right.
            call go_right
            goto lost_12
        * Walk straight ahead.
            call go_straight
            goto figure_in_woods
        * Go back the way you came.
            call go_back
            goto cave
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_6

scene lost_7
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto cave
        * Walk to the right.
            call go_right
            goto lost_2
        * Walk straight ahead.
            call go_straight
            goto lost_3
        * Go back the way you came.
            call go_back
            goto lost_5
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_7

scene lost_8
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto journal_page
        * Walk to the right.
            call go_right
            goto lost_9
        * Walk straight ahead.
            call go_straight
            goto wolves
        * Go back the way you came.
            call go_back
            goto lost_7
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_8

scene lost_9
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto lost_4
        * Walk to the right.
            call go_right
            goto lost_7
        * Walk straight ahead.
            call go_straight
            goto lost_11
        * Go back the way you came.
            call go_back
            goto lost_11
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_9

scene lost_10
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto wolves
        * Walk to the right.
            call go_right
            goto lost_12
        * Walk straight ahead.
            call go_straight
            goto figure_in_woods
        * Go back the way you came.
            call go_back
            goto lost_11
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_10

scene lost_11
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto lost_12
        * Walk to the right.
            call go_right
            goto lost_8
        * Walk straight ahead.
            call go_straight
            goto lost_10
        * Go back the way you came.
            call go_back
            goto lost_6
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_11

scene lost_12
    if steps > 7
        goto monster_appears
    count steps + 1
    music forest loop
    call arrive_in_woods
    > What would you like to do?
    choose I would like to...
        * Walk to the left.
            call go_left
            goto figure_in_woods
        * Walk to the right.
            call go_right
            goto lost_9
        * Walk straight ahead.
            call go_straight
            goto cave
        * Go back the way you came.
            if not has metal key
                call go_back
                goto dog
            else
                > As fun as that dog was, you don't have the energy to play with him again.
                count steps - 1
                wait 3
                goto lost_12
        * [has bus compass] Use the bus compass to go back to the bus station.
            goto follow_compass
        otherwise
            > This is a scary situation...
            wait 3
            goto lost_12

scene wolves
    music forest loop
    > You find yourself in the middle of the woods.
    wait 2
    art woods_wolves
    wait 2
    > It seems like you're being watched.
    wait 3
    mood danger
    art wolves
    wait 3
    > Wolves launch at you!
    wait 3
    die 10

scene figure_in_woods
    music forest loop
    > You find yourself in the middle of the woods.
    wait 2
    mood danger
    art woods_figure
    wait 2
    > You see a shadowy figure crouched down amongst the trees.
    wait 3
    if marked figure
        > They spring up, shining a light right at you.
        art hatchet
        > They throw a hatchet straight at your head with lightning speed!
        > It seems they weren't pleased you ran away...
        wait 5
        die 11
    else
        goto nap_choice

scene cave
    music forest loop
    > You find yourself in the middle of the woods.
    wait 2
    art cave
    wait 2
    > You see a cave. Do you go in or turn back?
    choose I would like to...
        * Head in.
            > You head inside the cave.
            wait 3
            mood cave
            art cave_inside
            music cave loop
            goto inside_cave
        * Go back.
            > You decide the cave is too scary.
            > You walk towards where you came.
            wait 3
            goto lost_7
        otherwise
            > This cave sure is scary.
            goto cave

scene inside_cave
    backdrop cave_inside
    > You find yourself in the middle of cave.
    > There seems to be two paths on opposite sides. Do you head left or right?
    choose I would like to...
        * Head left.
            solve 12
            > You head down the path to the left.
            wait 3
            if not has huge diamond
                > Something shiny is in the distance...
                wait 2
                art diamond
                wait 2
                > You find the largest diamond you've ever seen!
                give huge diamond
                > Hopefully you make it back home so you can sell it...
                wait 3
                > You leave the cave with your ticket to the rich life.
                wait 3
                goto cave
            else
                > It's a dead end. You head back to the entrance of the cave.
                wait 3
                goto cave
        * Head right.
            > You head down the path to the right.
            wait 3
            > You see something large in the distance.
            wait 3
            > It looks like...
            wait 2
            art bear
            > A BEAR!
            mood danger
            music bear loop
            wait 3
            > You run as fast as you can away from it.
            wait 3
            > But it hears you and soon catches up to you.
            wait 3
            > You turn to face your demise.
            > The bear bites down on your left hand, ripping it off.
            wait 3
            > It then rips off your right leg.
            > You soon bleed out.
            wait 3
            die 12
        otherwise
            goto inside_cave

scene campfire
    music forest loop
    > You find yourself in the middle of the woods.
    wait 2
    art woods_campfire
    wait 2
    > You notice that someone set up a campfire here.
    wait 3
    > It's clear that it's been a long time since it's been lit.
    wait 3
    if not marked compassHint
        > What would you like to do?
        choose I would like to...
            * Look around.
                > The campfire is in a sorry state.
                wait 3
                > And there doesn't seem to be anyone around.
                wait 3
                art paper_in_tree
                > You notice something is flapping at the top of a tree.
                wait 3
                > But it's too high up.
                wait 3
                > What would you like to do?
                choose I would like to...
                    * Climb up the tree to retrieve it.
                        > You grab onto a low hanging branch and hoist yourself up.
                        wait 3
                        > You reach up to grab onto another branch, and you make it!
                        > You climb onto the next branch.
                        wait 5
                        > You use a knob in the tree to gain some footing for your next reach.
                        wait 3
                        > You reach for the next branch.
                        wait 3
                        > But your foot slips!
                        wait 3
                        > You fall down and land on your feet.
                        wait 3
                        > You somehow survive the fall. But you definitely cannot climb this tree.
                        wait 3
                        if not has softball
                            > You'd probably need something to throw at the object to get it to fall down.
                            wait 3
                        > After such a fail of a climb you decide to head towards where you came.
                        wait 3
                        goto lost_3
                    * [has softball] Throw your softball at it.
                        > You wind up your arm and throw your softball at it.
                        wait 3
                        > It hits the tree and the object stuck in the branches comes floating down.
                        wait 3
                        > Unfortunately, your softball seems to have become stuck at the top of the tree.
                        take softball
                        wait 3
                        > But you can now see it was a piece of paper that has come free.
                        > It floats down to you.
                        wait 5
                        > This is what it reads:
                        wait 3
                        page margaret torn as treetop_page
                        > 12/08/2003
                        > I've waited for the bus every day since Wednesday.
                        > And it still hasn't shown. At least the Midnight Bus comes.
                        > And this compass is useful still at least.
                        > All I had to say to the driver was "I want to come back".
                        > Those exact words I guess. Otherwise he just keeps driving.
                        > I wonder if anyone else has discovered the compass trick.
                        > Paranormal phenomena is so strange haha.
                        read Press enter when you're done reading.
                        > You have surveyed the area fully. You decide to walk back towards where you came.
                        mark compassHint
                        wait 3
                        goto lost_3
                    * Leave it.
                        > You don't bother trying to get the object and walk back towards where you came.
                        wait 3
                        goto lost_3
            * Go back.
                > You walk towards where you came.
                wait 3
                goto lost_7
    else
        > There is nothing more to find here. You walk back towards where you came.
        wait 3
        goto lost_3

scene journal_page
    music forest loop
    > You find yourself in the middle of the woods.
    wait 2
    art woods_page
    wait 2
    > There's something in the grass.
    > It's a page of a notebook.
    wait 3
    > This is what it reads:
    wait 3
    page margaret torn as grass_page
    > 08/10/2003
    > I cannot believe I am still here.
    > I say four months and then I get hooked on researching the paranormal...
    > I haven't been able to ride the bus for a while too.
    > But it seems I can read notebook entries I don't write while riding.
    > So I can at least write my thoughts...
    > These woods aren't that bad.
    > The tree won't come near any light, so it's barely a threat.
    > And I met a really cute dog today.
    > If I recall, to get to him I went straight, right, left, right, back after entering the woods to reach him.
    > I wonder why he hasn't gone insane... he seems to have been here for a while.
    read Press enter when you're done reading.
    > You have surveyed the area fully. You decide to walk back towards where you came.
    wait 3
    goto lost_8

scene dog
    music forest loop
    > You find yourself in the middle of the woods.
    wait 2
    art woods_dog
    wait 2
    > It seems like you're being watched.
    wait 3
    art dog
    wait 2
    > "Woof! Woof woof woof!"
    wait 3
    > A dog runs up and barks at you. They look very friendly!
    wait 3
    > But just as suddenly as it appeared it ran off.
    wait 3
    if has whistle
        > Do you use the whistle to call it back?
        choose I would like to...
            * Yes.
                > You blow into the whistle.
                > You don't hear anything.
                wait 3
                > Yet, the dog comes running back to you!
                wait 2
                art dog
                wait 2
                > "Woof! Woof woof woof!"
                wait 3
                > The dog trots around in a circle.
                wait 3
                > It seems it wants you to play.
                wait 3
                if has plushie
                    > Do you let the dog play with your plushie?
                    choose I would like to...
                        * Yes.
                            > You wave your plushie around.
                            wait 3
                            > The dog's eyes grow wide and they start running in a circle.
                            wait 3
                            > You toss the plushie and the dog sprints after it.
                            wait 3
                            > The dog soon brings it back to you, panting.
                            wait 3
                            > You play catch with the dog for a few minutes.
                            wait 3
                            > You eventually put the plushie away.
                            wait 3
                            > The dog looks at you with a thankful look and trots back into the woods.
                            mark friend
                            wait 3
                            > You had a lot of fun playing with the dog.
                            > You feel like you've made a new friend.
                            > You walk back towards where you came.
                            wait 6
                            > But before you can leave the area, the dog comes trotting back.
                            wait 2
                            art dog_with_key
                            wait 2
                            > It has something on its tongue.
                            wait 3
                            > It seems like the dog wants you to have it.
                            > It's a small, metal key.
                            give metal key
                            wait 3
                            > The dog runs back into the woods.
                            wait 3
                            > You decide to walk back towards where you came.
                            wait 3
                            goto lost_12
                        * No.
                            > You decide to not let the dog play with the plushie.
                            > The dog soon runs back into the woods.
                            > You decide to walk back towards where you came.
                            wait 6
                            goto lost_12
                else
                    > But you don't have anything for a dog to play with.
                    wait 3
                    > The dog soon runs back into the woods.
                    > You decide to walk back towards where you came.
                    wait 4
                    goto lost_12
            * No.
                > You decide to not use the whistle.
                > You walk back towards where you came.
                wait 3
                goto lost_12
    else
        > You don't have anything to call it back.
        > You walk back towards where you came.
        wait 3
        goto lost_12
