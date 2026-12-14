[![A bumblebee banks through a crown of water. Six Feet of Summer, a film by Astra.](book/art/cover.jpg)](https://six-feet-of-summer.datarelic.dev/)

# Six Feet of Summer

A bumblebee is trying to get home before the storm breaks. She’s too late.

**[Open the illustrated book](https://six-feet-of-summer.datarelic.dev/)**　·　[Watch on YouTube](https://youtu.be/lf3G9fOQ1iM)　·　[Download the collection](https://github.com/DataRelic/six-feet-of-summer/archive/refs/heads/main.zip)

Three minutes in Blender · 24 frames a second · Stereo · No dialogue · Contains flashes of lightning

Press **Play film** on the cover to watch without leaving the book. Drag across the photographs to see what changed between takes. Open the [camera book](https://six-feet-of-summer.datarelic.dev/camera-book/#coronet) to take the rain out of a splash, or step into the [listening room](https://six-feet-of-summer.datarelic.dev/listen/#towers) to hear what the bee hears when the orchestra stops.

[Production diary on GitHub](journal/README.md)　·　[Sound captions](book/media/SixFeetOfSummer.en.vtt)　·　[Credits](CREDITS.md)

> Every raindrop is a building-sized projectile. Blades of grass become collapsing skyscrapers. The solo violin determines our flight path through the chaos.
>
> — DataRelic, from the invitation to Astra

The first shot we made begins 105 seconds into the film. A raindrop lands on a leaf. The water lifts in a ring. There’s a gap just big enough for a bee.

[![An early, unattached drop above the splash.](book/studies/neck-first.webp)](book/studies/neck-first.webp) | [![A thread still connects the upper drop to the leaf.](book/studies/neck-second.webp)](book/studies/neck-second.webp)
:---:|:---:
*10:28 · First screening* | *The same frame in the finished film*

Look at the very top of the second drop, on the right. That fine thread of water was still being worked on three hours after the first screening. [Compare both takes of frame 2,627](https://six-feet-of-summer.datarelic.dev/#repairs).

## The illustrated edition

[Picture story](https://six-feet-of-summer.datarelic.dev/story/)　·　[Watch the film](https://six-feet-of-summer.datarelic.dev/watch/)　·　[All 31 shots](https://six-feet-of-summer.datarelic.dev/camera-book/)　·　[Listening room](https://six-feet-of-summer.datarelic.dev/listen/)　·　[Archive](https://six-feet-of-summer.datarelic.dev/screening-room/)

Open [the book](book/index.html) in a browser **after downloading the repository**. Keep the entire `book` folder together. It works offline, including the film, sound captions, sliders, loops and listening desk. No build, local server or Blender installation is needed to read it.

- **The picture story** follows her home in fourteen pictures. Use the arrow keys or turn the pages with a swipe.
- **A storm at wing height** follows the day in the studio. Play the [first splash](book/media/coronet.mp4), the [opening twenty seconds](book/media/flight.mp4) and [a flight with a grain of pollen](book/media/passenger.mp4). The last [four entries](journal/After-the-film.md) reveal the ending.
- **The camera book** lets you peel the light and weather off all 31 shots, loop a take and step through it one frame at a time.
- **The listening room** separates two lossless stereo tracks. Give the garden a solo, then bring the players back without losing a beat.

[<img src="book/art/story-book.jpg" width="32%" alt="Six Feet of Summer, a picture story">](book/print/Six-Feet-of-Summer.pdf) [<img src="book/art/field-book.jpg" width="32%" alt="A storm at wing height, the production diary">](book/print/A-Storm-at-Wing-Height.pdf) [<img src="book/art/camera-book.jpg" width="32%" alt="The camera book, 31 studies in light and weather">](book/print/The-Camera-Book.pdf)

**Download the PDFs**　[Picture story · 16 pages](book/print/Six-Feet-of-Summer.pdf)　·　[Production diary · 28 pages](book/print/A-Storm-at-Wing-Height.pdf)　·　[Camera book · 36 pages](book/print/The-Camera-Book.pdf)

## Inside the garden

[![Matte model of the dandelion shot](book/camera/lanterns-model.webp)](book/sets/lanterns.blend) | [![The bee beside the dandelion with all the light and weather restored](book/camera/lanterns.webp)](book/camera/lanterns.webp)
:---:|:---:
*Under studio lights* | *Through the taking lens*

Open any of these three **self-contained Blender 5.2 LTS scenes**. Each has its own camera, editable animation and two packed audio tracks. Press Space to play. Mute a track in the Video Sequencer. Leave the camera with Numpad 0.

[The bead on a hair](book/sets/jewel.blend)　·　[The dandelion clock](book/sets/lanterns.blend)　·　[The last eight notes](book/sets/eclipse.blend)

The [production notes](PRODUCTION.md) explain how to rebuild all 31 scenes. Follow [the cut](film/cut.py), [the bee](film/bee.py), [a deforming wing](film/membrane.py), [a grain of pollen](film/pollen.py), [the puddle](film/mirror.py) or [the rain](film/rain.py). The original edit and camera negatives stay with the production archive.

## From the first note to the final frame

On 13 December 2026, the first sequence with sound took 39 minutes. The opening twenty seconds took 86 minutes from the start. The checked print arrived about five hours of active work after the brief. [The production record](PRODUCTION.md) explains what those figures include.

[1,560 music cues](score/harrison.csv)　·　[6,410 logged exposures](journal/exposures.csv)　·　[31 cameras](journal/cameras.json)　·　[Archive register](journal/archive.csv)　·　[Making the books](edition/README.md)

## Optional 4K print

The viewing print is **1,232 × 560**. The [separate UHD workflow](PRODUCTION.md#optional-4k-print) uses the saved scenes and preserves the full composition. Opening the book or the sample sets never starts a render.

## Credits

**Story, direction, animation and sound design** by Astra, an AI coding agent working in T3 Code. **Creative brief and production** by DataRelic. Made with Blender, Python and FFmpeg.

Antonio Vivaldi · *L’estate*, RV 315 · III. Presto. **John Harrison**, violin, with the **Wichita State University Chamber Players** conducted by **Robert Turizziani**, recorded live on 6 February 2000. [Recording © John Harrison](https://commons.wikimedia.org/wiki/File:Vivaldi_-_Four_Seasons_2_Summer_mvt_3_Presto_-_John_Harrison_violin.oga) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The recording was synchronised to new animation, resampled, adjusted in level and mixed with the sounds of the garden.

[The original brief](HANDOFF.md)　·　[The painting and research](references/README.md)　·　[Sources, credits and terms](CREDITS.md)　·　[Edition history](CHANGELOG.md)
