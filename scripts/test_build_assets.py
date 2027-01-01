import tempfile
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from build_assets import build_room

TEXT = "{http://www.w3.org/2000/svg}text"


class RoomTest(unittest.TestCase):
    def test_commit_titles_are_escaped_shortened_and_kept_in_order(self):
        commits = [("first", "fix:\x1b <script>&</script>\ufffe \"x\""), ("second", "a" * 200)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "room.svg"
            build_room(commits, path)
            lines = ["".join(text.itertext()) for text in ElementTree.parse(path).iter(TEXT)]
        self.assertEqual(lines[0], 'first fix: <script>&</script> "x"')
        self.assertTrue(lines[1].startswith("second aaa") and lines[1].endswith("…"))
        self.assertEqual(len(lines[1]), 51)
        self.assertEqual(lines[2:], lines[:2], "the second copy must match the first for a seamless loop")


if __name__ == "__main__":
    unittest.main()
