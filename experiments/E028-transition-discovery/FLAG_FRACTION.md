# Reach the deeper first foot contact before trying the clip again

The49-entry follow-up did not produce an actual flagpole base clip. In its
`j14440-h1-bN-c14489` case, after14487 Mario is X3410.4375/Y157, speed40,
facing1. After14488 it is X3412.9375/Y160 and grounded. The prior falling state
and source ordering imply prelanding Y161 with the right foot over the base;
`LandPlyr` aligns it toY160. This prelanding value is a source-derived inference,
not an instruction-hook measurement. The pole then attaches at14489/Y160. Earlier-jump cases first hit at14488 but
too far left; the nominal later clip inputs fail to move inside the base.

This identifies a concrete horizontal phase to change. For the14440/hold1
trajectory, X<3412 at the Y161 frame avoids the shallow foot landing. On the
next Y165 frame, moving roughly2.5 pixels can produce a deeper first foot
contact, like the baseline1-1 glitch. A short earlier Left brake changes the
horizontal phase without altering this already-started vertical trajectory.
The exact branch/order still requires emulator confirmation.

## Exact follow-up family before execution

Parent R000 and branch14437, horizon15500, same correct8-4 target as prior arms.
SHA256 `66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
41 entries: noop plus Left starts14478/14480/14482/14484 × lengths1–5 × nominal
clip contact C14489/14490. Reconstruct14438–14504 by clearing inherited A,
placing Right+A only at14440, and clearing inherited Left14486. Overlay the
selected Left interval. FromC onward use neutral except LR atC+1, Right atC+3,
and LR+A atC+4. Preserve all outside rows, original reset and controller2.

Observe the real first base contact, its X/subpixel and Y nibble, ensuing
ejection direction, actual grounding and jump acceptance, and first engine4/5.
Do not assume the nominalC equals actual collision. Continue through clock,
fireworks and correct8-4 timing. A base clip at clock243 may cost three fireworks;
if actually reached, a separate finite timing repair can test whether waiting
for242 preserves any ending advantage. No such repair is pre-authorized here.
This adds41 entries to the49 completed follow-up entries,90 of512 in total.

```sh
python3 experiments/E028-transition-discovery/generate_flag_fraction.py
python3 scripts/try_inputs.py --config experiments/E028-transition-discovery/flag-fraction.json --out local/experiments/E028/flag-fraction-001 --timeout 180
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E028/flag-fraction-001 --out local/experiments/E028/flag-fraction-observed-001 --end 15500
```

No changed trials before root review, commit and GO. The first49 follow-up
entries and their failed clip states remain part of the evidence and count.
