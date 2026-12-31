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
