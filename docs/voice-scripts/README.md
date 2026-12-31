# Voice scripts

Every text the museum reads aloud, one plain text file for each recording. `list.csv` lists them all with title, room, floor and length.

| Folder | What | Files | Characters |
|---|---|---|---|
| `guide/` | Rooms, floors and the dedication | 59 | 8,110 |
| `story/` | The stories on the walls | 522 | 248,074 |
| `life/` | The lives of the people | 1043 | 1,368,724 |

Everything is recorded with Kokoro (`python tools/voices.py`), on the graphics card if there is one and otherwise on the processor. A name ending in `_x` is the version for visitors who are not the owner of the tree.

## Using another voice, such as ElevenLabs

1. Read the text of a script with the new voice and save it as an MP3 with the same name: `story/c5.txt` becomes `c5.mp3`.
2. Put the MP3 in `assets/voices/`, over the old one if there is one.
3. Run `python tools/voices.py --index`.

To keep a new recording from being read again by Kokoro when its text changes, delete `source/voices/<id>.key`.

These files are made by `node tools/voices_text.mjs` (also part of `tools/update.py`). Change the story itself, not the script.
