"""
world/gravity.py - Gravity system.
Expands in diamond shape from black holes and suns.
Applied every 45 ticks. Highest value per tile wins (no stacking).
"""
from __future__ import annotations

class GravityField:
    """Per-sector gravity field. (tx,ty) -> (gx,gy)."""
    def __init__(self):
        self.field: dict = {}

    def clear(self): self.field.clear()

    def add_source(self, stx: int, sty: int, strength: float):
        max_r = max(1, int(strength) + 1)
        for dr in range(-max_r, max_r + 1):
            for dc in range(-max_r, max_r + 1):
                dist = abs(dr) + abs(dc)
                if dist == 0 or dist > max_r: continue
                value = strength / dist
                tx = stx + dc
                ty = sty + dr
                # Direction towards source
                gx = -dc / dist * value
                gy = -dr / dist * value
                key = (tx, ty)
                ex_gx, ex_gy = self.field.get(key, (0.0, 0.0))
                # Keep highest magnitude per axis
                self.field[key] = (
                    gx if abs(gx) > abs(ex_gx) else ex_gx,
                    gy if abs(gy) > abs(ex_gy) else ex_gy,
                )

    def get(self, tx: int, ty: int) -> tuple:
        return self.field.get((tx, ty), (0.0, 0.0))


class GravitySystem:
    """Manages gravity fields for all sectors. Applied every GRAVITY_CYCLE_TICKS."""
    def __init__(self):
        self._fields: dict = {}      # sector_key -> GravityField
        self._cycle_timer = 0
        self._dirty: set  = set()

    def mark_dirty(self, sector: tuple): self._dirty.add(sector)

    def rebuild_sector(self, sector: tuple, game):
        field = GravityField()
        sx, sy = sector
        for bh in game.black_holes:
            if bh.alive and bh.sector_x == sx and bh.sector_y == sy:
                field.add_source(bh.pos_x, bh.pos_y, bh.gravity)
        for sun in game.suns:
            if sun.alive and sun.sector_x == sx and sun.sector_y == sy:
                field.add_source(sun.pos_x, sun.pos_y, sun.gravity)
        self._fields[sector] = field

    def update(self, game):
        from constants import GRAVITY_CYCLE_TICKS
        for s in self._dirty: self.rebuild_sector(s, game)
        self._dirty.clear()

        self._cycle_timer += 1
        if self._cycle_timer < GRAVITY_CYCLE_TICKS: return
        self._cycle_timer = 0

        for ent in game.ships + game.projectiles:
            if not ent.alive: continue
            key   = (ent.sector_x, ent.sector_y)
            field = self._fields.get(key)
            if not field: continue
            gx, gy = field.get(ent.pos_x, ent.pos_y)
            if abs(gx) >= 1.0: ent.move_by(1 if gx > 0 else -1, 0)
            if abs(gy) >= 1.0: ent.move_by(0, 1 if gy > 0 else -1)
