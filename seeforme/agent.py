#!/usr/bin/env python3
"""See For Me: a low-vision reading assistant built on QVAC VisionPsy2 (llama.cpp).

Pipeline
1. Look at the photo with simple pixel checks (brightness, contrast, sharpness,
   whether ink runs off an edge, whether the text is tiny in a large frame).
2. Ask VisionPsy2 to read the photo (the "original" answer).
3. If the photo is hard to read, make an enhanced copy (invert dark screens,
   boost contrast, crop to the text and enlarge it, sharpen) and ask VisionPsy2 again.
4. Compare the two readings. If they disagree, or the photo is too degraded,
   warn the reader instead of presenting a confident guess.
5. Write a large-print, high-contrast HTML page (white background, black text)
   and, when a speech engine is installed, a spoken WAV file.
"""
from __future__ import annotations

import argparse
import base64
import difflib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MODEL_NAME = "qvac/VisionPsy2-850M-GGUF"
LM_FILE = "VisionPsy2-850M-q4_k_m-imat.gguf"
MMPROJ_FILE = "mmproj-VisionPsy2-850M-q8.gguf"
LLAMA_TAG = "b11938"

READ_PROMPT = (
    "Read all the text in this image exactly as written, line by line. "
    "If any part is blurry, cut off, or unreadable, say so."
)


def find_binary(name: str) -> str:
    env = os.environ.get("LLAMA_MTMD_CLI")
    if env and Path(env).exists():
        return env
    for cand in [ROOT / "bin" / "llama-b11938" / name, ROOT / "bin" / name]:
        if cand.exists():
            return str(cand)
    found = shutil.which(name)
    if found:
        return found
    sys.exit(f"Could not find {name}. Run scripts/setup.sh first, or set LLAMA_MTMD_CLI.")


def model_paths() -> tuple[Path, Path]:
    mdir = Path(os.environ.get("SEEFORME_MODELS", ROOT / "models"))
    lm, mp = mdir / LM_FILE, mdir / MMPROJ_FILE
    for p in (lm, mp):
        if not p.exists():
            sys.exit(f"Missing model file {p}. Run scripts/setup.sh first.")
    return lm, mp


# ---------------------------------------------------------------- image checks
def _gray(im: Image.Image) -> np.ndarray:
    return np.asarray(im.convert("L"), dtype=np.float32)


def analyze(im: Image.Image) -> dict:
    a = _gray(im)
    h, w = a.shape
    lap = np.abs(4 * a[1:-1, 1:-1] - a[:-2, 1:-1] - a[2:, 1:-1] - a[1:-1, :-2] - a[1:-1, 2:])
    bg = float(np.median(a))
    mask = np.abs(a - bg) > 40
    ys, xs = np.nonzero(mask)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else [0, 0, w, h]
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    edge = 3
    touches = {
        "left": bool(mask[:, :edge].any()),
        "right": bool(mask[:, -edge:].any()),
        "top": bool(mask[:edge, :].any()),
        "bottom": bool(mask[-edge:, :].any()),
    }
    # Ignore a full-bleed coloured header: only flag an edge if ink crosses it
    # on a minority of rows/columns (a cut-off line of text), not a solid band.
    info = {
        "width": w,
        "height": h,
        "mean_brightness": round(float(a.mean()), 1),
        "contrast_std": round(float(a.std()), 1),
        "sharpness": round(float(lap.var()), 1),
        "background_level": round(bg, 1),
        "content_bbox": bbox,
        "content_fraction": round((bw * bh) / float(w * h), 3),
        "ink_touches_edge": touches,
    }
    flags = []
    if info["mean_brightness"] < 80:
        flags.append("dark_background")
    if info["contrast_std"] < 25:
        flags.append("low_contrast")
    if info["sharpness"] < 80:
        flags.append("blurry_or_soft")
    if info["sharpness"] < 5:
        flags.append("very_degraded")
    def longest_run(col: np.ndarray) -> int:
        best = cur = 0
        for v in col:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        return best

    side_runs = [longest_run(mask[:, 0] | mask[:, 1]), longest_run(mask[:, -1] | mask[:, -2])]
    info["side_edge_ink_runs"] = side_runs
    # A long solid run on the edge is a designed colour band (for example a header),
    # while short runs are strokes of letters that the edge cuts through.
    if any(0 < r < max(12, 0.05 * h) for r in side_runs):
        flags.append("text_may_be_cut_off_at_side_edge")
    if info["content_fraction"] < 0.35 and max(bw, bh) < 0.6 * max(w, h):
        flags.append("small_text_in_large_frame")
    info["flags"] = flags
    return info


