"""Make visual contact sheets of the isolated review exports."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
try:
    FONT = ImageFont.truetype("arialbd.ttf", 15)
except OSError:
    FONT = ImageFont.load_default()

for folder in sorted((ROOT/"sheets").iterdir()):
    meta = json.loads((folder/"metadata.json").read_text(encoding="utf-8"))
    w, h = meta["frame_px"]
    board = Image.new("RGB", (4*300+110, 3*195+32), (15, 20, 30))
    draw = ImageDraw.Draw(board)
    for col, frame in enumerate((0, 4, 8, 12)):
        draw.text((110+col*300+10, 5), f"Frame {frame}", font=FONT, fill="white")
    for row, (mode, label) in enumerate(zip(("normal", "movement", "dodge"),
                                            ("Normal", "Bewegung", "Ausweichen"))):
        y = 32+row*195
        draw.text((4, y+7), label, font=FONT, fill=(210, 225, 240))
        with Image.open(folder/f"{mode}.png") as src:
            for col, f in enumerate((0, 4, 8, 12)):
                cell = src.convert("RGBA").crop(((f%4)*w, (f//4)*h,
                                                 (f%4+1)*w, (f//4+1)*h))
                cell.thumbnail((290, 180), Image.Resampling.LANCZOS)
                x = 110+col*300+(300-cell.width)//2
                board.paste(cell, (x, y+(195-cell.height)//2), cell)
    board.save(ROOT/"visual"/f"{folder.name}_frames.png")
