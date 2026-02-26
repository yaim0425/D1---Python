"""
modules/upgrade.py - Upgrade queue and synthesis/decomposition queues.
"""
from __future__ import annotations
from constants import UPGRADE_DEFAULTS

UPGRADE_DEFS = {
    "module_slots":      {"minerals":10,"metals":5, "metalloids":5, "nonmetals":5, "energy":8,  "ticks":600},
    "module_integrity":  {"minerals":8, "metals":10,"metalloids":3, "nonmetals":3, "energy":6,  "ticks":480},
    "shot_distance":     {"minerals":5, "metals":8, "metalloids":5, "nonmetals":2, "energy":5,  "ticks":300},
    "explosive_power":   {"minerals":6, "metals":10,"metalloids":8, "nonmetals":4, "energy":10, "ticks":480},
    "probe_count":       {"minerals":8, "metals":6, "metalloids":10,"nonmetals":3, "energy":8,  "ticks":360},
    "mine_count":        {"minerals":8, "metals":6, "metalloids":10,"nonmetals":3, "energy":8,  "ticks":360},
    "camouflage":        {"minerals":5, "metals":5, "metalloids":12,"nonmetals":8, "energy":10, "ticks":600},
    "storage":           {"minerals":12,"metals":8, "metalloids":4, "nonmetals":4, "energy":4,  "ticks":240},
    "energy_gen":        {"minerals":5, "metals":8, "metalloids":10,"nonmetals":6, "energy":2,  "ticks":420},
    "shield_gen":        {"minerals":8, "metals":10,"metalloids":8, "nonmetals":5, "energy":8,  "ticks":480},
    "mineral_processor": {"minerals":6, "metals":8, "metalloids":12,"nonmetals":6, "energy":6,  "ticks":360},
    "surveillance":      {"minerals":4, "metals":4, "metalloids":8, "nonmetals":8, "energy":6,  "ticks":300},
    "repair_speed":      {"minerals":5, "metals":12,"metalloids":6, "nonmetals":5, "energy":8,  "ticks":360},
    "jumps":             {"minerals":10,"metals":10,"metalloids":10,"nonmetals":10,"energy":15, "ticks":720},
    "conversion_list":   {"minerals":3, "metals":3, "metalloids":3, "nonmetals":3, "energy":3,  "ticks":180},
}

class UpgradeQueue:
    def __init__(self, owner):
        self.owner   = owner
        self.current = None   # {"name":str, "timer":int, "target_level":int}

    def can_afford(self, name: str, game) -> bool:
        defn = UPGRADE_DEFS.get(name, {})
        for r in ("minerals","metals","metalloids","nonmetals","energy"):
            st = self.owner.get_storage(r)
            if st is None or st.current < defn.get(r, 0): return False
        return True

    def start(self, name: str, game) -> bool:
        if self.current is not None: return False
        if not self.can_afford(name, game): return False
        defn = UPGRADE_DEFS.get(name, {})
        for r in ("minerals","metals","metalloids","nonmetals","energy"):
            st = self.owner.get_storage(r)
            if st: st.withdraw(float(defn.get(r, 0)))
        cur_lv = self.owner.upgrades.get(name, UPGRADE_DEFAULTS.get(name, 0))
        ticks  = defn.get("ticks", 300) * (cur_lv + 1)
        self.current = {"name": name, "timer": ticks, "target_level": cur_lv + 1}
        return True

    def cancel(self):
        self.current = None   # resources are lost

    def update(self, game):
        if self.current is None: return
        self.current["timer"] -= 1
        if self.current["timer"] <= 0:
            self.owner.upgrades[self.current["name"]] = self.current["target_level"]
            self.current = None

    def to_dict(self): return {"current": self.current}

    @classmethod
    def from_dict(cls, data, owner):
        q = cls(owner); q.current = data.get("current"); return q


class SynthesisQueue:
    """Manages synthesis and decomposition loops."""
    def __init__(self, owner):
        self.owner          = owner
        self.synth_queue:   list = []
        self.decomp_queue:  list = []
        self.proc_synth     = None
        self.proc_decomp    = None

    def max_size(self) -> int:
        return self.owner.upgrades.get("conversion_list",
               UPGRADE_DEFAULTS["conversion_list"])

    def add_synth(self, item_type: str, game) -> bool:
        if len(self.synth_queue) >= self.max_size(): return False
        self.synth_queue.append({"type": item_type, "timer": 0}); return True

    def add_decomp(self, item, game) -> bool:
        if len(self.decomp_queue) >= self.max_size(): return False
        self.decomp_queue.append({"item": item, "timer": 0}); return True

    def update(self, game):
        # --- Decomp first ---
        if self.proc_decomp is None and self.decomp_queue:
            self.proc_decomp = self.decomp_queue.pop(0)
            st = getattr(self.proc_decomp.get("item"), "synth_time", 60)
            self.proc_decomp["timer"] = max(1, st // 2)
        if self.proc_decomp is not None:
            self.proc_decomp["timer"] -= 1
            if self.proc_decomp["timer"] <= 0:
                self._finish_decomp(self.proc_decomp, game)
                self.proc_decomp = None
        # --- Synth after ---
        if self.proc_synth is None and self.synth_queue:
            self.proc_synth = self.synth_queue.pop(0)
            self.proc_synth["timer"] = 120
        if self.proc_synth is not None:
            self.proc_synth["timer"] -= 1
            if self.proc_synth["timer"] <= 0:
                self._finish_synth(self.proc_synth, game)
                self.proc_synth = None

    def _finish_synth(self, item, game):
        st = self.owner.get_storage("modules")
        if st: st.deposit(1)

    def _finish_decomp(self, item, game):
        # Return 75 % energy
        es = self.owner.get_storage("energy")
        if es: es.deposit(3.0)

    def to_dict(self):
        return {"synth_queue": self.synth_queue, "decomp_queue": self.decomp_queue,
                "proc_synth": self.proc_synth, "proc_decomp": self.proc_decomp}
