# Reading a screen recording

How to get frames out of a recording and use them to find a cause.

Measure a recording before proposing a cause: fitted against the map data it gave the mechanism of a fault that two rounds of guessing had missed.
- Without ffmpeg or OpenCV, Blender does it in background mode: `blender -b -P frames.py -- <mp4> <out folder> <step> <percent> [first last]`. The script adds the movie as a sequencer strip
  (`scene.sequence_editor.sequences.new_movie`), sets the render size to the strip's, `use_sequencer = True`, JPEG output and `frame_step`, and renders the animation. (Done with Blender 3.5.)
- Take every 15th frame at 50 % for an overview, then every frame at 100 % around the moment.
