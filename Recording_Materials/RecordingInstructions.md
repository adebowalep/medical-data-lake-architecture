# Recording Instructions

You must record this yourself. It has to be your voice, your screen, your delivery. Nothing here produces the video for you.

## What you need
- `Deliverables/DataLakeExecutivePresentation.pptx` (open it in PowerPoint, Keynote or Google Slides)
- `Recording_Materials/PresentationScript.md` on a second screen or printed
- A microphone: a headset or laptop microphone in a quiet room is enough

## Option A: macOS (QuickTime Player, built in)
1. Close messaging apps and turn on Do Not Disturb so no notifications appear.
2. Open the PPTX and start the slideshow (Keynote: Play; PowerPoint: Slide Show). Check slide 7 (diagram) is sharp at full screen.
3. In QuickTime Player choose File > New Screen Recording. Click the arrow beside the record button and choose your microphone. Do not choose "Show Mouse Clicks" unless you want them; showing the pointer is useful on the diagram slide.
4. Do a 15-second test: say a sentence, stop, play it back, and confirm the voice is clear and the slide text is readable.
5. Click record, choose the slideshow window or full screen, and begin with slide 1. Advance with the arrow key at each transition in the script.
6. Stop with the menu bar stop button. QuickTime saves a `.mov`.

## Option B: Zoom, Teams, Loom or OBS
Start a recording of your screen with microphone on, share the slideshow in full screen, speak, and stop. Any tool is fine as long as slides are visible and your voice is audible.

## Export and naming
- The assignment accepts **MP4 or MOV**. Name the file `DataLakeExecutivePresentation-Video.MP4` if it is an MP4, or `DataLakeExecutivePresentation-Video.MOV` if it is a QuickTime movie. Do not just rename a `.mov` to `.mp4`; export or convert it properly (QuickTime File > Export As > 1080p creates a standard file; HandBrake can produce a true MP4).
- Duration must be **6:30 to 6:50** (assignment limit 7:00, rubric 6 to 10 minutes). If you are outside it, re-record.
- Put the file in `Deliverables/`, check its duration and readability, then run `Working/package_submission.sh`.

## Pre-recording checklist
- [ ] Slides open in presentation mode, notes hidden from the recording
- [ ] Notifications off; browser tabs and desktop clean
- [ ] Microphone level tested; no echo or fan noise
- [ ] Script rehearsed twice; stopwatch run within 6:30 to 6:50
- [ ] Speaking naturally and elaborating, not reading slide text
- [ ] Files saved with the exact required name

## After recording
1. Play it from the start to the end once; check audio and that every slide is visible long enough.
2. Confirm duration in Finder > Get Info.
3. Place it in `Deliverables/` and run `bash Working/package_submission.sh` to build `Data Architect Big Data Project.zip` with the four required files.
