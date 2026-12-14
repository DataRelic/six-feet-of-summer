# Making the illustrated edition

The complete book is checked in under [book](../book/). Open [the front cover](../book/index.html) from a downloaded checkout. Keep its subfolders together. Use a current browser with JavaScript, H.264 and AAC. FLAC and Web Audio enable lossless listening and live mixing. The three PDFs, photographs, MP4s and captions are also ordinary files. The three sets open in Blender 5.2 LTS.

## Where to change something

| Part | Source |
| --- | --- |
| Story, journal, afterword, film link and credits | [notebook.py](notebook.py) and [CREDITS.md](../CREDITS.md) |
| Shot selection, picture descriptions and camera notes | [plates.py](plates.py) and [measurements](../journal/cameras.json) |
| Rhythm, waveform and passage boundaries | [soundtrack.py](soundtrack.py), [performance data](../journal/performance.json) and [the cue sheet](../score/harrison.csv) |
| Pages and GitHub journal | [templates](templates/), [press.py](press.py), [production notes](../PRODUCTION.md) and [the brief](../HANDOFF.md) |
| Type, navigation, player, light table and audio controls | [book/ui](../book/ui/) |
| Book covers, reading fonts and typesetting | [artwork.py](artwork.py), [web_assets.py](web_assets.py) and [printer.py](printer.py) |
| Captions | [English WebVTT](../book/media/SixFeetOfSummer.en.vtt) and [the three short versions](../book/media/) |
| Static web edition, including individual takes and FLAC tracks | [build.py](web/build.py) |

The press generates the ten HTML files, four data scripts in `book/ui` (`answer.js`, `captions.js`, `music.js` and `plates.js`), the copy of the tabular records, both journal Markdown files, the root README and the book inventory. Edit the source for each. The remaining JavaScript and CSS are authored directly. The print and web editions share the manuscript and choice of photographs.

## Rebind from a fresh checkout

Use Python 3.13, FFmpeg, ffprobe and Poppler’s `pdftoppm`. Work at the repository root. The standard desktop browser checks use Playwright. None of these commands starts Blender.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r edition/requirements.txt
python -m playwright install chromium
python edition/printer.py
python edition/check_pdfs.py
python edition/press.py
python edition/check.py
python edition/browser_check.py
```

The typesetter writes matching files to `output/pdf` and `book/print`. To revise just one, use `python edition/printer.py field`, `story` or `camera`. Check the contact sheets and individual pages under `tmp/pdfs`. The three cover photographs are made from the first pages. Rerun the press after every change under `book`. The [permanent address](https://six-feet-of-summer.datarelic.dev/) in the manuscript supplies the cover, README, journal and print links. GitHub’s About website uses the same address. Rebinding has no effect on hosting or repository visibility.

The [integrity check](check.py) resolves links and anchors, checks the issued workprints and every image, matches the lens and frame records, inspects caption times, and reconstructs the stereo mix against the original PCM digest. [Browser tests](browser_check.py) cover the reader, comparison controls, keyboard navigation, captioned player, shot loops and the listening desk. Pass `--origin` with the deployed HTTPS root for network tests.

## What needs the original production archive

The historical files capture different stages in the work. The first spray test and the three workprints cannot be reconstructed by rendering the latest sources. The web copies, measurements, checksums, audio, posters and both sides of the comparisons are already in the checkout.

- The [archive register](../journal/archive.csv) records the time of each original and the digest of its published copy. The [exposure log](../journal/exposures.csv) identifies every frame that survived the edit. Run [the edition check](check.py) to verify the published copies and all 4,320 selections.
- [models.py](models.py) visits the locked scenes in Blender, records each lens, replaces materials in memory and photographs the sets on CPU. Pass one or more shot names after `--` to select studies. The output goes to `scratch/field-models`. It leaves the original scenes untouched.
- [sets.py](sets.py) prepares three self-contained copies from the saved cameras and packs the exact stereo extracts. It checks the camera, frame range, object counts, sound, relative paths and script flags on reopening. Run with `--check` after `--` to verify existing sets against the production WAVs.
- [soundtrack.py](soundtrack.py) requires the three original stereo rolls. It insists that their sum reconstruct the master before cutting 24-bit FLAC pairs. It also checks that the two attacks compared at the end have exactly the same spacing at all four notes.
- [screening.py](screening.py) takes the higher-bitrate viewing master from `exports`. It encodes the picture in two passes, puts a keyframe at every cut and checks the audio packets against the master. The opening, splash and pollen workprints are independent original exports.
- [artwork.py](artwork.py) typesets the cover, social card and upload thumbnail from the archived unlettered splash and original engraving. [web_assets.py](web_assets.py) prepares two smaller cover encodings and the web fonts. Both can use the checked-in assets.

See the [production notes](../PRODUCTION.md#rebuild-the-film) before any photography. Rebuilding the book never requires a new film render.

## How the two players work

All normal **Watch** and **Play film** controls on the website open the owner’s [YouTube upload](https://youtu.be/lf3G9fOQ1iM) in a native dialog. The iframe is created on request at `www.youtube-nocookie.com`. Its referrer contains the origin only. Closing the dialog removes the player. Opening it stops other sound on the page. A reader can explicitly choose **Play MP4** for the captioned local print, or use the direct YouTube link. Opening the book from disk uses the local film automatically. No analytics, third-party fonts or third-party player scripts are loaded by the book.

The camera book uses the local print on disk. For HTTPS the web builder splits that print into 31 small, independently playable takes without re-encoding. It compares every compressed video sample to the original at the same position. Each loop fetches just its own take. The three historical workprints are available on demand.

The listening room uses no movie stream. Each passage has two synchronised FLAC tracks. On disk a script delivers the pair to the audio decoder to avoid local file restrictions. On HTTPS the builder extracts and verifies the original FLAC bytes and serves only those. The player queues one passage ahead, schedules both buffers on a shared clock, and changes gain without changing the playback position.

[audio.py](audio.py) rebuilds three portable AAC listening copies and the three short answers directly from the verified lossless rolls in the book. Browsers without Web Audio use these recordings with the same bookmarks and passage controls. Readers can download the three long mixes from the listening room. The camera book and selected entries in the diary cue the finished film to the corresponding whole second. Closing the dialog leaves the page in place.

## Build a static web copy

The [web builder](web/build.py) verifies the book inventory and writes a separate directory of static files. Give it an empty destination and the intended HTTPS root. It uses that address for canonical links, sharing cards and the sitemap. The command only writes files on disk.

```powershell
python edition/web/build.py main output/site --origin https://six-feet-of-summer.datarelic.dev/
```

To read the book offline, open [the original cover](../book/index.html). It includes the complete film and listening room without a web server.
