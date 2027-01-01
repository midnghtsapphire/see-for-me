# Changelog

All notable changes to this project are recorded here.

## 2026-12-28

- Created the See For Me prototype for the VisionPsy Hackathon (Everyday apps track).
- Added the agent in `seeforme/agent.py`: photo checks, VisionPsy2 reading, enhanced re-read, agreement check, large-print HTML page and spoken reading.
- Added six synthetic example photos in `examples/` and recorded results in `results/` and `results/RESULTS.md`.
- Added setup, batch-run, results and demo-video scripts, plus checks in `tests/`.
- Added README, Apache 2.0 LICENSE, `Library/` with hackathon rules notes, demo script and a 78-second demo video.

- Fixed `scripts/setup.sh` so it no longer stops on systems where `python3 -m pip` is missing. It now skips installation when Pillow and NumPy are already present, and otherwise uses pip or uv.

## 2026-12-30

- Added a demo video with narration in Audrey Evans's voice (`docs/demo-audrey-voice.mp4`) and synchronized captions. The original video is unchanged.

## 2026-12-30 — Shortened narration and smooth transitions

- Added docs/demo-audrey-voice-v2.mp4, with shorter narration, synchronized captions, 0.6-second crossfades, and a held and faded ending. Earlier videos are unchanged.

## 2026-12-31 (demo video v3 with presenter)

- Added docs/demo-audrey-voice-v3.mp4, a punchier cut of the See For Me demo. Audrey Evans appears on camera through her own HeyGen digital twin avatar, full-frame for the intro and the ending and in a picture-in-picture frame during the demo. It adds bold high-contrast titles and a music bed with impact hits at the silent section changes, and keeps the short narration in her voice from the previous version. The ending holds for 3 seconds after the last word and then fades out. Earlier videos are unchanged.

## 2026-12-31 (demo video v4)

- Added docs/demo-audrey-voice-v4.mp4. It keeps the v3 narration, music and timing, and shows Audrey Evans on camera with her original HeyGen look "Audrey with pastel hair podcasting", full-frame for the intro and the ending and in a picture-in-picture frame during the demo. The ending card "Thanks for watching" stays fully visible for about 3 seconds after the last spoken line, then fades. Earlier videos are unchanged.

## 2026-12-31 (demo video v5)

- Added docs/demo-audrey-voice-v5.mp4. It shows Audrey Evans on camera with her HeyGen look "Audrey podcasting - slim, healthy teeth", full-frame for the intro and the ending and in a picture-in-picture frame during the demo. The narration stays in her voice clone. Section joins are tightened to short gaps with 40 ms audio crossfades and short visual dissolves, and the captions and visuals follow the shorter timing. The ending card, including "Thanks for watching", stays fully visible for more than 3 seconds before the fade. Earlier videos are unchanged.
