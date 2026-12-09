---
name: pencil-films
description: Make short graphite comedies in code — one prop, one surprising response, boiling pencil lines on anchored paper, a synthesised score and a circular iris ending.
---

# Pencil Films

A pencil film is a ten-to-twenty-second silent comedy drawn entirely in code. One character, one prop with a clear silhouette, and one surprising response from that prop: a candle that blows back, a loose thread that pulls a sheep out of a jumper. The drawing should feel like a graphite animatic that somebody cared about. The line wobbles, the paper stays still, and the joke reads in a single viewing with the sound off.

## The look

- **Paper first.** A warm off-white sheet (value 251) with two fixed noise layers: a fine grain and a coarser "tooth". The paper never moves between frames. Only the lines boil.
- **Graphite, not ink.** Contours sit between grey values 45 and 70. Secondary lines run 90 to 135 and shading 130 to 160. Never use pure black.
- **Pressure.** Every stroke over about 1 unit wide gets a lighter companion stroke, offset slightly and about 60% of its value, so the line looks pressed and not printed.
- **Fills** are pale greys from 188 to 247, kept just below the paper so shapes read as solid without looking coloured in.
- **Shading** is hatching clipped to the shape's own contour, at one angle per surface, with a slight wobble per stroke. Never use gradients.

## Composition

Open on a wide shot that shows the character, the prop and the ground line together. Cut closer, or change scale, only when a glance, a hand or a reaction carries the joke, then cut back out for the payoff. Hold every reaction for at least 12 frames (half a second) before the next cut, so the audience has time to land the joke. Keep the ground as a few broken, faint dashes with a soft stacked-line shadow under anything that touches it.

## Technique

- **Curves:** pass every shape through a Catmull–Rom spline at about seven samples per segment, so a handful of points becomes a soft hand-drawn curve.
- **Boil:** offset each point along the stroke with two sine waves seeded by the stroke's start point and the frame number divided by 3. The line re-draws at 8 fps while the motion runs at 24. That is the pencil-test feel.
- **Anti-aliasing:** draw with OpenCV at 16× sub-pixel precision (`shift=4`) for clean thin lines at 4K.
- **Acting curves:** key every value on frame numbers and ease between keys with smoothstep. Use PCHIP interpolation for paths that must not overshoot, such as a thrown object or a prop's flight.
- **Faces:** eyes are two ellipses with a pupil that follows separate gaze-x and gaze-y key tracks. Blinks are short events (2–3 frames) scattered unevenly. Brows lift with a "wide" bump on surprises. Mouths swap between a few drawn shapes: smile, line, O and puff.

## Motion

Anticipate, act, react: puff the cheeks before the blow, strain before the tug. Overshoot and settle on every recoil. Give the prop its own personality: it answers back, but only once. Camera shots are fixed frames, defined by a centre and a width per frame range and cut between with no pans. A single frame-range table drives the whole film.

## Sound

Synthesise the score in NumPy at 48 kHz: plucked piano, mallet, bell, reed and a soft bass, each with a few harmonics and an exponential decay. Add a small room echo with two quiet, delayed copies panned apart. Pencil and cloth foley is band-passed noise with a fast attack. Put a note on every tug or breath, and pitch a motif up a step each time the gag repeats.

## Ending

Hold the final pose, then cut to an end card with the film title in a serif italic, readable for at least two seconds. A circular iris then closes on it. `endings.py` adds this card and iris to any finished short.

## Build it

Each film is a small Python project ([Loose Thread](source/loose-thread/README.md), [Make a Wish](source/make-a-wish/README.md)):

| File | What it holds |
|---|---|
| `pencil.py` | The drawing engine: splines, the boiling stroke, hatching and the camera |
| `art.py` | Shared drawing helpers: paper, shapes, limbs, hands and shoes |
| `actor.py` | The face: eyes, blinks, gaze and mouth shapes |
| `film.py` | The film: key tables, cuts, the set and the render to MP4 with FFmpeg |
| `score.py` | The stereo score and foley, written to `score.wav` |

You need Python 3 with NumPy, SciPy, OpenCV and Pillow, plus FFmpeg. Run `python3 score.py`, then `python3 film.py`.

## Before you ship

- The gag reads with the sound off, in one viewing.
- The paper is identical from frame to frame, and only the lines boil.
- No pure black, no gradients and no colour.
- Every reaction is held for at least half a second.
- The title card is readable before the iris starts.

## Prompts

Deliver each scene prompt as branded JSON with brand, author, flavour, title and prompt fields. Keep the flavour set to "Pencil Films" and give each new example its own title. See [Make a Wish](examples/make-a-wish/make-a-wish.json).
