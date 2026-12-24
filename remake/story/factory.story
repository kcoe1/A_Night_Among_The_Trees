# The lumber factory

scene factory_outside
    > You walk down the dirt road leading to the factory you work at.
    > An old lumber mill, it's isolated from civilization deep in the woods.
    > The area gets heavy snowfall during the winter, so for a few months out of the year the factory shuts down.
    wait 8
    > The factory comes into view.
    mark factory
    wait 2
    art factory
    wait 2
    if not marked electricity
        > The factory is dark inside.
    else
        > The factory shines a faint glow.
        > You can hear machines humming from inside.
    wait 3
    goto factory_outside_choice

scene factory_outside_choice
    mood factory
    backdrop factory
    music forest loop
    > What would you like to do?
    choose I would like to...
        * Look around the area.
            > The factory is surrounded by woods.
            if not marked electricity
                > It is quiet.
                > The power was shut off, so it is completely dark inside.
            else
                > A faint glow and hum emanates from the factory.
            wait 3
            if not has nightshade flower
                art nightshade
                > You notice a small flower blooming under the moonlight.
                > It seems it is the beautiful nightshade flower!
                wait 5
                > What would you like to do?
                choose I would like to...
                    * Pick up the flower.
                        > You pick up the nightshade flower.
                        give nightshade flower
                        wait 3
                    * Leave the flower alone.
                        > You decide to leave the flower alone.
                        wait 3
            > You feel you have properly surveyed the area.
            wait 3
            goto factory_outside_choice
        * Try to head inside.
            > You approach the door.
            wait 3
            if not marked electricity
                > Usually you would use your keycard to enter, but since the power is off the keycard scanner isn't on.
                > Fortunately, you closed up the factory, and have the key to get in.
                wait 5
            else
                > You swipe your keycard.
                wait 3
            > You unlock the door and head in.
            wait 5
            goto factory_main
        * Head back to the bus stop.
            > You head back to the bus stop.
            wait 3
            > You soon make it back.
            wait 3
            goto bus_stop
        otherwise
            > You consider your options.
            goto factory_outside_choice

scene factory_main
    if marked electricity
        mood machines
        art factory_inside_lit
    else
        mood factory
        art factory_inside
    > The factory's main floor spreads out in front of you.
    > Towering woodworking machines line up in rows.
    > Logs, planks, and other forms of wood fill up the rest of the room.
    wait 5
    > What would you like to do?
    choose I would like to...
        * Go to the manager's office.
            > You head to the manager's office.
            wait 3
            goto manager_office
        * Go to the storage room.
            > You head to the storage room.
            wait 3
            goto storage_room
        * Go to the power room.
            > You head to the power room.
            wait 3
            goto power_room
        * Return to the outside.
            > You head back outside.
            wait 3
            goto factory_outside_choice
        otherwise
            > You consider your options.
            goto factory_main

scene manager_office
    > You approach the manager's office.
    > The manager has always been a mysterious individual. In fact, you don't know if you've ever met them. Let alone been inside their office.
    > The only boss you've ever known is your shift lead.
    wait 8
    art manager_door
    > You reach the door.
    > There is a keypad next to it.
    mark keypad
    if not marked electricity
        > But without power you cannot use it.
        wait 3
        > You head back to the main area of the factory.
        goto factory_main
    else
        wait 3
        goto keypad

scene keypad
    backdrop manager_door
    > What would you like to do?
    choose I would like to...
        * Input the code.
            > The keypad lights up.
            keypad PLEASE ENTER PASSWORD:
                when 1849562
                    > You hear a click.
                    wait 3
                    music manager_office loop
                    > You try the door, and it swings open.
                    wait 3
                    art manager_office
                    > You step inside the manager's office.
                    wait 3
                    > Somewhat surprisingly, it looks like a normal office.
                    > There are a few awards on a shelf to your left.
                    > A large desk with a chair sits in the middle.
                    > And to your right a large window reveals the dark woods outside.
                    wait 10
                    goto inside_manager_office
                otherwise
                    > INCORRECT PASSWORD. PLEASE TRY AGAIN.
                    goto keypad
        * Return to the main area.
            > You return to the main area.
            wait 3
            goto factory_main

scene inside_manager_office
    backdrop manager_office
    > What would you like to do?
    choose I would like to...
        * Check out the trophies.
            art trophies
            > You check out the trophies.
            wait 3
            > There seems to be three awards displayed.
            wait 3
            > "Winter Woodchipper Contest Runner-up 1994"
            >
            > "National Logging Association Award for Environmental Impact 1996"
            >
            > "Department of Energy Assistance in Innovation Award 2002"
            wait 6
            goto inside_manager_office
        * Check out the desk.
            > You check out the desk.
            wait 3
            > On the desk is a stapler, some notepads, and a crumpled up piece of paper.
            wait 3
            > Oh, and a group photo of the factory's employees!
            > But it seems to be from a while ago. You only recognize two faces.
            wait 5
            > There are three drawers on the right side of the desk.
            wait 3
            goto desk
        * Check out the window.
            > You look out the window.
            wait 3
            > It seems like a normal window.
            wait 3
            goto inside_manager_office
        * Return to the main room.
            > You decide to head back to the main room.
            wait 3
            music factory loop
            goto factory_main
        otherwise
            > You feel a bit uneasy being here.
            wait 3
            goto inside_manager_office

