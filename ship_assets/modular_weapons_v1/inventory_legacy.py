"""Inventory old ship graphics without moving or modifying any of them."""
import argparse
import hashlib
import importlib.util
import json
from collections import defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ARCHIVE=ROOT/"asset_archive"/"legacy_ship_assets"

def inventory():
    records={}
    def add(path,category,role,reason):
        if not path.is_file():
            raise FileNotFoundError(path)
        key=path.relative_to(ROOT).as_posix()
        records[key]={"path":key,"category":category,"role":role,"reason":reason,
                      "sha256":hashlib.file_digest(path.open("rb"),"sha256").hexdigest(),
                      "bytes":path.stat().st_size,"action":"retained"}
    for path in sorted((ROOT/"fortress").glob("ship_lvl_*.png")):
        add(path,"hulls","runtime_or_fallback","Fortress and shipyard load by level.")
    weapons=ROOT/"Corridor_Slayer_Spielerwaffen"
    for folder in sorted(weapons.glob("kanone_*")):
        catalog=folder/"waffe.json"
        data=json.loads(catalog.read_text(encoding="utf-8-sig"))
        add(catalog,"weapons","runtime_or_fallback","Player weapon catalog.")
        active=set()
        for view in data["views"].values():
            for name in view["assets"]:
                p=folder/view["folder"]/name
                active.add(p.resolve())
                category="weapons" if name in ("cannon_idle.png","cannon_fire_sheet.png") else "effects"
                add(p,category,"runtime_or_fallback","Referenced by the weapon catalog.")
        for p in sorted(folder.rglob("*.png")):
            if p.resolve() not in active:
                add(p,"weapons","production_reference","Montage or source; retain for review.")
    for p in sorted(weapons.glob("*.png")):
        add(p,"weapons","production_reference","Catalog overview or production reference.")
    for p in sorted((ROOT/"antrieb").glob("*.png")):
        add(p,"engines","runtime_or_fallback","Shipyard module folder is enumerated by filename.")
    engine=ROOT/"antriebe"/"Antriebsgrafiken_LVL1-12"
    add(engine/"meta.json","engines","runtime_or_fallback","Engine animation metadata.")
    for p in sorted((engine/"ebenen").glob("*.png")):
        add(p,"engines","runtime_or_fallback","Level-based engine body, flame or glow loader.")
    duplicates=defaultdict(list)
    for r in records.values():
        duplicates[r["sha256"]].append(r["path"])
    result = {
      "schema_version":1,
      "state":"retained_until_renderer_acceptance",
      "archive_may_be_loaded":False,
      "exclude_from_release":["asset_archive/**"],
      "planned_categories":["hulls","weapons","engines","effects"],
      "moved_files":[],
      "retained":sorted(records.values(),key=lambda x:x["path"]),
      "identical_content_groups":[v for v in duplicates.values() if len(v)>1],
      "notes":[
        "No original file was moved or deleted.",
        "Runtime and fallback paths must be retired and tested in SHP-05/06 before archival.",
        "Production references require a separate tool and dependency review."
      ]
    }
    # Keep the SHP-04 engine records when regenerating the shared inventory.
    engine_handoff=HERE.parent/"modular_engines_v1"/"prepare_handoff.py"
    if engine_handoff.is_file():
        spec=importlib.util.spec_from_file_location("ship_engine_handoff",engine_handoff)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        result,_=module.augment_legacy(result)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--write-manifest",action="store_true")
    args=p.parse_args()
    result=inventory()
    if args.write_manifest:
        ARCHIVE.mkdir(parents=True,exist_ok=True)
        (ARCHIVE/"manifest.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({"retained":len(result["retained"]),
      "moved":len(result["moved_files"]),
      "duplicate_groups":len(result["identical_content_groups"])},indent=2))

