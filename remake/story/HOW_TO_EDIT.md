# Changing the story

Open any `.story` file in Notepad. Each file is one place in the game, made of scenes:

```
scene closet
    > You open the closet. It smells of cedar.
    wait 2
    if has flashlight
        > Your flashlight finds something in the corner.
    choose I would like to...
        * [has flashlight] Look in the corner.
            > It's a red scarf.
            give red scarf
            goto closet
        * Close the door.
            goto hallway
        otherwise
            goto closet
```

Indent with four spaces: whatever is indented under a line belongs to it.
Every scene must finish by going somewhere (`goto`, `die`, or a menu whose choices all do).
Lines starting with `#` are notes for you.

## Showing things

| Line | What it does |
| --- | --- |
| `> text` | Says something. `>` alone leaves a gap. |
| `art NAME` | Shows `art/NAME.txt`. |
| `backdrop NAME` | The same, for returning to a place. |
| `wait 3` | Pauses for 3 seconds. The player can skip it. |
| `music NAME loop` | Plays `assets/audio/NAME.ogg`. Use `once` to play it one time. Add `volume 0.6` for quieter. |
| `silence`, `fadeout 3` | Stops the music, or fades it over 3 seconds. |
| `mood danger` | Changes the window's colours until the player moves to another place. The moods are in `trees/look.py`. |
| `page margaret` | Opens a sheet of paper. The text after it is written on the paper, until the next `read`. Add `torn` for a ripped-out page, and `as NAME` to file it on the Documents screen (list the name in `documents.txt`). |
| `read Press enter when ready.` | Waits until the player has finished reading. |

Kinds of `page`: `maggie_child`, `maggie_older`, `margaret_1985`, `margaret` and `margaret_lost` (one person,
growing up), `alexandra` (the lab), `player`, `report` (typed), `rules` (a sign), `sketch`, `girl`, `floor` and `newspaper` (the first line is the headline).

## Remembering things

| Line | What it does |
| --- | --- |
| `give rope` / `take rope` | Adds or removes an item. |
| `mark met dog` / `unmark met dog` | Remembers that something happened tonight. |
| `solve 8` | The player got past what causes ending 8, so their notebook entry changes for good. |
| `count steps + 1` | Changes a number (`+`, `-` or `=`). |

Test them with `if`, `elif` and `else`: `has rope`, `marked met dog`, `reached 13` (that
ending has been found), `steps > 7`, `endings = 0`. Join them with `not`, `and`, `or`.

## Choices and moving on

| Line | What it does |
| --- | --- |
| `choose PROMPT` | A menu. Each choice starts with `*`; `[condition]` hides it unless true. |
| `choose PROMPT within 4` | A menu with 4 seconds to answer. Put what happens after that under `timeout`. |
| `otherwise` | What happens for a number that isn't on the menu. |
| `ask PROMPT` | The player types. Use `when some words`, `when blank`, `when anything`. |
| `keypad PROMPT` | A number lock. Use `when 1234` for the right code. |
| `offer PROMPT` | The player picks something they carry. Use `when ITEM`. |
| `goto SCENE` | Moves to another scene. |
| `call SCENE` | Plays another scene, then comes back. |
| `die 7` | The player dies and reaches ending 7. |

The endings are in `endings.txt`: number, title, hint, what the player writes about it in the
notebook, and what that entry says once they have worked it out, separated by `|`.

Pauses stretch by themselves when there is a lot to read, so `wait` only needs to set the mood.

After a change, start the game with `python play.py`. If something doesn't fit, the message
names the file and line. `python -m unittest discover tests` checks the whole story.
After the story changes, a saved night starts again from the beginning of its scene.
