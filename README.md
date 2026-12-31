# Family Museum Viewer

Walk through a family tree as if it were a museum. It runs in a web browser, on a computer or a phone, with nothing to install.

You start in the street, go in between the columns, and find a living oak in the middle of the building with one leaf for every person. **Going up is going back in time:** each floor is a hundred years older, and its rooms look like houses of that century. The four corners belong to the four grandparents, and a colored line in the floor leads you along each family.

## Finding your way

| | Computer | Phone or tablet |
|---|---|---|
| Walk | Click the floor, or use the arrow keys or W A S D | Tap the floor, or hold the arrows |
| Look around | Move the mouse, or rest it near the side of the window to keep turning (Help switches this off); dragging works too | Drag with a finger |
| See a picture, read a story, sit down, work something | Click it | Tap it |
| Be shown around | **Guided walk** | **Guided walk** |
| Tell the museum who you are | Type your name at the door. Family members answer one question, and every label then says how that person is related to **them**. Change it under **Help** | the same |
| Go straight to a person, a family, a time or a story | **Go to…** The search knows names, places and ideas: "space" finds the rocket men | the same |
| See the whole building from outside | **3D map**: drag to turn and tilt, right button to slide, wheel to zoom, then click a room or a picture | One finger turns, two fingers slide and zoom |
| Hear a picture's story | **Listen**, or press the brass button beside its label | the same |

Doors open by themselves. Hold a phone sideways.

## Using it for your own family

The building fills itself from data files. Change these, run the tools, and it becomes your museum:

| File | What it holds |
|---|---|
| `config.json` | The name over the door, the welcome text, where visitors start |
| `assets/data/content.json` | The people (`id`, `name`, dates, how they are related, life story, facts, pictures) and the stories |
| `assets/pics/` | The pictures, one JPEG per picture id |
| `tools/layout.py` | The rooms, and which people and stories hang in which room |
| `assets/voices/` | One MP3 per story, named after its id. Every story, life and room has one, read by Kokoro (`tools/voices.py`, on the graphics card or the processor) |
| `docs/voice-scripts/` | The words of every recording as plain text, ready for another voice such as ElevenLabs |
| `assets/map/` | A photograph of every room for the 3D map, made by `tools/mapshots.mjs` |
| `assets/data/search.*` | The search by meaning, made by `tools/search.py` with [Ollama](https://ollama.com/) and its `embeddinggemma` model |
| `assets/music/` | The music. `docs/LYRIA_PROMPTS.md` has a prompt for every room |

`python tools/update.py` runs every step in order after a change: it hangs the pictures again, draws the labels, and relights only the rooms that changed. Relighting needs [Blender](https://www.blender.org/) 5.2 and a graphics card; textures and models are fetched by `tools/fetch_assets.py`.

The top floor is always under construction. When research reaches an older century, it becomes the next floor.

## How sure is it?

Every person carries a label: proven, probable, possible, or no record yet. The label is on the wall, and "How we know" gives the reasons.

## Running it on your own computer

Double-click `Open museum.bat` on Windows, or run `python tools/serve.py 8123` and open <http://127.0.0.1:8123/>.

## Credits

See [CREDITS.md](CREDITS.md). The viewer is written with [three.js](https://threejs.org/).

## Whose museum is it?

The texts are written for one person, named in `config.json` under `visitors.me`. `src/who.js` works out everybody else's
relationships from the pedigree numbers, so "your great-grandfather" is right for a cousin, a parent or an in-law. A
visitor who is not family reads "Kevin's great-grandfather" instead. Sentences that say "your" have a second version under
`visitors.rooms` and `visitors.lives`: `{p2}` becomes "your father" (or whatever person p2 is to the visitor), `{p2's}`
"your father's", `{me}` "you" and `{me's}` "your". What a visitor types is kept on their own device and sent nowhere.
