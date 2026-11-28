# E140 · Recover running speed from a four-update 8-4 turn hop

R000 latches the water pipe on 16549, starts playable water on
16719, and reaches the displayed axe on 17868. An actual latch
by 16548 with the correct destination is the local timing gate.

E139's two-update turn hop lands on 16527 but is still at raw
−23 on 16532. E120's four-update hold lands on 16530 and reaches
raw −25 on 16531. On the next update, Right prepares the fast
leftward jump but loses one raw speed unit, returning to the
low-speed jump class. Use arbitrary in-air direction changes
with the longer hold to look for a landing that preserves more
left speed after the necessary change in facing. The game uses
the cached speed class when accepting a fresh jump, so raw speed,
force and facing are measured together.

Use the completed E139 observations of 128 initial force and
brake phases on 16501. Test the same six ground preparations
before a fresh A, holding A for four updates. The first
descending floor overlap is age 24 for cache below 16, age 27
for 16–24 and age 25 for at least 25. The age is measured from
the launch at age zero. Independently try all four horizontal
masks during the jump and all eight Left, Right and B masks
after it through 16532. Reuse the validated E139 horizontal and
camera calculations and the same 30-million-transition and
one-million-state limits per group. The relaxed gate at 16548
uses X3404.9375 and requires camera 3345 by 16532.

Replay the best eight distinct projected poses per landing
group. Check true destination 2/0, actual floor, raw speed, and
force in the game. A real pose within the relaxed gate earns a
separate return-jump search, including Right before a running
jump and an immediate jump with the retained facing. Verify
actual water readiness and the complete displayed finish from
power-on in pinned FCEUX before reporting a time saving.

```sh
python3 experiments/E140-eight-four-four-update-turn/turn.py screen
python3 experiments/E140-eight-four-four-update-turn/turn.py replay
```

Native histories, model output, and read-only replay traces
stay under ignored `local/experiments/E140/`.

## Observations and replay

The four landing groups evaluate 18,649,472 transitions.
Two groups reach the water destination, with 46,161 modeled
terminal movement states. Of those, 196 retain raw leftward
speed 25 or faster on 16532. None reaches the earlier mouth
gate even with the relaxed return. Native playback matches
all 16 selected landings, terminal poses, and destination
loads.

The [closest history](candidates/closest-four-update.fm2)
loads 2/0 on 16515, lands on 16530 at X3446.375 with raw −23,
and reaches X3444.8125 at raw −25 on 16531, matching E120's
early running checkpoint. Left on 16532 retains raw −25
at X3443.25 and leaves force 20. At the same X, R000 already
has raw −26. Even granting a two-unit leftward acceleration
on each following update, the best modeled progression
reaches only X3406.3125 on the gate, **1.375 pixels short**.
No setup passed the gate for a separate return trial.

The pinned original-start FCEUX replay matches all 32 full
RAM observations in the selected prefix. The [compact
evidence](evidence.json) records the model, runs, and saved
movie hashes. No earlier water or displayed endpoint was
measured.

```sh
cp experiments/E140-eight-four-four-update-turn/candidates/closest-four-update.fm2 local/experiments/E140/near.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E140/near.fm2 \
  --out local/experiments/E140/fceux-near-repeat --start 16501 --end 16532
```
