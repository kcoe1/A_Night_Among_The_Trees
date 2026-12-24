"""Side two: what people say, and what is written down. See story.py for how it works."""

from .story import DRIVER, GIRL, poster, schedule       # noqa: F401  (the stop hasn't changed)

HOST, THEM = "MS. RAVENLOCK", "THE FIGURE"


# --- the bus --------------------------------------------------------------------

def wake(game):
    yield "The television over the aisle has gone blue."
    yield "SIDE TWO."
    yield "Two of the seats behind you aren't empty anymore."


def girl_talk(game):
    if game.at("home"):
        yield from girl_story(game)
        return
    yield (GIRL, "The little one asked me if we were there yet.")
    yield (GIRL, "I didn't know what to tell her.")
    pick = yield ["\"Tell her soon.\"", "\"Where's 'there'?\"", "Say nothing."]
    if pick == 0:
        yield (GIRL, "That's what my mom used to say.")
        yield "She looks back out the window. She's smiling, a little."
    elif pick == 1:
        yield (GIRL, "I think you're supposed to know that before you get on.")


def lily(game):
    yield "Lily has her nose to the glass. She's counting trees."
    yield "\"...eight hundred, eight hundred and one...\""


def philip(game):
    yield "Philip Andrews turns his cap around, and around again."
    yield "\"I only went to check on the lights,\" he says."


def driver_talk(game):
    if game.at("home"):
        yield (DRIVER, "That's five.")
        return
    yield "The bus is already slowing down."
    yield "Out the front it's the same stop. The same bench. The same light."
    yield (DRIVER, "Other side of the road this time.")
    pick = yield ["Get off.", "Stay a little longer."]
    if pick == 0:
        yield (DRIVER, "I'll come back when there's someone to come back for.")
        game.after_talk = game.step_off
    else:
        yield (DRIVER, "Ride as long as you'd like.")


def bench_wait(game):
    names = game.names()
    if len(names) == 3:
        yield "You sit down. A pair of glasses, a whistle and a time card."
        yield "It isn't much. It's more than anyone else came back with."
        yield "\"Mary Heart.\""
        yield "\"Dave Peters.\""
        yield "\"Carol McClain.\""
        yield "The light over the stop goes out."
        game.call_bus()
    elif names:
        yield "The bus isn't coming for " + ("one" if len(names) == 1 else "two") + ". There are three on this side."
    else:
        yield "You wait for the bus."
        yield "Across the road there's a path. You're sure there wasn't one before."


# --- the flower -----------------------------------------------------------------

def flower(game):
    yield "You notice a small flower blooming under the moonlight."
    yield "It seems it is the beautiful nightshade flower!"
    game.take("has_flower", "A NIGHTSHADE FLOWER")


# --- Ms. Ravenlock ----------------------------------------------------------------

def rules(game):
    yield "RULES FOR VISITING MS. RAVENLOCK"
    yield "1. Never look Ms. Ravenlock in the eyes."
    yield "2. Always bring Ms. Ravenlock a gift. Nightshade flowers are her favorite."
    yield "3. Always say 'if I may' before saying anything to her."
    yield "4. Never interrupt Ms. Ravenlock when she is reading her favorite book."
    yield "5. Never refuse a gift from Ms. Ravenlock."
    yield "6. Always let Ms. Ravenlock eat first."
    yield "7. Never enter Ms. Ravenlock's bedroom."
    yield "8. Never sneeze in front of Ms. Ravenlock."
    yield "9. Always answer a question from Ms. Ravenlock truthfully."
    yield "10. Never enter the basement."


def knock_done(game):
    yield "You knock on the front door. There is no answer."
    yield "She must be asleep."


