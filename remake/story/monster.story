# The chase, alone

scene monster_appears
    silence
    wait 3
    > You realize the woods have grown quiet.
    wait 3
    music wood_creak once volume 0.04
    wait 2
    > What was that...?
    wait 2
    replay
    wait 2
    > It sounded like creaking wood.
    wait 3
    music wood_creak once volume 0.05
    wait 2
    volume 0.1
    replay
    wait 1.9
    volume 0.2
    replay
    wait 1.7
    > It sounds like it's getting closer...
    volume 0.3
    replay
    wait 1.5
    volume 0.4
    replay
    wait 1.3
    volume 0.5
    replay
    wait 1.1
    volume 0.6
    replay
    wait 0.9
    replay
    wait 0.7
    > It sounds like it's extremely close.
    replay
    wait 0.6
    replay
    wait 0.5
    replay
    wait 0.4
    replay
    wait 0.3
    replay
    wait 0.2
    replay
    wait 0.1
    music chase once volume 0.6
    > A towering figure comes into view behind the trees.
    wait 3
    art monster
    wait 2
    > It can only be described as a giant, moving tree.
    wait 3
    > It turns its body, and takes a step towards you.
    wait 4
    art run
    volume 1
    wait 2
    if has bus compass
        > You start running in the direction of the bus stop using your compass.
        wait 3
    > The tree is chasing you with furious speed.
    > You'll have to make decisions very quickly.
    wait 5
    goto chase_1

scene chase_1
    art tree_ahead
    > You look ahead and see you are running straight at a tree.
    > Do you veer left or right?
    choose I veer... within 4
        timeout
            > You take too long deciding and slam straight into the tree.
            wait 3
            art stomp
            > The moving tree catches up and stomps on you, instantly killing you.
            wait 3
            die 13
        * Left.
            > You veer left.
            wait 3
            > But the moving tree naturally leans left and gains on you.
            wait 2
            art stomp
            > The moving tree slams its body down on you, instantly killing you.
            wait 3
            die 13
        * Right.
            > You veer right.
            wait 3
            > The moving tree naturally leans left and slows down to turn right.
            wait 3
            > You gain some ground, but it's hot on your trail.
            wait 3
            goto chase_2
        otherwise
            > You slam straight into the tree.
            wait 3
            art stomp
            > The moving tree catches up and stomps on you, instantly killing you.
            wait 3
            die 13

scene chase_2
    > You keep running as fast as you can.
    wait 2
    art woods_wolves
    wait 2
    > You see that you're heading straight towards some wolves!
    wait 3
    > Do you run towards the wolves or find another path?
    choose I would like to... within 5
        timeout
            goto caught_by_tree
        * Run towards the wolves.
            > You run straight at the wolves.
            wait 3
            > As you run towards them they see the moving tree right behind you.
            wait 3
            art wolves_scared
            wait 2
            > Their eyes grow wide with fear and they run away!
            wait 3
            > And you keep running without slowing down to turn directions.
            wait 3
            goto chase_3
        * Find another path.
            > You look around for a different way to run to avoid the wolves.
            wait 3
            > The only feasible path is awfully muddy, yet you still run down it.
            wait 3
            > As you run you hit an exceptionally slippery mud puddle and fall face first.
            wait 3
            > Before you can get up the moving tree is upon you.
            art stomp
            > It slams its body down, instantly killing you.
            wait 3
            die 13
        otherwise
            > You take too long to decide and accidentally slam into a tree.
            wait 3
            art stomp
            > The moving tree catches up and stomps on you, instantly killing you.
            wait 3
            die 13

scene chase_3
    backdrop run
    if not has bus compass
        > You keep running but soon realize that it's meaningless.
        > You have no way of finding your way out of these woods.
        > You'd basically need a magical compass to do that.
        wait 6
        > You keep running, but the moving tree inevitably catches up to you.
        art stomp
        > And with one big stomp, it ends your life.
        wait 5
        die 13
    > The moving tree starts gaining on you...
    wait 3
    > Each stomp shakes the ground, making it hard to run.
    wait 3
    > If only you had a friend to distract this thing for even the slightest second!
    wait 3
    if not marked friend
        > But you haven't made any friends tonight...
        wait 3
        > The moving tree is right behind you.
        art stomp
        > And with one stomp it crushes you, ending your life.
        wait 4
        die 13
    else
        > "Woof woof woof!"
        wait 2
        art dog
        wait 2
        > The dog you met jumps out from behind the trees!
        wait 3
        > "Grrrrrr ruff ruff!"
        wait 3
        > The dog gets between you and the moving tree, distracting it momentarily.
        > Allowing you to gain some much needed ground.
        wait 5
        > You turn back and see the moving tree kick the dog with its huge trunk of a foot.
        > The dog is sent flying, hitting a tree and falling to the ground, not moving.
        wait 6
        > You keep running. But the tree is back to chasing you.
        wait 3
        goto chase_4

