# The figure's cabin

scene shadow_convo
    wait 6
    music cabin loop volume 0.3
    > You wake up in an old shack, sitting at a table.
    wait 3
    > The shack is dimly lit, creaking and moaning with every light breeze.
    mark cabin
    wait 3
    > The figure sits across from you.
    wait 3
    art cabin
    wait 3
    > What would you like to do?
    choose I would like to...
        * Wait and see what they want.
        * Try to run away.
            goto cabin_door_locked
        otherwise
            > It is not kindly of a guest to not respond appropriately...
            > You must now see what they want from you.
            wait 3
    > They give you a bowl of slop.
    > It seems they want you to eat it.
    wait 3
    art slop
    wait 3
    > It does not look tasty.
    goto slop

scene slop
    > What would you like to do?
    choose I would like to...
        * Eat the suspicious slop.
        * Refuse the meal.
            > You refuse to eat the generous meal.
            wait 1
            goto figure_strikes
        otherwise
            > You refuse to eat the generous meal.
            wait 1
            goto figure_strikes
    > You pick up a spoonful of the slop. It's sticky, oozing from all sides of the spoon.
    > It is a dark purple color, with black chunks floating in it.
    wait 5
    > A bubble bursts from the slop, and some lands on your hand.
    > It stings and irritates your skin.
    wait 5
    > Do you still eat the slop?
    choose I would like to...
        * Eat the slop.
        * Put the spoon down and politely decline.
            > You refuse to eat the generous meal.
            wait 1
            goto figure_strikes
        otherwise
            > You refuse as nicely as you can.
            wait 3
            goto figure_strikes
    > You bring the spoon to your mouth and take in a hearty serving of slop.
    wait 5
    > It tastes like syrupy gasoline. You feel like you're about to throw up.
    > But you manage to gulp it down.
    wait 5
    > What would you like to do?
    choose I would like to...
        * Say, "Thank you for the meal."
        * Eat another spoonful.
            > You scoop another spoonful of the slop, and eat it.
            wait 3
            > It is worse than before. You cannot help but throw up all over the table.
            wait 3
            > The figure slams down its feet, kicking their chair back, and stares down at you.
            wait 3
            > They take their staff and swing at you in one swift motion, striking you across the head.
            wait 3
            > You again fall unconscious. You are never found.
            wait 3
            die 3
        * Do nothing.
    > The figure says nothing.
    wait 3
    solve 3
    > They get up and go into the connecting room. You are now alone.
    wait 3
    art cabin_empty
    wait 3
    > The room is fairly empty. There is a table in the middle, and a light overhead.
    > There is a window on the left wall.
    > The door leading outside is behind you, and the door leading to the other room is right in front of you, behind the table.
    > Additionally, there is some equipment in the corner to your right.
    wait 8
    goto alone_in_the_cabin

scene alone_in_the_cabin
    backdrop cabin_empty
    > What would you like to do?
    choose I would like to...
        * Try to escape through the door.
            art cabin_door
            > You try to open the door, but it's locked.
            wait 3
            goto alone_in_the_cabin
        * Try to escape through the window.
            art cabin_window
            > You go over to the window. It is old and rusted.
            > You try to get it open, but it's stuck.
            wait 3
            > What would you like to do?
            choose I would like to...
                * Try to force it open.
                    art cabin_window_open
                    > You manage to force the window open, slamming up with a thud.
                    wait 3
                    > You can hear the mysterious figure heading for the room.
                    wait 3
                    solve 2
                    solve 5
                    > You quickly launch yourself out of the cabin, running as fast as you can.
                    art figure_in_doorway
                    > You look back and see the figure standing in the doorway of the cabin, But they're not chasing you.
                    wait 3
                    art woods
                    > After a few minutes you feel safe, and finally take a breath.
                    > But you soon realize you're lost in the woods.
                    goto woods
                * Give up and figure something else out.
                    > You step back and rethink your move.
                    goto alone_in_the_cabin
        * Wait for them to return.
            > You sit still, waiting for the figure to return.
            wait 10
            > It doesn't seem they're coming back.
            wait 3
            > What would you like to do?
            choose I would like to...
                * Give up and figure something else out.
                    > You step back and rethink your move.
                    goto alone_in_the_cabin
                * Wait some more.
                    > You continue to wait for the figure to return for a bit longer.
                    wait 10
                    > The door swings back open, and the figure walks back into the room.
                    art cabin
                    > They sit back down in front of you.
                    goto figure_part_two
                otherwise
                    > You mull over your options, but before you can think for too long, The figure steps back into the room, and sits down in front of you.
                    goto figure_part_two
        * Try the door to the other room.
            art cabin_door
            > You approach the door leading to the other room and try the knob.
            wait 3
            > The door easily swings open.
            wait 3
            if has hook
                goto other_room_no_hook
            else
                goto other_room
        * Investigate the equipment.
            > You walk over to the pile of equipment to see if you can find anything.
            wait 3
            if not has softball and not has rope and not has whistle
                > After rummaging about for a bit, you find three items of note.
                wait 3
                goto equipment
            else
                > After rummaging about for a bit, you find two items of note.
                wait 3
                goto equipment_paths
        otherwise
            > You consider your options carefully...
            goto alone_in_the_cabin

