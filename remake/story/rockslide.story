# The blocked tunnel and the clifftop

scene rockslide
    > You walk down the road to the west. The bus should have come from this direction.
    > Maybe someone closed the tunnel?
    wait 4
    > The entrance to the tunnel appears on the horizon.
    wait 3
    > As you draw closer, you realize that a rockslide has completely blocked off the entrance to the tunnel. You cannot squeeze through.
    mark rockslide
    wait 3
    art rockslide
    wait 3
    > At least you now know why there's been no busses. But how did this happen?
    wait 3
    goto at_the_rockslide

scene at_the_rockslide
    backdrop rockslide
    > What would you like to do?
    choose I would like to...
        * [has hook and has rope] Try to climb the rocks using some items you have.
            > Before attempting to climb the rocks manually, you realize you have some rope and a hook you managed to take from the cabin.
            wait 5
            music compass_found once
            art grappling_hook
            > After a little bit of work, you have managed to make a grappling hook!
            give grappling hook
            take rope
            take hook
            wait 5
            music forest loop
            goto swing_grappling_hook
        * [not has hook or not has rope] Try to climb the rocks.
            if has grappling hook
                goto swing_grappling_hook
            > You grip the first boulder, climbing up on it.
            > You set your eyes on the overhang of the entrance of the tunnel.
            > And you jump for it...
            wait 5
            > You make it!
            wait 2
            > You catch your breath and jump up to the next rock.
            wait 3
            > You grip onto it and hoist yourself up.
            > You again wind up for a big jump to the boulder to your right.
            wait 5
            > You jump for it!
            wait 2
            > And slip.
            wait 2
            > You fall down the rocks, breaking numerous bones and twisting your body.
            wait 2
            > You slam headfirst onto the road and instantly die.
            wait 2
            die 6
        * Look around the area.
            > This rockslide is a huge problem.
            > The bus won't be able to reach this area anytime soon.
            > And you recall the road ends in the middle of the woods the other way.
            > The rockslide looks climbable, but probably not without some equipment.
            wait 12
            > You notice a piece of paper underneath a rock.
            wait 3
            call ops_message_three
            > The wall of rock towers before you.
            wait 3
            goto at_the_rockslide
        * Go back to the bus station.
            > You head back to the bus stop.
            wait 3
            > The trees loom on either side as you head back.
            wait 3
            > You can hear strange noises in the dark woods.
            wait 3
            > You wonder if you've headed left three times in a row in the woods yet.
            wait 3
            > You soon make it back.
            wait 3
            goto bus_stop

scene swing_grappling_hook
    art grappling_hook
    solve 6
    > You swing your grappling hook and release, sending the hook high into the air.
    > It catches onto a rock at the very top and you start to make your ascent.
    wait 6
    > Soon, you reach the top.
    wait 3
    goto clifftop

scene ops_message_three
    > This is what it reads:
    wait 3
    page report as report_1997
    art letterhead
    > 09/10/1997
    > All seven seemed to be acutely affected by X443D2.
    > A common neurological link likely to be found.
    > Team 4R has been arranged to research this.
    read Press enter when you're done reading.

scene clifftop
    art clifftop
    > You turn around and look out over the cliff.
    wait 3
    > You view the road stretching out in a straight line as far as you can.
    > Sure enough, there's the gift shop down the road on the right.
    > You also see a mansion a little further down the road from it.
    > And there's the factory a little bit into the woods on the left.
    > You even spot a cabin nestled between the trees.
    wait 9
    > But you also see a strange, dark building buried deep in the woods.
    > There's no clear path leading towards it. You'd probably need help finding it.
    wait 5
    > What would you like to do?
    choose I would like to...
        * Climb down.
            > You scale down the cliffside and unhook the grappling hook.
            wait 3
            goto at_the_rockslide
        * Look around some more.
            > You look around the area.
            > It mostly seems just to be a small clearing with woods surrounding all sides.
            wait 5
            art trapdoor
            > Just as you're about to end your surveying, you notice a small trapdoor in the ground.
            wait 3
            > But it's locked.
            wait 3
            if has Ms. Ravenlock's gift
                > What would you like to do?
                choose I would like to...
                    * Use the key Ms. Ravenlock gave you on the trapdoor.
                        art trapdoor_open
                        > You open the trapdoor and find two pieces of paper inside a hole under it.
                        wait 3
                        > This is what the first paper reads:
                        wait 3
                        page margaret torn as trapdoor_page
                        > 12/01/2003
                        > That lumber mill manager stole it!!
                        > He must have found out that I had set up my research base there.
                        > But why should he care? It's abandoned! No one will notice if I occupy the space.
                        > All my research notes, my equipment, all of it...
                        > He must be working with them.
                        > He wouldn't have known otherwise. And what's with the employees knowing nothing about him?
                        > How does that happen? Doesn't that ring some alarm bells for them?
                        > Then again they are working here, so maybe they're not the brightest crew.
                        > All I have to go on is this note that I lifted off him:
                        >
                        > 1849562
                        read Press enter when you're done reading.
                        > You put the papers back inside the hole.
                        wait 3
                        > There's nothing left to see up here. You scale back down the cliffside.
                        wait 3
                        goto at_the_rockslide
                    * Ignore the trapdoor.
                        > You decide to ignore the trapdoor.
                        wait 3
                        goto clifftop
            else
                > There's nothing left to see up here. You scale back down the cliffside.
                wait 3
                goto at_the_rockslide
        otherwise
            > You decide to admire the view again.
            wait 3
            goto clifftop
