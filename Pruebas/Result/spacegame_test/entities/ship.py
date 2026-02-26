"""
entities/ship.py - Ship entity. Grid of modules, movement with 90° rotation,
battle state, shields, jumps.
"""
from __future__ import annotations
from typing import Optional
from entities.entity import Entity, IDestructible, ICollidable
from modules.module_base import (
    ModuleBase, ModuleType, CentralModule, EmptySlot, StorageModule, create_module
)
from modules.upgrade import UpgradeQueue, SynthesisQueue
from constants import (
    SHIP_SHAPE, UPGRADE_DEFAULTS, SHIP_MOVE_TICKS,
    BATTLE_EXIT_TICKS, SHIELD_REPAIR_DELAY, JUMP_RECHARGE_TICKS,
    DIR_UP, DIR_DELTA, GROUP_PLAYER
)

class Ship(Entity, IDestructible, ICollidable):
    def __init__(self, group_id, sector, pos, ship_name="Ship", upgrades=None):
        super().__init__(group_id, sector, pos)
        self.ship_name  = ship_name
        self.direction  = DIR_UP
        self.upgrades   = dict(upgrades or UPGRADE_DEFAULTS)

        self.module_grid: dict = {}   # (dr,dc) -> ModuleBase
        self._init_modules()
        self._storage_cache: dict = {}
        self._rebuild_storage_cache()

        self.upgrade_queue = UpgradeQueue(self)
        self.synth_queue   = SynthesisQueue(self)

        self.move_timer   = 0
        self.pending_move = None      # (dx, dy, desired_dir)

        self.jump_charges = 0
        self.jump_timer   = 0

        self.in_battle      = False
        self.battle_timer   = 0
        self.shield_repair_timer = 0

        self.shields: list = []
        self.ai_active     = (group_id != GROUP_PLAYER)
        self.ai_controller = None
        self._visibility_range = UPGRADE_DEFAULTS["surveillance"]

    # ── Module grid ───────────────────────────────────────
    def _init_modules(self):
        shape = SHIP_SHAPE
        rows, cols = len(shape), len(shape[0])
        cr, cc = rows // 2, cols // 2
        for r, row in enumerate(shape):
            for c, cell in enumerate(row):
                dr, dc = r - cr, c - cc
                if cell == 'X':
                    self.module_grid[(dr, dc)] = CentralModule(self, dr, dc)
                elif cell == 1:
                    self.module_grid[(dr, dc)] = EmptySlot(self, dr, dc)

    def get_central_module(self) -> Optional[CentralModule]:
        return self.module_grid.get((0, 0))

    def get_all_modules(self) -> list:
        return list(self.module_grid.values())

    def get_modules_of_type(self, mtype: str) -> list:
        return [m for m in self.module_grid.values()
                if m.module_type == mtype and m.is_functional]

    def place_module(self, row, col, module):
        if (row, col) in self.module_grid:
            self.module_grid[(row, col)] = module
            self._rebuild_storage_cache()

    def remove_module(self, row, col):
        if (row, col) in self.module_grid and (row, col) != (0, 0):
            self.module_grid[(row, col)] = EmptySlot(self, row, col)
            self._rebuild_storage_cache()

    def _rebuild_storage_cache(self):
        self._storage_cache = {}
        for m in self.module_grid.values():
            if isinstance(m, StorageModule) and m.resource_type not in self._storage_cache:
                self._storage_cache[m.resource_type] = m

    def get_storage(self, rtype: str) -> Optional[StorageModule]:
        return self._storage_cache.get(rtype)

    # ── Stats ─────────────────────────────────────────────
    @property
    def total_integrity(self) -> float:
        return sum(m.integrity for m in self.module_grid.values() if not m.destroyed)
    @property
    def max_total_integrity(self) -> float:
        return sum(m.max_integrity for m in self.module_grid.values())
    @property
    def damage_pct(self) -> float:
        if self.max_total_integrity == 0: return 0.0
        return (self.max_total_integrity - self.total_integrity) / self.max_total_integrity
    @property
    def energy_pct(self) -> float:
        central = self.get_central_module()
        st = self.get_storage("energy")
        cur = (central.energy_storage if central else 0) + (st.current if st else 0)
        cap = (central.energy_max if central else 1)  + (st.capacity if st else 0)
        return cur / max(cap, 0.001)
    @property
    def storage_pct(self) -> float:
        sl = [m for m in self.module_grid.values() if isinstance(m, StorageModule)]
        if not sl: return 0.0
        tc = sum(m.capacity for m in sl); cur = sum(m.current for m in sl)
        return cur / max(tc, 0.001)
    @property
    def is_destroyed(self) -> bool:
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
        if d == 0: return  dc,  dr    # UP
        if d == 1: return -dr,  dc    # RIGHT
        if d == 2: return -dc, -dr    # DOWN
        return dr, -dc                # LEFT

    # ── Destructible ──────────────────────────────────────
    def take_damage(self, amount: float, source):
        sx, sy = source if isinstance(source, tuple) else (self.pos_x, self.pos_y)
        mod = self._module_at(sx, sy)
        if mod: mod.take_damage(amount)
        self._enter_battle()

    def _module_at(self, wx, wy) -> Optional[ModuleBase]:
        for (dr, dc), mod in self.module_grid.items():
            rdx, rdy = self._rot(dr, dc)
            if self.pos_x + rdx == wx and self.pos_y + rdy == wy and not mod.destroyed:
                return mod
        return None

    # ── Battle ────────────────────────────────────────────
    def _enter_battle(self):
        self.in_battle = True
        self.battle_timer = BATTLE_EXIT_TICKS
        self.shield_repair_timer = SHIELD_REPAIR_DELAY

    def mark_as_target(self): self._enter_battle()

    # ── Movement ──────────────────────────────────────────
    def request_move(self, dx: int, dy: int):
        if dx == 0 and dy == 0: return
        desired = self._dir_from_delta(dx, dy)
        if desired is not None:
            self.pending_move = (dx, dy, desired)

    def _dir_from_delta(self, dx, dy) -> Optional[int]:
        for d, (ddx, ddy) in DIR_DELTA.items():
            if ddx == dx and ddy == dy: return d
        return None

    def attempt_jump(self, game):
        if self.jump_charges > 0:
            from constants import SECTOR_MIN, SECTOR_MAX
            dx, dy = DIR_DELTA[self.direction]
            span = SECTOR_MAX - SECTOR_MIN + 1
            self.sector_x = SECTOR_MIN + (self.sector_x + dx - SECTOR_MIN) % span
            self.sector_y = SECTOR_MIN + (self.sector_y + dy - SECTOR_MIN) % span
            self.jump_charges -= 1

    # ── Update ────────────────────────────────────────────
    def update(self, game):
        if self.is_destroyed:
            self.alive = False; return

        if self.battle_timer > 0: self.battle_timer -= 1
        else: self.in_battle = False

        if self.shield_repair_timer > 0: self.shield_repair_timer -= 1

        max_j = self.upgrades.get("jumps", UPGRADE_DEFAULTS["jumps"])
        if self.jump_charges < max_j:
            if self.jump_timer > 0: self.jump_timer -= 1
            else: self.jump_charges += 1; self.jump_timer = JUMP_RECHARGE_TICKS

        # Movement / rotation
        if self.move_timer > 0:
            self.move_timer -= 1
        elif self.pending_move is not None:
            dx, dy, desired = self.pending_move
            if self.direction != desired:
                self.direction = desired
                self.move_timer = SHIP_MOVE_TICKS
                self._consume_energy(1.0)
            else:
                if self._consume_energy(1.0):
                    self.move_by(dx, dy)
                    self.move_timer = SHIP_MOVE_TICKS
                self.pending_move = None

        for m in self.module_grid.values(): m.update(game)
        self.upgrade_queue.update(game)
        self.synth_queue.update(game)
        self._update_visibility(game)

    def _consume_energy(self, amount: float) -> bool:
        central = self.get_central_module()
        if central and central.energy_storage >= amount:
            central.energy_storage -= amount; return True
        st = self.get_storage("energy")
        if st and st.current >= amount:
            st.withdraw(amount); return True
        return False

    def _update_visibility(self, game):
        surv = self.get_modules_of_type(ModuleType.SURVEILLANCE)
        if surv: self._visibility_range = max(m.range_tiles for m in surv)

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

        # Direction arrow dot
        fdx, fdy = DIR_DELTA[self.direction]
        fx, fy = camera.world_to_screen(self.sector_x, self.sector_y,
                                        self.pos_x + fdx, self.pos_y + fdy)
        r = max(2, tp // 5)
        pygame.draw.circle(surface, (255, 255, 0), (fx + tp//2, fy + tp//2), r)

    def to_dict(self):
        d = super().to_dict()
        d.update({"ship_name": self.ship_name, "direction": self.direction,
                  "upgrades": self.upgrades, "in_battle": self.in_battle,
                  "battle_timer": self.battle_timer, "jump_charges": self.jump_charges,
                  "modules": {str(k): v.to_dict() for k, v in self.module_grid.items()},
                  "upgrade_queue": self.upgrade_queue.to_dict()})
        return d