scene equipment_paths
    if has softball
        goto equipment_no_softball
    elif has rope
        goto equipment_no_rope
    else
        goto equipment_no_whistle

scene equipment
    art equipment
    > You notice an old softball. It has some strange scratches on it.
    > A long rope is curled up on the floor. Despite the environment, it feels quite sturdy.
    > Additionally, there is a small whistle.
    wait 6
    > Do you pick any of the items up?
    choose I would like to pick up...
        * The softball.
            give softball
            > You pick up the softball. It feels heavy.
            wait 3
            goto alone_in_the_cabin
        * The rope.
            give rope
            > You pick up the rope. You hang it on your shoulder, ready to use it at any time.
            wait 3
            goto alone_in_the_cabin
        * The whistle.
            give whistle
            > You pick up the whistle, unsure of its purpose.
            wait 3
            goto alone_in_the_cabin
        * None of them.
            > You decide to not pick up any of the items and reconsider your options.
            wait 3
            goto alone_in_the_cabin

scene equipment_no_softball
    art equipment_no_softball
    > A long rope is curled up on the floor. Despite the environment, it feels quite sturdy.
    > Additionally, there is a small whistle.
    wait 6
    > Do you pick any of the items up?
    choose I would like to pick up...
        * The rope.
            goto grab_rope
        * The whistle.
            goto grab_whistle
        * Neither of them.
            goto leave_equipment

scene equipment_no_rope
    art equipment_no_rope
    > You notice an old softball. It has some strange scratches on it.
    > Additionally, there is a small whistle.
    wait 6
    > Do you pick any of the items up?
    choose I would like to pick up...
        * The softball.
            goto grab_softball
        * The whistle.
            goto grab_whistle
        * Neither of them.
            goto leave_equipment

scene equipment_no_whistle
    art equipment_no_whistle
    > You notice an old softball. It has some strange scratches on it.
    > A long rope is curled up on the floor. Despite the environment, it feels quite sturdy.
    wait 6
    > Do you pick any of the items up?
    choose I would like to pick up...
        * The softball.
            goto grab_softball
        * The rope.
            goto grab_rope
        * Neither of them.
            goto leave_equipment

scene grab_softball
    give softball
    > You pick up the softball. It feels heavy.
    wait 3
    > Before you can do anything else, the figure comes back into the room.
    goto figure_part_two

scene grab_rope
    give rope
    > You pick up the rope. You hang it on your shoulder, ready to use it at any time.
    wait 3
    > Before you can do anything else, the figure comes back into the room.
    goto figure_part_two

scene grab_whistle
    give whistle
    > You pick up the whistle, unsure of its purpose.
    wait 3
    > Before you can do anything else, the figure comes back into the room.
    goto figure_part_two

scene leave_equipment
    > You decide to reconsider your next move.
    wait 3
    goto alone_in_the_cabin

