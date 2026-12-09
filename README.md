# Pencil Films

An [innocrafted codes](https://github.com/Augustian24/innocrafted-codes) design skill by [@Augustbuilds](https://x.com/Augustbuilds).

Short graphite comedies drawn entirely in code: one character, one prop, one surprising response. The lines boil like a
pencil test while the paper stays still, a synthesised score lands every beat, and each film ends on a title card and a
circular iris.

![Make a Wish](examples/make-a-wish/poster.webp)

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
cd skills/pencil-films/source/make-a-wish
python3 score.py      # writes score.wav
python3 film.py wide  # writes the MP4 next to this folder
```

[source/endings/endings.py](source/endings/endings.py) adds the illustrated end title and iris to any finished short.

## Contribute

To suggest a film, open an issue with its prop and its gag. For an example, include the branded JSON, a poster, a short
preview and the film's source.

[MIT licence](LICENSE)
