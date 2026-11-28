# E261 — Compare crouched and standing contacts in 1-2 and 4-2

The aim is to identify a collision technique that retains horizontal
movement and can inform more than one underground passage. R000's
benchmarks are playable 4-1 on 3981, playable 8-1 on 7933, and the
displayed axe on 17,868. Score actual game state and time across each
passage. The source movies have separate category objectives.

## Source and fixed observations

- [Wade07's 6899S no-left submission](https://tasvideos.org/6899S)
  describes crouching to reach a foothold inside the 1-2 exit obstruction,
  then standing and running within the wall. The route collects an early
  mushroom and takes the middle pipe to World 5. Use the archived author
  input to locate the stance change and measure actual escape speed.
- [OmerAras55 and Brandon's 6785M minimum-presses publication](https://tasvideos.org/6785M)
  uses a crouched jump with Down held in the 4-2 warp room. The authors
  attribute one fewer jump to avoiding the ceiling with the crouched
  collision probes. Measure the approaching pace, landing, pipe latch
  and playable 8-1 in the exact final published movie.

Both archive headers name the pinned PRG0 game data. The verified game
source selects a different block-probe set for standing Big Mario than
for crouched or Small Mario. A crouch set on ground persists into the
jump. The input filter can clear the horizontal direction and Down when
they are combined on ground. Compare the retained movement and relevant
contact branch in the emulator, including those effective input bits.

Pin the exact downloaded FM2 bytes and commands. Observe from power-on
in pinned FCEUX, using full internal RAM on frames 2400–5600 for 6899S
and 8800–9900 for 6785M. Enable a neutral second input port only if the
observer requires it. No changed author gameplay occurs in the fixed
observations. Record actual crouch/size, immediate ground and wall
contacts, horizontal speed and camera separation, first control after
the pipes and relevant geometry. Before any changed-input replay, define
the exact stance toggle and matched input control using those measured
frames. Keep the author movies and exhaustive traces under
`local/experiments/E261/` with attribution.
