"""US1: application API and browser parity (WEB-01, API-01, API-02).

The suite lives in tests/protection/application/ (T008).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "application"))
from parity import Parity  # noqa: E402,F401

if __name__ == "__main__":
    unittest.main()
