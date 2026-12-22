"""Validate the isolated A15 review sheets and create a keyframe contact sheet."""
from pathlib import Path
import hashlib
import json

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SHEETS = ROOT / "sheets"
VISUAL = ROOT / "visual"
meta = json.loads((SHEETS / "metadata.json").read_text(encoding="utf-8"))
w, h = meta["frame_px"]
ax, ay = meta["anchor_px"]
modes = ("normal", "movement", "dodge")
sizes = (25, 35, 45)
report = {"sheets": {}, "wave_progress": {}, "previews": {}}
contact = Image.new("RGB", (900, 3 * 4 * 112), (15, 20, 30))
draw = ImageDraw.Draw(contact)
try:
    font = ImageFont.truetype("arial.ttf", 15)
except OSError:
    font = ImageFont.load_default()

for m, mode in enumerate(modes):
    phases = [round(r["wave_phase"], 4) for r in meta["source_registration"][mode]]
    # The last image is the exit of the wave, not a new wave crest.
    assert all(a < b for a, b in zip(phases[:-2], phases[1:-1])), (mode, phases)
    report["wave_progress"][mode] = phases
    for pct in sizes:
        path = SHEETS / f"{mode}_{pct}.png"
        with Image.open(path) as sheet:
            assert sheet.mode == "RGBA" and sheet.size == (4*w, 3*h)
            hashes, lengths, boxes = set(), [], []
            for i in range(12):
                x, y = (i % 4)*w, (i // 4)*h
                frame = sheet.crop((x, y, x+w, y+h))
                box = frame.getchannel("A").point(lambda a: 255 if a >= 64 else 0).getbbox()
                if i == meta["frames"]:
                    assert box is None
                    continue
                assert box is not None, (mode, pct, i)
                hashes.add(hashlib.sha256(frame.tobytes()).hexdigest())
                lengths.append(round((ax-box[0])*.939052/800, 4))
                boxes.append(box)
                assert box[0] > 0 and box[1] > 0 and box[2] < w and box[3] < h, (mode, pct, i, box)
                if pct == 35:
                    # Preserve the shared nozzle position, showing every authored frame.
                    tile = Image.new("RGBA", (220, 75), (15, 20, 30, 255))
                    tile.alpha_composite(frame.resize((175, 75), Image.Resampling.LANCZOS), (40, 0))
                    col, row = i % 4, i // 4
                    contact.paste(tile.convert("RGB"), (col*225, (m*4+row)*112))
                    draw.text((col*225+4, (m*4+row)*112+77), f"{mode} / {i:02}", fill="white", font=font)
            assert len(hashes) == meta["frames"], (mode, pct, len(hashes))
            assert all(pct/100*.85 <= v <= pct/100*1.1 for v in lengths), (mode, pct, lengths)
            report["sheets"][path.name] = {"unique_frames": len(hashes), "projected_length_fraction_min_max": [min(lengths), max(lengths)]}

for path in sorted(VISUAL.glob("*.gif")):
    with Image.open(path) as im:
        durations = []
        for i in range(im.n_frames):
            im.seek(i)
            durations.append(im.info.get("duration", 0))
        assert im.info.get("loop") == 0
        report["previews"][path.name] = {"size": im.size, "frames": im.n_frames, "duration_ms": sum(durations)}

contact.save(VISUAL / "A15_35_keyframe_kontaktbogen.png")
(ROOT / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