def knock(game):
    f = game.flags
    yield "You knock on the front door."
    yield "After a while, the door clicks, and slowly creaks open."
    game.open_front()
    if f.get("guest"):
        yield (HOST, "Back so soon, dear. I'd only just put the cups away.")
        yield (HOST, "Come in. Mind the runner.")
        game.welcome()
        return
    yield (HOST, "Welcome to my home dear. I am Ms. Ravenlock.")
    yield "It seems like she's waiting for something."
    options = (["Give her the nightshade flower."] if f.get("has_flower") else []) + ["Show her what's on your television.", "Do nothing."]
    said = options[(yield options)]
    if said.startswith("Give"):
        yield "Ms. Ravenlock smiles widely."
        yield (HOST, "Come in, dear.")
        f["guest"] = True
        game.welcome()
    elif said.startswith("Show"):
        yield "Ms. Ravenlock frowns at the sight of what you've presented her."
        yield (HOST, "Terrible taste, I must say. And you must be punished for trying to gift me this.")
        game.stabbed("She likes nightshade. The rules said so.")
    else:
        yield "Ms. Ravenlock frowns when you don't gift her anything."
        yield (HOST, "Terribly rude, I must say. And you must be punished for visiting my home and not bringing me a gift.")
        game.stabbed("Always bring Ms. Ravenlock a gift.")


def hall(game):
    yield "There are old paintings of her lining the walls, covered in dust and spider webs."
    yield "Ms. Ravenlock turns to you."
    yield (HOST, "Tell me, do you live here in these woods?")
    pick = yield ["\"Yes.\"", "\"No.\"", "\"If I may, I do not.\"", "\"If I may, I do.\"", "Say nothing."]
    if pick == 2:
        yield "Ms. Ravenlock nods."
        yield (HOST, "Oh you must be so tired and hungry dear. Please, follow me to my study.")
        game.to_study()
        return
    if pick in (1, 3):
        if pick == 3:
            yield (HOST, "How dare you lie to me in my own home.")
        else:
            yield (HOST, "What a flippant answer. I am ashamed that I failed to realize I let someone with no manners into my home.")
        why = "Say 'if I may'. Then tell her the truth."
    elif pick == 0:
        yield (HOST, "What a flippant answer. I am ashamed that I failed to realize I let someone with no manners into my home.")
        why = "You forgot to say 'if I may'."
    else:
        yield (HOST, "How dare you refuse to answer me in my own home.")
        why = "She does like to be answered."
    yield "Ms. Ravenlock blows out the candles. You are now in the darkness."
    game.stabbed(why)


def study(game):
    yield (HOST, "Please wait here while I get you something, dear.")
    game.host_away()
    yield "Clocks, dolls, fine china and other trinkets line the shelves."
    yield "The room is very dusty and you feel a sneeze coming on."
    pick = yield ["Let out the sneeze as quietly as possible.", "Hold it in."]
    if pick == 1:
        yield "You hold it in. But you really need to sneeze!"
        pick = yield ["Let out the sneeze as quietly as possible.", "Hold it in."]
        if pick == 1:
            yield "You try to hold it in, but it is too difficult!"
            yield "You let out a loud sneeze right when Ms. Ravenlock comes back into the study."
            yield (HOST, "How dare you sneeze all over my home. You must be reprimanded for this.")
            game.stabbed("Sneeze while she's out of the room.")
            return
    yield "You let out the sneeze quietly. She's still in the other room."
    yield "On your hip, the handheld clicks over by itself. Somewhere very far away, people are clapping."
    game.tune_in()


def mary(game, step):
    if step == 0:
        yield "VISITING HOURS, with your host, Ms. Ravenlock! Filmed before a live studio audience."
        yield "A woman in glasses is dusting the shelves, right where you're standing."
        yield "\"And who dusts the duster?\" she says. The audience loves that."
        yield "\"MARY!\" they all shout. It must be her catchphrase."
    elif step == 1:
        yield "Mary Heart dusts her way down the hall. She keeps stopping."
        yield "\"Ma'am? Is there somebody down there?\""
        yield "The audience goes, \"Ooooh.\""
    else:
        yield "She has her ear against the basement door."
        yield "\"They're humming,\" she says. \"It's sort of nice.\""
        yield "She takes off her glasses, folds them, and sets them down where someone will find them."
        yield "The door opens inward. Nobody claps."
        yield "The credits run for a long time. Her name isn't in them."


