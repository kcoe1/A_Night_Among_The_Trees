# The bus stop, the nap and the chase to the creek

scene first_night
    if endings = 0
        > You are waiting for the bus after a long day of work.
        > The bus stop is empty except for you. Everyone else left work long ago.
        > But you closed the factory up for the winter, and now you wait alone.
        wait 10
        > The road is empty.
        if marked electricity
            art bus_stop_lit
        else
            art bus_stop
        wait 3
        > There is no bus in sight. The schedule says two should have come by now, yet no bus has traveled by.
        > The bus stop has a schedule and bench for you to rest on.
        if not marked electricity
            > The bus stop is supposed to be illuminated by a streetlight, but it isn't on.
            > Given the remote location, the light is powered by the factory generator, but the factory is closed.
        else
            > The bus stop is illuminated by a streetlight, allowing for an oasis of light in the dark.
            > Given the remote location, the light is powered by the factory generator.
        wait 8
        > To your north is the road leading to the lumber factory where you work.
        > And to the east and west of you is a road stretching far beyond what your eyes can see.
        > And surrounding all else...
        wait 8
        music forest loop
        > The Woods.
        wait 8
    else
        > You are waiting for the bus after a long day of work.
        > The bus stop is empty except for you. Everyone else left work long ago.
        > But you closed the factory up for the winter, and now you wait alone.
        >
        > The road is empty.
        if marked electricity
            art bus_stop_lit
        else
            art bus_stop
        > There is no bus in sight. The schedule says two should have come by now, yet no bus has traveled by.
        > The bus stop has a schedule and bench for you to rest on.
        if not marked electricity
            > The bus stop is supposed to be illuminated by a streetlight, but it isn't on.
            > Given the remote location, the light is powered by the factory generator, but the factory is closed.
        else
            > The bus stop is illuminated by a streetlight, allowing for an oasis of light in the dark.
            > Given the remote location, the light is powered by the factory generator.
        >
        > To your north is the road leading to the lumber factory where you work.
        > And to the east and west of you is a road stretching far beyond what your eyes can see.
        > And surrounding all else...
        music forest loop
        > The Woods.
    goto bus_stop

scene bus_stop
    if marked electricity
        backdrop bus_stop_lit
        mood streetlight
    else
        backdrop bus_stop
        mood bus_stop
    if marked electricity and not marked lamp notice
        > As you return to the bus stop you notice the streetlight is now on.
        mark lamp notice
        wait 2
    count steps = 0
    > What would you like to do?
    > The trees demand that you answer with a single number.
    choose I would like to...
        * Wait for the bus.
            wait 1
            goto wait_for_bus
        * Take a nap on the bench.
            wait 1
            goto nap_time
        * Walk down the road to the east.
            wait 1
            goto walk_to_gift_shop
        * Walk down the road to the west.
            wait 1
            goto rockslide
        * Walk towards the lumber factory.
            wait 1
            goto factory_outside
        * Walk into the woods.
            wait 1
            > You walk north into the woods.
            wait 3
            goto woods
        * Check the items you have.
            > You check to see what you have.
            list items
            wait 3
            goto bus_stop
        otherwise
            > The trees are not pleased...
            goto bus_stop

scene wait_for_bus
    count waits = 0
    goto keep_waiting

scene keep_waiting
    count waits + 1
    if waits > 4
        goto midnight_bus_arrives
    > You wait for the bus.
    wait 8
    > It doesn't seem like it's coming.
    wait 3
    > What would you like to do?
    choose I would like to...
        * Wait some more.
            goto keep_waiting
        * Reconsider your options.
            > You realize the bus isn't coming.
            goto bus_stop

scene midnight_bus_arrives
    > You wait for the bus.
    wait 8
    art headlights
    > Dark purple headlights appear on the horizon.
    wait 3
    if not marked Mbus
        > A bus you've never seen before rolls up to the bus stop.
    else
        > The Midnight Bus rolls up to the bus stop.
    > The design on its side reads "The Midnight Bus".
    wait 3
    art midnight_bus
    wait 2
    > Its doors roll open, inviting you in.
    > But you cannot see the inside, it's pitch black.
    wait 3
    mark bus
    > What would you like to do?
    choose I would like to...
        * Board the midnight bus.
            mark Mbus
            > You step onboard, and the doors close behind you.
            wait 3
            > As soon as you step onboard you can suddenly see the interior, as if you crossed a threshold into another world.
            wait 6
            goto midnight_bus
        * Wait for the REAL bus.
            > This is not your bus. You wait for it to go along its way.
            wait 3
            goto let_it_pass

scene let_it_pass
    > You wait for the bus.
    wait 8
    > Your bus REALLY doesn't seem to be coming.
    wait 3
    > What would you like to do?
    choose I would like to...
        * STILL continue to wait for your bus.
            goto wait_forever
        * Reconsider your options.
            > You realize the bus isn't coming.
            goto bus_stop

