"""
modules/module_base.py - Abstract module base + all module types.
Every module occupies one grid tile in a ship or shipyard.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
from constants import MODULE_INTEGRITY_BASE, UPGRADE_DEFAULTS, SHIP_ENERGY_GEN_TICKS

# ── Type constants ────────────────────────────────────────
class ModuleType:
    EMPTY          = "empty"
    CENTRAL        = "central"
    ENGINE         = "engine"
    GENERATOR      = "generator"
    SHIELD_GEN     = "shield_gen"
    CANNON         = "cannon"
    PLASMA_CANNON  = "plasma_cannon"
    MISSILE        = "missile"
    PLASMA_MISSILE = "plasma_missile"
    MINE_LAYER     = "mine_layer"
    PROBE_LAUNCHER = "probe_launcher"
    CAMOUFLAGE     = "camouflage"
    STORAGE        = "storage"
    MINERAL_PROC   = "mineral_proc"
    SURVEILLANCE   = "surveillance"
    REPAIR         = "repair"
    MULTIMODULE    = "multimodule"

# ── Abstract base ─────────────────────────────────────────
class ModuleBase(ABC):
    _mid = 0
    def __init__(self, module_type: str, owner, row: int, col: int):
        ModuleBase._mid += 1
        self.module_id   = ModuleBase._mid
        self.module_type = module_type
        self.owner       = owner
        self.slot_row    = row
        self.slot_col    = col
        self.max_integrity = self._calc_max_integrity()
        self.integrity     = self.max_integrity
        self.active    = True
        self.destroyed = False

    def _calc_max_integrity(self) -> float:
        up = getattr(self.owner, "upgrades", {})
        nv = up.get("module_integrity", UPGRADE_DEFAULTS["module_integrity"])
        return float(MODULE_INTEGRITY_BASE + nv)

    def take_damage(self, amount: float):
        self.integrity = max(0.0, self.integrity - amount)
        if self.integrity <= 0: self._destroy()

    def repair(self, amount: float):
        self.integrity = min(self.max_integrity, self.integrity + amount)
        if self.destroyed and self.integrity > 0:
            self.destroyed = False; self.active = True

    def _destroy(self):
        self.destroyed = True; self.active = False

    @property
    def is_functional(self) -> bool:
        return self.active and not self.destroyed

    @abstractmethod
    def update(self, game): ...

    @abstractmethod
    def get_color(self, game) -> tuple: ...

    def draw_tile(self, surface, px: int, py: int, tp: int, game):
        import pygame
        color = (30, 30, 40) if self.destroyed else self.get_color(game)
        rect  = pygame.Rect(px, py, tp, tp)
        pygame.draw.rect(surface, color, rect)
        if not self.destroyed and self.max_integrity > 0:
            bh = max(2, tp // 8)
            bw = int(tp * (self.integrity / self.max_integrity))
            bc = (0,200,0) if self.integrity/self.max_integrity > 0.5 else (200,60,0)
            pygame.draw.rect(surface, bc, pygame.Rect(px, py+tp-bh, bw, bh))
        pygame.draw.rect(surface, (55,55,55), rect, 1)

    def to_dict(self) -> dict:
        return {"module_id": self.module_id, "module_type": self.module_type,
                "slot_row": self.slot_row, "slot_col": self.slot_col,
                "integrity": self.integrity, "max_integrity": self.max_integrity,
                "active": self.active, "destroyed": self.destroyed}

# ── Empty slot ────────────────────────────────────────────
class EmptySlot(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.EMPTY, owner, row, col)
        self.integrity = self.max_integrity = 0.0; self.active = False
    def _calc_max_integrity(self): return 0.0
    def update(self, game): pass
    def get_color(self, game): return (18, 18, 28)

# ── Central module ────────────────────────────────────────
class CentralModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.CENTRAL, owner, row, col)
        self.max_integrity = 1.0; self.integrity = 1.0
        self.energy_storage = float(UPGRADE_DEFAULTS.get("storage", 10))
        self.energy_max     = float(UPGRADE_DEFAULTS.get("storage", 10))
        self._e_timer = 0

    def _calc_max_integrity(self): return 1.0

    def update(self, game):
        if not self.is_functional: return
        self._e_timer += 1
        if self._e_timer >= SHIP_ENERGY_GEN_TICKS:
            self._e_timer = 0
            self.energy_storage = min(self.energy_max, self.energy_storage + 1.0)

    def get_color(self, game):
        from constants import GROUP_PLAYER
        if game is None:
            return (30, 220, 30) if self.owner.group_id == GROUP_PLAYER else (160, 60, 220)
        return game.settings.color("player") if self.owner.group_id == GROUP_PLAYER \
               else game.settings.color("info")

# ── Engine ────────────────────────────────────────────────
class EngineModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.ENGINE, owner, row, col)
    def update(self, game): pass
    def get_color(self, game): return (70, 70, 210)

# ── Energy generator ──────────────────────────────────────
class GeneratorModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.GENERATOR, owner, row, col)
        self._timer = 0
    def update(self, game):
        if not self.is_functional: return
        self._timer += 1
        if self._timer >= SHIP_ENERGY_GEN_TICKS:
            self._timer = 0
            up  = getattr(self.owner, "upgrades", {})
            gen = float(up.get("energy_gen", UPGRADE_DEFAULTS["energy_gen"]) + 1)
            st  = self.owner.get_storage("energy")
            if st: st.deposit(gen)
    def get_color(self, game): return (220, 200, 40)

# ── Shield generator ──────────────────────────────────────
class ShieldGenModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.SHIELD_GEN, owner, row, col)
        self.shields: list = []
    def update(self, game): pass
    def get_color(self, game): return (40, 200, 240)
    def shield_integrity(self) -> float:
        up = getattr(self.owner, "upgrades", {})
        return float(up.get("shield_gen", UPGRADE_DEFAULTS["shield_gen"]) + 1)

# ── Cannon ────────────────────────────────────────────────
class CannonModule(ModuleBase):
    MAX_CD = 10
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.CANNON, owner, row, col)
        self.cooldown = 0
    def update(self, game):
        if self.cooldown > 0: self.cooldown -= 1
    def can_fire(self): return self.is_functional and self.cooldown == 0
    def fire(self, game) -> bool:
        if not self.can_fire(): return False
        self.cooldown = self.MAX_CD; return True
    def get_color(self, game):
        pct = 1.0 - self.cooldown / self.MAX_CD if self.cooldown else 1.0
        return (200, int(50 + 170*pct), 20)

# ── Plasma cannon ─────────────────────────────────────────
class PlasmaCannonModule(CannonModule):
    def __init__(self, owner, row, col):
        super().__init__(owner, row, col)
        self.module_type = ModuleType.PLASMA_CANNON
    def get_color(self, game): return (240, 100, 240)

# ── Missile launcher ──────────────────────────────────────
class MissileLauncherModule(ModuleBase):
    MAX_CD = 20
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.MISSILE, owner, row, col)
        self.cooldown = 0
    def update(self, game):
        if self.cooldown > 0: self.cooldown -= 1
    def can_fire(self): return self.is_functional and self.cooldown == 0
    def fire(self, game) -> bool:
        if not self.can_fire(): return False
        self.cooldown = self.MAX_CD; return True
    def get_color(self, game):
        pct = 1.0 - self.cooldown / self.MAX_CD if self.cooldown else 1.0
        return (240, int(80+120*pct), 40)

# ── Plasma missile ────────────────────────────────────────
class PlasmaMissileLauncherModule(MissileLauncherModule):
    def __init__(self, owner, row, col):
        super().__init__(owner, row, col)
        self.module_type = ModuleType.PLASMA_MISSILE
    def get_color(self, game): return (200, 80, 255)

# ── Mine layer ────────────────────────────────────────────
class MineLayerModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.MINE_LAYER, owner, row, col)
    def update(self, game): pass
    def get_color(self, game): return (180, 40, 40)

# ── Probe launcher ────────────────────────────────────────
class ProbeLauncherModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.PROBE_LAUNCHER, owner, row, col)
    def update(self, game): pass
    def get_color(self, game): return (40, 180, 200)

# ── Camouflage ────────────────────────────────────────────
class CamouflageModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.CAMOUFLAGE, owner, row, col)
        self.active_cloak = False
        self._e_timer = 0
    def update(self, game):
        if not self.is_functional or not self.active_cloak: return
        self._e_timer += 1
        if self._e_timer >= 60:
            self._e_timer = 0
            up   = getattr(self.owner, "upgrades", {})
            nv   = up.get("camouflage", 0)
            cost = nv / 4.0
            st   = self.owner.get_storage("energy")
            if st and st.current >= cost: st.withdraw(cost)
            else: self.active_cloak = False
    def activate(self, game):
        up = getattr(self.owner, "upgrades", {})
        nv = up.get("camouflage", 0); cost = float(nv)
        st = self.owner.get_storage("energy")
        if st and st.current >= cost: st.withdraw(cost); self.active_cloak = True
    def deactivate(self): self.active_cloak = False
    def get_color(self, game): return (60,200,160) if self.active_cloak else (30,100,80)

# ── Storage ───────────────────────────────────────────────
class StorageModule(ModuleBase):
    RESOURCE_TYPES = ["minerals","metals","metalloids","nonmetals",
                      "energy","bullets","missiles","mines","probes","modules"]
    def __init__(self, owner, row, col, resource_type: str = "minerals"):
        self.resource_type = resource_type
        super().__init__(ModuleType.STORAGE, owner, row, col)
        up = getattr(owner, "upgrades", {})
        nv = up.get("storage", UPGRADE_DEFAULTS["storage"])
        self.capacity = float(10 + nv) if resource_type in \
            ("minerals","metals","metalloids","nonmetals","energy","bullets") else float(nv)
        self.current: float = 0.0

    def deposit(self, amount: float) -> float:
        space = self.capacity - self.current
        take  = min(space, amount)
        self.current += take; return amount - take

    def withdraw(self, amount: float) -> float:
        take = min(self.current, amount)
        self.current -= take; return take

    @property
    def is_full(self): return self.current >= self.capacity
    @property
    def fill_pct(self): return self.current / max(self.capacity, 0.001)

    def update(self, game): pass
    def get_color(self, game):
        p = self.fill_pct
        if game is None:
            if p < 0.25: return (220, 30, 30)
            if p > 0.75: return (30, 220, 30)
            return (160, 160, 160)
        if p < 0.25:  return game.settings.color("negative")
        if p > 0.75:  return game.settings.color("positive")
        return game.settings.color("neutral")

    def to_dict(self):
        d = super().to_dict()
        d.update({"resource_type": self.resource_type,
                  "capacity": self.capacity, "current": self.current}); return d

# ── Mineral processor ─────────────────────────────────────
class MineralProcessorModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.MINERAL_PROC, owner, row, col)
        self._timer = 0
    def update(self, game):
        if not self.is_functional: return
        self._timer += 1
        if self._timer >= 60:
            self._timer = 0; self._process(game)
    def _process(self, game):
        up  = getattr(self.owner, "upgrades", {})
        nv  = up.get("mineral_processor", UPGRADE_DEFAULTS["mineral_processor"])
        amt = float(nv + 1)
        ms  = self.owner.get_storage("minerals")
        if not ms or ms.current < amt: return
        ms.withdraw(amt)
        for rt, frac in [("metals",0.4),("metalloids",0.3),("nonmetals",0.2)]:
            st = self.owner.get_storage(rt)
            if st:
                overflow = st.deposit(amt * frac)
                if overflow > 0:
                    es = self.owner.get_storage("energy")
                    if es: es.deposit(overflow * 0.5)
    def get_color(self, game): return (150, 100, 40)

# ── Surveillance ──────────────────────────────────────────
class SurveillanceModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.SURVEILLANCE, owner, row, col)
    @property
    def range_tiles(self) -> int:
        up = getattr(self.owner, "upgrades", {})
        return up.get("surveillance", UPGRADE_DEFAULTS["surveillance"])
    def update(self, game): pass
    def get_color(self, game): return (40, 220, 180)

# ── Repair ────────────────────────────────────────────────
class RepairModule(ModuleBase):
    def __init__(self, owner, row, col):
        super().__init__(ModuleType.REPAIR, owner, row, col)
        self._timer = 0
    def update(self, game):
        if not self.is_functional: return
        if getattr(self.owner, "in_battle", False): return
        self._timer += 1
        if self._timer >= 60:
            self._timer = 0
            up = getattr(self.owner, "upgrades", {})
            nv = up.get("repair_speed", UPGRADE_DEFAULTS["repair_speed"])
            if nv == 0: return
            mods = [m for m in self.owner.get_all_modules()
                    if not m.destroyed and m.integrity < m.max_integrity]
            if mods:
                target = min(mods, key=lambda m: m.integrity / max(m.max_integrity,1))
                target.repair(float(nv))
    def get_color(self, game): return (60, 200, 80)

# ── Multimodule ───────────────────────────────────────────
class MultiModule(ModuleBase):
    def __init__(self, owner, row, col, sub_modules: list):
        self._sub = sub_modules[:4]
        super().__init__(ModuleType.MULTIMODULE, owner, row, col)
        total = sum(m.max_integrity for m in self._sub) / 4.0
        self.max_integrity = total; self.integrity = total
    def _calc_max_integrity(self): return 1.0
    def update(self, game):
        for m in self._sub: m.update(game)
    def get_color(self, game): return (120, 120, 220)
    def _destroy(self):
        super()._destroy()
        for m in self._sub: m._destroy()

# ── Factory ───────────────────────────────────────────────
_MODULE_CLASSES = {
    ModuleType.EMPTY:          EmptySlot,
    ModuleType.CENTRAL:        CentralModule,
    ModuleType.ENGINE:         EngineModule,
    ModuleType.GENERATOR:      GeneratorModule,
    ModuleType.SHIELD_GEN:     ShieldGenModule,
    ModuleType.CANNON:         CannonModule,
    ModuleType.PLASMA_CANNON:  PlasmaCannonModule,
    ModuleType.MISSILE:        MissileLauncherModule,
    ModuleType.PLASMA_MISSILE: PlasmaMissileLauncherModule,
    ModuleType.MINE_LAYER:     MineLayerModule,
    ModuleType.PROBE_LAUNCHER: ProbeLauncherModule,
    ModuleType.CAMOUFLAGE:     CamouflageModule,
    ModuleType.STORAGE:        StorageModule,
    ModuleType.MINERAL_PROC:   MineralProcessorModule,
    ModuleType.SURVEILLANCE:   SurveillanceModule,
    ModuleType.REPAIR:         RepairModule,
    ModuleType.MULTIMODULE:    MultiModule,
}

def create_module(mtype: str, owner, row: int, col: int, **kwargs):
    cls = _MODULE_CLASSES.get(mtype, EmptySlot)
    if mtype == ModuleType.STORAGE:
        return cls(owner, row, col, kwargs.get("resource_type", "minerals"))
    if mtype == ModuleType.MULTIMODULE:
        return cls(owner, row, col, kwargs.get("sub_modules", []))
    return cls(owner, row, col)
