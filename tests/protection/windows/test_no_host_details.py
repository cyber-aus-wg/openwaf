"""Guard: tracked files for the Windows track carry no real host address, account or host name.

The real values are supplied through OWF_WIN_TARGET and OWF_WIN_SANITISE only.
"""
import os
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TRACKED_ROOTS = [
    "tests/protection/windows",
    "docs/protection",
    "specs/002-protection",
]
FORBIDDEN = ["10.11.22.", "TEST-WIN2025", "Administrator@", "maryinvents"]
SKIP_DIRS = {"__pycache__", "evidence"}


class NoHostDetails(unittest.TestCase):
    def test_tracked_windows_files_have_no_host_details(self):
        hits = []
        for root in TRACKED_ROOTS:
            for dirpath, dirnames, filenames in os.walk(os.path.join(REPO, root)):
                dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
                for name in filenames:
                    if name.endswith(".pyc") or name == "test_no_host_details.py":
                        continue
                    path = os.path.join(dirpath, name)
                    with open(path, encoding="utf-8", errors="replace") as handle:
                        text = handle.read()
                    for word in FORBIDDEN:
                        if word in text:
                            hits.append(f"{os.path.relpath(path, REPO)}: {word}")
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
