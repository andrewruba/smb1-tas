# E228 · Compare the exact 2014 walkathon raised-pipe route

Mars608 and HappyLee report that their 2014 warpless walkathon gains
one frame at the upper-pipe walljump in room two of 8-4 compared with
Mars608's earlier warpless movie. This experiment measures the two
original controller movies and compares the contact with the later
walkathon rebound and the running-category near miss.
[2014 author notes](https://tasvideos.org/4409S) ·
[Earlier author notes](https://tasvideos.org/3315S)

## Fixed comparison

Use the official publication archives for the
[Mars608 and HappyLee input](https://tasvideos.org/2676M) and the
[Mars608 predecessor](https://tasvideos.org/1895M). The
[source pins](sources.json) specify the archive hashes, original ZIP
member names, exact movie hashes, author attribution, 91,304 and
91,954 input-row counts, and original reset commands. Both retain
their authentic two-port input. The archives and unedited extracted
movies are stored under ignored `local/experiments/E228/source/`.

Play each unchanged movie once from power-on in pinned FCEUX 2.8.0
with NTSC and the old PPU. Use the existing E017 read-only observer.
Log just the last 5,000 rows of each movie. The 2676M window is
86,305–91,304 and the 1895M window is 86,955–91,954. The combined
ceiling is two original-start playbacks, 183,258 emulated updates
and 10,000 position observations. Each process is bounded to 145
seconds. A missing room or incomplete replay remains incomplete
evidence. This scope adds zero changed controller histories.

In each saved trace, identify playable room two at X1848 and the
next playable fish-room entrance at X3128. Record the preceding
raised-pipe latch by the engine change, both feet in the mouth range,
effective Down, and loaded destination across entry. Score elapsed
frames from room-two control to the latch and to the next playable
room. Record each movement and side-timer sample from the first
grounded foothold at Y112, Y96, or Y64 near the pipe through the
first Y64 support. This distinguishes the contact, rebound, and
approach to Down from the later pipe animation.

Use the saved [E085](../E085-eight-four-walkathon-pipes/README.md)
replays as the later walkathon comparison. They measured a Y112
rebound with two airborne Left updates and a one-frame improvement
between 421 and 420 room-two updates. [E165](../E165-eight-four-raised-pipe-approach/README.md)
already tested that steering from two running-category Y112 footholds.
Compare with [E129](../E129-eight-four-raised-side-clearance/README.md)
at the earlier Y96 support and the pinned X2435.9375 Down attempt
on 16183. A different contact in the public donors merits describing
its exact prerequisites, including room-relative timing and speed.
A transferable running gain would need separate controller evidence.

Preflight checks both ZIPs and exact members, original controller
rows and ROM checksum, pinned emulator, read-only worker, and the
existing compact comparisons. It performs no emulator playback.

```sh
python3 experiments/E228-eight-four-walkathon-donor/donor.py extract
python3 experiments/E228-eight-four-walkathon-donor/donor.py check
```

Run the two pinned playbacks serially after review of the fixed scope.

```sh
for donor in 2676M 1895M; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E228-eight-four-walkathon-donor/donor.py play "$donor"
done
python3 experiments/E228-eight-four-walkathon-donor/donor.py inspect
```
