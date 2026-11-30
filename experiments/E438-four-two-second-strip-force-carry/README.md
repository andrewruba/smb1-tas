# E438 · Carry alternate force phases through the second 4-2 strip

R000 is the full-run benchmark. The pinned E130 thin-strip movie
reaches X876.75 at camera X745 on the last held update, 6963. It
reaches X916.8125 at raw speed 40 on 6982, already beyond the
ordinary X911.625 bridge threshold. Gain at least 1/16 pixel of
held separation while keeping bridge pace, or carry a measured
1/16-pixel bridge lead at the same integer separation. The full
bridge gate is 132 integer camera pixels at X911.625 or farther
on 6982. An earlier correct source latch needs 47/0 by 7160,
World 8 pipe by 7710 and playable 8-1 by 7912. Compare any
section improvement at the calibrated original-start axe.

## Starting state and bounds

Use the original-start E130 [thin-strip movie](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2) and the pinned E130 fast-descent pose on 6921. Mario is supported at X810.5625/Y176, raw and cached speed 40, camera X698, facing and moving right, and side timer zero. Verified PRG0 `LRAir` and `ImposeFriction` allow omission of Right in the capped E215 coast windows without changing X or height. The E215 receipts supply all 64 aligned force phases before and after 6921. E224 varies recovery from 64 measured contact states, and E419 varies launch and recovery from the one pinned force-72 origin. E438 composes independent launch inputs with eight other E215 phase origins, then independently varies held recovery only from new exact contact states.

1. Authenticate the pinned E130 controls, verified PRG0 and E215 native trace and movie data. Select measured force residues 4, 36, 68, 100, 132, 164, 196 and 228 at 6921. Recover their original controller prefixes with the E215 capped coast recipe. Require the archived E215 snapshots to match the pinned E130 ground pose, camera, timer, and vertical fields at the starting update.
2. Use the E416/E419 checked exact motion and foreground probes. Fix the fresh A launch to 6924 with 11 held updates. Independently vary the same ordinary horizontal and B input effects on 6922–6940 as E419. Admit the first west reset on the descending Y118 foot on 6940, with camera X744, X745 or X746. Reproduce the force-72 contact counts and carry leader. Deduplicate additional exact X, motion, camera and side timer states against that completed scope at the same vertical profile. Carry only new contacts through the final held update, including the same fresh lower-floor hop option. Use at most four million exact checks, 160,000 states per layer and 90 seconds of exact comparison.
3. Export at most one modeled leader from each camera and always include the unchanged thin-strip control in a bounded native playback. A selected model leader must tie or beat the pinned 131.75-pixel fractional hold. Inherit the thin-strip movie after its modeled last held update. Compare the live last hold and bridge on 6982 with the original control, preserving both simultaneous direction pairs, controller 2, commands and all other inputs. Independently replay the strongest actual gain from power-on in pinned FCEUX, NTSC and original PPU, if it occurs. A live 132-pixel bridge pass earns a separately defined source continuation. Keep all trial output under ignored `local/experiments/E438/`.

## Remaining phase coverage

Repeat the exact 6924 A11 launch comparison from the remaining 55
recorded force phases divisible by four at 6921. Rebuild the nine
previously compared phase contact sets to subtract exact overlap
before carrying any new contact. Keep the same probe order, launch,
reset update, camera columns, and last-held and bridge scores. Use
at most 14 million exact checks, 160,000 states in a layer and 120
seconds. For the new union, allow the same single native leader per
camera at or above the pinned held separation, with an unchanged
native control and independent pinned verification if a gain occurs.

## Results

The checked model reproduces E419's 11,101 force-72 contacts and
the pinned thin-strip movement over all 19 launch and 23 held
updates. The two batches cover all **64** measured force phases
at the same lower-floor position, facing, camera and vertical state.
The comparison completes without reaching any limit.

| Batch | Checks including controls | New camera X744 contacts | New camera X745 contacts | New camera X746 contacts |
| --- | ---: | ---: | ---: | ---: |
| Eight alternate phases | 1,781,961 | 16,458 | 8,771 | 223 |
| Remaining 55 phases, including overlap reconstruction | 10,693,606 | 4,831 | 1,336 | 66 |

The **31,685** additional contacts reproduce the prior maximum of
**X876.75 at camera X745 on 6963**, raw speed 24 and timer 1. That
is 131.75 pixels of separation, still 1/4 pixel short of 132. The
camera X744 group has no terminal pose above its scoring floor.
Camera X746 reaches a fractional separation of 130.875. The
modeled X745 leader in each batch has the same optimistic bridge
projection of X920.5 as E419.

Both restored native controls agree with all 46 overlapping
original-start FCEUX RAM samples. The two changed movies reproduce
the modeled hold on 6963. The first batch's force-164 leader reaches
X915.875 on 6982, 15/16 pixel behind the native control. The second
batch's force-160 leader reaches X915.8125, one pixel behind. Both
retain 131 integer camera pixels and raw speed 40. No result
qualifies for a new original-start FCEUX replay or a source-pipe
continuation. The scope covers the fixed 6924 A11 launch and first
descending west reset at Y118 on 6940 from the one measured floor
position at 6921.

Use a fresh local E438 output folder to reproduce the comparisons.
Existing receipts can be checked with the last command alone.

```sh
experiment=experiments/E438-four-two-second-strip-force-carry
python3 -B "$experiment/carry_phases.py" model
python3 -B "$experiment/carry_phases.py" replay
python3 -B "$experiment/carry_phases.py" remaining
python3 -B "$experiment/carry_phases.py" replay-remaining
python3 -B "$experiment/carry_phases.py" report | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
