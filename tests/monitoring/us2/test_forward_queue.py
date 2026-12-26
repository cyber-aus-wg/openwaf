"""US2: the forward action must drain its queue on reconnect, not on new traffic.

Observed 2026-12-24 (007 session 7, test_monitored_runtime.py): records made
during a collector outage stayed with the forwarder after the collector
returned, with the queue reading 0, until a later request produced new
records. windowSize="1" with queue.dequeueBatchSize="1" holds the single
in-flight message until the next enqueue re-drives the worker. The forward
action therefore needs a pipelined window, a batch larger than one, and a
non-zero enqueue timeout so the worker re-checks the queue on its own.
"""
import re
import unittest
from pathlib import Path

CONF = Path(__file__).resolve().parents[3] / "deploy/monitoring/rsyslog/rsyslog.conf"


def forward_action():
    text = CONF.read_text()
    match = re.search(r'action\(name="forward"[^)]*\)', text, re.S)
    assert match, "forward action not found"
    return match.group(0)


class ForwardQueue(unittest.TestCase):
    def test_window_and_batch_allow_drain_without_new_traffic(self):
        action = forward_action()
        window = int(re.search(r'windowSize="(\d+)"', action).group(1))
        batch = int(re.search(r'queue\.dequeueBatchSize="(\d+)"', action).group(1))
        enqueue = int(re.search(r'queue\.timeoutEnqueue="(\d+)"', action).group(1))
        self.assertGreaterEqual(window, 10)
        self.assertGreaterEqual(batch, 5)
        self.assertGreater(enqueue, 0)

    def test_outage_safety_is_unchanged(self):
        action = forward_action()
        self.assertIn('action.resumeRetryCount="-1"', action)
        self.assertIn('queue.type="LinkedList"', action)
        self.assertIn('queue.saveOnShutdown="on"', action)
        self.assertIn('timeout="3"', action)


if __name__ == "__main__":
    unittest.main()
