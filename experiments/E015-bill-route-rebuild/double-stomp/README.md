# Double-Goomba topology and staircase recovery

This arm tested **9,502 explicit entries** in fifteen finite batches through
the early-chain repairs below. The later next-level continuation is cataloged
separately. It achieved
the proposed two-Goomba stomp/clearance sequence and rebuilt its next jump, but
has not produced an earlier useful lower Bill. All results here are native
screening evidence; parent E015 owns any independent FCEUX and full-run checks.
Shared harness unchanged; no game RAM or ROM writes.

## New topology achieved, then continued

The retained [double-stomp seed](candidates/double-stomp-seed.fm2) changes the
12102 A hold from13 to17, uses continuous RB from12101, clears the original
12145/12168 A pulses and makes a fresh four-frame hop12160. Native full-start
probe observes:

- Goomba0 stomp12147, clears12178.
- Goomba1 stomp12177, clears12199.
- The first bounce is too low to clear the next staircase step. Mario hits the
  side at12156/X2930.4375 and loses horizontal speed. The fresh12160 jump repairs
  height, then Mario lands again12191.

This is a real input-only double-stomp sequence, unlike a counterfactual slot
edit. It does **not** make the paratroopa use slot0 on its own. Once slot0 is
free, it can fire an earlier leftward lower Bill12199/12200. That projectile
occupies the slot when Mario finally scrolls far enough to load the paratroopa.

The [fast-hop state](candidates/double-stomp-fast-hop.fm2) replaces the new hop
with Left12158 then RBA12159–12162, and continuous RB otherwise. It keeps both
Goomba clearances and improves Mario's12190 position by about17 pixels relative
to the original double-stomp seed. But the second enemy bounce hits the next
stair wall around12190, so this state needs another fresh jump too.

The [recovered route](candidates/double-stomp-recovered.fm2) instead extends the
original seed with RB through12280 and a fresh A12200 hold10. This repairs the
second staircase stop: Mario reaches X3154.625 at12280 with speed40. R000 is
X3241.0625 then. The lower Bill remains leftward from12199, the upper allocation
12235 is rejected12236, and the paratroopa loads12244 into **slot1**, because the
leftward Bill occupies0 until12272. Both the new topology and its downstream
constraint are retained rather than rejecting the first slower state.

![Native frame12156: the first short bounce meets the next stair](evidence/stair-wall-12156.png)

## Why a stronger enemy bounce is difficult

Pinned code in `external/smb1-disassembly/src/prg.asm`:

- `JumpSwimSub` (`4754–4770`) loads falling force whenever Mario's vertical speed
  is nonnegative. A normal descending stomp therefore already carries falling
  gravity. `SBnce` (`10696`) changes only vertical speed to−4; holding A during
  that bounce does not restore the original ascent force.
- `ChkForPlayerInjury` (`10555–10570`) permits a Goomba (ID6) stomp while rising
  or stationary only if `StompTimer` is nonzero. The ordinary first Goomba has
  no such timer. A fresh jump gives negative Y speed and a coincident background
  landing clears Y speed, so neither directly creates a strong ascending first
  stomp. The observed initial hold16 case lands too low and is killed12147.
- `StompTimer` is a frame timer at `$0791`, incremented by one on a stomp. On
  this ordinary unpaused path it is decremented before the next game frame;
  same-frame enemy chains are a distinct possibility, not present here.
- `FallMForceData` can select96 rather than144 when a fresh jump launches with
  absolute horizontal speed16–24 (`4858–4871`, `4938–4970`). However the same
  low-speed air state caps horizontal speed at24 (1.5 pixels/frame) until a
  suitable later landing/run setup. That cost must be recovered.

A source-guided lower-gravity test set the real force to96 in180 of1024 initial
variants. None stomped Goomba0 at that gravity. Their reduced air speed failed
to carry them across the gap on the tested holds. A follow-up retained four
near-route low-gravity launches and extended A to25–45 or64 frames; those also
failed to stomp Goomba0, typically reaching it too low and dying12177. This
bounds these launch/hold inputs, not every possible lower-gravity route.