def bedroom(game):
    yield "It's a large bedroom. All around the room are faded photos."
    yield "Every one of them is somebody who came to visit."
    yield (HOST, "But entering upon my room is unforgivable.")
    game.stabbed("Never enter Ms. Ravenlock's bedroom.")


def basement(game):
    yield "Boards, nailed across the door. The nails are on this side."
    pick = yield ["Put your ear to it.", "Leave it alone."]
    if pick == 0:
        yield "It's humming. It's sort of nice."
        yield "It knows the tune you were humming on the bus."


def sit(game):
    yield "You sit down in one of the chairs."
    game.host_back()
    yield (HOST, "Oh please sit down and enjoy some biscuits. I've made you my favorite.")
    yield "Ms. Ravenlock sits down in the other chair."
    if (yield ["Eat the biscuit.", "Don't eat the biscuit."]) == 0:
        yield "You chomp down on the biscuit before Ms. Ravenlock has a chance to eat hers."
        yield (HOST, "How dare you eat before me in my own home. You must be punished for this.")
        game.stabbed("Always let Ms. Ravenlock eat first.")
        return
    yield "You patiently wait to eat your biscuit. After letting Ms. Ravenlock eat first, you eat yours."
    yield (HOST, "It's so nice to have someone. They used to come every week, before the festival closed.")
    yield (HOST, "Then one week it was only me.")
    yield "Ms. Ravenlock lets out a slight yawn."
    yield (HOST, "My apologies, I seem to have grown weary. Would you fetch me my favorite book?")
    yield (HOST, "I believe I left it on the nightstand in my bedroom.")
    if (yield ["Fetch the book.", "\"If I may, it would be imprudent of a guest to trespass upon the host's room.\""]) == 0:
        yield from bedroom(game)
        return
    yield (HOST, "I suppose that is true, dear. How considerate of you.")
    yield (HOST, "Well it is getting late, and I must turn in for the night. I'll see you out.")
    game.to_door()


def see_out(game):
    yield (HOST, "Thank you for coming to visit me dear. I have something to give you before you go.")
    yield "She presents a small key."
    yield (HOST, "Please, dear, take this. I found it in the woods, and I'm afraid I have no use for it.")
    if (yield ["Take it.", "Don't take it."]) == 1:
        yield (HOST, "And after I showed you such hospitality... you refuse my gift? How dare you.")
        game.stabbed("Never refuse a gift from Ms. Ravenlock.")
        return
    game.take("has_key", "A SMALL KEY")
    yield "But in leaning toward you, her glasses slip off and fall to the floor!"
    yield "You look at the glasses. You do not look at anything else."
    known = game.flags.get("mary_seen", 0) >= 3
    options = ["Pick them up and hand them back."] + (["\"If I may. These are Mary Heart's.\""] if known else [])
    if (yield options) == 0:
        yield (HOST, "Thank you, dear. I'd be lost without them.")
        yield "She doesn't say whose they are. You don't think to ask."
        game.shown_out()
        return
    yield "She is quiet for a very long time."
    yield (HOST, "So they are, dear.")
    yield (HOST, "I thought I'd better wear them. So that when somebody came for her, they'd know they had the right house.")
    yield (HOST, "Seven years I've left the porch light on.")
    yield "She presses them into your hand and folds your fingers shut."
    yield (HOST, "Go on, then. And don't look at me, dear. I'm not at my best.")
    game.keep("mary", "MARY HEART")
    game.uncovered()


TAUNTS = ["You haven't said goodbye, dear.", "It's polite to look at someone when they speak to you.",
          "Is there something wrong with my face?", "They all looked, you know."]


# --- the factory ------------------------------------------------------------------

def mill_door(game):
    yield "You closed the factory up for the winter. You have the key."
    yield "You don't remember leaving anything running."
    game.unlock("mill")


def planks(game):
    yield "There are pale, almost pulsating streaks throughout the planks."
    yield "You've stacked thousands of these. You always wore gloves, so you never noticed they were warm."


