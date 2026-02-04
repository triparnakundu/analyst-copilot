"""
Simple evaluation helpers: track usage and compute basic metrics.
No external services; stores in-memory or simple JSON for demo.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Any


def _eval_path() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "eval_log.json"


def log_interaction(
    kind: str,
    query: str = "",
    response_length: int = 0,
    mode: str = "ollama",
    extra: dict[str, Any] | None = None,
) -> None:
    """Append one interaction to the eval log (for dashboard metrics)."""
    path = _eval_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "kind": kind,
        "query_length": len(query),
        "response_length": response_length,
        "mode": mode,
        **(extra or {}),
    }
    rows = []
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                rows = json.load(f)
        except (json.JSONDecodeError, IOError):
            rows = []
    rows.append(record)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows[-500:], f, indent=2)  # Keep last 500


def get_usage_stats() -> dict[str, Any]:
    """Return usage stats for the dashboard."""
    path = _eval_path()
    if not path.exists():
        return {
            "total_interactions": 0,
            "by_kind": {},
            "by_mode": {},
            "avg_response_length": 0,
        }
    try:
        with open(path, "r", encoding="utf-8") as f:
            rows = json.load(f)
    except (json.JSONDecodeError, IOError):
        return {
            "total_interactions": 0,
            "by_kind": {},
            "by_mode": {},
            "avg_response_length": 0,
        }
    by_kind: dict[str, int] = {}
    by_mode: dict[str, int] = {}
    total_len = 0
    for r in rows:
        by_kind[r.get("kind", "unknown")] = by_kind.get(r.get("kind", "unknown"), 0) + 1
        by_mode[r.get("mode", "unknown")] = by_mode.get(r.get("mode", "unknown"), 0) + 1
        total_len += r.get("response_length", 0)
    n = len(rows)
    return {
        "total_interactions": n,
        "by_kind": by_kind,
        "by_mode": by_mode,
        "avg_response_length": round(total_len / n, 0) if n else 0,
    }
