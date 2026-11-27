# E060 — Inspect full flagpole donor routes

Parent record R000, 17,868 displayed frames. Research source: Destroyer3886's
[TASVideos submission 10643S](https://tasvideos.org/10643S), "No Walk to Castle",
29,193 BizHawk inputs. This is an attributed existing trick, not a claim of a
new discovery. The question is whether its actual below-floor or enemy-assisted
contact supplies a new affordable route for this project's faster warps run.

## Hypothesis and objective

E049 rejected ordinary enemy transport to the 8-1 flag and left this donor
unretrieved. E059 now verifies a terrain-bypassing shallow shell elsewhere.
Before transferring either mechanism, inspect the donor's real 1-1 contact,
setup inventory and cost. `FlagpoleCollision` (prg.asm 11386) attaches Mario;
`PlayerEndLevel` (4654) advances the ending on a rightward obstruction rather
than a castle identity check. `EnemyStomped` (10623) supplies a different rising
contact from an ordinary jump. The decisive reachable route is not yet known.

Success for the goal requires the correct next playable section earlier than
R000, followed by an original-start full-run finish below 17,868. The 1-1
reference reaches 1-2 control at 2486. The donor's distance to a useful boundary
is unknown. Merely replaying its shortcut or comparing flag contact does not
prove a gain. This initial stage measures prerequisites, not a transfer search.

## Reproduction and search bounds

The official public input download was retrieved to ignored `local/reference/`.
`convert.py` strictly converts its two controller ports from BK2 ordering to
FM2 without adding/removing rows or changing held directions. All 29,193 rows
have no reset/power command; the movie starts from power-on. Exact archive,
BK2, converted FM2, source and tool hashes are pinned in `definition.json`.
The original ROM SHA1 matches the project's supplied Japan/USA PRG0 ROM.

Two unchanged original-start replays are defined: the donor and R000, each
limited to 6000 completed frames, 120 seconds, full 2 KiB RAM after each frame,
and read-only instruction snapshots for four named contact routines in 1-1.
No new controller history, RAM/ROM/register write, reset insertion or shifted
movie is permitted. The original formats and attribution stay local; compact
results and derived selected evidence belong here. This uses a custom FCEUX
observer because the native bounded harness does not establish cross-emulator
power-on semantics for this BizHawk donor. It adapts E059's callback ownership
checks. FCEUX 2.8.0, NTSC, original PPU and original ROM are checksum pinned.

```sh
python3 experiments/E060-full-flagpole-donor/convert.py --check
python3 experiments/E060-full-flagpole-donor/observe.py --check
python3 experiments/E060-full-flagpole-donor/observe.py --parent donor --out local/experiments/E060/donor-001
python3 experiments/E060-full-flagpole-donor/observe.py --parent r000 --out local/experiments/E060/r000-001
```

Commit this definition before playback. Compare actual first control events,
not raw counters across emulators by assumption. If the donor fails to reach
the claimed contact, preserve the outcome without adaptive timing offsets;
any repair, longer replay or input pilot needs a separate definition.

## Results and conclusion

Defined, not yet run. No timing gain or promoted record.