scene chase_4
    art cliff
    > You look ahead and see a steep cliffside stretching out in front of you.
    wait 3
    > It's about 11 feet high.
    wait 3
    > What do you do??
    choose I would like to... within 5
        timeout
            goto caught_by_tree
        * Try to climb the cliff.
            > You try to find a rock, or a branch, or anything to climb it.
            > But it's to no avail.
            wait 3
            if has hook and not has rope
                > You have a hook, but no rope to attach it to.
                > You wouldn't have time to make something even if you did anyways.
                wait 6
            elif has rope and not has hook
                > You have rope, but nothing that can hook onto the cliffside.
                > You wouldn't have time to make something even if you did anyways.
                wait 6
            elif has hook and has rope
                > You have rope, and a hook. You could make something out of this to climb the cliff.
                > But you have no time.
                > If only there was a situation that spurred you to make something before now...
                wait 6
            elif not has hook and not has rope
                > You'd surely need some sort of climbing tool to scale this cliff.
                wait 3
            else
                art stomp
                > The moving tree catches up to and stomps on you, killing you instantly.
                wait 3
                die 13
            art stomp
            > The moving tree catches up to and stomps on you, killing you instantly.
            wait 3
            die 13
        * [has grappling hook] Use your grappling hook to climb the cliff.
            > You whip out your grappling hook and swing it up.
            wait 3
            > It catches on a rock! You quickly climb up.
            wait 3
            > You take a moment to climb up but you make it before the moving tree can get you.
            wait 3
            > You turn back and face the giant tree which is still below the cliff.
            wait 3
            art monster_below
            wait 2
            if not has camera or not has film
                > But only for a moment. It's started climbing the cliff.
            else
                > You take this moment to snap a photo with your camera of the giant, moving tree.
                >
                > But only one. It starts climbing the cliff.
                give photo
                wait 3
            wait 3
            goto chase_5
        otherwise
            goto caught_by_tree

scene chase_5
    backdrop run
    > You run as fast as you can, but the moving tree is gaining ground with each step.
    wait 3
    > It seems the tree will reach you within a matter of seconds.
    wait 3
    if marked electricity
        art bus_stop_lit
        > However, on the horizon, you see the bus stop lit under the streetlamp!
        wait 3
        fadeout 3
        > You reach the bus stop, completely out of breath and collapse on the bench.
        > You close your eyes and let out a breath.
        wait 5
        solve 13
        > You look towards the woods, and see the moving tree shy away from the light of the streetlamp.
        wait 3
        > It lumbers back into the woods.
        wait 3
        goto victory
    else
        art bus_stop
        > However, you finally can see the bus stop!
        wait 3
        > You reach the bus stop, completely out of breath and collapse on the bench.
        >
        > You close your eyes and let out a breath.
        fadeout 3
        wait 5
        > To your horror, when you open your eyes, the moving tree's foot is directly above you.
        wait 3
        > With nothing to deter it from the bus stop, it seems it has no trouble stomping you here.
        art stomp
        > And with one plant of its foot, it squishes you, killing you instantly.
        wait 5
        die 13

scene victory
    > You stay under the sanctuary of the light, relieved you have escaped certain death.
    wait 3
    > You close your eyes.
    wait 3
    > And when you open them again...
    wait 3
    mood dawn
    art sunrise
    music sunrise loop
    > You see the sun coming up.
    wait 3
    > You take in the sunlight, feeling the cold air of the night drift away.
    wait 3
    > "Woof!"
    wait 2
    art dog
    wait 2
    > The dog you met comes out of the woods!
    wait 3
    > You kneel down and embrace the dog.
    wait 3
    > It's limping its right hind leg, but it still licks you all over your face.
    > Gross!
    wait 3
    > "Woof! Woof woof woof!"
    wait 5
    > The bus never did come, but you hike through the hills to the other side of the tunnel and hitchhike from there.
    > You soon arrived home with your new, playful companion. You have reached your home safe and sound.
    > You sent in your letter of resignation to the factory the following day.
    if has photo
        > No one would have believed your story if you didn't have photographic proof.
        > You only managed to show a few friends before the camera went missing one day.
        > You hadn't made copies yet, and you still wonder where it went. You are sure you didn't misplace it.
    else
        > No one believed your story. But that didn't matter, you were alive and that's what counted.
    if has huge diamond
        > You sold the huge diamond you found in that cave and received more money than you ever thought possible.
        > You now live your life in luxury. A nice tradeoff for that harrowing night at least.
    else
        > You found a new job working as a telemarketer. It's not great, but at least it pays the bills.
    >
    > You never came across the Midnight Bus again.
    > Probably for the best. Guess that means you aren't 'truly abandoned'.
    if marked figure
        > Sometimes you wonder if that strange figure you encountered is still out there, claiming victims.
        > You warned the authorities, but they didn't believe your story.
        > And they refused to go check those woods.
    > Overall, an interesting night to be sure. All you know is you won't be going back.
    read Press enter when you're done reading.
    if has photo and not has huge diamond
        goto photo_ending
    elif has huge diamond and not has photo
        goto diamond_ending
    elif has photo and has huge diamond
        goto joyful_ending
    else
        goto safe_ending

scene caught_by_tree
    > You take too long deciding and the moving tree catches up to you.
    wait 3
    art stomp
    > It raises its foot and stomps on you, instantly killing you.
    wait 3
    die 13
