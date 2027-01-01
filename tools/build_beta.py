"""Prepare an isolated Windows beta or an Android SDL2 project from tracked runtime data."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from campaign_bg_pack import read_index, read_frame, HEADER, ENTRY, MAGIC

PYTHON = "3.14.6"
EMBED_SHA256 = "df901e84a896ff1ee720ad03377e0c8d8c2244fda79808aeeaff6316df1cb75c"
WINDOWS_DEPS = ("pygame-ce==2.5.8", "numpy==2.5.4", "Pillow==11.3.0",
                "openpyxl==3.1.5", "et-xmlfile==2.0.0", "imageio==2.38.1",
                "imageio-ffmpeg==0.7.0")


def assets(platform):
    import campaign_system as campaign
    import normal_enemy_assets as normal
    import boss_v3_art as bosses
    import boss_fx
    import champion_presentation as champions
    from champion_assets import CHAMPION_FOLDERS, load_sheets
    from skilltree_v2.nexus_view import STILLS, GIFS, OVERVIEW, OVERVIEW_STILL, FONT_PATH, ART_NAMES
    from modular_ship_renderer import ModularShipRenderer

    paths = {Path(p) for p in ("audio/catalog.json", "champions/catalog.json", "champions/registry.json",
        "champions/runtime_v1/manifest.json", "game_data.xlsx", "bg_world.jpg",
        "Bruecke_Hyperlapse_Loop.gif", "logo.png", "menu_bg.png", "skill_tree_bg.jpg",
        "victory_audio.mp3", "boss_progression_data.json", "collision_shapes.json",
        "enemy_asset_registry.json", "normal_enemy_layout.json", "normal_enemy_hitboxes.json",
        "skilltree_v2/catalog.json", "skilltree_v2/legacy_price_reference.json")}
    paths.update(p.relative_to(ROOT) for p in (OVERVIEW, OVERVIEW_STILL, FONT_PATH,
                                                FONT_PATH.with_name("OFL.txt")))
    for name in ART_NAMES:
        paths.add((STILLS / (name + "_Spiel.png")).relative_to(ROOT))
        paths.add((GIFS / (name + "_Spiel.gif")).relative_to(ROOT))
    if platform == "windows":
        paths.update(map(Path, ("intro2.mp4", "victory_screen.mp4", "defeat_animation.mp4")))
    for sector in range(1, 16):
        for mission in (1, 6, 11):
            paths.add(Path(campaign.planet_background_pack_path(sector, mission)))
            paths.add(Path(campaign.planet_static_background_path(sector, mission)))
    for kind in normal.PROFILES:
        states = ["idle", "move", "attack", "hurt", "death"]
        if kind in ("shard", "carrier"):
            states += ["fx_impact", "fx_projectile"]
        for state in states:
            paths.add(Path("new_normal_enemy_assets") / ("enemy_" + kind) /
                      (normal.FILES.get(state, state) + ".png"))
    paths.update((boss_fx.ROOT / row[0]).relative_to(ROOT) for row in boss_fx.SHEETS.values())
    paths.add((bosses.ROOT / "manifest.json").relative_to(ROOT))
    for boss in bosses._index():
        folder = bosses.ROOT / boss
        paths.add((folder / "manifest.json").relative_to(ROOT))
        paths.update(p.relative_to(ROOT) for p in (bosses.POSE_ROOT / boss).glob("*_manifest.json"))
        for key, clip in bosses.manifest(boss)["clips"].items():
            if key.startswith("effects/") or key == "phase1/idle":
                paths.add((folder / clip["sheet"]).relative_to(ROOT))
            if not key.startswith("effects/"):
                base, active = bosses._body_clip(boss, key)
                paths.add((base / active["sheet"]).relative_to(ROOT))
    for key, folder in CHAMPION_FOLDERS.items():
        paths.add(Path("champions") / folder / "metadata.json")
        runtime = champions.runtime_manifest()[key]
        for name, sheet in load_sheets(key).items():
            if name in runtime:
                paths.add(Path("champions/runtime_v1") / runtime[name]["file"])
            else:
                paths.add(sheet.path.relative_to(ROOT))
    paths.update((champions.FX_DIR / (phase + ".png")).relative_to(ROOT) for phase in champions.PHASES)
    renderer = ModularShipRenderer()
    for hull in range(1, 13):
        folder = renderer.hulls / f"hull_{hull:02d}"
        paths.add((folder / "metadata.json").relative_to(ROOT))
        for name in ("hull", "sockets", "foreground_armor"):
            paths.add((folder / "layers" / (name + ".png")).relative_to(ROOT))
        mount = renderer.weapons / f"mounts/hull_{hull:02d}"
        paths.update((mount / name).relative_to(ROOT) for name in ("weapon_front_lip.png", "metadata.json"))
        for level in range(1, 16):
            for firing in (True, False):
                paths.add(renderer._gun_path(hull, level, firing).relative_to(ROOT))
    for level in range(1, 16):
        folder = renderer.final_engines / f"A{level:02d}"
        paths.add((folder / "metadata.json").relative_to(ROOT))
        for name in ("body", "normal", "movement", "dodge"):
            paths.add(renderer._final_engine_path(level, name, True).relative_to(ROOT))
            if platform == "windows":
                paths.add(renderer._final_engine_path(level, name, False).relative_to(ROOT))
    paths.update((p / "manifest.json").relative_to(ROOT) for p in (renderer.final_engines, renderer.runtime))
    paths.add((renderer.weapons / "metadata.json").relative_to(ROOT))
    for motif in range(1, 6):
        for name in ("projectile.png", "muzzle_flash_sheet.png", "impact_sheet.png"):
            paths.add((renderer.weapons / f"effects/motif_{motif:02d}" / name).relative_to(ROOT))
    for folder in ("ship_interiror", "ship_interiors_10_pngs", "schild", "defeat_fallback",
                   "ui_fonts", "summon/units", "fortress"):
        paths.update(p.relative_to(ROOT) for p in (ROOT / folder).rglob("*")
                     if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".ttf", ".json", ".txt"))
    for folder in ("skilltree_v2", "effects", ""):
        paths.update(p.relative_to(ROOT) for p in (ROOT / folder).glob("*.py"))
    # The standalone Lich Dragon in the test arena uses the legacy sprite loader.
    paths.add(Path("enemys/eney_lich_dragon/boss_lich_dragon_idle_8frames_1024x420.png"))
    paths.add(Path("mobile_assets.py"))
    return paths


def inventory(platform):
    tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split(chr(0)))
    files = sorted(p for p in assets(platform) if p.suffix != ".py" or p.as_posix() in tracked)
    if not {Path("beta_launcher.py"), Path("beta_diagnostics.py"), Path("main.py")} <= set(files):
        raise ValueError("Missing tracked beta entry points")
    for name in files:
        source = ROOT / name
        if name.as_posix() not in tracked:
            raise ValueError(f"Untracked input {name}")
        with source.open("rb") as stream:
            if stream.read(48).startswith(b"version https://git-lfs.github.com/spec/"):
                raise ValueError(f"Missing Git LFS content {name}")
            if source.suffix == ".bgpack":
                stream.seek(0)
                index = read_index(stream)
                if index.frames[-1].offset + index.frames[-1].length > source.stat().st_size:
                    raise ValueError(f"Incomplete pack {name}")
    return files


def mobile_pack(source, target):
    from PIL import Image
    with source.open("rb") as src, target.open("wb") as out:
        info = read_index(src)
        width = 640
        height = round(width * info.size[1] / info.size[0])
        out.write(HEADER.pack(MAGIC, width, height, len(info.frames), info.source_size,
                              info.source_mtime_ns, bytes.fromhex(info.source_sha256)))
        out.write(bytes(len(info.frames) * ENTRY.size))
        entries = []
        for i, frame in enumerate(info.frames):
            with Image.open(BytesIO(read_frame(src, info, i))) as image:
                image.draft("RGB", (width, height))
                resized = image.resize((width, height), Image.Resampling.LANCZOS)
                offset = out.tell()
                resized.save(out, "JPEG", quality=82, subsampling=2)
                entries.append(ENTRY.pack(offset, out.tell() - offset, frame.duration_ms))
        out.seek(HEADER.size)
        out.writelines(entries)
    with target.open("rb") as out:
        result = read_index(out)
        if result.ends_ms != info.ends_ms or result.size != (width, height):
            raise ValueError(f"Invalid mobile background {source}")


def mobile_animation(source, target):
    """Compile the opaque bridge and Nexus loops once, retaining every frame delay."""
    from PIL import Image, ImageSequence

    stamp = source.stat()
    digest = hashlib.sha256(source.read_bytes()).digest()
    with Image.open(source) as gif, target.open("wb") as out:
        width = min(960, gif.width)
        height = round(width * gif.height / gif.width)
        out.write(HEADER.pack(MAGIC, width, height, gif.n_frames, stamp.st_size,
                              stamp.st_mtime_ns, digest))
        out.write(bytes(gif.n_frames * ENTRY.size))
        entries = []
        for frame in ImageSequence.Iterator(gif):
            delay = frame.info.get("duration", 0)
            if delay <= 0:
                raise ValueError(f"Missing frame delay in {source}")
            image = frame.convert("RGB")
            if image.size != (width, height):
                image = image.resize((width, height), Image.Resampling.LANCZOS)
            offset = out.tell()
            image.save(out, "JPEG", quality=87, subsampling=0)
            entries.append(ENTRY.pack(offset, out.tell() - offset, delay))
        out.seek(HEADER.size)
        out.writelines(entries)


def mobile_poses(game):
    """Resize oversized motion cells individually and keep their logical pivots."""
    from PIL import Image
    root = game / "boss_battle_spritesheets/bosses_V3_motion_poses"
    for manifest in sorted(root.glob("*/*_manifest.json")):
        entries = json.loads(manifest.read_text(encoding="utf-8"))
        for clip in entries.values():
            path = manifest.parent / clip["sheet"]
            if not path.is_file():
                continue
            width, height = clip["frame_size"]
            count = clip["frame_count"]
            ratio = min(1., 640 / max(width, height))
            if ratio == 1 or max(width, height) <= 680:
                continue
            w, h = round(width*ratio), round(height*ratio)
            with Image.open(path) as source:
                if source.size != (width*count, height):
                    raise ValueError(f"Unexpected motion sheet {path}")
                sheet = Image.new("RGBA", (w*count, h))
                for i in range(count):
                    cell = source.crop((i*width, 0, (i+1)*width, height)).convert("RGBA")
                    sheet.paste(cell.resize((w, h), Image.Resampling.LANCZOS), (i*w, 0))
            sheet.save(path, compress_level=6)
            clip["frame_size"] = [w, h]
            ax, ay = clip["anchor_px"]
            clip["anchor_px"] = [ax*ratio, ay*ratio]
            clip["scale_width"] = clip.get("scale_width", width)*ratio
        manifest.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")


def windows_runtime(folder):
    runtime = folder / "runtime"
    runtime.mkdir()
    url = f"https://www.python.org/ftp/python/{PYTHON}/python-{PYTHON}-embed-amd64.zip"
    with urllib.request.urlopen(url, timeout=60) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != EMBED_SHA256:
        raise ValueError("Unexpected CPython distribution hash")
    with zipfile.ZipFile(BytesIO(payload)) as archive:
        archive.extractall(runtime)
    (runtime / "python314._pth").write_text("python314.zip\n.\nLib/site-packages\n../game\n", encoding="ascii")
    subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
                    "--platform=win_amd64", "--python-version=3.14", "--implementation=cp",
                    "--no-compile", "--only-binary=:all:", "--no-deps", "--target",
                    str(runtime / "Lib/site-packages"), *WINDOWS_DEPS], check=True)
    (folder / "Start.cmd").write_text('@echo off\ncd /d "%~dp0game"\n'
                                     '"%~dp0runtime\\pythonw.exe" -B beta_launcher.py\n', encoding="ascii")


def write_manifest(target, platform, inputs):
    game = target / "game"
    (target / "beta_manifest.json").write_text(json.dumps({
        "platform": platform, "files": {p.as_posix(): (game/p).stat().st_size for p in inputs}},
        sort_keys=True, indent=2), encoding="utf-8")


def mobile_enemies(game):
    """Bake the existing combat canvases once in the isolated Android staging tree."""
    import pygame
    from PIL import Image, PngImagePlugin
    import normal_enemy_assets as normal
    # Keep the original bounds even when this staging tree is the source.
    for kind in normal.PROFILES:
        normal._idle_size(kind)
    for kind in normal.PROFILES:
        for state, (cols, rows) in normal.GRIDS.items():
            frames = normal.clip(kind, state)
            if not frames:
                continue
            w, h = frames[0].get_size()
            image = Image.new("RGBA", (cols * w, rows * h))
            for i, frame in enumerate(frames):
                pixels = Image.frombytes("RGBA", (w, h), pygame.image.tobytes(frame, "RGBA"))
                image.paste(pixels, (i % cols * w, i // cols * h))
            path = game / "new_normal_enemy_assets" / ("enemy_" + kind) / (
                normal.FILES.get(state, state) + ".png")
            metadata = PngImagePlugin.PngInfo()
            metadata.add_text("cs_canvas", "1")
            image.save(path, pnginfo=metadata)


def build(platform, target):
    inputs = inventory(platform)
    target.mkdir(parents=True, exist_ok=False)
    game = target / "game"
    game.mkdir()
    packs = []
    animations = []
    for name in inputs:
        dest = game / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if platform == "android" and name.suffix == ".gif":
            animations.append((ROOT / name, dest.with_suffix(".bgpack")))
        elif platform == "android" and name.suffix == ".bgpack":
            packs.append((ROOT / name, dest))
        else:
            shutil.copyfile(ROOT / name, dest)
    if packs:
        with ThreadPoolExecutor(max_workers=4) as executor:
            list(executor.map(lambda pair: mobile_pack(*pair), packs))
        mobile_poses(game)
        mobile_enemies(game)
        with ThreadPoolExecutor(max_workers=3) as executor:
            list(executor.map(lambda pair: mobile_animation(*pair), animations))
        inputs = [p.with_suffix(".bgpack") if p.suffix == ".gif" else p for p in inputs]
    if platform == "windows":
        windows_runtime(target)
    else:
        (target / "main.py").write_text(
            "import sys, os\nfrom pathlib import Path\n"
            "sys.path.insert(0, str(Path(__file__).resolve().parent / 'game'))\n"
            "from beta_launcher import run\nrun()\n", encoding="utf-8")
    write_manifest(target, platform, inputs)
    print(platform, len(inputs), sum(p.stat().st_size for p in target.rglob("*") if p.is_file()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=("windows", "android"))
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    build(args.platform, args.target.resolve())
