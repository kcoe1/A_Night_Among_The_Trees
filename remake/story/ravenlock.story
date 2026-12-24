# Ms. Ravenlock's house

scene gravel_path
    > The woods are dark.
    wait 3
    > You see a large house ahead.
    goto outside_ravenlock_house

scene outside_ravenlock_house
    wait 2
    art ravenlock_house
    wait 2
    > What would you like to do?
    choose I would like to...
        * Look around the area.
            > The woods seem to be darker here.
            > There isn't any sign of life in the house.
            > And yet, you do not feel alone.
            wait 9
            > As you survey the trees you notice a piece of paper stuck in a low branch.
            wait 3
            call ops_message_two
            > The house looms before you.
            wait 3
            goto outside_ravenlock_house
        * Go towards the house.
            > You walk to the front door of the house.
            wait 3
            goto front_door
        * Turn back.
            goto back_to_the_road

scene ops_message_two
    > This is what it reads:
    wait 3
    page report as report_2002
    art letterhead
    > 05/14/2002
    > Containment of X443F1 has been breached.
    > Current location: Within 1000km.
    > Current status: Active.
    > The electromagnetic signal emitted from its identifier is strong.
    > X443F1 must be within 10000 kilometers of receiver.
    > Likely unable to travel outside this range.
    > Adverse effects of X443F1 electromagnetic presence present.
    > Prolonged exposure led to psychosis in all human subjects.
    > Test X443E49 deemed a failure.
    > Secure containment likely impossible.
    read Press enter when you're done reading.

scene front_door
    art door_rules
    > You reach the front door. There is something posted on the door.
    wait 3
    page rules as rules
    > RULES FOR VISITING MS. RAVENLOCK
    > 1. Never look Ms. Ravenlock in the eyes.
    > 2. Always bring Ms. Ravenlock a gift. Nightshade flowers are her favorite.
    > 3. Always say 'if I may' before saying anything to her.
    > 4. Never interrupt Ms. Ravenlock when she is reading her favorite book.
    > 5. Never refuse a gift from Ms. Ravenlock.
    > 6. Always let Ms. Ravenlock eat first.
    > 7. Never enter Ms. Ravenlock's bedroom.
    > 8. Never sneeze in front of Ms. Ravenlock.
    > 9. Always answer a question from Ms. Ravenlock truthfully.
    > 10. Never enter the basement.
    read Press enter when you're done reading.
    > What would you like to do?
    choose I would like to...
        * Knock on the door.
            if not has Ms. Ravenlock's gift
                > You knock on the front door.
                wait 3
                > After a while, the door clicks, and slowly creaks open.
                wait 3
                goto ms_ravenlock_at_door
            else
                > You knock on the front door.
                wait 3
                > There is no answer.
                > She must be asleep.
                wait 6
                > What would you like to do?
                choose I would like to...
                    * Go inside.
                        art door_rules
                        > You try the door, but it seems to be locked.
                        wait 3
                        > You decide to head back to the road, and soon you're back.
                        goto down_road_choice
                    * Return to the road.
                        > You decide not to enter Ms. Ravenlock's home while she's asleep.
                        wait 3
                        > You head back to the road.
                        wait 3
                        > You soon reach the road.
                        wait 3
                        goto down_road_choice
        * Return to the road.
            goto back_to_the_road

scene ms_ravenlock_at_door
    art ms_ravenlock
    > A short woman stands in the doorway.
    wait 3
    > She has short, curly black hair, large yet thin foggy glasses hiding her eyes, and is wearing a black robe.
    wait 5
    > "Welcome to my home dear. I am Ms. Ravenlock."
    wait 3
    > It seems like she's waiting for something.
    wait 3
    > What would you like to do?
    choose I would like to...
        * Give her a gift.
            > You check to see what you have.
            wait 3
            list items
            > What would you like to give them?
            > The trees demand that you answer with an item, such as 'employee keycard'.
            offer I would like to give them my...
                when nightshade flower
                    > Ms. Ravenlock smiles widely.
                    wait 3
                    > "Come in, dear."
                    wait 3
                    > Ms. Ravenlock motions you to follow her in.
                    wait 3
                    goto main_hallway
                when anything
                    > Ms. Ravenlock frowns at the sight of what you've presented her.
                    wait 3
                    > "Terrible taste, I must say. And you must be punished for trying to gift me this."
                    wait 3
                    goto stabbed_on_porch
                otherwise
                    > You don't have that item in your inventory!
                    wait 3
                    goto no_gift
        * Do nothing.
            goto no_gift

scene no_gift
    > Ms. Ravenlock frowns when you don't gift her anything.
    wait 3
    > "Terribly rude, I must say. And you must be punished for visiting my home and not bringing me a gift."
    wait 3
    goto stabbed_on_porch

scene stabbed_on_porch
    art dagger
    mood blood
    > Before you know it, Ms. Ravenlock has revealed a dagger from inside her robe!
    wait 3
    > Ms. Ravenlock stabs you right in the heart with frightening speed.
    wait 3
    > Your vision blurs as you see the blood from your body spill onto her front porch.
    wait 3
    die 18

