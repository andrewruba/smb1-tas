# Retain the actual base-clip state through the next timer digit

The force family produces a real 8-3 base clip with `cap-right-01` and
`cap-right-10`: Y176 grounding on 14492, raw speed 255 on the 14493 jump,
and direct engine5 at 14495/Y164 while the flag stays Y48. This skips the
normal slide but reaches correct 8-4 at 15265, 42 frames later than R000.
Clock244 becomes243 on 14490, before flag contact; the observed full ending
includes three fireworks. No run-time gain has been established.

The timer next becomes eligible to decrement on 14514 if gameplay remains
active. A later base jump may reach clock242 without fireworks. This requires
holding Mario inside the base, where zero raw speed can trigger ejections;
it is not safe to assume a stationary wait. The four input policies below
explicitly test that retention and resulting force. They are controller
sequences, not RAM interventions or an adaptive policy.

## Exact finite family before execution

R000 SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`;
branch14437, end15500, same correct 8-4 target. Use the exact already-run
`cap-right-01` input setup through14492. Its full movie SHA256 is recorded in
`selected.json` as `base-clip-243`; generation derives the identical parent
edits from the committed force generator.

38 explicit entries: inherited R000 noop, known base-clip243 control, and
delay18–26 crossed with four wait policies: neutral, Right, LR, or alternating
LR/Right starting LR. Hold the chosen policy on14493 through14492+delay,
then LR+A on14493+delay. Neutral after the takeoff through14540. All masks
before14493 and outside the defined range remain the known setup; other rows,
original reset and controller2 stay inherited. In particular no other A
occurs while waiting. There are38 distinct movies within this family.

Measure whether ground/base geometry is retained, displacement, raw speed,
force, timer at real contact, engine4/5, actual fireworks and correct8-4.
All waiting and ending cost is included in absolute next-section time.
This raises conditional entries from107 to145 of512; initial105 unchanged.
No changed trials before root review, commit and GO.

```sh
python3 experiments/E028-transition-discovery/generate_flag_clock.py
python3 scripts/try_inputs.py --config experiments/E028-transition-discovery/flag-clock.json --out local/experiments/E028/flag-clock-001 --timeout 180
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E028/flag-clock-001 --out local/experiments/E028/flag-clock-observed-001 --end 15500
```
