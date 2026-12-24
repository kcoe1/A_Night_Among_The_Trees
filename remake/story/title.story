# The title screen, the list of endings and the walkthrough

scene main
    music title loop volume 0.6
    give employee keycard
    give factory key
    art title
    goto title_menu

scene title_menu
    backdrop title
    > Ready to walk among the trees?
    if power_starts > 0
        > You will now start the game with electricity turned on!
    choose Your answer:
        * Yes.
            > The trees await...
            fadeout 3
            wait 3
            goto first_night
        * No.
            > Perhaps the wise choice...
            wait 3
            > But not any acceptable one.
            wait 3
            goto title_menu
        * [saved_night > 0] Continue where you left off.
            resume
        * [saves > 0] Load a saved game.
            open load
            goto title_menu
        * [documents > 0] Look through the documents you have found.
            open documents
            goto title_menu
        * [endings > 0] See what endings you have found.
            goto endings_found
        * [endings > 0] Access the game walkthrough.
            goto walkthrough
        * [deaths > 1] Get a hint for one of the endings.
            goto hint_offer
        * [deaths > 1] View the credits.
            music coastal_drive loop
            wait 4
            > Rolling credits...
            wait 5
            call credits
            goto title_menu
        * [compass_starts > 0] Start the game with the bus compass.
            give bus compass
            > The trees await...
            fadeout 3
            wait 3
            goto first_night
        * [lab_starts > 0] Start from the research base.
            > The trees await...
            fadeout 3
            wait 3
            goto research_base_main_room
        otherwise
            > The trees do not take kindly to that response...
            goto title_menu

scene endings_found
    > You have found the following endings:
    list endings
    > Try to reach them all! Good luck.
    read Press enter to return to the title screen.
    goto title_menu

scene walkthrough
    > Welcome to Night Among The Trees' Q&A System!
    > Here you can get some questions you might have about the game answered.
    > But I encourage you to explore the game first before looking at these!
    goto walkthrough_1

scene walkthrough_1
    > Please choose the question you want an answer to.
    > This first page is for early game questions.
    choose I would like to...
        * Question 1: Where should I go first?
            > Go to the factory first. Make sure to check out the outside area and grab the gloves before turning on the power.
            read Press enter when ready.
            goto walkthrough_1
        * Question 2: How can I get into the gift shop?
            > You need to turn on the power first.
            > This can be done in the factory.
            read Press enter when ready.
            goto walkthrough_1
        * Question 3: How can I navigate the woods?
            > The woods are very tricky to navigate.
            > However, any time you enter them you will start at the same location, regardless of where you entered from.
            > However, beware! If you go into the woods without the compass you are already dead.
            read Press enter when ready.
            goto walkthrough_1
        * Question 4: Where can I find a gift for Ms. Ravenlock?
            > The gift for Ms. Ravenlock is located outside the factory.
            read Press enter when ready.
            goto walkthrough_1
        * Question 5: Can I climb the rockslide?
            > You cannot climb the rockslide until late in the game.
            > I recommend focusing on other areas before then.
            read Press enter when ready.
            goto walkthrough_1
        * Question 6: How can I beat the game?
            > There are two good endings to the game.
            > First, you can escape the monster among the trees.
            > To do this you need quite a few items, so I do not recommend trying this until you feel adequately prepared.
            > Question 13 will list the items you need if you want to know though!
            read Press enter when ready.
            goto walkthrough_1
        * Next set of questions.
            goto walkthrough_2
        * Return to the title screen.
            goto title_menu