def enhance(im: Image.Image, info: dict) -> tuple[Image.Image, list[str]]:
    steps = []
    g = im.convert("L")
    flags = info["flags"]
    if "small_text_in_large_frame" in flags or "very_degraded" in flags:
        x0, y0, x1, y1 = info["content_bbox"]
        pad = 12
        g = g.crop((max(0, x0 - pad), max(0, y0 - pad), min(g.width, x1 + pad), min(g.height, y1 + pad)))
        steps.append("cropped to the text area")
    if "dark_background" in flags:
        g = ImageOps.invert(g)
        steps.append("inverted dark background to dark text on white")
    if "low_contrast" in flags or "dark_background" in flags or "very_degraded" in flags:
        g = ImageOps.autocontrast(g, cutoff=1)
        steps.append("boosted contrast")
    scale = 1
    if g.width < 900:
        scale = min(4, max(2, round(900 / max(1, g.width))))
    if scale > 1:
        g = g.resize((g.width * scale, g.height * scale), Image.LANCZOS)
        steps.append(f"enlarged {scale}x")
    if "blurry_or_soft" in flags:
        g = g.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=2))
        steps.append("sharpened")
    return g.convert("RGB"), steps


# ---------------------------------------------------------------- model call
def ask_visionpsy(image: Path, prompt: str, max_tokens: int = 256) -> tuple[str, float]:
    cli = find_binary("llama-mtmd-cli")
    lm, mp = model_paths()
    env = dict(os.environ)
    env["LD_LIBRARY_PATH"] = str(Path(cli).parent) + ":" + env.get("LD_LIBRARY_PATH", "")
    cmd = [
        cli, "-m", str(lm), "--mmproj", str(mp), "--image", str(image), "-p", prompt,
        "-n", str(max_tokens), "-c", "4096", "--temp", "0", "--jinja", "-ngl", "0",
        "-t", os.environ.get("SEEFORME_THREADS", "4"),
        "--image-min-tokens", "64", "--image-max-tokens", os.environ.get("SEEFORME_MAX_IMG_TOKENS", "1024"),
    ]
    t0 = time.time()
    for attempt in range(3):
        p = subprocess.run(cmd, capture_output=True, text=True, env=env)
        if p.returncode == 0:
            return p.stdout.strip(), round(time.time() - t0, 1)
        time.sleep(5)
    raise RuntimeError(f"llama-mtmd-cli failed (exit {p.returncode}): {p.stderr[-800:]}")


