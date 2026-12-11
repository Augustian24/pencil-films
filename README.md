# Pencil Films

A design by [innocrafted codes](https://codes.innocrafted.com) · [@Augustbuilds](https://x.com/Augustbuilds).

Short graphite comedies drawn entirely in code: one character, one prop, one surprising response. The lines boil like a
pencil test while the paper stays still, a synthesised score lands every beat, and each film ends on a title card and a
circular iris.

![Make a Wish](examples/make-a-wish/poster.webp)

## Features

- Two finished short films, Loose Thread and Make a Wish: one character, one prop and one surprising response.
- Graphite lines that redraw at 8 fps over paper that never moves, like a pencil test.
- Faces that act: blinks, glances, lifted brows and mouth shapes, all keyed by hand.
- A score and pencil foley composed in code and timed to the frame.
- Each film ends on an illustrated title card and a closing circular iris.
- A 4K 16:9 master, plus a 1080 × 1920 vertical version of Make a Wish.

## How it's made

- **Python:** NumPy for maths, OpenCV for anti-aliased drawing at 16× sub-pixel precision, Pillow, and SciPy for smooth paths.
- `pencil.py` draws splines and the boiling stroke, `art.py` the paper and shapes, `actor.py` the face, and `film.py` holds the timing tables, the camera cuts and the render. `score.py` writes the soundtrack.
- Frames are piped straight into FFmpeg with the score, then loudness-normalised and encoded to H.264.

## Assets and licences

| Part | Source | Licence |
|---|---|---|
| Films, drawings and code | Original | MIT |
| Music and sound effects | Synthesised by `score.py` | MIT |
| Images, fonts, samples | None | — |

## Controls

| Command (run inside a film's folder) | What it does |
|---|---|
| `python3 score.py` | Writes `score.wav` |
| `python3 film.py` | Renders the 4K 16:9 film next to the folder |
| `python3 film.py phone` | Make a Wish only: the 1080 × 1920 vertical version |
| `python3 film.py board sheet.png` | A contact sheet of key frames, for checking timing |
| `python3 ../endings/endings.py` | Adds the illustrated end title and iris to a finished short |

To render any example to a video on your own machine, use [innocrafted-render](https://github.com/Augustbuilds/innocrafted-render): `node render.mjs ../pencil-films --list`.

## Use the skill

Give your coding assistant [SKILL.md](SKILL.md) when starting a film. To use the flavour in a chat, copy an example's JSON
and replace the title and scene with your idea.

| Film | Watch | JSON prompt | Source |
|---|---|---|---|
| Loose Thread | [preview](examples/loose-thread/preview.mp4) | [loose-thread.json](examples/loose-thread/loose-thread.json) | [source/loose-thread](source/loose-thread/README.md) |
| Make a Wish | [preview](examples/make-a-wish/preview.mp4) | [make-a-wish.json](examples/make-a-wish/make-a-wish.json) | [source/make-a-wish](source/make-a-wish/README.md) |

## Render a film

Each film is a small Python project. You need Python 3 with NumPy, SciPy, OpenCV and Pillow, plus FFmpeg.

```bash
cd source/make-a-wish
python3 score.py        # writes score.wav
python3 film.py         # writes the 4K film next to this folder
python3 film.py phone   # Make a Wish only: the vertical version
```

[source/endings/endings.py](source/endings/endings.py) adds the illustrated end title and iris to any finished short.

## Contribute

To suggest a film, open an issue with its prop and its gag. For an example, include the branded JSON, a poster, a short
preview and the film's source.

[MIT licence](LICENSE)
