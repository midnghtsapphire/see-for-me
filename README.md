# See For Me

A low-vision reading assistant built on **QVAC VisionPsy2** for the VisionPsy Hackathon: Build Agents That See (Everyday apps track).

See For Me takes a photo of a label, a letter, a bill or an appliance screen, asks VisionPsy2 to read it, and gives the answer back in large, bold, dark text on a white background, plus a spoken reading. When the photo is dark, blurry, faint, or cut off, it makes an enhanced copy, asks VisionPsy2 to read that too, and warns the reader if the two readings disagree.

## Who it helps

People with low vision who cannot read small, dim or low-contrast text, such as grey text on a dark appliance screen, faint date stamps, or small print on bills and labels. Dark screens with small grey text are especially hard to see, so the app turns them into large dark text on white.

## How it works

1. **Photo checks (plain code, no model).** Measures brightness, contrast and sharpness, checks whether letter strokes run off the left or right edge, and checks whether the text is tiny inside a large frame.
2. **First reading.** VisionPsy2-850M reads the photo as given. This is the "original model answer" in the results.
3. **Enhanced copy, only if needed.** Dark screens are inverted to dark text on white, contrast is boosted, tiny text is cropped and enlarged, and soft photos are sharpened. VisionPsy2 reads the enhanced copy.
4. **Compare.** The two readings are compared. If the words or numbers differ, the reader is warned that some of the reading may be wrong and asked to check or retake the photo. This catches cases where the model writes fluent but invented text for print that is too degraded to read.
5. **Accessible output.** `reading.html` shows the reading in 40 px bold black text on white, with warnings in a bordered box (not colour alone), the original photo, the enhanced copy, and an audio player. `reading.wav` is the spoken reading (needs espeak-ng).
6. **Questions.** Add `-q "your question"` and VisionPsy2 answers it about the photo.

Everything runs locally on the CPU. No API keys and no cloud calls are needed, so photos of private mail stay on the device.

## Setup

Requirements: Linux x86-64 or arm64, Python 3.10 or newer, about 2 GB of free disk space and about 2 GB of free RAM. No GPU needed.

```bash
git clone https://github.com/midnghtsapphire/see-for-me.git
cd see-for-me
./scripts/setup.sh          # downloads llama.cpp b11938 and the VisionPsy2-850M GGUF files
sudo apt-get install espeak-ng   # optional, for spoken readings
```

On macOS or Windows, build llama.cpp tag `b11938` and point `LLAMA_MTMD_CLI` at its `llama-mtmd-cli`.

## Run

```bash
python3 -m seeforme.agent examples/01_medicine_label.png
python3 -m seeforme.agent examples/02_dark_washer_screen.png -q "How many minutes are left, and is the door locked?"
```

Output goes to `results/<image name>/`: `reading.html`, `reading.wav`, `result.json`, `original.png` and, when used, `enhanced.png`.

Run every example and rebuild the results file:

```bash
python3 scripts/run_examples.py
```

Checks that do not need the model:

```bash
python3 -m unittest discover -s tests -v
```

## Model and settings

| Item | Value |
| --- | --- |
| Model | QVAC VisionPsy2-850M, GGUF |
| Files | `VisionPsy2-850M-q4_k_m-imat.gguf` (464 MB), `mmproj-VisionPsy2-850M-q8.gguf` (114 MB) |
| Runtime | llama.cpp `b11938`, `llama-mtmd-cli`, CPU |
| Decoding | greedy (`--temp 0`), non-thinking mode (`--jinja`) |
| Context / image tokens | 4096 / 64 to 1024 |
| Reading prompt | "Read all the text in this image exactly as written, line by line. If any part is blurry, cut off, or unreadable, say so." |
| Device used for results | Linux x86-64 virtual machine, 8 CPU cores, 15 GB RAM, no GPU |

Environment options: `SEEFORME_MODELS` (model folder), `LLAMA_MTMD_CLI` (binary path), `SEEFORME_THREADS` (default 4), `SEEFORME_MAX_IMG_TOKENS` (default 1024).

## What each tool does

- **VisionPsy2-850M**: reads the text in the photo and answers questions about it.
- **Pixel checks (Pillow and NumPy)**: decide whether a photo is dark, low contrast, blurry, cut off or tiny, and build the enhanced copy.
- **Comparison (Python difflib)**: measures how closely the two readings agree.
- **espeak-ng** (optional): speaks the reading.

## Results

See [results/RESULTS.md](results/RESULTS.md). Six synthetic examples are included: a clear pharmacy label, a dark washer screen, a blurry bill cut off at the edge, two look-alike bottles with glare, a faint date stamp, and a nutrition label too degraded to read.

Short summary:

- Clear label, dark washer screen, two bottles and faint stamp: VisionPsy2 read the text correctly.
- Cut-off bill: VisionPsy2 read the visible text but did not flag that the last line was cut off. The pixel check warned the reader.
- Unreadable nutrition label: VisionPsy2 wrote a fluent label with invented numbers. The two readings disagreed, so See For Me warned the reader.

Model answers can vary slightly between runs and machines even with greedy decoding.

## Limits

- The photo checks use fixed thresholds tuned on these synthetic examples. Real phone photos will need tuning.
- The cut-off check only looks at the left and right edges.
- A warning means "check this", not "this is wrong".
- Not a medical device. Always confirm medicine doses with a pharmacist or the printed label.

## Hackathon notes

- Track: Everyday apps.
- Built for this hackathon. The prototype was prepared before submissions opened on 11 January 2027, which the rules allow, and will be improved during the hackathon week.
- Reused: VisionPsy2-850M weights (Apache 2.0) and llama.cpp (MIT). Everything else in this repo was written for this project.

## Repository layout

- `seeforme/agent.py`: the agent.
- `examples/`: synthetic test photos.
- `results/`: outputs and `RESULTS.md`.
- `scripts/`: setup, batch run, results builder, demo video builder.
- `tests/`: checks for the pixel analysis.
- `docs/`: screenshots and the demo video script.
- `Library/`: source documents.

## License

Apache License 2.0. See [LICENSE](LICENSE). VisionPsy2 weights are Apache 2.0 and are downloaded, not stored in this repo.
