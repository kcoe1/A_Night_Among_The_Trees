# The last stand with Margaret

scene back_to_margaret
    music rain loop
    > A light drizzle has started since you've been inside.
    wait 5
    > You climb up the fence and swing yourself over.
    wait 3
    > Using the bus compass, you make your way back to The Lonely Beaver.
    wait 3
    > As you walk, you think about all the events that have happened tonight.
    > Ms. Ravenlock in that mansion at the end of the road...
    > The Midnight Bus...
    > The mysterious figure, who turned out to be Margaret, the paranormal researcher...
    > The factory you work at and what its true purpose is...
    > The rockslide and its true cause...
    > The friendly dog who lives deep in the woods...
    > And now a secret research base...
    > If anything, tonight has been eventful.
    wait 3
    read Press enter when you're ready.
    goto meet_margaret_again

scene meet_margaret_again
    > You step out of the woods and onto the road.
    wait 3
    > You make your way to The Lonely Beaver.
    wait 2
    art gift_shop_street
    wait 2
    > As you approach the gift shop, Margaret comes out to meet you carrying an axe.
    wait 2
    art figure_unmasked_7
    wait 2
    > "Hey! What did you find at the research base?"
    wait 3
    > "Did you find anything to destroy that monster?"
    wait 3
    if remembers plasma
        > You show Margaret the plasma gun you found.
        wait 3
        > "I sure hope that thing works. Only one way to find out."
    else
        > You let Margaret know you did not bring anything from the base.
        wait 3
        > "Shoot, that's probably not good..."
        wait 3
        > "Well we have to try to destroy it regardless."
        wait 3
        > "We'll just hope for the best."
    wait 3
    > "Ok, so this is the plan I came up with."
    wait 3
    > "We'll head into the woods and stay near the campfire."
    wait 3
    > "I'll start chopping nearby trees with this axe."
    wait 3
    > "That will lure it to us."
    wait 3
    if remembers plasma
        > "Once it appears you'll run up and spray the plasma on it."
        wait 3
        > "Assuming that stuff works, it'll be down in no time."
        wait 3
        > "And we just keep going at it until it's gone."
        wait 3
    else
        > "Once it appears I will distract it by making a lot of noise."
        wait 3
        > "You will then sneak around it and try to climb up it."
        wait 3
        > "Once you reach the main section of it, use this axe to start chopping at it."
        wait 3
        > "Hopefully you will eventually wound it enough that it falls, and then I can"
        > "take a turn chopping at it."
        wait 7
        > "We will keep going at it until it's nothing more than woodchips."
    wait 3
    > "So, are you ready to do this thing?"
    wait 3
    goto are_you_ready

scene are_you_ready
    choose Am I ready?
        * Yes.
            goto ready
        * No.
            > It's now or never.
            wait 2
            goto are_you_ready

scene ready
    music footsteps loop
    > You and Margaret head into the woods to prepare.
    wait 5
    music rain loop
    art woods_campfire
    > You arrive at the campfire. Margaret turns to face you.
    wait 3
    > "Ok, we'll wait here for it."
    wait 3
    > "I'll start chopping at a tree."
    wait 3
    > "It shouldn't be long..."
    wait 3
    music chopping loop
    art margaret_chopping
    > Margaret heads over to a large, healthy tree and swings at it with her axe.
    wait 3
    > The clouds intensify overhead, growing darker with each swing of Margaret's axe.
    wait 3
    music thunder loop
    wait 3
    > The sky is dark.
    wait 3
    > The leaves rustle with the wind.
    wait 3
    > The rain is pouring.
    wait 3
    mood danger
    music chase once volume 1
    > A towering figure comes into view behind the trees.
    wait 3
    art monster_in_rain
    wait 2
    > It can only be described as a giant, moving tree.
    wait 3
    > Margaret yells at you.
    wait 4
    > "THIS IS IT!"
    wait 3
    if remembers plasma
        goto plasma_fight
    else
        goto forgone_fight

scene plasma_fight
    > The tree is lumbering towards Margaret.
    wait 3
    > Running up to the tree, you take out your plasma gun and aim.
    wait 3
    art plasma_gun
    > As you turn it on, a screen labeled 'ENERGY BAR' lights up.
    > You yell out to Margaret that it's not charged up.
    wait 3
    > "You've got to be kidding me! You didn't charge it??"
    wait 3
    > The tree is nearly upon you.
    wait 3
    > "There's no time! We need to go!"
    wait 3
    > Margaret runs to you and grabs your hand, pulling you away from the tree.
    wait 2
    art run
    wait 2
    goto final_run

scene final_run
    > The tree is chasing you with furious speed.
    > You'll have to make decisions very quickly.
    wait 5
    goto chase_with_margaret_1