scene main_hallway
    music ravenlock loop
    art hallway
    > You follow Ms. Ravenlock into the main hallway of her home.
    wait 3
    > There are old paintings of her lining the walls, covered in dust and spider webs and lit by sparse candlelight.
    wait 5
    > The floor is carpeted yet still creaks under you with every step.
    wait 3
    art ms_ravenlock
    > Ms. Ravenlock turns to you.
    wait 3
    > "Tell me, do you live here in these woods?"
    >
    > What do you say?
    choose I would like to say...
        * Say "Yes."
            > "What a flippant answer. I am ashamed that I failed to realize I let someone with no manners into my home."
            wait 5
            > It seems you forgot to say 'If I may' before answering.
            wait 3
            goto candle_blown_out
        * Say "No."
            > "How dare you lie to me in my own home."
            wait 3
            > Ms. Ravenlock frowns at you.
            wait 3
            > "And what a flippant answer. I am ashamed that I failed to realize I let someone with no manners into my home."
            wait 5
            > It seems you failed to tell the truth to Ms. Ravenlock.
            >
            > And it seems you forgot to say 'If I may' before answering.
            wait 6
            goto candle_blown_out
        * Say something else.
            > What do you say?
            choose I would like to say...
                * Say "If I may, I do not."
                    > Ms. Ravenlock nods.
                    wait 3
                    > "Oh you must be so tired and hungry dear. Please, follow me to my study."
                    wait 3
                    art hallway
                    > Ms. Ravenlock leads you into one of the other rooms.
                    wait 3
                    goto study
                * Say "If I may, I do."
                    > "How dare you lie to me in my own home."
                    wait 3
                    > Ms. Ravenlock frowns at you.
                    wait 3
                    > It seems you failed to tell the truth to Ms. Ravenlock.
                    wait 6
                    goto candle_blown_out
                * Say nothing.
                    goto say_nothing
        otherwise
            goto say_nothing

scene study
    art study
    > Ms. Ravenlock's study is also dimly lit with candlelight.
    > Worn drapes hang over the windows, and the gaudy wallpaper peels at every seam.
    > A large armchair sits in one of the corners, and a rocking chair in the other.
    > Clocks, dolls, fine china and other trinkets line the shelves, with piles of books underneath.
    wait 15
    > "Please wait here while I get you something, dear."
    wait 3
    > Ms. Ravenlock disappears into the other room.
    wait 3
    > The room is very dusty and you feel a sneeze coming on.
    wait 3
    > What do you do?
    choose I would like to...
        * Let out the sneeze as quietly as possible.
            goto quiet_sneeze
        * Hold it in.
            > You hold it in.
            wait 3
            > But you really need to sneeze!
            wait 3
            > What do you do?
            choose I would like to...
                * Let out the sneeze as quietly as possible.
                    goto quiet_sneeze
                * Hold it in.
                    > You hold it in.
                    wait 3
                    > But you really need to sneeze!
                    wait 3
                    > What do you do?
                    choose I would like to...
                        * Let out the sneeze as quietly as possible.
                            > You try to sneeze quietly, but having been holding it in so much, you can't sneeze quietly!
                            goto loud_sneeze
                        * Hold it in.
                            > You try to hold it in, but it is too difficult!
                            goto loud_sneeze

scene tea_time
    > "Oh please sit down and enjoy some biscuits. I've made you my favorite."
    wait 3
    art tea
    > You sit down in one of the chairs and Ms. Ravenlock gives you a biscuit and some tea.
    wait 3
    > Ms. Ravenlock sits down in the other chair.
    wait 3
    > What do you do?
    choose I would like to...
        * Eat the biscuit.
            > You chomp down on the biscuit before Ms. Ravenlock has a chance to eat hers.
            wait 3
            > "How dare you eat before me in my own home. You must be punished for this."
            goto stabbed_in_study
        * Don't eat the biscuit.
            > You patiently wait to eat your biscuit.
            wait 3
            > Ms. Ravenlock settles into her chair and eats her biscuit.
            wait 3
            > After letting Ms. Ravenlock eat first, you eat yours.
            goto ravenlock_yawns
        otherwise
            > You mull over whether to eat the biscuit or not.
            wait 3
            > While you think, Ms. Ravenlock eats her biscuit.
            wait 3
            > You end up deciding to eat yours too, since Ms. Ravenlock seemed like she quite enjoyed it.
            goto ravenlock_yawns

