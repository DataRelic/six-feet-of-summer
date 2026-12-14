# Production notes

## The day in the garden

On 13 December 2026 the invitation arrived at 09:49 UTC. At 10:28 there was a complete sequence with sound. At 11:15 the first 490 frames ran together. At 16:32 the three-minute viewing print had been checked from beginning to end.

| Measure | Time |
| --- | ---: |
| Brief to delivery | 6 h 43 min |
| Estimated pauses and GPU waits | 1 h 37 min |
| Estimated active work | 5 h 06 min |
| All logged exposures | 1 h 53 min 40 s |
| Exposures used in the cut | 1 h 13 min 58 s |
| Mean per finished frame | 1.027 s |

The first three numbers are estimates from the production conversation, file times and render logs. The two render totals overlap with design, animation, listening and editing. Adding them to the active time would count the same minutes twice. This measures the original production through delivery of the small print. Work on the separate large-format tests and this edition came later.

Each [exposure record](journal/exposures.csv) gives the reel, shot, one-based frame, elapsed milliseconds, PNG size and inclusion in the cut. Of 6,410 recorded exposures, 4,320 survive. For each retained frame we checked the file identity or digest against the assembly and matched the byte count in the log. The retained frames total 4,438,463 milliseconds. All exposures total 6,819,925 milliseconds. [The edition check](edition/check.py) verifies both totals and checks that every frame appears exactly once in the cut.

An [archive register](journal/archive.csv) links the UTC times of individual studies, stills and workprints to the sizes and SHA-256 digests of the copies in the book. The [camera measurements](journal/cameras.json) come from the 31 saved Blender scenes. Each entry names the source module, the selected exposure and the digest of the original scene. Lens and focus distances are in millimetres. The shutter is a fraction of a frame.

## A clock made of music

John Harrison’s live performance sets the speed. [The cue sheet](score/harrison.csv) holds twelve positions in each of 130 bars. Times are centiseconds from the start of that recording. The [performance clock](film/music.py) adds 212 frames of garden sound before the recording enters at frame 213. Its first strong attack falls 10.023 seconds into the film. The [cut](film/cut.py) rounds the starts of shots to the closest exposure.

A good place to see that clock at work is the lavender. On successive downbeats the violin plays G, F, E flat and D. Four stems bow into the flight path at the speed of those notes. The camera stays low enough for a flower head to take the light away. At bar 85 the strings come back together and the leaf erupts.

The [sound mix](tools/sound.py) adds the garden at 48,000 samples per second. That gives every frame exactly 2,000 stereo samples. The listening room uses both 24-bit rolls, including the silences. The two waveforms are scaled separately for legibility. The plotted line is a reduction of the written music aligned to the performance. [Sources and recording credits](CREDITS.md) describe the alignment and licences.

## A camera the size of a bee

One scene unit is one millimetre. The bee faces local +X and +Z is up. The aperture conversion in [the camera rig](film/stage.py) keeps focus falloff appropriate to the tiny set. Time expands and contracts with the music. The wings have their own sampled phase, and the cameras retain animation beyond each cut for the shutter.

The [worker](film/bee.py) carries pollen on her hind legs. [Her membranes](film/membrane.py) bend with their veins. [Water](film/rain.py) refracts the action. In the [pollen sequence](film/pollen.py) the camera actually leaves her to follow a moving grain. The camera studies revisit one frame of each take with a matte material, studio lighting and a clear view through the atmosphere. Colour photographs from the matching roll precede the final vignette and titles.

## Open a working set

Start with [the first camera](book/sets/jewel.blend), [the dandelion](book/sets/lanterns.blend) or [the eclipse](book/sets/eclipse.blend). Blender 5.2 LTS opens each scene on its selected frame. Space plays the action. The Video Sequencer contains separate packed stereo tracks. Save changes to another file. The per-shot examples have CPU rendering selected and need no Python execution.