scene forgone_fight
    > The tree is lumbering towards Margaret.
    wait 3
    > "Here, catch this! Go chop that thing up!"
    wait 3
    > Running towards the tree, you reach out your hand to catch the axe.
    wait 3
    > Margaret tosses it at you, but just at that moment you slip and fall!
    wait 3
    art hatchet
    > The blade of the axe lands straight down on your neck, instantly killing you.
    wait 2
    die 19

scene chase_with_margaret_1
    art tree_ahead
    > You look ahead and see you and Margaret are running straight at a tree.
    > Do you veer left or right?
    choose I veer... within 4
        timeout
            > You take too long deciding and slam straight into the tree with Margaret.
            wait 3
            art stomp
            > The moving tree catches up and stomps down, instantly killing both of you.
            wait 3
            die 13
        * Left.
            > You veer left.
            wait 3
            > But the moving tree naturally leans left and gains on you and Margaret.
            wait 2
            art stomp
            > The moving tree slams its body down, instantly killing both of you.
            wait 3
            die 13
        * Right.
            > You veer right.
            wait 3
            > The moving tree naturally leans left and slows down to turn right.
            wait 3
            > You and Margaret gain some ground, but it's hot on your trail.
            wait 3
            goto chase_with_margaret_2
        otherwise
            > You and Margaret slam straight into the tree.
            wait 3
            art stomp
            > The moving tree catches up and stomps down, instantly killing both of you.
            wait 3
            die 13

scene chase_with_margaret_2
    > The plasma gun is still warming up...
    >
    > You and Margaret keep running as fast as you can.
    wait 2
    art woods_wolves
    wait 2
    > You see that you're heading straight towards some wolves!
    wait 3
    > Do you run towards the wolves or find another path?
    choose I would like to... within 5
        timeout
            > You take too long deciding and the moving tree catches up to you and Margaret.
            wait 3
            art stomp
            > It raises its foot and stomps on you, instantly killing both of you.
            wait 3
            die 13
        * Run towards the wolves.
            > You run straight at the wolves.
            wait 3
            > As you run towards them they see the moving tree right behind you.
            wait 3
            art wolves_scared
            wait 2
            > Their eyes grow wide with fear and they run away!
            wait 3
            > And you and Margaret keep running without slowing down to turn directions.
            wait 3
            goto chase_with_margaret_3
        * Find another path.
            > You look around for a different way to run to avoid the wolves.
            wait 3
            > The only feasible path is awfully muddy, yet you yank Margaret and still run down it.
            wait 3
            > As you run you hit an exceptionally slippery mud puddle and you both fall face first.
            wait 3
            > Before either of you can get up the moving tree is upon you.
            art stomp
            > It slams its body down, instantly killing both of you.
            wait 3
            die 13
        otherwise
            > You and Margaret take too long to decide and accidentally slam into a tree.
            wait 3
            art stomp
            > The moving tree catches up and stomps down, instantly killing both of you.
            wait 3
            die 13

scene chase_with_margaret_3
    backdrop run
    > The moving tree starts gaining on you both...
    wait 3
    > And the plasma gun is still warming up. It's a little over halfway.
    wait 3
    > Each stomp shakes the ground, making it hard to run.
    wait 3
    > "Woof woof woof!"
    wait 2
    art dog
    wait 2
    > The dog you met jumps out from behind the trees!
    wait 3
    > "Grrrrrr ruff ruff!"
    wait 3
    > The dog barks loudly, distracting it momentarily.
    > Allowing you and Margaret to gain some much needed ground.
    wait 5
    > You turn back and see the moving tree kick the dog with its huge trunk of a foot.
    > The dog is sent flying, hitting a tree and falling to the ground, not moving.
    wait 6
    > You and Margaret keep running. But the tree is back to chasing you.
    wait 3
    goto chase_with_margaret_4

scene chase_with_margaret_4
    art cliff
    > You look ahead and see a steep cliffside stretching out in front of you and Margaret.
    wait 3
    > It's about 11 feet high.
    wait 3
    > What do you do??
    choose I would like to... within 5
        timeout
            > You take too long deciding and the moving tree catches up to you and Margaret.
            wait 3
            art stomp
            > It raises its foot and stomps down, instantly killing both of you.
            wait 3
            die 13
        * Try to climb the cliff.
            > You try to find a rock, or a branch, or anything to climb it.
            > But it's to no avail.
            wait 3
            art stomp
            > The moving tree catches up to and stomps on you, killing both of you instantly.
            wait 3
            die 13
        * Use your grappling hook to climb the cliff.
            > You whip out your grappling hook and swing it up.
            wait 3
            > It catches on a rock! You quickly climb up with Margaret.
            wait 3
            > You take a moment to climb up but you make it before the moving tree can get you.
            wait 3
            > You turn back and face the giant tree which is still below the cliff.
            wait 3
            art monster_below_in_rain
            wait 2
            if has camera and has film
                > You take this moment to snap a photo with your camera of the giant, moving tree.
                >
                > But only one. It starts climbing the cliff.
                give photo
                wait 3
            goto fire_plasma_gun
        otherwise
            goto caught_by_tree