scene reading_hour
    backdrop study
    > What would you like to do?
    choose I would like to...
        * Fetch the book.
            art hallway
            > You head out into the main hallway and soon find the staircase.
            wait 3
            > After heading up the steps, you enter the first door on the right.
            wait 3
            art bedroom
            > The room is a large bedroom. A bed sits against the back wall and a large dresser stands next to it.
            > All around the room are faded photos and various trinkets.
            wait 6
            > You find a book on the nightstand next to the bed.
            wait 3
            > It's titled, "Bury Him Darkly".
            wait 3
            art ms_ravenlock
            > You turn around to head back to the study, but see Ms. Ravenlock standing in the doorway.
            wait 5
            > "I regret asking you to fetch my book, dear. But entering upon my room is unforgivable."
            wait 5
            mood blood
            art dagger
            > Before you know it, Ms. Ravenlock has revealed a dagger from inside her robe!
            wait 3
            > Ms. Ravenlock stabs you right in the heart with frightening speed.
            wait 3
            > Your vision blurs as you see the blood from your body spill onto her bedroom carpet.
            wait 3
            die 18
        * Say "If I may, it would be imprudent of a guest to trespass upon the host's room."
            > "I suppose that is true, dear. How considerate of you."
            wait 3
            > "Well it is getting late, and I must turn in for the night. I'll see you out."
            wait 3
            goto see_you_out
        otherwise
            > You mull over whether refusing to get her book or going to her bedroom is worse.
            goto reading_hour

scene see_you_out
    art hallway
    > Ms. Ravenlock guides you back into the hallway and to the front door.
    wait 3
    > "Thank you for coming to visit me dear. I have something to give you before you go."
    wait 3
    > Ms. Ravenlock leans down to grab something from a bin next to the door.
    wait 3
    art glasses
    > But in doing so her glasses slip off and fall to the floor!
    wait 3
    > Do you look her in the eyes?
    choose I would like to...
        * Yes.
            art ms_ravenlock
            > You look straight at her in the eyes.
            wait 3
            > They are pale and foggy, and stare back at you.
            wait 3
            art dagger
            > Ms. Ravenlock screams out and stabs you straight in the heart!
            wait 3
            > She twists the blade lodged in your chest as blood spills onto the floor.
            wait 5
            > Ms. Ravenlock takes the blade out and pushes you to the floor.
            wait 3
            > She then gets on top of you and stabs your eye out!
            wait 3
            > With your one eye still intact you watch her squish your eye lodged on the blade with her teeth.
            wait 6
            > As it all fades to black, you watch her raise her blade, preparing to take your second eye as hers.
            wait 6
            die 18
        * No.
            > You avert your gaze until Ms. Ravenlock puts her glasses back on.
            wait 3
            art small_key
            > Ms. Ravenlock opens the front door for you and presents a small key.
            wait 3
            > "Please, dear, take this. I found it in the woods, and I'm afraid I have no use for it."
            wait 3
            goto ravenlocks_gift

scene ravenlocks_gift
    > Do you accept the gift?
    choose I would like to...
        * Yes.
            > You humbly accept the gift Ms. Ravenlock has presented to you.
            give Ms. Ravenlock's gift
            solve 18
            wait 3
            > "I must go rest now. Take care, dear."
            wait 3
            > With that, Ms. Ravenlock closes the front door.
            wait 3
            > You are back outside.
            wait 3
            goto outside_ravenlock_house
        * No.
            > You do not take the generous gift presented to you.
            wait 3
            > "And after I showed you such hospitality... you refuse my gift? How dare you."
            wait 3
            goto stabbed_on_porch

scene candle_blown_out
    mood blood
    art candle
    > Ms. Ravenlock grabs the only nearby candle and blows it out.
    art candle_out
    > You are now in the darkness.
    wait 6
    art dagger
    > Before you can consider your next move, you feel a sharp stab in your chest.
    wait 3
    > You fall to the ground, feeling your shirt soaked in blood.
    wait 3
    die 18

scene stabbed_in_study
    art dagger
    wait 3
    mood blood
    > Before you know it, Ms. Ravenlock has revealed a dagger from inside her robe!
    wait 3
    > Ms. Ravenlock stabs you right in the heart with frightening speed.
    wait 3
    > Your vision blurs as you see the blood from your body spill onto her study's rug.
    wait 3
    die 18

scene ravenlock_yawns
    wait 3
    > Ms. Ravenlock lets out a slight yawn.
    wait 3
    > "My apologies, I seem to have grown weary. Would you fetch me my favorite book?"
    > "I like to read it before bed."
    wait 6
    > "I believe I left it on the nightstand in my bedroom."
    > "It's the first room on the right at the top of the staircase."
    wait 6
    goto reading_hour

scene say_nothing
    > You don't say anything.
    wait 3
    > Ms. Ravenlock frowns at you.
    wait 3
    > "How dare you refuse to answer me in my own home."
    wait 5
    > It seems you have offended Ms. Ravenlock.
    wait 6
    goto candle_blown_out

scene quiet_sneeze
    > You let out the sneeze quietly.
    wait 3
    > Fortunately, Ms. Ravenlock is not in the room right now and did not hear.
    wait 3
    > Ms. Ravenlock soon comes back into the study, carrying a tray with tea and biscuits.
    wait 3
    goto tea_time

scene back_to_the_road
    > You decide to head back to the road.
    wait 3
    > You are soon back where you were.
    wait 3
    goto down_road_choice

scene loud_sneeze
    wait 3
    > You let out a loud sneeze right when Ms. Ravenlock comes back into the study.
    wait 3
    > "How dare you sneeze all over my home. You must be reprimanded for this."
    goto stabbed_in_study
