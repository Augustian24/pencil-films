# Make a Wish

An original 10.5-second graphite animation and stereo score by Augustbuilds.

The film uses Python 3 with NumPy, SciPy and OpenCV. FFmpeg must be available on the command line. Pillow is used only by the optional contact-sheet preview.

From this source folder, run the following commands to rebuild both MP4s in its parent folder.

```sh
python3 score.py
python3 film.py phone
python3 film.py wide
```

`score.wav` is the original editable stereo mix. The individual notes and effects are in `score.py`. Character acting, camera cuts and scene timing are in `film.py`, measured in frames at 24 fps.
