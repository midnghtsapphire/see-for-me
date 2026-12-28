# Demo video script (target length: under 2 minutes)

Record the terminal and the large-print pages. Spoken narration can be read aloud or generated with espeak-ng. Keep on-screen text large.

| Time | Screen | Narration |
| --- | --- | --- |
| 0:00-0:10 | Title card: "See For Me - a low-vision reading assistant built on QVAC VisionPsy2" | "See For Me helps people with low vision read labels, bills and screens. It runs QVAC VisionPsy2 locally." |
| 0:10-0:25 | Show examples/02_dark_washer_screen.png full screen | "This washer screen has small grey text on a dark background. For someone with low vision, it is almost invisible." |
| 0:25-0:45 | Terminal: python3 -m seeforme.agent examples/02_dark_washer_screen.png, then open results/02_dark_washer_screen/reading.html and play reading.wav | "See For Me checks the photo, asks VisionPsy2 to read it, and shows the answer in large black text on white, and reads it aloud. Cycle Delicates, time left 47 minutes, door locked." |
| 0:45-1:00 | Terminal with -q question; show the answer section | "You can also ask a question. How many minutes are left, and is the door locked? VisionPsy2 answers: 47 minutes, and the door is locked." |
| 1:00-1:12 | examples/01_medicine_label.png and its reading page | "On a clear pharmacy label, VisionPsy2 reads every line correctly, with no warnings." |
| 1:12-1:30 | Tricky case 1: examples/03_blurry_cropped_bill.png and its reading page, highlight the warning | "This bill is blurry and cut off at the right edge. VisionPsy2 read the visible text but did not notice the cut-off line. See For Me saw letter strokes running off the edge and warned: some text may be missing." |
| 1:30-1:50 | Tricky case 2: examples/07_unreadable_nutrition.png, its reading page with the mismatch warning | "This nutrition label is too small and blurred to read. VisionPsy2 still wrote a confident label with invented numbers. See For Me re-read an enhanced copy, saw the two readings disagree, and told the reader to check it or take the photo again." |
| 1:50-2:00 | Repo page and results/RESULTS.md | "Code, setup and all results are in the repository. See For Me: VisionPsy2 reads, and the reader gets large print, speech, and an honest warning when the photo cannot be trusted." |
