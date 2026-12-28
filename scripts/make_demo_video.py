#!/usr/bin/env python3
"""Build docs/demo.mp4 from screenshots, title cards and espeak-ng narration."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
TMP = DOCS / "video_frames"
TMP.mkdir(exist_ok=True)
W, H = 1280, 720
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def card(path, title, lines):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.text((60, 180), title, font=ImageFont.truetype(FONT, 72), fill="black")
    y = 320
    for l in lines:
        d.text((60, y), l, font=ImageFont.truetype(FONT, 40), fill="black")
        y += 64
    im.save(path)

def fit(src, dst, caption, crop_h=None):
    im = Image.open(src).convert("RGB")
    if crop_h:
        im = im.crop((0, 0, im.width, min(crop_h, im.height)))
    canvas = Image.new("RGB", (W, H), "white")
    top = 70 if caption else 0
    scale = min(W / im.width, (H - top) / im.height)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    canvas.paste(im, ((W - im.width) // 2, top + (H - top - im.height) // 2))
    if caption:
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, W, 64], fill="white")
        d.text((20, 12), caption, font=ImageFont.truetype(FONT, 34), fill="black")
        d.line([0, 64, W, 64], fill="black", width=3)
    canvas.save(dst)

def shot(html, png):
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    "--window-size=1200,1500", f"--screenshot={png}", f"file://{html}"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

R = ROOT / "results"
E = ROOT / "examples"
for n in ["01_medicine_label", "02_dark_washer_screen", "02_dark_washer_screen_question", "03_blurry_cropped_bill", "07_unreadable_nutrition"]:
    shot(R / n / "reading.html", TMP / f"page_{n}.png")

card(TMP / "s0.png", "See For Me", ["A low-vision reading assistant", "built on QVAC VisionPsy2"])
fit(E / "02_dark_washer_screen.png", TMP / "s1.png", "A dark washer screen with small grey text")
fit(TMP / "page_02_dark_washer_screen.png", TMP / "s2.png", "See For Me: large black text on white, plus speech", crop_h=960)
fit(TMP / "page_02_dark_washer_screen_question.png", TMP / "s3.png", "Ask a question about the photo", crop_h=960)
fit(TMP / "page_01_medicine_label.png", TMP / "s4.png", "Clear label: read correctly, no warnings", crop_h=960)
fit(TMP / "page_03_blurry_cropped_bill.png", TMP / "s5.png", "Tricky case: blurry bill cut off at the edge", crop_h=960)
fit(TMP / "page_07_unreadable_nutrition.png", TMP / "s6.png", "Tricky case: unreadable label, invented numbers", crop_h=960)
card(TMP / "s7.png", "See For Me", ["VisionPsy2 reads the photo.", "Large print, speech, and honest warnings.", "github.com/midnghtsapphire/see-for-me"])

scenes = [
 ("s0", "See For Me helps people with low vision read labels, bills and screens. It runs QVAC Vision Psy 2 locally."),
 ("s1", "This washer screen has small grey text on a dark background. For someone with low vision, it is almost invisible."),
 ("s2", "See For Me checks the photo, asks Vision Psy 2 to read it, and shows the answer in large black text on white, and reads it aloud."),
 ("s3", "You can also ask a question. How many minutes are left, and is the door locked? The answer: 47 minutes, and the door is locked."),
 ("s4", "On a clear pharmacy label, Vision Psy 2 reads every line correctly, with no warnings."),
 ("s5", "This bill is blurry and cut off at the right edge. Vision Psy 2 read the visible text, but did not notice the cut off line. See For Me saw letters running off the edge, and warned that some text may be missing."),
 ("s6", "This nutrition label is too small and blurred to read. Vision Psy 2 still wrote a confident label with invented numbers. See For Me re read an enhanced copy, saw that the two readings disagree, and warned the reader to check it."),
 ("s7", "Code, setup and all results are in the repository."),
]
parts = []
for name, text in scenes:
    wav = TMP / f"{name}.wav"
    subprocess.run(["espeak-ng", "-s", "155", "-w", str(wav), text], check=True)
    mp4 = TMP / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", str(TMP / f"{name}.png"), "-i", str(wav),
                    "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "25",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", "-af", "apad=pad_dur=0.6", str(mp4)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    parts.append(mp4)
lst = TMP / "list.txt"
lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(DOCS / "demo.mp4")],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(DOCS / "demo.mp4")],
                     capture_output=True, text=True).stdout.strip()
print("demo.mp4 duration", dur)
