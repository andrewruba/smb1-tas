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
