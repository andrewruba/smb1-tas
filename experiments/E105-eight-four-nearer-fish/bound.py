#!/usr/bin/env python3
"""Relax horizontal motion and camera from the measured 8-4 bounce."""
import csv
import json

from fish import OUT


CONTACT, DEADLINE = 16494, 16548
DESTINATION_CAMERA = 3345
MOUTH_RIGHT = 3404 * 16 + 15


def speed_options(speed, grounded):
    variants = set(range(max(-40, speed - 2), min(40, speed + 2) + 1))
    if grounded and abs(speed) >= 24:
        variants.add(24 if speed > 0 else -24)
    if grounded and abs(speed) <= 10:
        variants.update(range(-2, 3))
    return variants


def x_units(row):
    return 16 * (int(row["x_page"]) * 256 + int(row["x"])) + int(row["x_sub"]) // 16


def fall_bands(row):
    assert int(row["vertical_force"]) == int(row["fall_force"]) == 144
    y, force, dummy = (int(row[field]) for field in ("y", "y_fraction", "y_dummy"))
    speed = -3
    contacts = {}
    for frame in range(CONTACT + 1, DEADLINE + 1):
        carry, dummy = divmod(dummy + force, 256)
        y += speed + carry
        assert y > 32
        carry, force = divmod(force + 144, 256)
        speed += carry
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        for height in (80, 128):
            if height <= y < height + 5 and speed >= 0:
                contacts.setdefault(height, frame)
        if 128 in contacts:
            return contacts
    raise ValueError("The free fall did not reach its lower floor band")


def measured_start():
    with (OUT / "approach-001/milestones.csv").open(newline="") as stream:
        contacts = [row for row in csv.DictReader(stream) if row["milestone_id"] == "stomp"]
    assert len(contacts) == 37
    assert {(int(row["frame"]), int(row["speed"])) for row in contacts} == {(CONTACT, 40)}
    greatest_x = max(map(x_units, contacts))
    least_x = min(map(x_units, contacts))
    largest_camera = max(int(row["camera_page"]) * 256 + int(row["camera_x"]) for row in contacts)
    bands = [fall_bands(row) for row in contacts]
    earliest_pipe = min(row[80] for row in bands)
    earliest_floor = min(row[128] for row in bands)
    minimum_x_near_pipe = min(least_x + 40 * elapsed - elapsed * (elapsed + 1)
                             for elapsed in range(earliest_pipe - CONTACT, earliest_floor - CONTACT))
    assert minimum_x_near_pipe > 3420 * 16 + 15
    return greatest_x, largest_camera, earliest_pipe, earliest_floor, minimum_x_near_pipe


def evaluate(respect_fall):
    start_x, camera, earliest_pipe, earliest_floor, minimum_x_near_pipe = measured_start()
    frontier = {(start_x, 40): camera}
    options = {grounded: {speed: speed_options(speed, grounded) for speed in range(-40, 41)}
               for grounded in (False, True)}
    updates, largest = 0, 1
    first_reached, minimum = None, None
    for frame in range(CONTACT + 1, DEADLINE + 1):
        following = {}
        allowed = options[not respect_fall or frame > earliest_floor]
        for (x, speed), previous_camera in frontier.items():
            for next_speed in allowed[speed]:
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
                respect_fall=respect_fall, earliest_pipe_height_frame=earliest_pipe,
                earliest_lower_floor_frame=earliest_floor, minimum_x_before_floor=minimum_x_near_pipe / 16,
                first_load_possible=first_reached, deadline=DEADLINE, transitions=updates,
                largest_frontier=largest, mouth_right=MOUTH_RIGHT / 16,
                minimum_loaded_x=minimum / 16 if minimum is not None else None,
                mouth_possible=minimum is not None and minimum <= MOUTH_RIGHT)


if __name__ == "__main__":
    print(json.dumps({"free_grounding": evaluate(False), "measured_fall": evaluate(True)}, indent=2))