scene walkthrough_2
    > Please choose the question you want an answer to.
    > This second page is for middle game questions.
    choose I would like to...
        * Question 7: What is the 'bus pass'?
            > The notebook you find in the gift shop can be used as your bus pass.
            read Press enter when ready.
            goto walkthrough_2
        * Question 8: Where is the cabin?/How can I survive the cabin?
            > You can reach the cabin by sleeping on the bus bench. Once you're in the cabin, be polite and wait to see what they want. Then eat the slop, but only one bite.
            > Say thank you, or say nothing, just don't eat another spoonful.
            > You then will be able to move about the cabin! But be cautious...
            read Press enter when ready.
            goto walkthrough_2
        * Question 9: What items do I need from the cabin?
            > You need the rope, the whistle, and a hook from the cabin.
            > First, go into the connecting room and slowly take the hook.
            > Then get the rope and whistle from the pile of items.
            > After this, escape the cabin by going through the window.
            > However, beware! If you go to the cabin without the compass you are already dead.
            > Oh, and try the rockslide again after you get these items...
            read Press enter when ready.
            goto walkthrough_2
        * Question 10: How can I access the gift shop backroom?
            > You cannot access the gift shop backroom until late in the game.
            > I recommend focusing on other areas before then.
            read Press enter when ready.
            goto walkthrough_2
        * Question 11: What are the key areas in the woods and how do I reach them?
            > Follow these paths after entering the woods to reach the key areas.
            > However, beware! If you go into the woods without the compass you are already dead.
            > Campfire: Forward, forward.
            > Cave: Right, left, left. (Go left, not right in the cave.)
            > Journal page location: left, left, left.
            > Dog: forward, right, left, right, backward.
            read Press enter when ready.
            goto walkthrough_2
        * Question 12: How can I reach the item stuck in a tree near the campfire?
            > You need the softball from the cabin.
            > However, you cannot win if you don't get the whistle and rope, so seeing this journal entry does ultimately result in a game over.
            > If you do escape the cabin after getting the softball, go forward, forward in the woods.
            read Press enter when ready.
            goto walkthrough_2
        * Next set of questions.
            goto walkthrough_3
        * Previous page.
            goto walkthrough_1

scene walkthrough_3
    > Please choose the question you want an answer to.
    > This last page is for end game questions.
    choose I would like to...
        * Question 13: What items do I need to beat the monster among the trees?
            > You first need to veer right, and then run at the wolves.
            > Then you will be safe if you have...
            > 1. Fully befriended the dog. (the game will tell you when you do!)
            > 2. Made the grappling hook by taking the rope and hook to the rockslide.
            > 3. Gotten the compass.
            > 4. Kept the electricity on.
            > ...and input all the prompts in a timely manner!
            > Additionally, if you have the camera and film you can take a picture of the monster, unlocking a secret ending.
            > Or if you got the diamond from the cave: this too unlocks a secret ending.
            > And of course, if you have both, this unlocks an even more secret ending!
            read Press enter when ready.
            goto walkthrough_3
        * Question 14: How can I get the compass?
            > To get the compass, perhaps the most valuable item in the game, you must first find The Midnight Bus by waiting for the real bus.
            > You must then present the notebook you got from the gift shop as your bus pass.
            > Talk to the driver until you can input a unique sentence.
            > Type in the next line exactly as it appears:
            > I want to come back
            > And then you will get the bus compass! You can go into and come back from the woods as you please.
            > Also, the time spent in the woods will reset every time you leave, so don't worry about running into the monster among the trees too much.
            read Press enter when ready.
            goto walkthrough_3
        * Question 15: How can I get the key needed for the trapdoor?
            > The key to the trapdoor will be given to you by Ms. Ravenlock.
            > Just follow the rules and she will give it to you.
            read Press enter when ready.
            goto walkthrough_3
        * Question 16: [REDACTED]
            goto walkthrough_3
        * Question 17: How can I get the key for the manager's desk?
            > The dog has the key to the manager's desk.
            > Visit the dog with the whistle and the plushie and you can get it.
            read Press enter when ready.
            goto walkthrough_3
        * Question 18: What is the creator's favorite ending and how do I reach it?
            > My favorite ending is ending #4!
            > In the cabin, wait until you can roam around.
            > Then go to the connecting room.
            > Choose to stand still, and then choose to take the item the figure offers to you.
            read Press enter when ready.
            goto walkthrough_3
        * Previous page.
            goto walkthrough_2