## Finite bounds and counts

| Family | Entries | Branch / end | Bounds defined before trials |
| --- | ---: | --- | --- |
| `double-001…003` |2163|12090 /12280|First A starts12102/12103, holds16–24; fresh second jump starts12144–12172 step2, holds4/8/12/20; original steering or continuous RB12101–12247; original12145/12168 hops cleared; three no-ops |
| `double-accelerate-001` |505|12090 /12190|First jump12102/h17,12102/h18,12103/h16; second start12158–12164,hold1–6; previous-frame L/LR/LRB/neutral; RB otherwise; one no-op |
| `double-continue-001` |793|12090 /12280|Three retained early states × third jump12190–12200 × holds1/3/6/10/14/20 × preframe L/LR/RB/neutral; continuous RB through12280; one no-op |
| `double-gravity-001/002` |1026|12080 /12280|L brake starts12091–12098, length5–12; new jump12102–12105,holds1/8/16/24; RB otherwise, old later hops cleared; two no-ops |
| `double-long-gravity-001` |49|12080 /12280|Four retained brake/jump tuples × holds25–45 step2 or64; one no-op |

Counts include repeated/no-op movies; automatic baseline rows and read-only
replays/probes are not extra input trials. The first three families contain
3,457 distinct movies in3,461 entries. The lower-gravity aggregate separately
records its distinct count. No family evaluates correct8-3 arrival; blank target
fields are intentional, not completion claims.

## Evidence and reproduction

`run-summary.json`, `screening.csv`, `selected-checkpoints.csv` and
`selected-events.csv` cover the first five runs. `gravity-run-summary.json`,
`gravity-screening.csv` and `gravity-selected-checkpoints.csv` cover the last
three. All eight shared-harness runs and observer restores pass. Four read-only
full-start native probes pin the exact stomp, landing and failure frames. Full
traces/screenshots/trial movies remain under ignored `local/experiments/E015/`.

Run from repository root with fresh outputs:

```sh
python3 experiments/E015-bill-route-rebuild/double-stomp/generate.py --part 0 --out local/experiments/E015/double-repro.json
python3 scripts/try_inputs.py --config local/experiments/E015/double-repro.json --out local/experiments/E015/double-repro --timeout 180
python3 experiments/E014-slot-release/observe.py --run local/experiments/E015/double-repro --out local/experiments/E015/double-repro-observed
```

Repeat generator parts1/2 for the initial grid. `accelerate.py` and `continue.py`
accept `--out`; the latter reads the original retained local candidates named
in its `SEEDS`, so reproduce those earlier runs first. Use this subtree's
`observe.py` for acceleration/continuation to include the extra staircase
checkpoints. `gravity.py` accepts `--part 0/1 --out`; `long_gravity.py` accepts
`--out`; use `gravity_observe.py` for those outputs. The authoritative first
lower-gravity observations have suffix `-observed-002`; earlier versions only
had an overly broad copied metadata note, and are not the cataloged source.

`python3 experiments/E015-bill-route-rebuild/double-stomp/summarize.py` and
`summarize_gravity.py` regenerate these aggregates from the original named local
runs. Both verify hashes/counts/restoration controls. `screens.lua` is an
input-only native screenshot replay; it reads a probe job from
`SMB1_DOUBLE_JOB` and writes captures to `SMB1_DOUBLE_OUT`.


## Earlier chain landing and repaired later jumps

The parent-verified early-chain seed changes12038 from Left to A and clears
12039 A, landing at12099 instead of12101. This arm then tested **4,966 entries**
(4,906 distinct movies) on that new prefix, with explicit no-op and R000 controls
in every batch. Starting the following jump12100/12101 changes contact geometry,
but the earliest first-Goomba stomp remains12147. The retained double route
contacts it with MarioY156 (the old seedY157); it still hits the first stair.

