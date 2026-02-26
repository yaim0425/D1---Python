"""
network/game_log.py - Logs every action and event to disk for replay/debug.
"""
import json, os, time
from constants import LOG_DIR

class GameLog:
    def __init__(self, save_name: str):
        self.save_name = save_name
        self.entries: list = []
        os.makedirs(LOG_DIR, exist_ok=True)
        self._path = os.path.join(LOG_DIR, f"{save_name}_{int(time.time())}.log.json")

    def record(self, action: dict, tick: int, extra: dict = None):
        e = dict(action); e["tick"] = tick
        if extra: e.update(extra)
        self.entries.append(e)

    def record_event(self, event_type: str, tick: int, data: dict = None):
        self.entries.append({"event": event_type, "tick": tick, **(data or {})})

    def flush(self):
        try:
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(self.entries, f)
        except OSError: pass
