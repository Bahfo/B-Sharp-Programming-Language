"""
Live event stream between a pytest run and the console (JSON lines).

Events written by conftest.py (`--bsharp-events PATH`):
  {"e": "collected", "total": N}
  {"e": "start", "id": nodeid}
  {"e": "result", "id": nodeid, "outcome": ..., "duration": s, "message": str}
  {"e": "finished", "exitstatus": n, "run_id": id-or-null}
"""

from __future__ import annotations

import json
from pathlib import Path


class EventWriter:
    def __init__(self, path):
        self._fh = open(path, "a", encoding="utf-8")

    def emit(self, **event):
        self._fh.write(json.dumps(event) + "\n")
        self._fh.flush()

    def close(self):
        self._fh.close()


class EventTail:
    """Reads complete new lines from an event file as it grows."""

    def __init__(self, path):
        self.path = Path(path)
        self._offset = 0
        self._partial = ""

    def read(self):
        if not self.path.exists():
            return []
        with open(self.path, "r", encoding="utf-8") as fh:
            fh.seek(self._offset)
            chunk = fh.read()
            self._offset = fh.tell()
        data = self._partial + chunk
        lines = data.split("\n")
        self._partial = lines.pop()
        events = []
        for line in lines:
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        return events


class RunState:
    """Aggregates events into progress counters for display."""

    OUTCOMES = ("passed", "failed", "error", "skipped", "xfailed", "xpassed")

    def __init__(self):
        self.total = None
        self.current = None
        self.results = {}
        self.order = []
        self.finished = False
        self.exitstatus = None
        self.run_id = None

    def apply(self, event):
        kind = event.get("e")
        if kind == "collected":
            self.total = event["total"]
        elif kind == "start":
            self.current = event["id"]
        elif kind == "result":
            if event["id"] not in self.results:
                self.order.append(event["id"])
            self.results[event["id"]] = event
        elif kind == "finished":
            self.finished = True
            self.exitstatus = event.get("exitstatus")
            self.run_id = event.get("run_id")

    @property
    def done(self):
        return len(self.results)

    def counts(self):
        counts = {o: 0 for o in self.OUTCOMES}
        for r in self.results.values():
            counts[r["outcome"]] = counts.get(r["outcome"], 0) + 1
        return counts

    def failures(self):
        return [self.results[n] for n in self.order
                if self.results[n]["outcome"] in ("failed", "error", "xpassed")]
