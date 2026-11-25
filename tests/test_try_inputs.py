"""FM2 editing and search-boundary checks using synthetic input files."""
import importlib.util
from pathlib import Path
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("try_inputs", PROJECT / "scripts/try_inputs.py")
harness = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(harness)


class TryInputsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "synthetic.fm2"
        self.headers = (
            b"version 3\r\nemuVersion 9828\r\npalFlag 0\r\n"
            b"fourscore 0\r\nport0 1\r\nport1 1\r\nport2 0\r\n"
            b"comment author Synthetic test fixture\r\n"
        )
        self.rows = [b"|1|........|........||\r\n"] + [
            b"|0|.......A|..D.....||\r\n" for _ in range(11)
        ]
        self.raw = self.headers + b"".join(self.rows)
        self.path.write_bytes(self.raw)

    def read(self, data=None):
        if data is not None:
            self.path.write_bytes(data)
        return harness.read_movie(self.path)

    def config(self, edits=None, **changes):
        config = {
            "branch_frame": 3, "end_frame": 10,
            "trials": [{"id": "trial", "edits": [] if edits is None else edits}],
        }
        config.update(changes)
        return config

    def validate(self, config, data=None):
        inputs = self.read(data)[3]
        return harness.validate_config(config, inputs)

    def test_noop_preserves_movie_bytes_including_headers_and_line_endings(self):
        raw, lines, row_indices, inputs = self.read()
        self.assertEqual(raw, self.raw)
        config = self.config()
        harness.validate_config(config, inputs)
        self.assertEqual(harness.edited_movie(lines, row_indices, config["trials"][0]), self.raw)

    def test_whole_mask_edit_retains_opposites_and_preserves_other_inputs(self):
        raw, lines, row_indices, inputs = self.read()
        config = self.config([
            {"frame": 4, "length": 2, "buttons": "RL....B."},
        ])
        job = harness.validate_config(config, inputs)
        self.assertEqual(job["trials"][0]["edits"], [{"frame": 4, "length": 2, "mask": 194}])
        edited = harness.edited_movie(lines, row_indices, config["trials"][0])
        expected_rows = list(self.rows)
        expected_rows[3:5] = [b"|0|RL....B.|..D.....||\r\n"] * 2
        self.assertEqual(edited, self.headers + b"".join(expected_rows))
        self.assertNotEqual(edited, raw)

    def test_edit_bounds_use_consumed_branch_and_inclusive_end_without_overlap(self):
        valid = [
            self.config([{"frame": 4, "length": 1, "buttons": "........"}]),
            self.config([{"frame": 10, "length": 1, "buttons": "........"}]),
            self.config([{"frame": 12, "length": 1, "buttons": "........"}], end_frame=15),
        ]
        for config in valid:
            with self.subTest(valid=config):
                self.validate(config)
        invalid = [
            self.config([{"frame": 3, "length": 1, "buttons": "........"}]),
            self.config([{"frame": 11, "length": 1, "buttons": "........"}]),
            self.config([{"frame": 10, "length": 2, "buttons": "........"}]),
            self.config([{"frame": 13, "length": 1, "buttons": "........"}], end_frame=15),
            self.config([
                {"frame": 4, "length": 2, "buttons": "........"},
                {"frame": 5, "length": 1, "buttons": ".......A"},
            ]),
        ]
        for config in invalid:
            with self.subTest(invalid=config):
                with self.assertRaises(ValueError):
                    self.validate(config)

    def test_reset_requires_settling_before_branch_and_cannot_occur_during_trial(self):
        self.validate(self.config(branch_frame=3))
        with self.assertRaises(ValueError):
            self.validate(self.config(branch_frame=2))
        for command in (b"1", b"2"):
            with self.subTest(command=command):
                rows = list(self.rows)
                rows[6] = b"|" + command + b"|........|........||\r\n"
                with self.assertRaises(ValueError):
                    self.validate(self.config(), self.headers + b"".join(rows))
                rows = list(self.rows)
                rows[3] = b"|" + command + b"|........|........||\r\n"
                reset_movie = self.headers + b"".join(rows)
                with self.assertRaises(ValueError):
                    self.validate(self.config(branch_frame=5), reset_movie)
                self.validate(self.config(branch_frame=6), reset_movie)

    def test_unsupported_formats_and_commands_are_rejected(self):
        variants = [
            self.raw.replace(b"palFlag 0", b"palFlag 1"),
            self.raw.replace(b"fourscore 0", b"fourscore 1"),
            self.raw.replace(b"port0 1", b"port0 2"),
            self.raw.replace(b"version 3", b"version 2"),
            b"binary 1\r\n" + self.raw,
            b"savestate base64:AA==\r\n" + self.raw,
            self.raw.replace(b"|1|........|", b"|4|........|", 1),
            self.raw.replace(b"|1|........|", b"|1|.......|", 1),
        ]
        for index, data in enumerate(variants):
            with self.subTest(format=index):
                with self.assertRaises(ValueError):
                    self.read(data)


if __name__ == "__main__":
    unittest.main()
