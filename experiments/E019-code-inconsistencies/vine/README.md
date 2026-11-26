# E019 vine arm

Source facts: 4-2's `$03,$85` object is at page4 column0, world X1024 Y80.
Its collision-buffer base is `$0500`; therefore PutPlayerOnVine's low-byte-zero
page rewrite is geometrically applicable. Underground 1-2 has no vine object.
The baseline passes X1024 at FCEUX after-frame7039; this alone does not prove
vine activation. Source contact requires player X nibble6..9, a side `$26`
metatile, and no left-edge facing override. Ground LR can install facing3;
airborne land movement retains it. A climbing LR side-switch can install0.

First read-only family `observe`: original movie, branch6980, end7140, one explicit
no-op, automatic direct baseline and restored baseline. The custom experiment
worker adds per-frame vine/buffer/facing state absent from the shared harness;
shared tools remain unchanged. Only controller input and RAM reads are used.
All later families must be defined and committed before execution. Arm cap2048
explicit entries, including no-ops; automatic control runs recorded separately.

Run generator to a fresh local path, then `run.py --config PATH --out FRESH`.
Movie, ROM, runner, worker, driver and config hashes plus git provenance are saved.
Outputs and full trial traces stay under ignored local/experiments/E019/vine*.
No emulator-confirmed new effect or time gain has yet been established.

## Approach family, defined before execution

Observation: native baseline/noop activate the vine at7039 with count2; height26
at7090, then despawn before7100 while scrolling away. No climb tile/attachment.
`approach` keeps the original spawn prefix through7039, then replaces7040..7190.
Hold Left from7040 for20,28,36,44,52 frames, neutral afterward. Override a single
jump starting7072..7144 step4, duration8 or24, with Left+A or Right+A. This is
380 combinations plus explicit no-op; direct/restored baseline are automatic.
Objective is a controllable high foothold/attachment setup while preserving vine,
not a time gain. All masks and horizons are explicit; no adaptive emulator policy.
A later family may extend a selected grounded foothold into a second jump.