def gloves(game):
    yield "Leaning on the wall is an old broom, and in the corner is a pair of rubber gloves."
    game.take("has_gloves", "RUBBER GLOVES")


def switch(game):
    f = game.flags
    if f.get("supply"):
        yield "MAIN POWER. It's on."
        return
    yield "MAIN POWER. A leak has caused the floor to be wet, and many of the electronics are soaked."
    if (yield ["Grip the switch and swing it up.", "Leave it."]) == 1:
        return
    if f.get("has_gloves"):
        game.power_on()
        yield "The lights immediately turn on, and you can hear machinery humming."
        yield "It takes you a second to realize the humming started first."
    else:
        yield "Suddenly you feel a large surge of electricity shoot through you."
        game.shocked("The floor is wet. There must be gloves here somewhere.")


def rack(game):
    yield "Everybody's time cards, in their slots. Yours is at the end."
    yield "One slot is empty. It still has its label."
    yield "McCLAIN, C.   EMPLOYEE No. 1849562"


def clock(game):
    f = game.flags
    if not f.get("has_card"):
        yield "The time clock. You've stood here every morning for years." if f.get("supply") else "The time clock. It's stopped at 9:58."
        return
    if not f.get("supply"):
        yield "You try to push the card in. Without power, the clock won't take it."
        return
    yield "You put Carol McClain's card in the clock."
    yield "It thinks about it."
    yield "OUT.   And the date. And, for some reason, THANK YOU."
    game.clock_out()


def carol(game):
    yield "On the screen it's the end of a shift. Everyone's pulling their coats on, laughing."
    yield "A woman with long dark hair knocks on the manager's door."
    yield "\"I just need tonight. It's the festival. I told them I'd be there.\""
    yield "The door opens, just enough. She goes in."
    yield "The whistle blows. Everyone goes home."
    yield "They'll write down that she went missing from the fair. It was easier."


def keypad(game):
    f = game.flags
    if not f.get("supply"):
        yield "There is a keypad next to the manager's door. But without power you cannot use it."
        return
    code = yield {"code": "PLEASE ENTER PASSWORD:"}
    if code == "1849562":
        yield "You hear a click."
        game.unlock("manager")
        f["office"] = True
    elif code:
        yield "INCORRECT PASSWORD. PLEASE TRY AGAIN."


def manager(game):
    yield "The manager has always been a mysterious individual. In fact, you don't know if you've ever met them."
    yield "There's a plank in the chair. It's wearing a tie."
    yield "It's the warmest one in the building."


def letter(game):
    yield "09/20/2004.   ATTENTION TO THE DENDROLOGY BIOENGINEERING PROJECT MATERIALS MANUFACTURING SUPERVISOR:"
    yield "THE DENDROLOGY BIOENGINEERING PROJECT IS HEREBY TERMINATED."
    yield "ALL MANUFACTURING OF MATERIALS MUST BE CEASED BY 31 DECEMBER 2004."
    yield "Under it, in pencil, in a slow, splintery hand: \"what about us\""


def card(game):
    yield "A time card. McCLAIN, C.   IN: 10/04/97, 9:58 PM."
    yield "There's no OUT. Somebody has stamped it every week since."
    yield "OVERTIME. OVERTIME. OVERTIME. OVERTIME."
    game.take("has_card", "CAROL'S TIME CARD")


# --- the cabin --------------------------------------------------------------------

def struck(game):
    yield "There's a light on in the window."
    yield "You're steps away from the door, when suddenly they raise their staff and swing at your head, making contact."


def meal(game):
    yield "You wake up in an old shack, sitting at a table. The figure sits across from you."
    yield "They give you a bowl of slop. It seems they want you to eat it."
    while True:
        pick = yield ["Eat the slop.", "Politely decline."]
        if pick == 1:
            yield "You refuse as nicely as you can."
            yield "The figure slams down its feet, kicking their chair back, and stares down at you."
            game.caught("It is not kindly of a guest to refuse.")
            return
        break
    yield "You bring the spoon to your mouth and take in a hearty serving of slop."
    yield "It tastes like syrupy gasoline. You feel like you're about to throw up."
    yield "But you manage to gulp it down."
    if (yield ["\"Thank you for the meal.\"", "Eat another spoonful."]) == 1:
        yield "It is worse than before. You cannot help but throw up all over the table."
        game.caught("One was plenty.")
        return
    yield "The figure doesn't answer."
    yield "They get up and go into the connecting room."
    game.left_alone()


