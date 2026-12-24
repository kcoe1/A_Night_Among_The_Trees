# Game over, hints and the other endings

scene game_over
    mood blood
    music game_over loop
    > YOU HAVE DIED.
    wait 2
    art game_over
    wait 5
    ending
    > You have reached ending #{ending}.
    > "{title}"
    > There are 20 endings to reach in this game.
    > Can you reach them all?
    wait 5
    goto death_teardown

scene death_teardown
    start over
    if power_starts > 0
        mark electricity
    goto hint_offer

scene hint_offer
    mood endings
    if deaths_explained = 0 and deaths > 0
        > Do not fret that you have died!
        > This game is meant to be played multiple times.
        > And each time you play you may reach a new ending!
        count deaths_explained + 1
        wait 9
    choose The trees are waiting...
        * [checkpoint > 0] Go back to just before it happened.
            rewind
        * Begin the night again.
            goto next_night
        * Get a hint for one of the endings.
            goto choose_hint
        * Return to the title screen.
            > The trees yearn for your next visit...
            wait 6
            goto next_visit

scene choose_hint
    > You may get a hint for one of the endings in this game, if you wish.
    pick ending The ending I want a hint on is number...
        when 20
            > No hint for this one! Just keep going.
            goto after_hint
        when anything
            > Here is your hint:
            > {hint}
            goto after_hint
        otherwise
            goto hint_offer

scene after_hint
    > Good luck...
    wait 5
    goto hint_offer

scene next_night
    if good_endings = 1
        goto recall_message
    give employee keycard
    give factory key
    goto first_night

scene next_visit
    if good_endings = 1
        goto recall_message
    goto main

scene recall_message
    silence
    > Pssssst.
    wait 4
    > Hey.
    wait 3
    > Good job getting such a great ending.
    wait 3
    > Really, congrats.
    wait 3
    > And as a reward...
    wait 3
    > You'll now start the game with all items you had before you died!
    wait 6
    > I hope you keep going until you reach ending 20.
    > There is more to accomplish in this game than just escaping!
    wait 6
    count good_endings + 1
    goto main

scene hunter_ending
    mood hunter
    count checkpoint = 0
    wait 8
    > YOU HAVE BECOME A HUNTER.
    wait 2
    art ending_hunter
    wait 3
    ending 4
    goto other_ending_reached

scene void_ending
    mood void
    music game_over loop
    > YOU ARE LOST IN THE VOID.
    wait 2
    > o -/- |\
    wait 3
    ending 9
    goto other_ending_reached

scene safe_ending
    mood dawn
    count checkpoint = 0
    > YOU SURVIVED THE NIGHT!!! Congratulations!
    wait 2
    art ending_safe
    wait 2
    ending 14
    goto good_ending_reached

scene diamond_ending
    mood diamond
    count checkpoint = 0
    > YOU SURVIVED THE NIGHT!!! Congratulations!
    wait 2
    art ending_rich
    wait 2
    ending 16
    goto good_ending_reached

scene photo_ending
    mood dawn
    count checkpoint = 0
    > YOU SURVIVED THE NIGHT!!! Congratulations!
    wait 2
    art ending_photo
    wait 3
    ending 15
    goto good_ending_reached

scene joyful_ending
    mood dawn
    count checkpoint = 0
    > YOU SURVIVED THE NIGHT!!! Congratulations!
    wait 2
    art ending_rich_photo
    wait 2
    ending 17
    goto good_ending_reached

scene good_ending_reached
    > You have reached ending #{ending}.
    > "{title}"
    > There are 20 endings to reach in this game.
    > Can you reach them all?
    wait 6
    mark recall
    count good_endings + 1
    goto death_teardown

scene other_ending_reached
    > You have reached ending #{ending}.
    > "{title}"
    >
    > There are 20 endings to reach in this game.
    > Can you reach them all?
    wait 6
    goto death_teardown
