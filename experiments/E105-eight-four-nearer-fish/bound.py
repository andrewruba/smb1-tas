#!/usr/bin/env python3
"""Relax horizontal motion and camera from the measured 8-4 bounce."""
import csv
import json

from fish import OUT


CONTACT, DEADLINE = 16494, 16548
DESTINATION_CAMERA = 3345
MOUTH_RIGHT = 3404 * 16 + 15


def speed_options(speed):
    variants = set(range(max(-40, speed - 2), min(40, speed + 2) + 1))
    if abs(speed) >= 24:
        variants.add(24 if speed > 0 else -24)
    if abs(speed) <= 10:
        variants.update(range(-2, 3))
    return variants


def measured_start():
    with (OUT / "approach-001/milestones.csv").open(newline="") as stream:
        contacts = [row for row in csv.DictReader(stream) if row["milestone_id"] == "stomp"]
    assert len(contacts) == 37
    assert {(int(row["frame"]), int(row["speed"])) for row in contacts} == {(CONTACT, 40)}
    greatest_x = max(16 * (int(row["x_page"]) * 256 + int(row["x"])) + int(row["x_sub"]) // 16
                     for row in contacts)
    largest_camera = max(int(row["camera_page"]) * 256 + int(row["camera_x"]) for row in contacts)
    return greatest_x, largest_camera


def evaluate():
    start_x, camera = measured_start()
    frontier = {(start_x, 40): camera}
    options = {speed: speed_options(speed) for speed in range(-40, 41)}
    updates, largest = 0, 1
    first_reached, minimum = None, None
    for frame in range(CONTACT + 1, DEADLINE + 1):
        following = {}
        for (x, speed), previous_camera in frontier.items():
            for next_speed in options[speed]:
                next_x = x + next_speed
                advance = max(0, next_x // 16 - x // 16)
                next_camera = min(DESTINATION_CAMERA, previous_camera + advance)
                key = next_x, next_speed
                following[key] = max(next_camera, following.get(key, 0))
                updates += 1
        frontier = following
        largest = max(largest, len(frontier))
        assert len(frontier) <= 250000 and updates <= 25000000
        loaded = [x for (x, _), value in frontier.items() if value == DESTINATION_CAMERA]
        if loaded and first_reached is None:
            first_reached = frame
        if frame == DEADLINE and loaded:
            minimum = min(loaded)
    return dict(start_frame=CONTACT, start_x=start_x / 16, start_camera=camera,
                first_load_possible=first_reached, deadline=DEADLINE, transitions=updates,
                largest_frontier=largest, mouth_right=MOUTH_RIGHT / 16,
                minimum_loaded_x=minimum / 16 if minimum is not None else None,
                mouth_possible=minimum is not None and minimum <= MOUTH_RIGHT)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
