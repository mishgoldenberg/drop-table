# How to make a video like this with Claude

![The table, the smash and the wireframe](preview.jpg)

I made the DROP TABLE reel on [@mish.builds](https://www.instagram.com/mish.builds/) with Claude. No filming, no AI video generator. Claude wrote code, and the code built the table, broke it and lit the room in Blender, a free 3D program.

You don't need to know 3D. You describe what you want, look at the picture, and say what's wrong with it.

## 1. Get the tools

- [Blender](https://www.blender.org/download/) 5 (free)
- Claude. [Claude Code](https://claude.com/claude-code) is easiest, because it can run Blender and look at the pictures itself
- [ffmpeg](https://ffmpeg.org/download.html) to turn the pictures into a video

A graphics card makes it much faster. It works without one, just slowly.

## 2. Break your first table

Download [`starter.py`](starter.py) and run this in the same folder:

```
blender -b --python starter.py
```

If it says "blender not found", use the full path to the program, for example `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"`.

You get three pictures in `frames/`:

![A plain table falls and breaks](starter.jpg)

For the whole video:

```
blender -b --python starter.py -- all
ffmpeg -framerate 30 -i frames/%04d.png -pix_fmt yuv420p table.mp4
```

The numbers at the top of the file change the height, the pieces, the colours and the slow motion.

## 3. Make it yours

Give `starter.py` to Claude and ask for one change at a time:

1. "Run this and show me the pictures. Then put four chairs around the table."
2. "Add food: spaghetti, bread, a glass of wine. Everything made in code, no downloads."
3. "The wood looks like plastic. Make it look old and used."
4. "Hang the table from four ropes. Tie them to iron rings, so they really look attached."
5. "Make the ropes snap one by one, then play the crash in slow motion."

## What helped me most

- **Pictures first, video last.** Get one still right before you render hundreds of frames.
- **Say what looks wrong, not how to fix it.** "The ropes don't touch the table" is enough.
- **Ask for small previews.** A tiny, grainy version shows if the movement works in a minute or two.
- **Let physics do the breaking.** Blender works out where every piece lands.
- **Add sound.** Free recordings from [Freesound](https://freesound.org/) make the crash feel real. Check the licence of each one.

## The full scene

`full/` has the code from the reel. It's big and was written for one video, so use it to look things up rather than as a starting point.

```
cd full
blender -b --python sim_tilt.py
blender -b --python sim_smash.py -- 220
blender -b --python film.py -- frames=74-622 out=fr
blender -b --python film.py -- frames=622-752 out=fr
blender -b --python film2.py -- part=open frames=0-32 out=op
blender -b --python film2.py -- part=open frames=32-98 out=op
blender -b --python film2.py -- part=outro frames=0-36 out=ou
blender -b --python film2.py -- part=outro frames=36-228 out=ou
blender -b --python film2.py -- part=outro wire=1 frames=57-141 out=wr
```

The opening (`op/`), the story (`fr/`) and the outro (`ou/`, with the wireframe in `wr/`) are joined afterwards. It needs an NVIDIA RTX card (for others, change `OPTIX` in `eye.py`), and all the frames take a few hours. Captions, voice and sound are not included.

MIT license.