scene wait_forever
    > You are steadfast. You are not moving from this spot until your bus comes.
    wait 3
    > And wait you do. You wait countless hours for your bus, but it never arrives.
    > You collapse due to dehydration. But you die peacefully knowing one day...
    wait 6
    > the bus will come.
    wait 3
    die 7

scene nap_time
    > You rest your head on the cold, metal bench.
    > Closing your eyes, you try to not imagine all the horrors that could be lurking in the woods.
    art blackout
    > You manage to fall asleep.
    wait 8
    > You open your eyes after some time, still tired despite your slumber.
    wait 4
    > A shadowy figure stands across the road from you.
    wait 4
    art figure_across_road
    wait 3
    > They were not there when you fell asleep.
    wait 3
    > They stand motionless. You are unable to make out any of their details.
    > But their eyes seem to study every inch of your body, sending a shiver down your spine.
    wait 5
    if not marked figure
        mark figure
        goto nap_choice
    else
        art hatchet
        > They throw a hatchet straight at your head with lightning speed!
        > It seems they weren't pleased you ran away...
        wait 5
        die 11

scene nap_choice
    > What would you like to do?
    choose I would like to...
        * Ignore them.
            > You ignore their presence, hoping they go away.
            goto chased
        * Approach them.
            > You walk towards the figure.
            wait 3
            art figure_close
            > You're steps away from them, when suddenly they raise their staff and swing at your head, making contact.
            goto wake_in_cabin
        * Say something to them.
            > You shout at them, "Hey, who are you?"
            wait 3
            > They do not reply.
            wait 3
            > You start walking towards them.
            wait 3
            > "I don't want any trouble," you shout.
            wait 3
            > They do not reply.
            wait 3
            > "If you think you can jump me you got another thing-"
            art figure_close
            > But before you can finish, they rush towards you, raising their staff.
            wait 4
            > They swing at your head, making contact.
            goto wake_in_cabin
        * Run away.
            > You turn and run from them.
            goto chased
        otherwise
            > The figure stands still.
            wait 3
            goto nap_choice

scene chased
    wait 3
    art figure_close
    > They begin approaching you, gaining speed with each step.
    mood danger
    music suspense once
    wait 3
    art woods
    > You run for your life, running as fast as you can.
    wait 3
    > But they're gaining on you.
    wait 2
    music forest once
    goto chased_choice

scene chased_choice
    > What would you like to do?
    choose I would like to...
        * Stop and allow them to reach you.
            art figure_close
            > You stop, and within moments they are upon you.
            wait 3
            > Suddenly, they raise their staff and swing at your head, making contact.
            goto wake_in_cabin
        * Keep running!
            > You run like your life depends on it. And perhaps it does.
            wait 3
            goto log
        otherwise
            goto too_slow

scene log
    art log
    > As you run, a large log blocks your path.
    wait 3
    > What would you like to do?
    choose I would like to...
        * Jump over the log.
            > You swiftly jump over the log, hoping to gain some distance between you and the shadowy figure.
            wait 3
            art woods_figure
            > But they jump over it too.
            wait 3
            goto creek
        * Run around the log.
            > You try to run around the log, but the ground is wet and muddy.
            wait 3
            art figure_close
            > You slip and fall. Within moments the figure stands over you.
            wait 3
            > Suddenly, they raise their staff and swing at your head, making contact.
            goto wake_in_cabin
        otherwise
            goto too_slow

scene creek
    art creek
    mood creek
    > You keep running and come upon a creek, darkened by night sky.
    wait 3
    > You cannot see the bottom.
    wait 3
    > What would you like to do?
    choose I would like to...
        * Run straight through the creek.
            > You run straight through the creek.
            > Fortunately, the creek is shallow and the current is weak.
            wait 3
            solve 1
            > You safely make it to the other side.
            > You turn back, and the figure has stopped at the edge of the creek.
            wait 3
            art figure_at_creek
            wait 3
            art woods
            > You lose sight of them.
            > And you suddenly realize you are lost among the trees.
            goto woods
        * Hop across the rocks.
            > You try to hop across the rocks scattered across the creek.
            > But they are wet and slippery, and you fall straight in.
            wait 3
            > You hit your head on a rock, and you lay facedown in the water.
            > Unconscious, you drown lost in the woods.
            > Never to be found.
            wait 5
            die 1
        * Stop and allow the shadowy figure to reach you.
            > You stop at the creek, unsure of its misty waters.
            art figure_close
            > And the figure is soon upon you.
            wait 3
            > Suddenly, they raise their staff and swing at your head, making contact.
            goto wake_in_cabin
        otherwise
            goto too_slow

scene wake_in_cabin
    wait 3
    art blackout
    > You fall unconscious.
    fadeout 3
    wait 5
    goto shadow_convo

scene too_slow
    > Your indecisiveness has allowed them to reach you.
    wait 3
    > There is no running away now.
    art figure_close
    > They are upon you.
    wait 3
    > Suddenly, they raise their staff and swing at your head, making contact.
    goto wake_in_cabin
