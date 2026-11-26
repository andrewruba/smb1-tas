# Measured tall-pipe geometry and enemy phase

The unchanged full job passed all controls: **639 full RAM snapshots, 509,949 prior watched values, nine terminal RAM pairs and 71 baseline/noop RAM pairs**. It adds zero controller histories. The replay plan, worker and 19 dependency pins were saved before execution; exhaustive RAM stays in ignored `local/experiments/E042/direct-pipe-geometry-001/`.

The selected `upper-a6901` history has the expected two-column pipe at X1152/1168: top row160 uses metatiles18/19, body rows176/192 use20/21, and row144 is empty. This exact route's loaded buffers agree across7044–7110. Small Mario's side probe is Y+24, so Y≤135 clears the pipe's top; a descending foot contact at Y133–135 could use body support at playerY144. That contact is a hypothesis, not an outcome of this unchanged observation.

| Frame | Plant Y | Move flag | Speed | Timer |
|---:|---:|---:|---:|---:|
| 7045 | 136 | 0 | −1 | 33 |
| 7056 | 136 | 0 | −1 | 22 |
| 7077 | 136 | 0 | −1 | 1 |
| 7078 | 137 | 1 | +1 | 0 |
| 7085 | 140 | 1 | +1 | 0 |
| 7093 | 144 | 1 | +1 | 0 |
| 7099 | 147 | 1 | +1 | 0 |

Slot0 is the active Piranha at X1160, with upper/lower positions136/160. Its descent starts7078 and advances one pixel every two movie frames. The source proximity check only prevents starting ascent from the lower endpoint; standing close does not postpone this already-raised plant's descent. Enemy collision is evaluated on odd movie frames here. The source box offsets are X+3..13 and Y+14..20; saved even-frame boxes can retain the pre-movement Y, so the compact evidence keeps both actual coordinates and box bytes.

The original upper route collides with the pipe on7056 and reaches X1150.125/Y128 on7102, after the plant has descended to149. A new earlier contact cannot assume that late safe phase. A lower playerY144 foothold could remain below the raised plant during the earlier window, but a controller-derived inward traversal and exit still need their own bounded definition and replay.

[Compact summary](evidence/summary.json), [plant phase](evidence/plant.csv), [all-slot samples](evidence/enemies.csv), [player states](evidence/player.csv), and [loaded terrain](evidence/tiles.csv) are regenerated and checked by `analyze.py`. Root independently verified the unchanged upper route through7056 in [FCEUX](../../evidence/verification-upper.json); this extended native observation preserves that same tested job and does not claim a newly verified full run.
