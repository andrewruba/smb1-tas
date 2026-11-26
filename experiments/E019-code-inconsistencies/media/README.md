# E019 — Short vine-glitch video

Requested follow-up media, captured from the already verified
`vine/candidates/facing0-high.fm2`. No new input variants or gameplay claims.

The local-only clip is
`local/experiments/E019/video-vine-zero-001/vine-air-climb.mp4`.
It shows input frames7499–7593, played at12 source frames/second (about one-fifth
normal speed), with half-second holds at either end. The unaltered game image
is enlarged3× with nearest-neighbor scaling; the MP4 has no audio. Mario climbs
the vine, snaps to the left screen edge, then continues climbing through air.
This clip ends before the already verified warp-area arrival.

[Video provenance](video.json) retains the original-start capture manifest,
movie/ROM/emulator/worker hashes, every source PNG hash, video checksum and
encoding metadata. Captured RAM fields match the earlier independent FCEUX
trace throughout their overlap7521–7593. Representative images were inspected
to confirm that the visible snap and air climb appear in the clip. Raw after-input
state and the displayed picture are separate; the video adds no coordinate labels.

Reproduce using a fresh output directory from the repository root:

```sh
python3 experiments/E019-code-inconsistencies/media/capture.py --variant facing0-high --start 7499 --end 7593 --out local/experiments/E019/video-vine-zero-NEW
ffmpeg -hide_banner -loglevel error -n -framerate 12 -start_number 7499 -i local/experiments/E019/video-vine-zero-NEW/frames/%05d.png -vf 'scale=768:720:flags=neighbor,tpad=start_duration=0.5:stop_duration=0.5:start_mode=clone:stop_mode=clone' -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 60 -movflags +faststart local/experiments/E019/video-vine-zero-NEW/vine-air-climb.mp4
```

An initial capture of facing3-high remains local at `video-vine-001`; the
facing0 version was selected because Mario is lower on screen and the detached
climb is visible for longer. Videos and screenshot sequences remain ignored.
