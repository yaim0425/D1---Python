"""
entities/shipyard.py - Shipyard entity. Larger grid, builds ships, can rotate/jump.
"""
from __future__ import annotations
from typing import Optional
from entities.entity import Entity, IDestructible, ICollidable
from modules.module_base import (
    CentralModule, EmptySlot, StorageModule, create_module, ModuleType
)
from modules.upgrade import UpgradeQueue, SynthesisQueue
from constants import (
    SHIPYARD_SHAPE, UPGRADE_DEFAULTS, BATTLE_EXIT_TICKS,
    JUMP_RECHARGE_TICKS, DIR_UP, DIR_DELTA, DIFFICULTY_RESOURCES, GROUP_PLAYER
)

class Shipyard(Entity, IDestructible, ICollidable):
    def __init__(self, group_id, sector, pos, difficulty="medium", upgrades=None):
        super().__init__(group_id, sector, pos)
        self.direction = DIR_UP
        self.upgrades  = dict(upgrades or UPGRADE_DEFAULTS)

        self.module_grid: dict = {}
        self._init_modules()
        self._storage_cache: dict = {}
        self._init_storages(difficulty)
        self._rebuild_storage_cache()

        self.upgrade_queue = UpgradeQueue(self)
        self.synth_queue   = SynthesisQueue(self)

        self.in_battle      = False
        self.battle_timer   = 0
        self.shield_repair_timer = 0
        self.jump_charges   = 0
        self.jump_timer     = 0
        self.build_queue: list = []

    # ── Init ──────────────────────────────────────────────
    def _init_modules(self):
        shape = SHIPYARD_SHAPE
        rows, cols = len(shape), len(shape[0])
        cr, cc = rows // 2, cols // 2
        for r, row in enumerate(shape):
            for c, cell in enumerate(row):
                dr, dc = r - cr, c - cc
                if cell == 'X':
                    self.module_grid[(dr, dc)] = CentralModule(self, dr, dc)
                elif cell in (1, 'A'):
                    self.module_grid[(dr, dc)] = EmptySlot(self, dr, dc)

    def _init_storages(self, difficulty: str):
        resources = DIFFICULTY_RESOURCES.get(difficulty, DIFFICULTY_RESOURCES["medium"])
        empty_slots = [k for k, m in self.module_grid.items() if isinstance(m, EmptySlot)]
        for i, (rtype, amount) in enumerate(resources.items()):
            if i >= len(empty_slots): break
            k = empty_slots[i]
            st = StorageModule(self, k[0], k[1], rtype)
            st.capacity = max(st.capacity, float(amount) * 2)
            st.current  = float(amount)
            self.module_grid[k] = st

    def _rebuild_storage_cache(self):
        self._storage_cache = {}
        for m in self.module_grid.values():
            if isinstance(m, StorageModule) and m.resource_type not in self._storage_cache:
                self._storage_cache[m.resource_type] = m

    def get_storage(self, rtype) -> Optional[StorageModule]:
        return self._storage_cache.get(rtype)

    def get_all_modules(self) -> list:
        return list(self.module_grid.values())

    def get_modules_of_type(self, mtype) -> list:
        return [m for m in self.module_grid.values()
                if m.module_type == mtype and m.is_functional]

    def get_central_module(self) -> Optional[CentralModule]:
        return self.module_grid.get((0, 0))

    def place_module(self, row, col, module):
        if (row, col) in self.module_grid:
            self.module_grid[(row, col)] = module
            self._rebuild_storage_cache()

    def remove_module(self, row, col):
        if (row, col) in self.module_grid and (row, col) != (0, 0):
            self.module_grid[(row, col)] = EmptySlot(self, row, col)
            self._rebuild_storage_cache()

    # ── Stats ─────────────────────────────────────────────
    @property
    def total_integrity(self):
        return sum(m.integrity for m in self.module_grid.values() if not m.destroyed)
    @property
    def max_total_integrity(self):
        return sum(m.max_integrity for m in self.module_grid.values())
    @property
    def damage_pct(self):
        if self.max_total_integrity == 0: return 0.0
        return (self.max_total_integrity - self.total_integrity) / self.max_total_integrity
    @property
    def energy_pct(self):
        central = self.get_central_module()
        st = self.get_storage("energy")
        cur = (central.energy_storage if central else 0) + (st.current if st else 0)
        cap = (central.energy_max    if central else 1)  + (st.capacity if st else 0)
        return cur / max(cap, 0.001)
    @property
    def storage_pct(self):
        sl = [m for m in self.module_grid.values() if isinstance(m, StorageModule)]
        if not sl: return 0.0
        return sum(m.current for m in sl) / max(sum(m.capacity for m in sl), 0.001)

    @property
    def is_destroyed(self):
        c = self.get_central_module()
        return c is None or c.destroyed

    # ── Collidable ────────────────────────────────────────
    def get_tiles(self) -> list:
        tiles = []
        for (dr, dc), mod in self.module_grid.items():
            if not mod.destroyed:
                rdx, rdy = self._rot(dr, dc)
                tiles.append((self.pos_x + rdx, self.pos_y + rdy,
                               self.sector_x, self.sector_y))
        return tiles

    def _rot(self, dr, dc):
        d = self.direction
        if d == 0: return  dc,  dr
        if d == 1: return -dr,  dc
        if d == 2: return -dc, -dr
        return dr, -dc

    # ── Destructible ──────────────────────────────────────
    @property
    def damage_pct(self):
        if self.max_total_integrity == 0: return 0.0
        return (self.max_total_integrity - self.total_integrity) / self.max_total_integrity

    def take_damage(self, amount, source):
        sx, sy = source if isinstance(source, tuple) else (self.pos_x, self.pos_y)
        mod = self._module_at(sx, sy)
        if mod: mod.take_damage(amount)
        self._enter_battle()

    def _module_at(self, wx, wy):
        for (dr, dc), mod in self.module_grid.items():
            rdx, rdy = self._rot(dr, dc)
            if self.pos_x + rdx == wx and self.pos_y + rdy == wy and not mod.destroyed:
                return mod
        return None

    # ── Battle ────────────────────────────────────────────
    def _enter_battle(self):
        self.in_battle = True; self.battle_timer = BATTLE_EXIT_TICKS

    def mark_as_target(self): self._enter_battle()

    # ── Update ────────────────────────────────────────────
    def update(self, game):
        if self.is_destroyed:
            self.alive = False
            for g in game.groups:
                if g.group_id == self.group_id: g.check_defeat(); break
            return

        if self.battle_timer > 0: self.battle_timer -= 1
        else: self.in_battle = False

        max_j = self.upgrades.get("jumps", 0)
        if self.jump_charges < max_j:
            if self.jump_timer > 0: self.jump_timer -= 1
            else: self.jump_charges += 1; self.jump_timer = JUMP_RECHARGE_TICKS

        for m in self.module_grid.values(): m.update(game)
        self.upgrade_queue.update(game)
        self.synth_queue.update(game)

        if self.build_queue:
            self.build_queue[0]["timer"] -= 1
            if self.build_queue[0]["timer"] <= 0:
                self._spawn_ship(self.build_queue.pop(0), game)

    def queue_ship(self, ship_type="basic"):
        self.build_queue.append({"timer": 300, "ship_type": ship_type})

    def _spawn_ship(self, item, game):
        from entities.ship import Ship
        ship = Ship(self.group_id, self.sector, self.pos,
                    ship_name=f"Ship_{self.group_id}")
        ship.move_by(0, 3)
        game.ships.append(ship)
        for g in game.groups:
            if g.group_id == self.group_id: g.add_ship(ship); break

    # ── Draw ──────────────────────────────────────────────
    def draw(self, surface, camera):
        import pygame
        from game_state import game
        tp = camera.tile_px
        for (dr, dc), mod in self.module_grid.items():
            rdx, rdy = self._rot(dr, dc)
            sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                            self.pos_x + rdx, self.pos_y + rdy)
            if not camera.on_screen(sx, sy, tp): continue
            mod.draw_tile(surface, sx, sy, tp, game)

    def to_dict(self):
        d = super().to_dict()
        d.update({"direction": self.direction, "upgrades": self.upgrades,
                  "in_battle": self.in_battle,
                  "modules": {str(k): v.to_dict() for k, v in self.module_grid.items()}})
        return d