scene other_room
    art hook_room
    > The figure stands over a sink, filled to the brim with black slop.
    > Rabbits, raccoons, ferrets and other critters hang from the ceiling on hooks, dripping blood onto the wooden floor.
    > Additional hooks hang empty, ready for flesh to hang from them.
    > Moonlight pours in from the window over the sink, the only light source allowing you to see the grotesque scene.
    wait 15
    > The figure doesn't seem to notice you.
    > They have a large coat and a furry hat on, not allowing you to see the details of their body.
    wait 5
    > What would you like to do?
    choose I would like to...
        * Back into the previous room and close the door.
            goto close_the_door_quietly
        * Stand still.
            > You stand still, waiting for the figure to do something.
            wait 3
            > The figure turns towards you.
            wait 3
            > They pick up a hatchet from the sink. It is coated in black slop.
            wait 3
            art hatchet_offer
            > The figure reaches out, seemingly offering the hatchet to you.
            > You stare at the hatchet, and you sense that this is an offer for a new life.
            wait 7
            > What would you like to do?
            choose I would like to...
                * Stand still.
                    goto refuse_hatchet
                * Take the hatchet.
                    goto take_hatchet
                otherwise
                    goto refuse_hatchet
        * Approach the figure.
            > You step towards the figure.
            > The figure does not seem to notice you approach them.
            wait 3
            > What would you like to do?
            choose I would like to...
                * Continue to approach.
                    goto hatchet_to_the_head
                * Step back and reconsider your options.
                    > You step back, unsure if it is the right choice to approach them.
                    > You decide to take in your surroundings again.
                    wait 3
                    goto other_room
                otherwise
                    > You shiver with fear.
                    wait 3
                    > You step back, unsure if it is the right choice to approach them.
                    > You decide to take in your surroundings again.
                    wait 3
                    goto other_room
        * Try to steal one of the hooks.
            > Hooks hang from the ceiling, rusty, cold, and dripping with fresh blood.
            > You reach out, attempting to take one of the hooks off its chain.
            wait 3
            > How do you remove the hook?
            choose I would like to...
                * Slowly, making as little noise as possible.
                    > You slowly and silently lift free the hook from the hanging chain.
                    wait 3
                    > Miraculously, you get it free without alerting the figure.
                    give hook
                    wait 3
                    > You slowly back into the previous room, relieved you managed to take the hook.
                    wait 3
                    goto alone_in_the_cabin
                * Quickly, getting it over with.
                    > You rapidly take the hook off the chain, making it clang in the process.
                    > You turn to back out of the room.
                    wait 3
                    > But the figure noticed you take it.
                    wait 3
                    art hatchet
                    > The figure rushes at you and reveals a hatchet.
                    > Wielding the hatchet, they swing at your head.
                    > It slams into your skull, instantly killing you.
                    wait 3
                    die 2
                otherwise
                    > You don't know how to best approach your thievery, and step back to take in your surroundings again.
                    goto other_room
        otherwise
            > You mull over your options, and take in the scene again.
            wait 3
            goto other_room

scene other_room_no_hook
    art hook_room
    > The figure stands over a sink, filled to the brim with black slop.
    > Rabbits, raccoons, ferrets and other critters hang from the ceiling on hooks, dripping blood onto the wooden floor.
    > Additional hooks hang empty, ready for flesh to hang from them.
    > Moonlight pours in from the window over the sink, the only light source allowing you to see the grotesque scene.
    wait 15
    > The figure doesn't seem to notice you.
    > They have a large coat and a furry hat on, not allowing you to see the details of their body.
    wait 5
    > What would you like to do?
    choose I would like to...
        * Back into the previous room and close the door.
            goto close_the_door_quietly
        * Stand still.
            > You stand still, waiting for the figure to do something.
            wait 3
            > The figure turns toward you.
            > The figure picks up a hatchet from the sink. It is coated in black slop.
            art hatchet_offer
            > The figure reaches out, seemingly offering the hatchet to you.
            > You stare at the hatchet, and you sense that this is an offer for a new life.
            wait 10
            > What would you like to do?
            choose I would like to...
                * Stand still.
                    goto refuse_hatchet
                * Take the hatchet.
                    goto take_hatchet
                otherwise
                    goto refuse_hatchet
        * Approach the figure.
            > You step towards the figure.
            > The figure does not seem to notice you approach them.
            wait 3
            > What would you like to do?
            choose I would like to...
                * Continue to approach.
                    goto hatchet_to_the_head
                * Step back and reconsider your options.
                    > You step back, unsure if it is the right choice to approach them.
                    > You decide to take in your surroundings again.
                    wait 3
                    goto other_room_no_hook
                otherwise
                    > You shiver with fear.
                    wait 3
                    > You step back, unsure if it is the right choice to approach them.
                    > You decide to take in your surroundings again.
                    wait 3
                    goto other_room_no_hook
        otherwise
            > You mull over your options, and take in the scene again.
            wait 3
            goto other_room_no_hook

