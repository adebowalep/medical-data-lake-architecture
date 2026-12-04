import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script_data import SLIDES, WPM, words, secs, est_seconds
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Recording_Materials")
os.makedirs(OUT, exist_ok=True)
fmt = lambda s: f"{int(s)//60}:{int(s)%60:02d}"
tot = sum(secs(s["target"]) for s in SLIDES)

# ---------------- script
L = ["# Presentation Script: Data Lake Value Proposition", "",
     "Audience: the company's non-technical executive leadership. Goal: persuade them to approve a proof of concept.", "",
     f"Target length **{fmt(tot)}** (assignment maximum 7:00; rubric range 6:00-10:00). Word count about {sum(words(s['text']) for s in SLIDES)} at roughly {WPM} words per minute.", "",
     "**How to use this script.** It is written to be spoken, not read. Practise it aloud three times, then record using your own words where they come more naturally; "
     "the rubric requires you to elaborate on the slides rather than read them word for word. Pause for a breath at each slide change. "
     "Figures quoted (8,000 facilities, 15 million files a day, 15-20% yearly growth, about 8 TB) come from the company profile. "
     "Latency and recovery numbers are proposed targets, so the script calls them targets.", "", "---", ""]
cum = 0
for s in SLIDES:
    t = secs(s["target"])
    L += [f"## Slide {s['n']}: {s['title']}  ({s['target']}, runs {fmt(cum)} to {fmt(cum+t)})", "",
          f"*Cue:* {s['cue']}", "", s["text"], ""]
    if s["transition"]:
        L += [f"*Transition:* {s['transition']}", ""]
    cum += t
L += ["---", "", "## Delivery tips", "",
      "- Talk to one person (the CTO). Short sentences. Do not read slide text aloud; the audience can read it faster than you can say it.",
      "- On slide 2 and slide 6, pause after each number so it lands.",
      "- On slide 7 (diagram) trace the path with the mouse pointer: orange path first, blue path second, bottom bands last.",
      "- If you run long, cut the optional sentences marked in PresentationTiming.md, not the final decision request.",
      "- Do not claim guarantees. Use the words target, proposed and proof of concept."]
open(os.path.join(OUT, "PresentationScript.md"), "w").write("\n".join(L))

# ---------------- timing
T = ["# Presentation Timing", "", f"Planned total: **{fmt(tot)}** (window required: 6:30 to 6:50). Pace assumption: {WPM} words per minute.", "",
     "| Slide | Title | Words | Target | Cumulative end | Estimated at pace |", "|---|---|---|---|---|---|"]
cum = 0
for s in SLIDES:
    t = secs(s["target"]); cum += t
    T.append(f"| {s['n']} | {s['title']} | {words(s['text'])} | {s['target']} | {fmt(cum)} | {fmt(est_seconds(s))} |")
T += ["", f"Total words {sum(words(s['text']) for s in SLIDES)}; estimated {fmt(sum(est_seconds(s) for s in SLIDES))}; planned {fmt(tot)}.", "",
      "## If you finish outside 6:30 to 6:50", "",
      "**Too long (over 6:50)** cut in this order: (1) slide 2, the sentence beginning 'We have already upgraded'; (2) slide 3, the last sentence; (3) slide 5, 'Many of you know the data warehouse'; (4) slide 7, the sentence about rejected alternatives.", "",
      "**Too short (under 6:30)** add: (1) one concrete example on slide 4 (a facility sending a corrected file after an error is quarantined and replayed); (2) on slide 8, why each step has a checkpoint (we compare results with the old system before moving on).", "",
      "Practise with a stopwatch; record only when two practice runs land within the window. Check the recording's duration in the file details afterwards."]
open(os.path.join(OUT, "PresentationTiming.md"), "w").write("\n".join(T))

# ---------------- recording instructions
R = """# Recording Instructions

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
"""
open(os.path.join(OUT, "RecordingInstructions.md"), "w").write(R)
print("docs written")
