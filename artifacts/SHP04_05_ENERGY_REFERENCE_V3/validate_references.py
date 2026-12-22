"""Check the isolated review exports. No game or save files are written."""
from pathlib import Path
from PIL import Image
import hashlib
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
MODES = ("normal", "movement", "dodge")


def cells(path, size):
    with Image.open(path) as im:
        im = im.convert("RGBA")
    w, h = size
    assert im.size == (4*w, 4*h), (path, im.size)
    return [im.crop(((i%4)*w, (i//4)*h, (i%4+1)*w, (i//4+1)*h)) for i in range(16)]


def main():
    results = {"scope": "Review exports only", "stages": {}, "previews": {}}
    for folder in sorted((ROOT/"sheets").iterdir()):
        meta = json.loads((folder/"metadata.json").read_text(encoding="utf-8"))
        size = meta["frame_px"]
        mobile = meta["mobile_frame_px"]
        stage = {"frame_px": size, "mobile_frame_px": mobile, "modes": {}}
        sequences = {}
        for mode in MODES:
            frames = cells(folder/f"{mode}.png", size)
            cells(folder/f"{mode}_mobile.png", mobile)
            alpha = [np.asarray(f.getchannel("A")) for f in frames]
            assert all(a.min() == 0 and a.max() > 200 for a in alpha)
            edge = max(max(int(a[0].max()), int(a[-1].max()),
                           int(a[:, 0].max()), int(a[:, -1].max())) for a in alpha)
            unique = len({hashlib.sha256(f.tobytes()).digest() for f in frames})
            assert unique == 16
            sequences[mode] = frames
            stage["modes"][mode] = {
                "frames": len(frames), "unique_frames": unique,
                "edge_alpha_max": edge,
                "desktop_decoded_MiB": round(size[0]*size[1]*16*4/1024**2, 2),
                "mobile_decoded_MiB": round(mobile[0]*mobile[1]*16*4/1024**2, 2),
            }
        for d, n in ((0, 0), (15, 15)):
            assert sequences["dodge"][d].tobytes() == sequences["normal"][n].tobytes()
        stage["dodge_endpoints_match_normal"] = True
        if folder.name == "A15":
            # Visible horizontal extension from the nozzle at alpha >= 64.
            root_x = meta["nozzles_in_frame_px"][0][0]
            scale = .280 * 1.08 * (1+.03*2) / (1020*.5)
            lengths = []
            for f in sequences["normal"]:
                a = np.asarray(f.getchannel("A"))
                _, x = np.nonzero(a >= 64)
                lengths.append(max(0, root_x-float(x.min()))/.5*scale)
            stage["normal_visible_horizontal_fraction_of_R12_width_median"] = round(float(np.median(lengths)), 3)
        results["stages"][folder.name] = stage
    for path in sorted((ROOT/"visual").glob("*.gif")):
        with Image.open(path) as im:
            assert im.n_frames == 32
            results["previews"][path.name] = {"size_px": list(im.size), "frames": im.n_frames}
    (ROOT/"validation.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
