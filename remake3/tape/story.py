"""What people say, and what is written down.

A conversation is a generator. It yields:
  "words"                 a line, spoken or narrated
  ("name", "words")       a line from somebody
  ["choice", ...]         and gets back the number picked
"""

GIRL, DRIVER, YOU = "GIRL", "DRIVER", ""

CONTROLS = ["W A S D  MOVE     MOUSE  LOOK", "E  USE     SHIFT  RUN     F  LIGHT"]


def wake(game):
    yield "You wake up on a bus."
    yield "You don't remember getting on."
    yield "That's all right. Nobody else does either."


def window(game):
    yield "Trees."
    yield "The same trees, you think. Every eleven seconds."


def girl_talk(game):
    f = game.flags
    if game.at("home"):
        yield from girl_after(game)
        return
    if not f.get("met_girl"):
        f["met_girl"] = True
        yield "She doesn't look at you. She just stares out the window."
    while True:
        options = ["\"What is this bus?\"", "\"How long have you been riding?\"", "\"Is somebody waiting for you?\""]
        if f.get("has_tape"):
            options.append("Show her the tape.")
        options.append("Leave her alone.")
        pick = yield options
        said = options[pick]
        if pick == 0:
            yield (GIRL, "I don't really know.")
            yield (GIRL, "My friend told me there's this bus where time doesn't pass.")
            yield (GIRL, "You can just ride as long as you like.")
        elif pick == 1:
            yield "She lets out a slight laugh."
            yield (GIRL, "What year is it?")
            yield "You start to answer."
            yield (GIRL, "No. Don't.")
        elif pick == 2:
            yield (GIRL, "If somebody was, it wouldn't have stopped for me.")
            yield (GIRL, "That's how you get on. Nobody tells you that part.")
            yield (GIRL, "It only stops once they've quit looking.")
        elif said.startswith("Show"):
            yield (GIRL, "I used to rent that one. It was always there.")
            yield (GIRL, "My brother said there were seven people in it, and if you got them all home you won.")
            yield (GIRL, "I never saw anybody win.")
            yield (GIRL, "There's a player under the TV.")
        else:
            return


def driver_talk(game):
    f = game.flags
    if game.at("home"):
        yield (DRIVER, "That's two.")
        yield "He says it like he's been counting for a long time."
        return
    n = f["asked"] = f.get("asked", 0) + 1
    if n == 1:
        yield "He doesn't look at you. He just keeps driving."
        yield (DRIVER, "Ride as long as you'd like.")
    elif n == 2:
        yield "There's a sign over the windshield."
        yield "PLEASE DO NOT ASK THE DRIVER WHERE HE IS GOING."
        yield "Below it, in pen: \"he doesn't know\""
    else:
        yield "He just keeps driving."


def tape_box(game):
    yield "A rental tape, on the seat across from yours. The case is cracked."
    yield "A NIGHT AMONG THE TREES. For one player."
    yield "There's a sticker on the spine. DUE BACK JAN 2 1998."
    yield "Nobody ever came to collect it."
    game.take("has_tape", "THE TAPE")


def player_empty(game):
    yield "A VCR, bolted under the television. The light is on."
    yield "The slot is empty. It has been waiting."


def after_tape(game):
    yield (DRIVER, "This is you.")
    yield "You tell him this isn't your stop."
    yield (DRIVER, "It's on your tape.")


def poster(game):
    yield "SEVEN MISSING FROM LOCAL PAUL BUNYAN FESTIVAL"
    yield "Jason Wick. Carol McClain. Dave Peters. Philip Andrews."
    yield "Mary Heart. Antonio Garcia. Lily Turner."
    yield "Somebody has stuck a strip of paper across the bottom."
    yield "SEARCH ENDED. THANK YOU FOR YOUR PATIENCE."


def schedule(game):
    yield "The schedule says two should have come by now."
    yield "It's for October 1997."


def handheld(game):
    yield "A little television, left on the bench. It has a tag on it."
    yield "LOST PROPERTY. IF FOUND, TUNE IN."
    game.take("has_tv", "THE HANDHELD")


