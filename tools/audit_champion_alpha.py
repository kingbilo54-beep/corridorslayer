"""Inspect transparent runtime cells, frame occupancy and edge contact."""
import json
from pathlib import Path
from PIL import Image
from champion_assets import ROOT, CHAMPION_FOLDERS, load_sheets


def main():
    runtime = ROOT / "champions/runtime_v1"
    manifest = json.loads((runtime / "manifest.json").read_text(encoding="utf-8"))
    rows = []
    for key in CHAMPION_FOLDERS:
        for clip, source in load_sheets(key).items():
            entry = manifest[key][clip]
            with Image.open(runtime / entry["file"]) as image:
                alpha = image.convert("RGBA").getchannel("A")
                cols, rows_n = entry["grid"]
                cw, ch = entry["cell"]
                extrema = alpha.getextrema()
                empty, edges = [], []
                for i in range(source.frames):
                    x, y = (i % cols)*cw, (i // cols)*ch
                    box = alpha.crop((x, y, x+cw, y+ch)).getbbox()
                    if box is None:
                        empty.append(i)
                    elif box[0] == 0 or box[1] == 0 or box[2] == cw or box[3] == ch:
                        edges.append(i)
                rows.append(dict(champion=key, clip=clip, frames=source.frames,
                                 fps=source.fps, loop=source.loop, anchor=source.anchor,
                                 alpha_range=extrema, empty_frames=empty, edge_frames=edges))
    summary = dict(sheets=len(rows), frames=sum(r["frames"] for r in rows),
                   opaque_sheets=[r["champion"]+"/"+r["clip"] for r in rows
                                  if r["alpha_range"][0] > 0],
                   empty_cells=sum(len(r["empty_frames"]) for r in rows),
                   edge_cells=sum(len(r["edge_frames"]) for r in rows), sheets_detail=rows)
    out = ROOT / "artifacts/CHM09/asset_alpha_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Sheets", summary["sheets"], "frames", summary["frames"],
          "empty", summary["empty_cells"], "edge", summary["edge_cells"],
          "opaque", summary["opaque_sheets"])


if __name__ == "__main__":
    main()
