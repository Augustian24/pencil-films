# Loose Thread

An original pencil short, composed for 16:9. The master is 3840 × 2160 at 24 fps. The final card shows only the film title and ends with a circular iris.

To rebuild on macOS, install Python 3, NumPy, OpenCV, Pillow and SciPy, with FFmpeg on the command line. The end title uses the macOS Georgia Bold Italic font. From this source directory run:

```sh
python3 score.py
python3 film.py
```

The stereo master is score.wav. Film timing, artwork and the iris are in film.py, with facial drawings in actor.py and shared pencil drawing functions in art.py and pencil.py.
