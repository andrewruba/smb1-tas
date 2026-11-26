# Repair the demonstrated deep-contact clip using retained force

The 41-entry fractional phase family reached a new state in
`brake-14480-n3-c14489`: first base collision at 14489/Y165, right ejection
on 14490 and 14491, then actual grounding inside the base at 14492/Y176.
The next LR+A jump fails to reach the flag because another side collision
moves Mario left. Observed before that jump, the horizontal force is 224;
after it, raw horizontal speed is zero and force 16. R000's successful
1-1 base clip instead starts its analogous jump with force 12 and reaches
raw speed 255 (-1), suppressing the extra left ejection.

Source facts: `ImposeFriction` subtracts the friction low byte and borrow
from raw horizontal speed. `ImpedePlayerMove` tests the raw speed sign;
for a left-side collision it bypasses ejection when raw speed is negative.
Holding Right at the existing positive speed cap updates force even when
raw speed stays capped at 40. This changes the later residue without an
immediate horizontal displacement change. The later braking may differ
by one speed unit, so the actual deep-contact state must be rechecked.

## Exact finite family before execution

R000 SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`,
branch 14437, end 15500; same correct 8-4 target as prior arms.
17 entries: inherited noop plus Right duration 0 through 15 beginning at
14441 on the demonstrated deep-contact setup. Duration zero repeats the
prior changed candidate as a mechanism control. Reconstruct 14438–14504
by clearing inherited A, put Right+A only at 14440, Left at 14480–14482,
neutral at 14486, and neutral from 14489 onward except LR at 14490,
Right at 14492, and LR+A at 14493. Overlay the selected Right interval
14441 through 14440+duration. Preserve all outside rows, original reset,
and controller 2. All 17 movies are distinct within this family.

Observe force and raw speed through the deep collision, grounding,
takeoff, flagpole contact, engine 4/5 ordering, and absolute full ending.
Score correct 8-4 control, including timer conversion and actual fireworks;
255 is the no-fireworks sentinel. Any later clock repair remains a separate
plan after an actual base clip. These 17 entries bring conditional entries
to 107 of 512, plus 105 initial entries. No changed trials until root commit
and GO.

```sh
python3 experiments/E028-transition-discovery/generate_flag_force.py
python3 scripts/try_inputs.py --config experiments/E028-transition-discovery/flag-force.json --out local/experiments/E028/flag-force-001 --timeout 180
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E028/flag-force-001 --out local/experiments/E028/flag-force-observed-001 --end 15500
```