# ---------------------------------------------------------------- comparison
def normalize(text: str) -> str:
    t = text.lower()
    t = re.sub(r"[*_#`]", "", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def similarity(a: str, b: str) -> float:
    return round(difflib.SequenceMatcher(None, normalize(a), normalize(b)).ratio(), 3)


def numbers(text: str) -> list[str]:
    return re.findall(r"\d+(?:[.,]\d+)?", text)


def clean_lines(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        s = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", line).strip()
        s = s.replace("**", "").replace("__", "")
        if s:
            out.append(s)
    return out


# ---------------------------------------------------------------- output
def speak(text: str, wav: Path) -> bool:
    engine = shutil.which("espeak-ng") or shutil.which("espeak")
    if not engine:
        return False
    subprocess.run([engine, "-s", "150", "-w", str(wav), text], check=False)
    return wav.exists()


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def write_html(out: Path, image: Path, result: dict, enhanced: Path | None, label: str | None = None) -> None:
    lines = clean_lines(result["final_text"])
    warn = "".join(f"<li>{html.escape(w)}</li>" for w in result["warnings"])
    enh = ""
    if enhanced and enhanced.exists():
        enh = (f"<h2>Enhanced copy the model re-read</h2><img alt=\"Enhanced copy\" "
               f"src=\"data:image/png;base64,{b64(enhanced)}\">")
    ans = ""
    if result.get("question"):
        ans = (f"<h2>Answer to: {html.escape(result['question'])}</h2>"
               f"<p class=\"big\">{html.escape(result.get('answer', ''))}</p>")
    audio = ""
    if result.get("audio"):
        audio = f"<audio controls src=\"{html.escape(Path(result['audio']).name)}\"></audio>"
    body = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>See For Me: {html.escape(image.name)}</title>
<style>
 body {{ background:#ffffff; color:#000000; font-family: Arial, Helvetica, sans-serif;
        font-size: 32px; line-height: 1.5; margin: 0; padding: 32px; max-width: 1100px; }}
 h1 {{ font-size: 48px; margin-top: 0; }}
 h2 {{ font-size: 36px; border-bottom: 4px solid #000; padding-bottom: 6px; }}
 .big {{ font-size: 40px; font-weight: bold; }}
 .read li {{ margin-bottom: 10px; }}
 .warn {{ border: 6px solid #000; background: #fff4b8; padding: 16px 24px; }}
 .ok {{ border: 6px solid #000; background: #e6ffe6; padding: 16px 24px; }}
 img {{ max-width: 100%; border: 3px solid #000; }}
 .meta {{ font-size: 22px; }}
 a {{ color: #0000cc; }}
</style></head><body>
<h1>See For Me</h1>
<p class="meta">Photo: {html.escape(label or image.name)} · Model: VisionPsy2-850M (Q4_K_M GGUF) via llama.cpp {LLAMA_TAG}, run locally</p>
{audio}
<div class="{'warn' if result['warnings'] else 'ok'}">
<strong>{'Please check this reading' if result['warnings'] else 'No problems found with this photo'}</strong>
<ul>{warn or '<li>The photo looked clear enough to read.</li>'}</ul>
</div>
<h2>What the photo says</h2>
<ul class="read big">{''.join(f'<li>{html.escape(l)}</li>' for l in lines)}</ul>
{ans}
<h2>Original photo</h2>
<img alt="Original photo" src="data:image/png;base64,{b64(image)}">
{enh}
<h2>How this reading was made</h2>
<ul class="meta">
<li>Photo checks: {html.escape(', '.join(result['quality']['flags']) or 'none')}</li>
<li>Enhancement: {html.escape(', '.join(result['enhancement_steps']) or 'not needed')}</li>
<li>Agreement between the two readings: {html.escape(str(result.get('agreement', 'only one reading')))}</li>
<li>Time: {result['seconds']} seconds</li>
</ul>
</body></html>
"""
    out.write_text(body, encoding="utf-8")


# ---------------------------------------------------------------- main
def run(image_path: Path, question: str | None, outdir: Path, audio: bool = True) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    im = Image.open(image_path).convert("RGB")
    src = outdir / "original.png"
    im.save(src)
    info = analyze(im)
    t0 = time.time()

    original_answer, t_orig = ask_visionpsy(src, READ_PROMPT)
    enhanced_answer = None
    steps: list[str] = []
    enh_path = None
    hard = bool(info["flags"])
    if hard:
        enh, steps = enhance(im, info)
        enh_path = outdir / "enhanced.png"
        enh.save(enh_path)
        enhanced_answer, _ = ask_visionpsy(enh_path, READ_PROMPT)

    warnings: list[str] = []
    corrections: list[str] = []
    final = original_answer
    agreement = None
    if enhanced_answer is not None:
        agreement = similarity(original_answer, enhanced_answer)
        nums_differ = numbers(original_answer) != numbers(enhanced_answer)
        if agreement < 0.85 or nums_differ:
            warnings.append(
                "The two readings of this photo do not match, so some words or numbers may be wrong. "
                "Please check against the original or take the photo again."
            )
        # Prefer the enhanced reading when the original photo was dark, low contrast or tiny.
        if any(f in info["flags"] for f in ("dark_background", "low_contrast", "small_text_in_large_frame", "very_degraded")):
            if normalize(enhanced_answer) != normalize(original_answer):
                # Only switch to the enhanced reading when the two readings agree on the
                # content. If they disagree, keep the original and warn the reader.
                if agreement >= 0.85 and not nums_differ and len(normalize(enhanced_answer)) >= len(normalize(original_answer)):
                    final = enhanced_answer
                    corrections.append("Used the reading of the enhanced copy.")
                else:
                    corrections.append("Kept the reading of the original photo.")
    if "text_may_be_cut_off_at_side_edge" in info["flags"]:
        warnings.append("Some text runs off the edge of the photo, so part of it may be missing.")
    if "very_degraded" in info["flags"]:
        warnings.append("The photo is very blurry or faint. Small print may be unreadable; a closer, sharper photo would help.")
    if "dark_background" in info["flags"]:
        warnings.append("The photo has a dark background with dim text, which is hard to see with low vision. The reading below is shown in large dark text on white.")
    if "blurry_or_soft" in info["flags"] and "very_degraded" not in info["flags"]:
        warnings.append("The photo is a little blurry.")

    result = {
        "image": image_path.name,
        "model": MODEL_NAME,
        "model_files": [LM_FILE, MMPROJ_FILE],
        "runtime": f"llama.cpp {LLAMA_TAG} llama-mtmd-cli, CPU, greedy decoding (--temp 0), non-thinking mode (--jinja)",
        "prompt": READ_PROMPT,
        "quality": info,
        "enhancement_steps": steps,
        "original_model_answer": original_answer,
        "enhanced_model_answer": enhanced_answer,
        "agreement": agreement,
        "final_text": final,
        "corrections": corrections,
        "warnings": warnings,
    }

    if question:
        q_img = enh_path if (enh_path and final is enhanced_answer) else src
        ans, _ = ask_visionpsy(q_img, question + " Answer in one or two short sentences.")
        result["question"] = question
        result["answer"] = ans
        result["answer_image"] = Path(q_img).name

    if audio:
        spoken = ". ".join(clean_lines(final))
        if warnings:
            spoken = "Please check this reading. " + " ".join(warnings) + " " + spoken
        wav = outdir / "reading.wav"
        if speak(spoken, wav):
            result["audio"] = str(wav)

    result["seconds"] = round(time.time() - t0, 1)
    (outdir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    result["source_name"] = image_path.name
    write_html(outdir / "reading.html", src, result, enh_path, image_path.name)
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description="See For Me: read a photo aloud and in large print using VisionPsy2.")
    ap.add_argument("image")
    ap.add_argument("-q", "--question", help="Optional question about the photo")
    ap.add_argument("-o", "--out", default=None, help="Output folder (default results/<image name>)")
    ap.add_argument("--no-audio", action="store_true")
    a = ap.parse_args()
    img = Path(a.image)
    out = Path(a.out) if a.out else ROOT / "results" / img.stem
    res = run(img, a.question, out, audio=not a.no_audio)
    print(json.dumps({k: res[k] for k in ("image", "quality", "original_model_answer", "enhanced_model_answer",
                                          "agreement", "final_text", "warnings", "seconds") if k in res}, indent=2))
    print(f"\nLarge-print page: {out / 'reading.html'}")


if __name__ == "__main__":
    main()
