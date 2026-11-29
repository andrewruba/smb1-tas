# E299 · Check for a recoverable lag frame in the warps route

R000 and the E122 and E289 fast 4-2 routes finish at 17,868
displayed frames. E122 and E289 enter the World 8 pipe on 7711.
The lives-screen timer writes on 7767 after the interval counter
reloads. One earlier movie update would matter if it brought the
timer write ahead of that reload or removed real elapsed time.

E006's lag audit used retained timer observations and source cycle
counts for 8-4. Extend the measurement to the full playable warps
route and the two fastest complete 4-2 routes. The hypothesis is that
an overloaded gameplay or rendering update might skip a controller
poll before the pipe or elsewhere, independently of Mario's movement.

## Fixed playback and scoring

Replay the unchanged R000, E122 `world-eight-7711.fm2` and E289
`wide-camera-entry.fm2` movies from power-on in pinned FCEUX 2.8.0,
NTSC with the original PPU. Each replay ends on 17868. Limit the
experiment to three fixed original-start movies, at most 53,604
movie advances, with both controller ports and commands preserved.
The observer reports after-frame RAM, FCEUX's input-poll lag flag
and read-only execution counts for NMI (`$8082`), interval decrement
(`$8102`), `ReadJoypads` (`$8e5c`), `InitializeArea` (`$8fe4`),
and `ResetScreenTimer` (`$88a5`). These addresses come from the
verified original ROM listing.

Compare world, level, mode, task, engine and interval with the
existing original-start traces on every movie frame from 196 through
17868. Count input-poll lag and interval holds in the measured
active gameplay and between each latch and the lives-screen timer.
Check whether each hold follows the fixed `InitializeArea` memory
clear, takes place with pause or master timer active, or leaves an
unexplained missed update. E006 calculates 33,660 CPU cycles for
the unconditional area memory clear, above the 29,781-cycle ceiling
of a full NTSC frame. An active game update without a poll or a
shorter path to the lives-screen wait would earn a separate trial
with the associated objects, camera or controller history changed.

The three existing calibrated timing measurements determine the
finish comparison. This experiment adds cadence evidence. It may
locate an opportunity but only a changed verified run can save time.
Keep raw traces under ignored `local/experiments/E299/`.
