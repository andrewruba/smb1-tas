# E044 earlier-floor and force-residue audit

This post-search audit reads completed evidence and verified source. **No input
family was defined or executed.** The force12 continuation below is a source-only
calculation, not an observed movie or a global optimality claim. It records why
the concrete ordinary-restart proposal does not yet justify another grid.

## Exact parents and evidence

E044 full original-start parents:

- `recovery/candidates/jump-16090-h6.fm2`, SHA256
  `0b5ed75e1ef7592c3955883f1b06d2487a736ddc9fe693de20d264da10ffc538`.
- `recovery/candidates/jump-16090-h12.fm2`, SHA256
  `1ae32e1c14a3b999beac26f0c76f50492e1de5af76e2c1a71af70ab19bd3f1c0`.
- `recovery/candidates/jump-16090-h16.fm2`, SHA256
  `0bb0e9e96c6ef2b3a1258d9edb0ad0c8abcf327774fb8ecfe63c4e4c094d4cca`.

Their measured states are in
`local/experiments/E044/recovery-observed-001/checkpoints.csv` and
`geometry-ram.csv`; compact reconstruction is `recovery/catalog.py` and
`recovery/evidence/results.json`.

Earlier comparisons use
`local/experiments/E018/wall-upstream-configs-001/firsthop16075.fm2`
(SHA256 `92c6061603c7f79ee78579359851a21aeb442ff2cc68c34d7a86560f05a0b829`),
whose inputs are pinned in `experiments/E018-transition-gains/wall/upstream-plan.json`,
and the observed trial `firsthop16075-h2-s16178-d16182-D` in
`local/experiments/E018/wall-upstream-001-observed/checkpoints.csv`.
The earlier second-jump control is
`experiments/E025-next-route-tests/wall/candidates/grounded-approach-walljump-miss.fm2`,
SHA256 `99acfdfb5b32c50ab549e2952e8c822d3a361e7b12dea374b5e1d1a6723950e1`,
trial `f16075-j16133-h26-L`. Its native observation is
`local/experiments/E025/wall-pilot-001-observed/checkpoints.csv`; independent
FCEUX fields are in `local/experiments/E025/fceux-wall-grounded-001/trace.csv`.

## Measured comparison at16131

All three E044 parents and the earlier16075-hop setup have
X2341.0625/Y176, raw/cache40, facing1/moving1, camera2229,
collision255, side timer0, running speed40 and running timer0.

| State | Horizontal force | Y fraction | Y dummy | Saved input / previous AB |
| --- | ---: | ---: | ---: | --- |
| E018 firsthop16075 / E025 early-jump prefix | 200 | 0 | 64 | 0 / 0 |
| E044 h6 | 24 | 0 | 88 | 65 / 64 |
| E044 h12 | 24 | 0 | 80 | 65 / 64 |
| E044 h16 | 24 | 0 | 32 | 65 / 64 |

The old force200 and new force24 are both residue0 modulo8. The earlier E044
pipe-ground force244 is residue4, but that is a different frame and location.
A fresh grounded jump resets the vertical fraction/dummy and origin, so the
listed Y-dummy differences alone do not give the next jump a higher arc.

The forward Paratroopas match the E025 control in the observed integer fields:
slots2/3 are X2470/2508,Y146/187 on16131; X2454/2492,Y171/142 on16163;
and X2452/2489,Y185/145 on16168. The changed first two enemies remain behind
Mario. This is a comparison of observed fields, not complete-state equality.

## Earliest-contact bounds from this floor

With ordinary horizontal motion capped at40/16 pixels per frame, even spending
every frame at the cap from16131 gives X2418.5625 on16162. The raised pipe begins
at2432 and the right foot adds12, requiring integerX2420. Force or facing changes
alone therefore cannot ground this pipe before16163. This bound excludes a new
external position writer or a different starting X.

A fresh cached-speed40 jump starts atY176 with speed−5 and gravity40/256 while
A remains held. Its position displacement after n updates, before collisions,
is floor((-1280n+20n(n−1))/256), with minimum integerY93. Earlier release increases
gravity. Thus an ordinary floor jump cannot reach the Y80–84 band needed for a
higher wall landing; its useful wall support remainsY96.

At16163 the optimistic unbraked pre-collision X is2421.0625. The usual right-side
ejection produces X2420.0625, only0.875 ahead of R000's measured wall-ground
X2419.1875. This is the same upper starting position considered by the separate
high-pipe contact audit; it is not an observed E044 early-floor continuation.

## What E038 actually archived

`local/experiments/E038/approach-001/useful.csv` contains32 generated Y96-ground
rows at16163, collapsing to these three logged tuples:

| X | Cached speed | Force | Facing / moving |
| ---: | ---: | ---: | --- |
| 2419.125 | 37 | 48 | 2 / 1 |
| 2419.1875 | 38 | 248 | 2 / 1 |
| 2419.3125 | 40 | 192 | 2 / 1 |

Four exact input prefixes from those rows reappear in later archived states,
using forces192/248. These earliest wall tuples are all residue0 modulo8;
residue4 does appear in later wall-ground/raised-top records. E038's archive
does not contain the complete intermediate frontier. It has no useful rows
on16130–16133, and `paths.csv` keeps only the per-layer winner plus final/selected
entry paths. **Absence from these compact tuples is not proof that a state was
never generated, retained or searched.** No exhaustive phase coverage is claimed.

E017 already explicitly tested ordinary friction228 on its original16135
approach to reach the other modulo8 class; see
`experiments/E017-acceleration-physics/wall/README.md`, “Expand force residues”.
Its tested scope does not automatically cover an earlier16133 launch combined
with a different wall X/cache/force tuple.

## Concrete residue4 proposal and ordinary-restart failure

On the measured E044 h16 parent,16090–16116 are capped airborne frames. Omitting
only Right for those27 frames, preserving A/B and every other bit, is predicted
to preserve X/Y while omitting27 additions of228. The later16131 force would be
(24+27×28) mod256 =12. This is a source-reachable hypothesis requiring actual
replay; no corresponding movie or trial was created.

From that predicted floor state, a Left pulse16132, fresh Right+A16133 with26
A frames and11 Right frames, then Left braking16155 yields the following source
arithmetic: Left16132 leaves speed39/force60; the fresh jump restores40; the
brake leaves speed39/force12. With no intervening collision,16163 reaches
X2420.4375 before the foot/side checks, then grounds atY96 and ejects to
X2419.4375/cache39/force12. This is a distinct residue4 earliest-wall tuple,
not proof of useful advancement.

With A16164–16166 and ordinary Right recovery beginning16166, the predicted
first recovery speeds are1,3,5. After the initial walljump ejection, X reaches
exactly2419.0 on16168 whileY72. The side probe then samples row96 and causes
another reset. Delaying Right until16167 avoids that reset but leaves the path
0.25pixel behind R000 at16168 and0.375 behind at16169. These calculations include
the inherited cached-speed/nonzero-running friction branches, but they are
not emulator validation and do not close other recovery policies.

Verified source anchors: grounded facing/air motion4735–4800; fresh jump and
force selection4910–5048; friction5090–5135; foot landing11180–11235;
side ejection11547–11589; collision probe adders12295–12308 in
`external/smb1-disassembly/src/prg.asm`.

The audit therefore preserves an unexhausted force coupling, but identifies no
positive ordinary-restart gate that warrants an independent sweep. The separate
negative-speed/ejection-avoidance analysis must be evaluated on its own evidence.