scene fire_plasma_gun
    mood plasma
    art plasma_gun
    > You check the plasma gun.
    wait 3
    > Lit up by LED's it reads, 'FULLY CHARGED'.
    wait 3
    > "Now! Use it!!!"
    wait 3
    > You aim the plasma gun right at the moving tree towering before you.
    wait 3
    if remembers plasma good
        solve 19
        art plasma_beam
        > You pull the trigger.
        wait 3
        > The tree rears back and falls to the ground the moment the plasma makes contact with it.
        wait 3
        > You stand at the edge of the cliff, sending a steady stream of blue-hot at the tree.
        wait 3
        > The tree reels in pain, trying to crawl away from its demise.
        wait 3
        > You keep the trigger firmly pressed down.
        wait 3
        > The tree creaks and writhes in obvious pain, its wood disintegrating by the second.
        wait 3
        > "Keep going! It's nearly dead!"
        wait 3
        > The moving tree grabs onto the nearest forest tree, almost hugging it.
        wait 3
        goto final_choice
    else
        art plasma_beam
        > You pull the trigger.
        wait 3
        > No matter how much you spray, it has no effect.
        wait 3
        > "It's no use! We have to go!"
        wait 3
        > However, you and Margaret stalled too long.
        > The tree is already nearly over the cliff.
        wait 3
        art stomp
        > And with one motion, it pulls itself up and slams down on you and Margaret.
        wait 3
        die 13

scene final_choice
    fadeout 3
    wait 3
    music rain loop
    > The tree writhes with each new section of bark you introduce to the plasma.
    wait 3
    goto keep_going

scene keep_going
    mood plasma
    > Do you keep going?
    choose ...
        * Yes.
            > You continue the stream of plasma.
            wait 3
            > You successfully disintegrate its trunks acting as arms and legs.
            wait 3
            > It has stopped moving.
            wait 3
            > You scale down the cliff using the rope from your grappling hook.
            wait 3
            > You launch plasma onto what remains of the moving tree until it is no more.
            wait 6
            > You scale back up the cliff.
            wait 3
            goto for_now
        * No.
            > You stop spraying it with plasma.
            wait 3
            > All that remains is half of its main trunk and one of its 'arms'.
            wait 3
            > It clings to the forest tree and stops moving.
            wait 3
            > "Why did you stop?? We are nearly there!"
            wait 3
            > You look up at Margaret.
            wait 6
            > "Ok. I understand. Let's go."
            wait 3
            goto for_now
        otherwise
            > It writhes in pain.
            goto keep_going

scene for_now
    if marked electricity
        art bus_stop_lit
    else
        art bus_stop
    > Exhausted, you and Margaret return to the bus stop.
    wait 3
    music coastal_drive loop
    wait 6
    mood dawn
    art sunrise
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
    > You kneel down and embrace the dog. Margaret joins you.
    wait 3
    > It's limping its right hind leg, but it still licks you and Margaret all over your face.
    > Gross!
    wait 3
    > "Woof! Woof woof woof!"
    wait 5
    > The bus never did come, but you and Margaret hike through the hills to the other side of the tunnel.
    > A kind driver soon picked you up and you, Margaret, and the dog all headed to your home.
    > You soon arrived home with your new, playful companion and Margaret. You have reached your home safe and sound.
    > You sent in your letter of resignation to the factory the following day.
    if has photo
        > No one would have believed your story if you didn't have photographic proof.
        > Except Margaret, of course.
        > You only managed to show a few friends before the camera went missing one day.
        > You hadn't made copies yet, and you still wonder where it went. You are sure you didn't misplace it.
    else
        > No one believed your story, except Margaret. But that didn't matter, you were alive and that's what counted.
    if has huge diamond
        > You sold the huge diamond you found in that cave and received more money than you ever thought possible.
        > You now live your life in luxury. A nice tradeoff for that harrowing night at least.
    else
        > You found a new job working as a telemarketer. It's not great, but at least it pays the bills.
    >
    > You never came across the Midnight Bus again.
    > Probably for the best. Guess that means you aren't 'truly abandoned'.
    > Overall, an interesting night to be sure.
    > Best of all, you have made two new lifelong friends.
    > However, Margaret left the very next day.
    > Before she left, she told you, "There's more paranormal research to be done."
    > "I'll be heading to Oregon. If it's meant to be, we'll meet again."
    read Press enter when you're done reading.
    goto final_ending

scene final_ending
    call credits
    goto end_of_endings

scene end_of_endings
    > YOU SURVIVED THE NIGHT!!! Congratulations!
    wait 2
    ending 20
    > Thank you for playing this game.
    wait 3
    > Hopefully you now understand what happened in the woods that night.
    wait 3
    > Again, thank you.
    wait 3
    > ~Kieran
    wait 12
    goto main
