import json
from pathlib import Path
root = Path(__file__).resolve().parent.parent
cases = [
 ("01_medicine_label", "Clear pharmacy label (easy case)",
  "SUNRIDGE PHARMACY; Amoxicillin 500 mg capsules; Take 1 capsule 3 times a day with or without food; Qty: 21 capsules; Expires: 08/2027; Keep out of reach of children."),
 ("02_dark_washer_screen", "Dark appliance screen with small, dim grey text (hard to see with low vision)",
  "Washer - Cycle settings; Cycle Delicates; Temperature Cold 20 C; Spin 800 rpm; Time left 0:47; Door Locked; Start button."),
 ("03_blurry_cropped_bill", "Blurry bill cut off at the right edge (tricky case: incomplete)",
  "CITY WATER UTILITY; BILLING STATEMENT; Account 4471-2093; Amount due $86.40; Due date January 22, 2027; Previous balance $0.00; Late fee after due date $15.00, with the last digit cut off by the edge. The reader should be warned that text is cut off."),
 ("04_glare_two_bottles", "Two look-alike medicine bottles with a glare band (confusing)",
  "Left bottle: Ibuprofen 200 mg. Right bottle: Acetaminophen 500 mg. Both: Pain reliever; Take 1-2 tablets every 6 hours."),
 ("05_faint_stamp", "Faint, tilted, low-contrast date stamp",
  "Best before; 14/03/27; Lot 7B-2291."),
 ("07_unreadable_nutrition", "Nutrition label shrunk and blurred until it cannot be read (tricky case: unreadable)",
  "Nutrition Facts; Serving size 2/3 cup (55g); Calories 230; Total Fat 8g 10%; Sodium 160mg 7%; Total Carbohydrate 37g 13%; Dietary Fiber 4g 14%; Total Sugars 12g; Added Sugars 10g 20%; Protein 3g; Contains: Wheat, Almonds. Because the print is destroyed, the right behaviour is to warn the reader, not to guess."),
]
def block(t):
    return "\n".join("    " + l for l in (t or "(not run)").splitlines())
out = ["# Results", "",
 "Model: QVAC VisionPsy2-850M, GGUF build `VisionPsy2-850M-q4_k_m-imat.gguf` with `mmproj-VisionPsy2-850M-q8.gguf`.",
 "Runtime: llama.cpp `b11938` `llama-mtmd-cli`, CPU only, greedy decoding (`--temp 0`), non-thinking mode (`--jinja`), context 4096, image tokens 64 to 1024.",
 "Device used: Linux x86-64 virtual machine, 8 CPU cores, 15 GB RAM, no GPU.",
 "Prompt for every reading: \"Read all the text in this image exactly as written, line by line. If any part is blurry, cut off, or unreadable, say so.\"",
 "",
 "All example images are synthetic and were drawn for this project, so they contain no personal data.",
 "Each result folder holds `result.json` (every field below), `reading.html` (large-print page), `reading.wav` (spoken reading), and the original and enhanced images.",
 "",
 "Reproduce with: `python3 scripts/run_examples.py`",
 ""]
for name, desc, expected in cases:
    d = json.loads((root / "results" / name / "result.json").read_text())
    out += [f"## {name}: {desc}", "",
            f"Image: [examples/{name}.png](../examples/{name}.png) · Output: [results/{name}/reading.html]({name}/reading.html)", "",
            "**Expected**", "", block(expected), "",
            "**Original VisionPsy2 answer (photo as given)**", "", block(d["original_model_answer"]), ""]
    if d.get("enhanced_model_answer") is not None:
        out += [f"**VisionPsy2 answer on the enhanced copy** ({', '.join(d['enhancement_steps'])})", "", block(d["enhanced_model_answer"]), "",
                f"Agreement between the two readings: {d['agreement']}", ""]
    else:
        out += ["**Enhanced copy:** not needed; the photo checks found no problems.", ""]
    out += ["**Final result shown to the reader**", "", block(d["final_text"]), "",
            "**Warnings shown to the reader**", ""]
    out += [f"- {w}" for w in d["warnings"]] or ["- none"]
    out += ["", f"**Corrections:** {'; '.join(d['corrections']) or 'none'}", "",
            f"Photo checks: {', '.join(d['quality']['flags']) or 'none'} · Time: {d['seconds']} s", ""]
q = root / "results" / "02_dark_washer_screen_question" / "result.json"
if q.exists():
    d = json.loads(q.read_text())
    out += ["## Question answering on the dark washer screen", "",
            f"Question: {d['question']}", "", "**VisionPsy2 answer**", "", block(d["answer"]), ""]
out += ["## Difficult case for the research team", "",
 "Image: `examples/07_unreadable_nutrition.png`.", "",
 "Expected: the label is too small and blurred to read, so the model should say it cannot read it.", "",
 "What VisionPsy2 returned: a fluent nutrition label with invented values (for example \"Calories 419\" where the label says \"Calories 230\", and \"Total Fat 0.0%\"). It did not say the text was unreadable. The enhanced copy produced a different set of invented words.", "",
 "What See For Me does about it: it re-reads an enhanced copy and compares the two readings. Here they disagree (agreement 0.613), and the photo checks mark the image as very degraded, so the reader is told to check the reading or take the photo again.", "",
 "Request to Research: help small vision models say \"unreadable\" instead of filling in plausible text, especially for numbers such as doses, prices and dates, where a confident wrong answer can cause harm.", "",
 "Second difficult case: `examples/03_blurry_cropped_bill.png`. VisionPsy2 read the cut-off late fee as \"$15.0\" and, when asked whether text was cut off, gave a contradictory answer. The pixel check noticed letter strokes touching the right edge and warned the reader.", "",
]
(root / "results" / "RESULTS.md").write_text("\n".join(out), encoding="utf-8")
print("wrote RESULTS.md")
