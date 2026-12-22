# Boss animation asset requirements

The runtime selects body animations from combat states. Missing body states
fall back to the existing idle animation; it does not synthesize replacement
sprite art. The `skill1.png` and `skill2.png` files are ability illustrations
and effects, not safe substitutes for full boss body animations. They must not
be played in place of a boss sprite. A later ability-FX integration needs
per-asset frame timing, effect anchors, and confirmation of which cells belong
to each combat ability.
Frames are loaded from
`enemys/enemy_<boss>/<state>/enemy_<boss>_<state>_<index>.png`, with indices
starting at `0`. Sprite sheets are also accepted by the existing sheet loader.
The loader crops a whole sequence against one shared alpha bound so anchors do
not move from frame to frame. Non-idle states are scaled to the visible idle
height. Keep all frames transparent, in the same facing/perspective, and
aligned to a stable body anchor.

Use the 8 FPS runtime cadence as the authoring target. Recommended frame counts
are 8 for looping idle, 4 for anticipation, 6 for attack, 2 for impact, 4 for
recovery, and 3 for hurt. Death is optional and should be a one-shot. Match
durations to the combat attack configuration; the frame counts are guidelines,
not permission to alter projectile timing. Canvas dimensions may vary by boss
and state; do not crop attack reach at the canvas edge.

For attack-specific poses, use the combat attack key as a state suffix. For
example, `attack_starfall_fan` is resolved before the generic `attack` state.
The folders and filename stems follow the same naming pattern as other states.

## Required animation sequences

All ten listed bosses have an idle sequence. Eight current v6 GIFs now load
as 32 transparent PNG frames at their authored 60 ms cadence. Dreadmaw and
Shadow Weave retain their original 8-frame transparent PNG idles: their v6
GIF backgrounds connect to the subject, so automatic removal could cut body
pixels. Original GIFs and PNG sheets remain untouched. Two legacy directory
spellings (`eney_lich_dragon`, `enemy_primodial_serpent`) are preserved for
the source sheets; extracted sequences use the loader's canonical type path.

`damage_taken` strips are not used as boss bodies. Visual inspection found
impact/effect cells and inconsistent body content, so they can replace a
boss with unrelated artwork. The renderer keeps the correct boss idle/state
and existing combat hit feedback until dedicated hurt art is available.
`phase2_form` is used only for the visually confirmed same-boss forms listed
in `BOSS_VALID_PHASE2_FORMS` (Astral Centaur, Colossal Armadillo, Corrupted
Gryphon, Lich Dragon, and Void Lurker); ambiguous or mismatched strips are
catalogued but not rendered as bodies. `skill1` and `skill2` are still not runtime FX:
their cells mix body poses and effects, without reliable per-cell timing or
screen anchors. See `enemy_asset_registry.json` for paths and per-type
integration status.

| Boss ID | Attack-specific sequence keys |
|---|---|
| `astral_centaur` | `astral_lances`, `starfall_fan` |
| `colossal_armadillo` | `rolling_shells`, `shell_burst` |
| `corrupted_gryphon` | `talon_dive`, `wing_sweep` |
| `dreadmaw_behemoth` | `maw_barrage`, `shock_ring` |
| `obsidian_mantis` | `cross_lasers`, `scissor_shards` |
| `primordial_serpent` | `serpent_wave`, `coil_orbs` |
| `shadow_weave` | `web_spiral`, `void_mines` |
| `spire_walker` | `pillar_laser`, `spire_shards` |
| `void_lurker` | `seeking_void`, `eclipse_burst` |
| `lich_dragon` | phase appearance for the Void Lurker; its attack pose sequences are not present |

For each attack key, produce the keyed anticipation, attack, impact, and
recovery sequence. Generic state sequences can be shared only where the
existing art genuinely supports both attacks. Add a hurt sequence per boss.

## Existing Dragon asset gaps

The dragon has idle, breath attack, attack2, and hurt material. No `attack3`
sheet exists. Until one is authored, the ice-spike attack uses the existing
spike-lane telegraph and keeps the dragon's animated idle visible. This is a
clearly documented temporary fallback, not an attack-body animation.

