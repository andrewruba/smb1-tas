# E011 — 1-2 exit clip, warp activation and return

**No earlier 4-1 arrival in 3,245 screening entries (2,562 distinct movies).**
Several clips move Mario farther locally, but their camera state can prevent
warp activation. A repaired setup reaches the same next-level boundary and
matches the baseline's **17,868-frame finish in FCEUX**. Seventeen parameter entries
also reproduce the known **Minus World** mechanism, providing a concrete
unexpected-code-effect example for lead 6. Shared harness unchanged.

## Hypothesis and observations

Change the exit-clip approach together with the later activation turn and pipe
return. Preserve distinct X/camera/contact states instead of pruning solely by
position. Parent R000; [E006 lead 5](../E006-baseline-profile/HYPOTHESES.md#5-1-2-clip-activate-the-warp-and-return-as-one-problem).

The experiment-local probes read RAM during ordinary input replay; they do not
write memory. Baseline `WarpZoneControl` changes 0→1 at frame 3545, but the desired
4-3-2 warp mapping is only installed as control **4 at frame 3720**, exactly when
camera reaches **2816**. A nonzero warp-control flag is therefore insufficient.
At that point the baseline is already at its turnaround apex, X2944.

| Observation | Baseline | Best local-X clip | Repaired correct-world tie | Unexpected warp |
| --- | ---: | ---: | ---: | ---: |
| X lead at 3635, pixels | 0 | +1.875 | +1.0625 | +1.0625 |
| Camera delta at 3635, pixels | 0 | -2 | -2 | -2 |
| Correct warp control4 activation | 3720 | Absent in inspected suffix | 3715 | Absent |
| Pipe entry | 3766 | No correct-world target by4100 | 3772 | 3767 |
| Correct 4-1 ready | 3981 | No match by4100 | 3981 | Wrong destination |
| Internal axe with original later inputs | 17867 | Not measured | 17867 | None by19000 |

The highest-X candidate shortens the first approach A hold from19 to18 frames.
Its extra camera separation leaves the camera at2814 at the turn, so the old
suffix never installs control4. This is a measured case where a local X lead is
not useful by itself.

The repaired candidate instead uses hold20, shifts the activation turn two
frames later and the return hop four later, then Down six later. It activates
control4 five frames earlier, enters the pipe six frames later, yet reaches
4-1 on the **same frame3981**. Its native internal axe remains17867, and its
19000-frame native RAM hash matches the baseline. Independent replay from the
original start in pinned FCEUX confirms 4-1 readiness3981, water readiness16719,
internal axe17867, displayed finish17868 and late ending18757. All six finish
PNGs (17865–17870) are byte-identical to E001's calibrated baseline captures.
After world4 readiness, all recorded fields other than the visible-OAM count
agree with E001; that count differs on35 rows in4-1, so the full traces are not
byte-identical. The six finish images are identical.
See [FCEUX validation](evidence/fceux-validation.json) and
[checkpoint rows](evidence/fceux-checkpoints.csv).

## The unexpected effect: world index35

Seventeen follow-up entries end the screening horizon in world index35, level0,
area pointer1, entrance0. The preserved example uses approach hold20, the original
turn and return-hop start, a shorter four-frame return A hold, and Down at3767.
Camera remains2814 and `WarpZoneControl` remains1. Pipe entry then sets world35;
the native next control-ready state appears at4014. An independent FCEUX replay
confirms world35 readiness4014 and captures the displayed world “-1”; that
reproduction and image are cataloged in [E012](../E012-weird-code-effects/README.md).

This follows the code exactly: [HandlePipeEntry](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11497)
uses `(WarpZoneControl & 3) * 4`, plus Mario's low-X pipe selection, to index
[WarpZoneNumbers](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L1104).
Control1 and the left pipe select `$24` (36), then decrement it to world index35.
That entry is a space in the displayed warp-number table. The source itself
identifies its role in the Minus World; this is a **reproduction of a known
mechanism, not a newly discovered glitch**. It does not improve the current route.

The earlier control0→1 transition comes from `WarpZoneObject` (`prg.asm:5357`),
which clears scroll lock and increments control when the AND of Mario's Y low
and high bytes is zero. Our observed ordinary Y-high1 case makes that test depend
on Y parity. The later area object overwrites control with4. That unusual test
and the table lookup explain why changing approach geometry can retain a wrong
mapping instead of merely delaying the same warp.

## Bounds and actual trials

Plan committed before trials at `d7c35d8f2daee48b40b33148a7a9d92530e1afdb`.
Branch after input3500. Initial finite allowance4000 screening entries.

1. **Approach/contact grid:** jump start3505–3513; A hold14,18,19,20,24; L brake
   3547–3551; shift both clip A pulses3579/3583 by -1,0,+1. The rest of the clip
   and later route initially remain baseline. There are675 combinations plus
   no-op. Evaluate the same676 entries at3635 for state diagnostics and4100
   for the complete correct-world predicate: **1,352 trial-horizon entries**.
2. **Combined follow-up:** preserve approach holds18,19,20 at baseline start/brake/
   contact; shift activation turn -1…+3; shift return hop -2…+4; return A hold4
   or6; shift Down -2…+6. There are1890 combinations plus three batch no-ops:
   **1,893 entries**, evaluated through4100. Twenty-one distinct changed movies
   across both stages reach the correct 4-1 target, all at3981. Seventeen entries
   take the unexpected world35 route.
3. **Native continuation:** no-op, repaired correct-world tie, and unexpected
   warp through19000, three additional entries. Correct tie reaches axe17867;
   unexpected warp does not complete by that horizon. The correct tie was then
   fully verified in FCEUX; E012 separately verifies the unexpected destination.

All target comparisons require world3/level0, normal mode/task/engine, ground
area and page0; merely changing WorldNumber during pipe entry does not count.
All branch restoration and repeated-baseline controls passed. Bounds do not
exhaust alternative multi-hop clips, arbitrary input sequences, or other routes.

## Reproduce and evidence

```sh
python3 experiments/E011-exit-warp-setup/generate.py --out local/experiments/E011/approach-local.json --horizon 3635
python3 experiments/E011-exit-warp-setup/generate.py --out local/experiments/E011/approach-world4.json
python3 experiments/E011-exit-warp-setup/generate.py --phase followup --out local/experiments/E011/followup-grid
python3 scripts/try_inputs.py --config local/experiments/E011/approach-world4.json --out local/experiments/E011/world4-001 --timeout 150
```

Run the local config and each follow-up batch similarly, using fresh directories.
The follow-up batches map to world4-002/003/004. Selected continuation and probe:

```sh
python3 scripts/try_inputs.py --config experiments/E011-exit-warp-setup/continuation.json --out local/experiments/E011/continuation-001 --timeout 120
python3 experiments/E011-exit-warp-setup/inspect.py --movie experiments/E011-exit-warp-setup/candidates/minus-world.fm2 --out local/experiments/E011/weird-warp-inspection --end 4100
```

[Screening summary](evidence/screening-summary.json) retains exact hashes, counts,
run paths and unexpected-world IDs. Selected movies and baseline/local-lead/
repaired/weird traces are committed here. Complete trial dumps remain under
ignored `local/experiments/E011/`. Concurrent isolated experiments explain
source-dirty flags; exact hashes preserve execution provenance.

[FCEUX measurement](evidence/fceux-repaired-measurement.json) preserves exact
movie, ROM, emulator and timing-tool hashes/settings. PNGs and full traces remain
local with committed hashes; the eight checkpoint rows are retained here.

Retain the repaired timing tie and the wrong-warp example as setup evidence.
No new record or improvement point is warranted.