def bench_wait(game):
    names = game.names()
    if len(names) == 2:
        yield "You sit down. You put the mitten and the cap beside you on the bench."
        yield "Then, because nobody else is going to, you say it out loud."
        yield "\"Lily Turner.\""
        yield "\"Philip Andrews.\""
        yield "The light over the stop goes out."
        game.call_bus()
    elif names:
        yield "You wait a while. One of them is a lot fewer than two."
    else:
        yield "You wait for the bus."
        yield "It doesn't seem like it's coming. It has no one to come for."


def lily(game, step):
    if step == 0:
        yield "On the screen, a girl with a red balloon has her face to the wall."
        yield "\"...eight, nine, ten.\""
        yield "She turns around. She's delighted. She runs."
    elif step == 1:
        yield "\"You're getting warmer!\""
    elif step == 2:
        yield "\"No, you have to look with that. You won't see me with your eyes.\""
    else:
        yield "She isn't playing anymore. She's facing the trees."
        yield "\"I hid really good,\" she says."
        yield "\"I hid so good nobody came.\""
        yield "The balloon goes up. The picture rolls. When it settles, there's nobody there."


def mitten(game):
    yield "A red mitten, sewn inside with a name. L. TURNER."
    yield "It's still warm."
    game.keep("lily", "LILY TURNER")


def generator(game):
    f = game.flags
    if f.get("power"):
        yield "It's running. It sounds pleased with itself."
    elif f.get("has_fuse"):
        yield "You push the fuse in and pull the cord."
        game.start_power()
    else:
        yield "A generator. Someone left the panel open, in a hurry."
        yield "There's a slot where a fuse should be."


def fuse(game):
    yield "A fuse. It rolls across the shelf to meet you."
    game.take("has_fuse", "A FUSE")


def philip(game):
    yield "On the screen, every light at the fair goes out at once."
    yield "Everybody laughs. Somebody whistles."
    yield "A man in a cap says, \"I got it, I got it,\" and walks off toward the generator."
    yield "He stops at the edge of the trees. He tilts his head, like someone's said his name."
    yield "\"Hello?\""
    yield "Nobody at the fair sees him go. They're all waiting for the lights."


def cap(game):
    yield "A yellow cap, grown halfway into a root. You have to pull."
    yield "PHILIP ANDREWS, in marker, under the brim."
    yield "Behind you, something puts its weight on a branch."
    game.keep("philip", "PHILIP ANDREWS")


def shop_tv(game):
    f = game.flags
    n = f["psa"] = f.get("psa", 0) + 1
    if n == 1:
        yield "The television is on. There's no plug."
        yield "\"...so remember, kids! A tree never asks where you're going.\""
        yield "\"A tree never leaves you behind!\""
        yield "A MESSAGE FROM THE DENDROLOGY BIOENGINEERING PROJECT."
    else:
        yield "\"A tree never leaves you behind!\""


def register(game):
    yield "You open it, and a stream of spiders scatter out."
    yield "You manage not to get bitten."


def note(game):
    yield "A note, held down with a stone."
    yield "\"I managed to set up my campfire. I needed it to be a path I can actually remember.\""
    yield "\"If I stay in the woods too long, of course, then I'd definitely run into it!\""
    yield "The \"it\" is underlined twice."


def foil(game):
    yield "Someone has made an antenna out of a coat hanger and foil."
    yield "It fits your set. A new channel comes in, very low."
    game.take("has_foil", "CHANNEL 44")


def fire(game):
    if game.flags.get("fire"):
        yield "It's a small fire. It's doing its best."
    else:
        yield "It's clear that it's been a long time since it's been lit."
        yield "The match in your pocket is not one you remember putting there."
        game.light_fire()


def first_sight(game):
    yield "Someone is standing in the trees."


REWOUND = ["That isn't how it went.", "You've seen this part.", "Be kind.", "It remembers you now, too.",
           "The tape is getting thin here."]


def girl_after(game):
    yield (GIRL, "You said their names.")
    yield (GIRL, "I don't think anybody's done that.")
    yield "Two seats that were empty aren't."
    yield "You tell her that leaves five."
    yield "She counts the empty seats. She counts them again."
    yield (GIRL, "Six.")
