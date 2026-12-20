"""Capture benchmark timing and configuration before source analysis begins."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import time


class RunMetadata:
    def __init__(self, path: str | Path, *, model: str | None = None,
                 reasoning: str | None = None, resources: dict | None = None):
        self.path = Path(path)
        self.data = {
            "started_at": datetime.now(timezone.utc).isoformat(),
            "started_monotonic": time.monotonic(),
            "model_changes": [],
            "model": model,
            "reasoning": reasoning,
            "initial_model": model,
            "initial_reasoning": reasoning,
            "resources": resources or {},
            "revision_cycles": 0,
            "events": [],
        }
        self._write()

    def _write(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        serializable = dict(self.data)
        serializable.pop("started_monotonic", None)
        self.path.write_text(json.dumps(serializable, indent=2) + "\n", encoding="utf-8")

    def record_model_change(self, model: str, reasoning: str | None = None) -> None:
        self.data["model_changes"].append({"at": datetime.now(timezone.utc).isoformat(),
                                           "model": model, "reasoning": reasoning})
        self.data["model"] = model
        if reasoning is not None:
            self.data["reasoning"] = reasoning
        self._write()

    def record_event(self, name: str, **details) -> None:
        self.data["events"].append({"at": datetime.now(timezone.utc).isoformat(),
                                    "name": name, **details})
        self._write()

    def record_revision(self, label: str | None = None) -> None:
        self.data["revision_cycles"] += 1
        self.record_event("revision", label=label)

    def finish(self) -> dict:
        self.data["finished_at"] = datetime.now(timezone.utc).isoformat()
        self.data["elapsed_seconds"] = round(time.monotonic() - self.data["started_monotonic"], 3)
        self._write()
        return {key: value for key, value in self.data.items() if key != "started_monotonic"}