A different hold avoids both Goombas, keeps full running speed and lands on the
stairtopY96 at12170. Its old third jump was now too early, so a new third-hop
family repairs the cannon approach. The retained
[fast stair state](candidates/early-chain-fast-stair.fm2) is that prefix before
choosing the new third jump. With unbraked third jumps the paratroopa takes3 at
12208, Goomba0 clears12211, Goomba1 clears12224, and cannon3 timer is still2 at
12223. Thus full-speed arrival alone does not solve the cooldown/topology pair.

The [slot0 paratroopa state](candidates/early-chain-paratroopa-slot0.fm2) adds
LR12176 then RBA12177 held20 frames. This makes the paratroopa actually load
into **slot0 at12229**, after Goomba0 clears12228. It produces an accepted lower
rightward Bill12275, fifty frames after baseline. LR clamps speed40 to24 on
the ground; the fresh jump keeps airspeed24, explaining the late arrival.
A follow-up restored RB for1–3 ground frames between LR and the jump. That
recovers faster travel but the tested fast variants send the paratroopa back
to3, with the earliest accepted rightward lower Bill12233. All slot0 cases in
that follow-up retain the immediate LR→jump sequence and its speed cost.

The [new recovered double-stomp route](candidates/early-chain-double-recovered.fm2)
keeps Goomba stomps12147/12177 and removals12178/12199, then adds Left12194 and
fresh RBA12195 held10. It reachesX3169 at12280,14.375 pixels ahead of the old
recovered route, while retaining speed40. The earlier leftward Bill still
occupies0; paratroopa takes1 at12237. No rightward lower Bill appears by12280.
These are retained partial states, not verified run savings.

| Early-chain family | Entries | Bounds defined before trials |
| --- | ---: | --- |
| `double-early-001…003` |2886|First jump12100/12101,holds14–22; original/RB steering; second jump12143–12162,holds1/4/8/16; old later A pulses cleared; horizon12280 |
| `double-early-accelerate-001` |506|First12100/h19,12100/h20,12101/h18; second12157–12163,holds1–6; preframe L/LR/LRB/neutral; RB otherwise; horizon12190 |
| `double-early-top-001` |722|Fast stair seed; third jump12171–12179,holds1–20; preframe L/LR/RB/neutral; RB otherwise; horizon12280 |
| `double-early-reroute-001` |226|Fast stair seed; third jump12174–12180,holds6/8/10/12/14/16/18/20; LR then0–3 RB groundframes before jump; horizon12280 |
| `double-early-finish-001` |626|Two new double-stomp states; third jump12187–12199,holds1/3/6/10/14/20; preframe L/LR/RB/neutral; horizon12280 |

All use branch12030 and the earlier-chain seed. Counts include fourteen repeated
controls. `early-run-summary.json` and `early-screening.csv` cover all seven
runs; `early-selected-checkpoints.csv` and `early-selected-events.csv` retain
selected controls and transitions. Three additional read-only stomp passes pin
the first-contact timing. Three full-start native probes pin stairtop landing,
slot0 reassignment and the improved double-stomp continuation. All restore and
no-op checks pass. These screens stop before next-level completion.

Use `early_chain.py --part 0/1/2`, `early_repair.py --family accelerate/top`, or
`early_finish.py --family reroute/double`, each with a fresh `--out`, then the
unchanged harness with `--movie experiments/E015-bill-route-rebuild/speed/candidates/early-chain-landing.fm2`.
Use this subtree's `observe.py`; the first three also use `gravity_observe.py`
for exact stomp times. `summarize_early.py` validates and reproduces the compact
aggregates. Later generators read the named retained local source movies, so
reproduce predecessor batches first.


## Complete slower route retained

The [separate continuation report](CONTINUATION.md) catalogs another4,988 entries
and a complete real-slot0 route: lower rightward Bill12275, successful Bill
flagpole glitch12525, correct8-3 ready13332 (+210). Six fireworks account for
most of the ending cost. Parent FCEUX confirms the completed timing. An ascending
Bill-stomp alternative avoids fireworks but uses an ordinary finish and is slower.
