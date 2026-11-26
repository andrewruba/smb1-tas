# A distinct spot: falling entrance to the 1-1 coin room

This arm changes the long falling startup and first ledge jump in the1-1 bonus
room. E012 already tested late side-pipe inputs752–764 exhaustively; this family
instead edits656–706, well before those contacts. It does not repeat that grid.

The verified baseline reaches player control after655 at X24/Y48, falling,
facing right, raw speed0, camera0. It taps Left656–658, then accelerates right
while falling. It first lands689 at X37.375/Y176 with raw speed16, jumps690
under the walking-speed cap, and lands on the next ledge707 atY128/speed24.
Grounded Right708 and facing preparation709 precede the710 running jump.
The side-pipe entry is766; surface control1048; correct1-2 control2486.

**Hypothesis:** changing the long entrance fall can produce distinct facing,
fractional force, left-screen clamp, first-landing and coin/corner states before
the short ledge jump. Some may preserve more speed or produce another contact
behavior. The longest Left holds deliberately explore the screen edge and
slower states rather than merely shift the baseline turn one frame.
Whether an unusual state is useful is an emulator question; it must reach the
side pipe and preserve a faster next-level start or useful continuation.

Source anchors: `PlayerEntrance` forces neutral input only before control is
released (`prg.asm:4286–4352`); ordinary airborne facing differs from grounded
facing (`4735–4802`); jump/ground selection and cached-speed caps are in
`4886–5052`; the left-screen clamp is in `4217–4244`; foot landing and side-pipe
state/facing predicates are in `11180–11328`. No memory or registers are written.

## Exact family before execution

Parent R000 SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch655; horizon2600. The parent and branch reproduce the full starting state;
the shared harness restores complete savestates and checks repeat controls.

73 explicit initial entries: inherited noop plus initial Left hold0/3/8/16/24/32
starting656, crossed with jump starts689/690/691/692 and A holds6/10/14.
Replace656–706 with Left-only for the chosen initial duration, then Right+B.
Overlay A only for the selected jump interval. Resume the complete inherited
input at707, including its later ledge/recovery jumps. Preserve earlier rows,
reset and controller2; all73 movies are distinct. This brings E028's declared
initial families to105 entries, within192. The separate flag-clip follow-up is
accounted against the512 follow-up allowance, not this initial count.

Observe screen-edge clamp, first grounded state, accepted fresh jump, position,
speed/force/facing, coin/corner collisions, first engine2 side-pipe contact and
correct surface readiness. Score correct playable1-2 before2486 with world0,
level1, mode1, task3, engine8, underground type2 and page0. An earlier surface
start is a local checkpoint until the full ending preserves it; inherited
later-input failure does not automatically reject a useful entry state.

```sh
python3 experiments/E028-transition-discovery/generate_bonus.py
python3 scripts/try_inputs.py --config experiments/E028-transition-discovery/bonus-pilot.json --out local/experiments/E028/bonus-001 --timeout 180
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E028/bonus-001 --out local/experiments/E028/bonus-observed-001 --end 2600
```

Run only after this exact definition is reviewed, committed and released by root.
If there is a concrete new effect, define its finite follow-up before pushing it.