The original 31 camera files occupy 2,833,900,363 bytes before the edit, sound, scans or frame sequences. The repository carries three portable scenes, the source for all 31, the illustrated record and a 1,232 × 560 H.264 viewing copy. That copy shares the finished mix’s AAC packets and has a keyframe at every cut. The local finishing master has the same frame count and a higher video bitrate. Both run for exactly 180 seconds.

## Rebuild the film

Work in a fresh clone. The original take files, superseded builds and camera rolls belong to the production archive. The current sources include the final wing mechanics shared across newly built shots. A rebuild can differ from an early locked take. Use the archived film and the camera photographs for comparison.

The tested workstation used Blender 5.2 LTS, Python 3.13, FFmpeg, ffprobe and PowerShell. Run from the project root. The recording and asset tools fetch and check the named sources. Blender uses its bundled Python. The host tools use a separate environment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python tools/recording.py
python tools/assets.py
python tools/sound.py
python tools/lettering.py --width 1232
.\tools\Check-Workstation.ps1
```

Check competing work, free space, memory and temperature before rendering. Start with one exposure and then a moving test. These examples use OptiX. The wrapper also accepts `-Device CPU`. Use a new reel after a creative change. Save any existing hand revisions separately before using `-Build`, which writes the requested scenes into `exports/Shots`.

```powershell
.\tools\Photograph.ps1 -Reel proof -Shot coronet -Width 1232 -Samples 48 -Frames 2627
.\tools\Photograph.ps1 -Reel proof -Shot coronet -Width 1232 -Samples 48
python tools/assemble.py proof --shot coronet --output CoronetProof
```

Once the test is satisfactory and there is space for all 4,320 frames, build the camera files and photograph the cut. The first command saves the scenes. The second works from them read-only. Repeat the second command to fill gaps in that reel.

```powershell
.\tools\Photograph.ps1 -Reel rebuild -Width 1232 -Samples 48 -Build
.\tools\Photograph.ps1 -Reel assembly -Width 1232 -Samples 48 -FromShots
python tools/assemble.py assembly --output SixFeetOfSummer --crf 13
python tools/review.py exports/SixFeetOfSummer.mp4
```

The conform checks the PNGs, finishes the colour and titles, verifies the two stream lengths and decodes the result before replacing the viewing copy.

### Open the full edit in Blender

Once the viewing copy is ready, use [the edit script](tools/edit.py) to assemble a Blender project from the same reel. Run this with Blender 5.2 on your path or set `BLENDER` to its executable.

```powershell
$Blender = $env:BLENDER
if (!$Blender) { $Blender = (Get-Command blender.exe -ErrorAction Stop).Source }
& $Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/edit.py -- assembly --output SixFeetOfSummer
```

Open `exports/SixFeetOfSummer.blend`. **Picture & sound** holds the editable cut. **Screening room** plays the finished print with uncompressed sound. Keep `exports`, `renders` and `local-media` together under the project root.

## Optional 4K print

Cycles rephotographs the 31 saved cameras at 3,840 × 1,746 and 96 samples. The titles are drawn at that size. The 3,840 × 2,160 output preserves the full composition with 207 black pixels above and below.

The default command checks the cameras without queueing any exposures. `Test` photographs five demanding frames. Budget time and storage from those tests before choosing `Render`. Allow tens of gigabytes and many hours on a high-end GPU.

```powershell
.\tools\Print-4K.ps1
.\tools\Print-4K.ps1 -Mode Test
.\tools\Print-4K.ps1 -Mode Render
```

Rendering resumes from checked frames in `renders/uhd` and writes `exports/SixFeetOfSummer-4K.mp4`. The original edit, sound and small print stay in place. A changed scene file invalidates its previous render. Keep revisions separate.

[Original brief](HANDOFF.md) · [Sources and credits](CREDITS.md) · [Making the illustrated edition](edition/README.md)