def meal_again(game):
    yield "You wake up at the table. Your bowl is empty. You can hear a tap running next door."


def cabin_door(game):
    yield "You try to open the door, but it's locked."


def places(game):
    yield "Bowls of black slop. The spoon is standing up in yours."


def tally(game):
    yield "Someone has cut marks into the wall. Seven of them."
    yield "Under the seventh: \"they stopped calling\""


def back_room(game):
    yield "The figure stands over a sink, filled to the brim with black slop."
    yield "Rabbits, raccoons, ferrets and other critters hang from the ceiling on hooks."
    yield "The figure doesn't seem to notice you."
    if (yield ["Close the door quietly.", "Say hello."]) == 1:
        yield "They pick up a hatchet from the sink."
        game.caught("Some people don't like to be surprised.")


def heap(game):
    yield "You notice an old softball. It has some strange scratches on it."
    yield "A long rope is curled up on the floor."


def window(game):
    yield "It is old and rusted. You try to get it open, but it's stuck."
    yield "It might give, if you really put your weight into it."


def dave(game):
    yield "On the screen, a man is standing right where you are, cutting a mark into the wall."
    yield "\"Day three. I can hear them calling. I blew it till I saw stars.\""
    yield "He holds up a red whistle and shakes it at the camera, like it's an old joke."
    yield "\"Day five. They're farther off. I think they've got the wrong hill.\""
    yield "\"Day seven.\""
    yield "He listens for a while."
    yield "He hangs the whistle on a nail by the door, where somebody might see it."


def whistle(game):
    yield "It's hanging on a nail by the door. D. PETERS, in nail polish. A kid's handwriting."
    yield "You lift it off. The pea rolls. It peeps."
    yield "Next door, the tap stops running."
    game.keep("dave", "DAVE PETERS")
    game.harvest()


def climbed_out(game):
    yield "You manage to force the window open, slamming up with a thud, and launch yourself out."
    yield "You look back and see the figure standing at the window. But they're not chasing you."


# --- going home -------------------------------------------------------------------

def girl_story(game):
    yield (DRIVER, "That's five.")
    yield "The girl has turned around to look at them all."
    yield (GIRL, "Somebody came back for them.")
    yield "After some time she speaks again."
    yield (GIRL, "I killed my boyfriend.")
    yield (GIRL, "Every time I think about it I start crying. I know once I go back my life is over.")
    yield (GIRL, "That's why I've been here so long.")
    yield "She lets out a slight laugh."
    yield (GIRL, "He told me while we were on the literal edge of a cliff! So I pushed him. And he fell.")
    yield (GIRL, "You have to believe me! I would never, ever do that normally.")
    pick = yield ["\"I believe you.\"", "\"Is anybody looking for him?\"", "Say nothing."]
    if pick == 0:
        yield (GIRL, "You're the first person I've told.")
    elif pick == 1:
        yield "She opens her mouth, and shuts it again."
        yield (GIRL, "...They wouldn't know where.")
        yield (GIRL, "I'm the only one who knows where.")
    yield "She looks at Mary Heart, who can't see much without her glasses, and is smiling at everyone."
    yield (GIRL, "It's about time I face what I've done.")
    yield "She stands up and walks up to the bus driver. She says something to him and he nods."
    yield "The bus slowly comes to a stop, and she walks off."
    game.girl_leaves()
    yield "She left her notebook on the seat. The first page is a drawing of a boy at the edge of something."
    yield "You count the empty ones. There ought to be two."
    yield "One of them is still warm. One of them has your coat on it."
    yield "You weren't wearing a coat."