scene desk
    backdrop desk
    > What would you like to do?
    choose I would like to...
        * Read the crumpled up piece of paper.
            > You unfold the paper.
            wait 3
            > This is what it reads:
            wait 3
            goto paper_message
        * Open the first drawer.
            > You open the first drawer.
            wait 3
            if not has film
                > Inside is some bubble gum, a packet of tissues, and a roll of film.
                wait 3
                > What do you do?
                choose I would like to...
                    * Take the roll of film.
                        > You take the roll of film.
                        wait 3
                        if has camera
                            > You now have film for your camera!
                            > But you should wait until there's something worth taking a picture of.
                            wait 5
                            > You close the drawer.
                            wait 3
                            goto desk
                        else
                            > You close the drawer.
                            wait 3
                            goto desk
                    * Close the drawer.
                        > You decide to close the drawer.
                        wait 3
                        goto desk
            else
                > Inside is some bubble gum and a packet of tissues.
                wait 3
                > Nothing is really worth taking. You close the drawer.
                wait 3
                goto desk
        * Open the second drawer.
            > You open the second drawer.
            goto empty_drawer
        * Open the third drawer.
            > You try to open the third drawer, but there is a lock on it.
            wait 3
            if has metal key
                > What would you like to do?
                choose I would like to...
                    * [not has remote control] Use the metal key with the drawer's lock.
                        > You put the metal key inside the drawer and try to turn it.
                        wait 3
                        > The drawer unlocks and slides open with ease.
                        wait 3
                        > Inside is what looks like a handmade remote control.
                        wait 3
                        > It only has two buttons: "Open" and "Close".
                        wait 3
                        > You take the remote and close the drawer.
                        wait 3
                        give remote control
                        goto desk
                    * [has remote control] Use the metal key with the drawer's lock.
                        > You open the drawer.
                        goto empty_drawer
                    * Reconsider opening the drawer.
                        > You decide to not open the drawer.
                        wait 3
                        goto desk
            else
                > You are unable to open it.
                wait 3
                goto desk
        * Decide to do something else.
            > You decide to do something else.
            wait 3
            goto inside_manager_office
        otherwise
            > You consider your options.
            goto desk

scene paper_message
    page report as supervisor_notice
    art letterhead
    > 09/20/2004
    > ATTENTION TO THE DENDROLOGY BIOENGINEERING PROJECT MATERIALS MANUFACTURING SUPERVISOR:
    >
    > THE DENDROLOGY BIOENGINEERING PROJECT IS HEREBY TERMINATED.
    > ALL COLLECTION AND PROCESSING OF MATERIALS MUST BE CEASED BY 30 NOVEMBER 2004.
    > ALL MANUFACTURING OF MATERIALS MUST BE CEASED BY 31 DECEMBER 2004.
    > ANY RESPONSE TO THIS NOTICE MUST BE SUBMITTED TO THE DENDROLOGY BIOENGINEERING PROJECT ASSISTANT SUPERVISOR.
    > CONFIDENTIALITY OF THE DENDROLOGY BIOENGINEERING PROJECT IS REQUIRED INDEFINITELY.
    read Press enter when you're done reading.
    > You put the paper back where you found it.
    wait 3
    goto desk

scene storage_room
    if marked electricity
        mood machines
    else
        mood factory
    if has gloves
        art storage_room_no_gloves
    else
        art storage_room
    > You look around the storage room.
    if not has gloves
        > There are two items that interest you.
        > Leaning on the wall is an old broom and in the corner is a pair of rubber gloves.
    else
        > Leaning against the wall is an old broom.
    wait 3
    > What would you like to do?
    choose I would like to...
        * Clean up for a little bit using the broom.
            > You pick up the broom and sweep for a bit.
            wait 3
            > The area is much cleaner now!
            wait 3
            goto storage_room
        * [not has gloves] Put on the rubber gloves.
            > You put on the rubber gloves.
            give gloves
            wait 3
            goto storage_room
        * Head back to the main area of the factory.
            > You return to the main area.
            wait 3
            goto factory_main
        otherwise
            > You consider your options.
            wait 3
            goto storage_room

scene power_room
    if marked electricity
        mood machines
        art power_room_on
    else
        mood factory
        art power_room
    > You enter the power room.
    > The power room is filled with electrical equipment you don't understand.
    > But you do know where the switchboard is.
    > A leak has caused the floor to be wet, and many of the electronics are soaked.
    > You're not sure if the power is going to work.
    wait 3
    goto power_choice

scene power_choice
    > What would you like to do?
    if not marked electricity
        choose I would like to...
            * Turn on "MAIN POWER".
                > You grip the switch and swing it up.
                if has gloves
                    wait 3
                    music factory loop
                    mark electricity
                    mood machines
                    count power_starts + 1
                    solve 8
                    art power_room_on
                    > The lights immediately turn on, and you can hear machinery humming.
                    wait 3
                    goto power_choice
                else
                    art electrocuted
                    > Suddenly you feel a large surge of electricity shoot through you.
                    mood surge
                    music electrocution once
                    wait 3
                    > The electrocution stops your heart, and you collapse.
                    wait 3
                    die 8
            * Head back to the main area of the factory.
                > You return to the main area.
                wait 3
                goto factory_main
            otherwise
                > You consider your options.
                wait 3
                goto power_choice
    else
        choose I would like to...
            * Turn off "MAIN POWER".
                > You grip the switch and swing it down.
                wait 3
                music forest loop
                unmark electricity
                mood factory
                art power_room
                > The power is now off.
                wait 3
                goto power_choice
            * Head back to the main area of the factory.
                > You return to the main area.
                wait 3
                goto factory_main
            otherwise
                > You consider your options.
                wait 3
                goto power_choice

scene empty_drawer
    wait 3
    > It's empty.
    wait 3
    > You close the drawer.
    wait 3
    goto desk
