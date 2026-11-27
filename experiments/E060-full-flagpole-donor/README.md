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

Both unchanged observations completed 6000 frames with 6000 independently
attributed RAM snapshots. R000 reproduces 1-1 control196, 1-2 control2486 and
4-1 control3981. The donor stays in mode0 for all6000 frames: its Start33
does not start gameplay in this FCEUX power-on sequence. Demo-mode enemy
contacts are not donor gameplay. The first sandboxed process exited before
emulation because SDL had no display; `donor-001/run.json` preserves that failure.
The completed replay is `donor-002`; the baseline is `r000-001`.

`evidence.json` retains reproducible compact original observations. Run
`python3 experiments/E060-full-flagpole-donor/summarize.py` to check them against
their frozen local archives. This is a cross-emulator startup mismatch, not a
tested failure of the published trick. No timing gain or promoted record.

### Two fixed startup adaptations

Existing E043 FCEUX evidence and the new R000 observation both reach first
normal control after196, with the next input197 entering normal player physics.
E043's unchanged power-on donor starts with Start42; the new raw donor has
Start33 and its first gameplay mask (Left+Right+B) on196. These observations
justify two explicit compatibility tests; neither is called an unchanged
replay of the published donor.

1. `title42`: clear the Start press at33 and press Start at42; preserve every
   gameplay row, both ports and all other commands exactly.
2. `control197`: the same title edits, then insert one neutral row at196 and
   move the original196-to-end suffix one row later. This places the first
   normal movement mask on197. The input movie has29194 rows; the original
   donor and the title-only version remain29193 rows.

`adapt_start.py` reconstructs the two attributed derived FM2s and its `--check`
mode verifies them byte for byte. `definition-adapted.json` freezes this family
and the separate `observe_adapted.py` driver. Each test has the same6000-frame,
120-second bound and unchanged read-only Lua observer. This is exactly two new
controller histories, not an adaptive startup-offset search. No further
retiming or route repair is authorized by this definition.

```sh
python3 experiments/E060-full-flagpole-donor/adapt_start.py --check
python3 experiments/E060-full-flagpole-donor/observe_adapted.py --check
python3 experiments/E060-full-flagpole-donor/observe_adapted.py --parent title42 --out local/experiments/E060/title42-001
python3 experiments/E060-full-flagpole-donor/observe_adapted.py --parent control197 --out local/experiments/E060/control197-001
```

The native V3 harness is deferred until startup and concrete contacts are
established. Source/trace interpretation does not establish BizHawk/FCEUX
full-state equivalence. A successful adapted prefix would only demonstrate its
own reachable game interaction and measured setup cost.

### Completed adapted observations

Both fixed adaptations completed6000 observed frames. `title42` first dies on964
and never reaches1-2. `control197` reaches the full flagpole shortcut on4401 and
correct underground1-2 control on5319, **2833 frames later than R0002486**.
This reproduces the attributed interaction in an adapted original-start FCEUX
movie; the unmodified BizHawk movie is still not cross-core verified.

The instruction hook at4401 sees playerX3159.3125/Y166 rising at raw vertical
speed-1. The completed frame has engine5 and saved flag collisionY166 while
the flag remains high atY48. On4402, rightward collision starts star task2.
Tasks3/4/5 occur4628/4660/4776. The captured4401 image confirms the pole-base
contact. This is an actual slide-and-castle-walk bypass, not merely a low grab.

The useful route mechanism precedes that contact:

- Koopa0 falls into a pit, reachesY206 on1593, and is stopped on1594. At1920
  its revival timer expires; it becomes a walking Koopa while retainingY206.
  The wrapped enemy background check prevents a new falling-state assignment,
  so it walks through terrain at0.5pixels/update.
- Mario contacts it at4060 with playerY207. The resulting bounce lets Mario
  enter the lower floor, reaching groundedY192 on4075. Side-contact corrections
  and three small jumps complete the entry. From the resulting lower support,
  Mario accelerates to2.5pixels/update through the floor without that enemy.
- A fresh jump at4391 rises fromY192 to the166 flag contact. Thus the enemy is
  used to enter the floor upstream; it need not travel to the flagpole.

Relevant source is `MoveNormalEnemy`/`ReviveStunned` (prg.asm8335–8410),
`HandleStompedShellE` (10681–10700), the enemy Y exclusion (11912–11925), and
`DoFootCheck`/`LandPlyr` (11180–11237). Full RAM and executed stomp/flag hooks
support the observations; exact unsampled instruction paths remain source
interpretation. Four completed FCEUX observations total24,000 frames, including
two new adapted histories. All output hashes and callback ownership checks pass.

The long1-1 setup is not a candidate improvement. A concrete new transfer lead
is using the already retained E059 deepY206 shell to enter8-2's lower floor,
then bypass the cannon/Bill route. Its current first bounce starts atY184,
not the donor's207, and there is a48-pixel pit beyond the first cannon. Both
entry geometry and later pit crossings require new bounded evidence. This
changes the question from transporting an enemy to the flag to routing Mario
under the floor. No such transfer or faster run has yet been demonstrated.
