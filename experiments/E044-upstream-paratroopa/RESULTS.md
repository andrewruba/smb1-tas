# E044 pilot results

**The earlier stomp exists, and hold5 provides a useful full-speed landing. No
earlier correct-room arrival was obtained with the inherited inputs.** This
file records results; the pinned README remains the original trial definition.

The exact four-entry pilot ran from committed definition `4095620` on a clean
tree. The detailed observer replayed the same histories without adding inputs.
All 1,920 full-RAM snapshots passed the defined controls, including full state
restore/frame count, unchanged/noop equality, complete baseline repeat, five
terminal and target comparisons, and 55,440 fields from existing independent
FCEUX traces. These pilot results are native observations; the subsequent
selected original-start FCEUX check is recorded below.

| History | New slot0 stomp | Slot1 stomp | First later ground | Correct room by 16420 |
| --- | --- | --- | --- | --- |
| Unchanged | None | 16083, Y144 | 16133, Y176 | 16354 |
| Hold5 | 16069, Y168 | None | 16086, Y176, raw40 | No |
| Hold6 | 16069, Y162 | 16083, Y158 | 16100, Y176, raw0 | No |
| Hold7 | 16069, Y156 | 16083, Y151 | 16102, Y176, raw0 | No |

Every listed stomp has live enemy ID14→0, collision bit0→1 and Mario vertical
speed `$fc` (−4). Slot0's new demotion occurs before the former 16070 search
branch. The baseline already stomps slot1; that event alone is not new.

The changed stomps retain gravity144 and the existing jump origin/fractional
state. The baseline's slot1 stomp retains the weaker fresh-jump gravity40.
Consequently, the two changed double-stomp trajectories remain low: hold6 and
hold7 hit the X2272 pipe on16099 at Y173 and Y167, resetting horizontal speed
and setting side timer16. Neither reaches the intended Y128 pipe-top ground
in the competitive window. Both enter the death routine on16115 under the
inherited suffix. Their first ground still has cache40, which disappears on
the next grounded update; this is retained evidence, not a tested repair.

The useful state is **hold5 at16086**:

| Field | Observed value |
| --- | --- |
| Position | X2228.5625 / Y176 |
| State and speed | Grounded; raw40 / cache40 / force88 |
| Facing / moving | 2 / 1 |
| Collision / side timer | 255 / 0 |
| Camera | 2116 |
| Y fraction / dummy | 0 / 16 |
| Gravity / fall gravity | 144 / 144 |
| Previous A/B | 128: A still held |

X and camera equal baseline through this landing. The first X difference is
16087, when the inherited neutral horizontal input reduces speed to38 on the
ground. Hold5 stays alive through16420 but its inherited suffix does not enter
the correct next room. A fresh jump continuation must first release A; merely
keeping the original hold cannot jump from this new landing.

[The complete hold5 movie](candidates/hold-5.fm2) preserves the original start,
commands, P2 and all later inputs; its only change is A16041. SHA256:
`a926a2d945e45865c9a21b77a3f1bbae2264c98d866dc644a48e902cd40421c8`.
It is retained for the observed setup, not as an improvement or a repaired run.

`catalog.py` checks the frozen definition, local output hashes, exact candidate
hashes and event predicates, then reproduces [the compact result](evidence/pilot.json),
[selected states and RAM hashes](evidence/selected-states.csv), and results.csv.
Full logs remain under `local/experiments/E044/pilot-001/` and `observed-001/`.
Only the four original histories have been tested. Any continuation requires
its own finite definition and execution authorization; no timing gain is claimed.

## Independent selected replay

Original-start pinned FCEUX now verifies hold5 from16036 through16120. All85
complete RAM snapshots match the native observation:174,080 bytes compared.
The five executed hooks on16069 show slot0 entering the stomp handler asID14,
the demotion store changing only its ID byte to0, and the bounce store changing
only Mario's Y-speed byte to252. Gravity, fractions and jump origin are preserved.
The full-speed ground state at16086 matches exactly.

The [independent verification](evidence/fceux-verification.json), selected
[states](evidence/fceux-selected-states.csv) and
[executed hooks](evidence/fceux-selected-hooks.csv) are checked by
`python3 experiments/E044-upstream-paratroopa/verification.py`. The replay used
source commitf3e2340 on a clean tree. This validates the setup and its first
failure, not a faster room or completed run.