scene figure_part_two
    > The figure stares at you.
    wait 3
    > They finally speak. "I will now prepare you for harvest."
    wait 5
    > It seems they plan to eat you...
    > Surely killing you in the process.
    wait 3
    > They return to the other room.
    > You can hear them searching for something.
    wait 3
    > What would you like to do?
    choose I would like to...
        * Try to escape through the door.
            goto cabin_door_locked
        * Try to escape through the window.
            art cabin_window
            > You rush over to the window. It is old and rusted.
            > You try to get it open, but it's stuck.
            wait 3
            > What would you like to do?
            choose I would like to...
                * Try to force it open.
                    art cabin_window_open
                    > You manage to force the window open, slamming up with a thud.
                    wait 3
                    > You can hear the mysterious figure heading for the room.
                    wait 3
                    solve 2
                    solve 5
                    > You quickly launch yourself out of the cabin, running as fast as you can.
                    art figure_in_doorway
                    > You look back and see the figure standing in the doorway of the cabin, But they're not chasing you.
                    wait 8
                    art woods
                    > After a few minutes you feel safe, and finally take a breath.
                    > But you soon realize you're lost in the woods.
                    wait 5
                    goto woods
                * Give up and figure something else out.
                    > You don't have time to reconsider your move.
                    > They're back.
        * Wait to be prepared for harvest.
            > You patiently wait for harvest.
            > And soon, they return to the room.
        otherwise
            > You take too long considering your options.
            > They return to the room.
    wait 5
    > They grab you by your shirt and drag you into the backroom.
    > Kicking and squirming, you fail to break free of their grasp.
    wait 3
    art hook_room
    > They lift you up, and slap your upper back into one of the empty hooks.
    wait 3
    > The pain is like nothing you have ever felt. You feel your blood flow down your back as everything becomes blurry.
    wait 3
    > The last thing you see is the figure beam in excitement as your last ember of life fades from you.
    wait 3
    die 5

scene refuse_hatchet
    mood blood
    > You stand still and, in effect, refuse the hatchet.
    wait 3
    art figure_close
    > The figure screams at you, furious that you refused the offer.
    > You have never heard such an unnatural scream before.
    wait 3
    > The figure raises the hatchet and strikes you, instantly killing you.
    wait 3
    die 2

scene figure_strikes
    art figure_close
    mood blood
    > The figure slams down its feet, kicking their chair back, and stares down at you.
    wait 3
    > They take their staff and swing at you in one swift motion, striking you across the head.
    wait 3
    > You again fall unconscious. You are never found.
    wait 3
    die 2

scene cabin_door_locked
    mood danger
    > You jump up and run for the door.
    > You reach the door and try to turn the knob.
    wait 4
    art cabin_door
    > It's locked.
    wait 3
    art figure_close
    > You turn around and the figure is standing right in front of you.
    wait 4
    > He strikes you with his staff, and you again fall unconscious.
    > You are never found.
    wait 3
    die 2

scene take_hatchet
    mood hunter
    > You take the hatchet. Despite the slop, you feel your grip strengthen around it.
    > The figure motions you to follow them, and you follow.
    wait 5
    music hunter loop volume 0.7
    > You hunt with the figure for the rest of your days, living off slop cooked from the animals you kill.
    wait 6
    > You never do get a good look at the figure, as you soon become completely infatuated with the hunt, not caring about their appearance.
    wait 6
    goto hunter_ending

scene hatchet_to_the_head
    mood blood
    > You continue to approach, when suddenly the figure turns towards you.
    wait 3
    art hatchet
    > They are wielding a hatchet, and swing it at your head.
    > It slams into your skull, instantly killing you.
    wait 3
    die 2

scene close_the_door_quietly
    > You step back slowly, trying to not make any sudden moves.
    > You gingerly close the door.
    wait 3
    > You let out a breath, now back in the front room.
    goto alone_in_the_cabin
