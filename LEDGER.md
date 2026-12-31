# Ledger

Append-only record of changes to this repository.

## 2026-12-28 - Prototype created

- What: Built "See For Me", a low-vision reading assistant that uses QVAC VisionPsy2-850M (GGUF, Q4_K_M) through llama.cpp b11938 on CPU.
- Why: Entry for the VisionPsy Hackathon: Build Agents That See on DoraHacks, Everyday apps track. Submissions open 2027-01-11 12:00 UTC and close 2027-01-17 16:00 UTC.
- How: The agent checks the photo with pixel measurements, asks VisionPsy2 to read it, and when the photo is dark, low contrast, blurry, tiny or cut off, makes an enhanced copy and asks again. If the two readings disagree, or the photo is cut off or very degraded, the large-print page warns the reader. Output is a white-background, large-text HTML page and an optional spoken WAV from espeak-ng.
- Results: Clear pharmacy label, dark washer screen, two look-alike bottles and faint date stamp were read correctly. On the blurry bill cut off at the right edge, VisionPsy2 did not flag the cut-off line; the pixel check warned the reader. On the nutrition label too degraded to read, VisionPsy2 produced invented numbers; the two readings disagreed and the reader was warned. Details in results/RESULTS.md.
- Files: README.md, LICENSE, CHANGELOG.md, LEDGER.md, .gitignore, requirements.txt, seeforme/, examples/, results/, scripts/, tests/, docs/, Library/.
- Checks: python3 -m unittest discover -s tests: 6 tests passed. No secrets, keys or personal data are stored. Example images are synthetic.
- Next: During the hackathon week (11 to 17 January 2027), improve the prototype, re-run results, upload the demo video to a public link, and submit on DoraHacks.

## 2026-12-28 - Setup script fix

- What: Changed `scripts/setup.sh` dependency step.
- Why: A fresh clone test ran `./scripts/setup.sh`; the llama.cpp binaries and VisionPsy2 GGUF files downloaded, but the script ended with "No module named pip" on this machine, where Python has no pip module.
- How: If Pillow and NumPy already import, the step is skipped. Otherwise it uses `python3 -m pip` if available, then `uv`, and otherwise prints an install hint.
- Checks: Re-ran `./scripts/setup.sh` in the fresh clone; it finished and printed the setup-done message. The agent then read `examples/03_blurry_cropped_bill.png` and warned that text runs off the edge. Unit tests: 6 passed.

## 2026-12-30 - Add demo video narrated by Audrey Evans

- Time: 2026-12-30 22:39 MT.
- What: Added `docs/demo-audrey-voice.mp4` and `docs/demo-audrey-voice.srt`.
- Why: Audrey Evans requested narration using her own voice on HeyGen.
- How: Generated narration from the existing demo narration with Audrey Evans's HeyGen voice clone and combined it with the video using FFmpeg. Retimed the existing scenes to the new narration, preserving the original on-screen headings. The original `docs/demo.mp4` remains unchanged.
- Verified: 68.40 seconds, under the contest limit of 2 minutes. Full video decoded successfully; checked audio and video streams and compared frames. No additional purchase or Git LFS was used.
- Files: docs/demo-audrey-voice.mp4, docs/demo-audrey-voice.srt, CHANGELOG.md, LEDGER.md.

## 2026-12-30 23:17 MT - Shortened narration and smooth transitions

- What: Added docs/demo-audrey-voice-v2.mp4, docs/demo-audrey-voice-v2.srt, docs/demo-audrey-voice-v2.script.md.
- Why: Audrey Evans reported that words were cut off and transitions were abrupt, and requested shorter, simpler narration.
- How: Shortened each narration section and generated a separate HeyGen clip for each section in Audrey Evans's voice. Checked each clip with speech recognition before editing. Included every complete clip, added silence after each section, and used 0.6-second video and audio crossfades only during silence. Held the final card for 3 seconds after the last word and faded out the audio and video.
- Verified: Duration 54.04 seconds. Full decode succeeded. Checked frames and audio at every transition and during the final 10 seconds.
- Files: docs/demo-audrey-voice-v2.mp4, docs/demo-audrey-voice-v2.srt, docs/demo-audrey-voice-v2.script.md, CHANGELOG.md, LEDGER.md.
