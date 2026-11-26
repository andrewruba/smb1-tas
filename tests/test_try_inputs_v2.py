"""Pure v2 contract checks with synthetic movies; never launch an emulator."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("try_inputs_v2", PROJECT / "scripts/try_inputs_v2.py")
harness = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(harness)
V1_SPEC = importlib.util.spec_from_file_location("try_inputs_fixture", PROJECT / "scripts/try_inputs.py")
movie_io = importlib.util.module_from_spec(V1_SPEC)
V1_SPEC.loader.exec_module(movie_io)


class TryInputsV2Tests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.movie = Path(temporary.name) / "synthetic.fm2"
        self.headers = (
            b"version 3\r\nemuVersion 9828\r\npalFlag 0\r\n"
            b"fourscore 0\r\nport0 1\r\nport1 1\r\nport2 0\r\n"
            b"comment byte-preserved synthetic v2 fixture\r\n"
        )
        self.rows = [b"|1|........|..DU....||\r\n"] + [
            (b"|0|R......A|RL......||\r\n" if frame % 2 else
             b"|0|......B.|..DU....||\r\n") for frame in range(2, 21)
        ]
        self.raw = self.headers + b"".join(self.rows)
        self.movie.write_bytes(self.raw)
        _, self.lines, self.indices, self.inputs = movie_io.read_movie(self.movie)

    def config(self):
        return {
            "schema_version": 2,
            "branch_frame": 3,
            "end_frame": 10,
            "trials": [{"id": "route", "edits": [
                {"frame": 4, "length": 5, "buttons": "RLDU..B."}
            ]}],
            "milestones": [{
                "id": "contact", "kind": "section", "start_frame": 5,
                "end_frame": 6, "when": {"0x000e": 8},
                "previous": {"0x001d": {"min": 1, "max": 2}},
            }],
            "references": {"contact": {
                "label": "R000", "frame": 7, "kind": "section",
                "movie_sha256": "a" * 64,
                "evidence_path": "experiments/synthetic/reference.json",
                "evidence_sha256": "b" * 64,
            }},
            "continuations": [{
                "id": "after-contact", "from_trial": "route",
                "at_milestone": "contact", "end_frame": 14,
                "trials": [{"id": "child", "edits": [
                    {"frame": 7, "length": 4, "buttons": "RLDU...A"}
                ]}],
            }],
            "limits": {"max_episodes": 3, "max_emulated_frames": 44},
        }

    def validate(self, config, inputs=None):
        return harness.validate_config(config, self.inputs if inputs is None else inputs)

    def rejected(self, cases):
        for label, config in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    self.validate(config)

    def test_exact_budget_counts_independent_child_replay_and_earliest_checkpoint(self):
        config = self.config()
        before = copy.deepcopy(config)
        job = self.validate(config)
        # Prefix3 + two roots*7 + baseline-repeat7 + child9 + child-replay11.
        self.assertEqual(job["bounds"], {
            "max_episodes": 3, "max_emulated_frames": 44, "max_control_replays": 2,
        })
        self.assertEqual(config, before, "Validation must not rewrite the author's config")
        for field, value in (("max_episodes", 2), ("max_emulated_frames", 43)):
            invalid = self.config()
            invalid["limits"][field] = value
            with self.subTest(under_budget=field), self.assertRaises(ValueError):
                self.validate(invalid)

    def test_bounds_cover_all_declared_children_even_if_checkpoint_may_miss(self):
        config = self.config()
        config["continuations"][0]["trials"].append({"id": "noop-child", "edits": []})
        config["limits"] = {"max_episodes": 4, "max_emulated_frames": 64}
        self.assertEqual(self.validate(config)["bounds"], {
            "max_episodes": 4, "max_emulated_frames": 64, "max_control_replays": 3,
        })
        config["continuations"] = []
        config["limits"] = {"max_episodes": 2, "max_emulated_frames": 24}
        self.assertEqual(self.validate(config)["bounds"], {
            "max_episodes": 2, "max_emulated_frames": 24, "max_control_replays": 1,
        })

    def test_reference_validation_is_pure_and_does_not_require_evidence_file(self):
        # This path deliberately does not exist; execution verifies files/hashes.
        self.assertFalse((PROJECT / self.config()["references"]["contact"]["evidence_path"]).exists())
        self.validate(self.config())

    def test_child_horizon_milestone_is_valid_without_becoming_a_root_checkpoint(self):
        config = self.config()
        config["milestones"].append({
            "id": "later-section", "kind": "section", "start_frame": 12,
            "end_frame": 14, "when": {"0x000e": 8},
        })
        job = self.validate(config)
        later = next(m for m in job["milestones"] if m["id"] == "later-section")
        self.assertEqual((later["start_frame"], later["end_frame"]), (12, 14))
        config["continuations"][0]["at_milestone"] = "later-section"
        config["continuations"][0]["end_frame"] = 18
        config["continuations"][0]["trials"][0]["edits"] = [
            {"frame": 15, "length": 1, "buttons": "........"}
        ]
        config["limits"] = {"max_episodes": 10, "max_emulated_frames": 1000}
        with self.assertRaises(ValueError):
            self.validate(config)

    def test_explicit_identical_noops_still_consume_separate_episode_budget(self):
        config = self.config()
        config["trials"][0]["edits"] = []
        config["trials"].append({"id": "another-noop", "edits": []})
        config["limits"] = {"max_episodes": 4, "max_emulated_frames": 51}
        for trial in config["trials"]:
            self.assertEqual(harness.export_episode(self.lines, self.indices, trial), self.raw)
        self.assertEqual(self.validate(config)["bounds"], {
            "max_episodes": 4, "max_emulated_frames": 51, "max_control_replays": 2,
        })

    def test_root_export_preserves_opposite_directions_other_pad_commands_and_tail(self):
        config = self.config()
        self.validate(config)
        expected = list(self.rows)
        for frame in range(4, 9):
            pieces = expected[frame - 1].split(b"|")
            pieces[2] = b"RLDU..B."
            expected[frame - 1] = b"|".join(pieces)
        actual = harness.export_episode(self.lines, self.indices, config["trials"][0])
        self.assertEqual(actual, self.headers + b"".join(expected))
        self.assertEqual(self.movie.read_bytes(), self.raw)

    def test_child_export_overrides_root_only_on_its_exact_inclusive_window(self):
        config = self.config()
        root = config["trials"][0]
        child = config["continuations"][0]["trials"][0]
        expected = list(self.rows)
        for frame in range(4, 11):
            pieces = expected[frame - 1].split(b"|")
            pieces[2] = b"RLDU..B." if frame < 7 else b"RLDU...A"
            expected[frame - 1] = b"|".join(pieces)
        actual = harness.export_episode(self.lines, self.indices, root, child)
        self.assertEqual(actual, self.headers + b"".join(expected))
        # The inherited root edit at6 survives; child7 replaces an overlapping edit.
        self.assertIn(b"|0|RLDU..B.|..DU....||\r\n", actual)
        self.assertEqual(self.movie.read_bytes(), self.raw)

    def test_noop_root_and_child_are_byte_identical(self):
        noop = {"id": "noop", "edits": []}
        self.assertEqual(harness.export_episode(self.lines, self.indices, noop), self.raw)
        self.assertEqual(harness.export_episode(self.lines, self.indices, noop, noop), self.raw)

    def test_child_may_outlast_root_and_edit_last_movie_row_but_not_beyond_eof(self):
        config = self.config()
        family = config["continuations"][0]
        family["end_frame"] = 23
        family["trials"][0]["edits"] = [{"frame": 20, "length": 1, "buttons": "........"}]
        config["limits"]["max_emulated_frames"] = 100
        self.validate(config)
        family["trials"][0]["edits"][0]["frame"] = 21
        with self.assertRaises(ValueError):
            self.validate(config)

    def test_checkpoint_source_and_child_boundaries_are_unambiguous(self):
        cases = []
        for frame in (5, 6, 15):
            config = self.config()
            config["continuations"][0]["trials"][0]["edits"] = [
                {"frame": frame, "length": 1, "buttons": "........"}
            ]
            cases.append((f"child edit at{frame}", config))
        for field, value in (("from_trial", "child"), ("at_milestone", "missing"), ("end_frame", 6)):
            config = self.config()
            config["continuations"][0][field] = value
            cases.append((f"invalid family {field}", config))
        config = self.config()
        config["continuations"][0]["trials"][0]["continuations"] = []
        cases.append(("nested child configuration", config))
        self.rejected(cases)
        config = self.config()
        config["continuations"][0]["from_trial"] = "baseline"
        self.validate(config)

    def test_reset_or_power_in_later_child_horizon_is_rejected(self):
        for command in (1, 2):
            inputs = copy.deepcopy(self.inputs)
            inputs[11][0] = command  # Beyond root end10, inside child end14.
            with self.subTest(command=command), self.assertRaises(ValueError):
                self.validate(self.config(), inputs)

    def test_root_family_and_child_identifiers_are_unique_and_safe(self):
        cases = []
        for invalid_id in ("baseline", "bad/name", "a" * 65):
            config = self.config()
            config["trials"][0]["id"] = invalid_id
            config["continuations"][0]["from_trial"] = invalid_id
            cases.append((f"root id {invalid_id}", config))
        config = self.config()
        config["continuations"].append(copy.deepcopy(config["continuations"][0]))
        config["limits"] = {"max_episodes": 10, "max_emulated_frames": 1000}
        cases.append(("duplicate family", config))
        config = self.config()
        config["continuations"][0]["trials"].append(
            copy.deepcopy(config["continuations"][0]["trials"][0]))
        config["limits"] = {"max_episodes": 10, "max_emulated_frames": 1000}
        cases.append(("duplicate child", config))
        self.rejected(cases)

    def test_strict_top_level_and_finite_scalar_types(self):
        cases = []
        for field, values in {
            "schema_version": [1, "2", 2.0, True],
            "branch_frame": [True, 3.0, "3", float("nan"), float("inf")],
            "end_frame": [True, 10.0, "10", float("nan"), float("inf"), 3],
        }.items():
            for value in values:
                config = self.config(); config[field] = value
                cases.append((f"{field}={value!r}", config))
        config = self.config(); config["unexpected"] = 1
        cases.append(("unknown top-level field", config))
        for key in self.config():
            config = self.config(); del config[key]
            cases.append((f"missing {key}", config))
        self.rejected(cases)

    def test_global_caps_and_strict_limit_types(self):
        cases = []
        for field, value in [("max_episodes", 10001), ("max_emulated_frames", 50000001),
                             ("max_episodes", True), ("max_emulated_frames", 44.0),
                             ("max_emulated_frames", float("inf"))]:
            config = self.config(); config["limits"][field] = value
            cases.append((f"limit {field}={value!r}", config))
        config = self.config(); config["limits"]["unbounded"] = True
        cases.append(("unknown limit", config))
        self.rejected(cases)

    def test_milestone_predicates_ranges_ids_and_windows_are_strict(self):
        cases = []
        for predicate in [{}, {"0x0800": 1}, {"0x000e": True}, {"0x000e": 256},
                          {"0x000e": -1}, {"0x000e": 8.0},
                          {"0x000e": {"min": 9, "max": 8}},
                          {"0x000e": {"min": 0}},
                          {"0x000e": {"min": 0, "max": 8, "step": 1}},
                          {"0x000e": {"min": 0, "max": float("nan")}},
                          {"0xe": 8, "0x000e": 8}]:
            config = self.config(); config["milestones"][0]["when"] = predicate
            cases.append((f"predicate {predicate!r}", config))
        for field, value in [("start_frame", 3), ("start_frame", 7), ("start_frame", 5.0),
                             ("end_frame", 11), ("kind", "displayed_finish"),
                             ("id", "invalid name"), ("id", "x" * 65)]:
            config = self.config(); config["milestones"][0][field] = value
            cases.append((f"milestone {field}={value!r}", config))
        config = self.config(); config["milestones"].append(copy.deepcopy(config["milestones"][0]))
        cases.append(("duplicate milestone", config))
        self.rejected(cases)

    def test_reference_identity_kind_hash_and_path_safety(self):
        cases = []
        for field, value in [("frame", True), ("frame", 0), ("frame", 7.0),
                             ("kind", "diagnostic"), ("kind", "displayed_finish"),
                             ("movie_sha256", "a" * 63), ("evidence_sha256", "g" * 64),
                             ("evidence_path", "/tmp/reference.json"),
                             ("evidence_path", "../reference.json"),
                             ("evidence_path", "experiments/../reference.json")]:
            config = self.config(); config["references"]["contact"][field] = value
            cases.append((f"reference {field}={value!r}", config))
        config = self.config(); config["references"]["unknown"] = config["references"].pop("contact")
        cases.append(("unknown reference milestone", config))
        config = self.config(); config["references"]["contact"]["verified_finish"] = True
        cases.append(("native reference cannot assert finish verification", config))
        self.rejected(cases)

    def test_optional_watches_and_trace_windows_are_bounded(self):
        config = self.config()
        config["watches"] = {"test_force": "0x0705"}
        config["trace_windows"] = [{"start_frame": 4, "end_frame": 5},
                                   {"start_frame": 6, "end_frame": 8}]
        self.validate(config)
        cases = []
        for watches in [{"bad name": "0x0705"}, {"test_force": "0x0800"}, {"test_force": True},
                        {"kind": "0x000e"}, {"reference_label": "0x000e"},
                        {"ram_sha256": "0x000e"}, {"world": "0x075f"}]:
            invalid = copy.deepcopy(config); invalid["watches"] = watches
            cases.append((f"watches {watches!r}", invalid))
        for windows in [[{"start_frame": 6, "end_frame": 5}],
                        [{"start_frame": 4.0, "end_frame": 5}],
                        [{"start_frame": 4, "end_frame": 6}, {"start_frame": 6, "end_frame": 8}]]:
            invalid = copy.deepcopy(config); invalid["trace_windows"] = windows
            cases.append((f"trace windows {windows!r}", invalid))
        self.rejected(cases)

    def test_reference_and_parent_scores_are_independent_and_missing_is_not_zero(self):
        reference = self.config()["references"]["contact"]
        self.assertEqual(harness.score_event(5, reference, None), {
            "reference_frames_earlier": 2, "parent_frames_earlier": None,
        })
        self.assertEqual(harness.score_event(5, reference, 4), {
            "reference_frames_earlier": 2, "parent_frames_earlier": -1,
        })
        self.assertEqual(harness.score_event(None, reference, 4), {
            "reference_frames_earlier": None, "parent_frames_earlier": None,
        })
        self.assertEqual(harness.score_event(7, None, 7), {
            "reference_frames_earlier": None, "parent_frames_earlier": 0,
        })


if __name__ == "__main__":
    unittest.main()
