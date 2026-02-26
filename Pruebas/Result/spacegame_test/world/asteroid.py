"""
world/asteroid.py - Asteroids, Black Holes, Suns.
Asteroids: 3 types (metals/metalloids/nonmetals), 4 movement patterns,
irregular pixel shape generated from seed.
"""
from __future__ import annotations
import math
from entities.entity import Entity, IDestructible, ICollidable

class Asteroid(Entity, IDestructible, ICollidable):
    TYPES = ["metals", "metalloids", "nonmetals"]
    MOVES = ["none", "circle", "square", "ellipse"]

    def __init__(self, group_id, sector, pos,
                 atype: str, size: tuple, movement: str, seed: int,
                 integrity: float = None):
        super().__init__(group_id, sector, pos)
        self.atype    = atype
        self.width    = max(1, size[0])
        self.height   = max(1, size[1])
        self.movement = movement
        self.seed     = seed

        self.max_integrity = float(self.width * self.height * 10)
        self.integrity     = float(integrity) if integrity else self.max_integrity

        self._move_tick = 0
        self._origin_pos    = pos
        self._origin_sector = sector
        self._phase = float(seed % 360)

        self._shape   = self._build_shape()   # list of (dr, dc)
        self.resources = self._calc_resources()

    # ── Shape ─────────────────────────────────────────────
    def _build_shape(self):
        import random
        rng = random.Random(self.seed)
        offsets = []
        hr = self.height // 2
        hc = self.width  // 2
        for r in range(self.height):
            for c in range(self.width):
                if rng.random() > 0.15:
                    offsets.append((r - hr, c - hc))
        if not offsets:
            offsets = [(0, 0)]
        return offsets

    def _calc_resources(self):
        base = len(self._shape) * 2
        if self.atype == "metals":
            return {"metals": base, "metalloids": base//5, "nonmetals": base//10}
        elif self.atype == "metalloids":
            return {"metals": base//5, "metalloids": base, "nonmetals": base//5}
        else:
            return {"metals": base//10, "metalloids": base//5, "nonmetals": base}

    # ── IDestructible ─────────────────────────────────────
    @property
    def is_destroyed(self): return self.integrity <= 0

    def take_damage(self, amount, source):
        self.integrity = max(0.0, self.integrity - amount)
        if self.is_destroyed: self.alive = False

    # ── ICollidable ───────────────────────────────────────
    def get_tiles(self):
        return [(self.pos_x + dc, self.pos_y + dr,
                 self.sector_x,   self.sector_y)
                for dr, dc in self._shape]

    # ── Movement ──────────────────────────────────────────
    def update(self, game):
        if not self.alive or self.movement == "none": return
        self._move_tick += 1
        period = 240
        t = (self._move_tick + self._phase) / period * math.pi * 2
        ox, oy = self._origin_pos
        R = 5

        if self.movement == "circle":
            nx = int(ox + R * math.cos(t))
            ny = int(oy + R * math.sin(t))
        elif self.movement == "ellipse":
            nx = int(ox + R * 1.5 * math.cos(t))
            ny = int(oy + R * 0.7 * math.sin(t))
        elif self.movement == "square":
            p = (t % (math.pi * 2)) / (math.pi * 2)
            if   p < 0.25: nx = int(ox - R + 2*R*(p/0.25));       ny = int(oy - R)
            elif p < 0.50: nx = int(ox + R);                       ny = int(oy - R + 2*R*((p-0.25)/0.25))
            elif p < 0.75: nx = int(ox + R - 2*R*((p-0.50)/0.25));ny = int(oy + R)
            else:          nx = int(ox - R);                       ny = int(oy + R - 2*R*((p-0.75)/0.25))
        else: return

        dx = nx - self.pos_x
        dy = ny - self.pos_y
        if dx or dy: self.move_by(dx, dy)

    # ── Draw ──────────────────────────────────────────────
    def draw(self, surface, camera):
        import pygame
        tp   = camera.tile_px
        frac = self.integrity / max(self.max_integrity, 1)
        if   self.atype == "metals":      base = (180, 140, 100)
        elif self.atype == "metalloids":  base = (140, 160, 100)
        else:                             base = (120, 120, 180)
        dim   = int(55 + 200 * frac)
        color = tuple(min(255, c * dim // 255) for c in base)

        for dr, dc in self._shape:
            sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                            self.pos_x + dc, self.pos_y + dr)
            if not camera.on_screen(sx, sy, tp): continue
            rect = pygame.Rect(sx, sy, tp, tp)
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, (55, 45, 35), rect, 1)

    def to_dict(self):
        d = super().to_dict()
        d.update({"atype": self.atype, "width": self.width, "height": self.height,
                  "movement": self.movement, "seed": self.seed,
                  "integrity": self.integrity})
        return d


class BlackHole(Entity, IDestructible, ICollidable):
    def __init__(self, group_id, sector, pos, size: int, seed: int):
        super().__init__(group_id, sector, pos)
        from constants import BLACK_HOLE_MIN_INTEGRITY
        self.size = max(1, size)
        self.seed = seed
        self.max_integrity = float(BLACK_HOLE_MIN_INTEGRITY * self.size)
        self.integrity     = self.max_integrity

    @property
    def is_destroyed(self): return self.integrity <= 0
    @property
    def gravity(self) -> float: return self.integrity / 1_000_000.0

    def take_damage(self, amount, source):
        self.integrity = max(0.0, self.integrity - amount)
        if self.is_destroyed: self.alive = False

    def get_tiles(self):
        return [(self.pos_x + dc, self.pos_y + dr,
                 self.sector_x, self.sector_y)
                for dr in range(self.size)
                for dc in range(self.size)]

    def update(self, game): pass

    def draw(self, surface, camera):
        import pygame
        tp = camera.tile_px
        for dr in range(self.size):
            for dc in range(self.size):
                sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                                self.pos_x+dc, self.pos_y+dr)
                if not camera.on_screen(sx, sy, tp): continue
                rect = pygame.Rect(sx, sy, tp, tp)
                pygame.draw.rect(surface, (8, 0, 18), rect)
                pygame.draw.rect(surface, (90, 0, 140), rect, 1)

    def to_dict(self):
        d = super().to_dict()
        d.update({"size": self.size, "seed": self.seed, "integrity": self.integrity})
        return d


class Sun(Entity, IDestructible, ICollidable):
    def __init__(self, group_id, sector, pos, size: int, seed: int):
        super().__init__(group_id, sector, pos)
        from constants import SUN_MIN_INTEGRITY
        self.size = max(5, size)
        self.seed = seed
        self.max_integrity = float(SUN_MIN_INTEGRITY * self.size)
        self.integrity     = self.max_integrity

    @property
    def is_destroyed(self): return self.integrity <= 0
    @property
    def gravity(self) -> float: return self.integrity / 1000.0

    def take_damage(self, amount, source):
        self.integrity = max(0.0, self.integrity - amount)
        if self.is_destroyed: self.alive = False

    def get_tiles(self):
        return [(self.pos_x + dc, self.pos_y + dr,
                 self.sector_x, self.sector_y)
                for dr in range(self.size)
                for dc in range(self.size)]

    def update(self, game): pass

    def draw(self, surface, camera):
        import pygame
        tp = camera.tile_px
        half = self.size // 2
        for dr in range(self.size):
            for dc in range(self.size):
                sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                                self.pos_x+dc, self.pos_y+dr)
                if not camera.on_screen(sx, sy, tp): continue
                dist = abs(dr - half) + abs(dc - half)
                frac = 1.0 - dist / max(self.size, 1)
                r = min(255, int(180 + 75 * frac))
                g = min(255, int(80  + 80 * frac))
                rect = pygame.Rect(sx, sy, tp, tp)
                pygame.draw.rect(surface, (r, g, 15), rect)
                pygame.draw.rect(surface, (255, 200, 80), rect, 1)

    def to_dict(self):
        d = super().to_dict()
        d.update({"size": self.size, "seed": self.seed, "integrity": self.integrity})
        return d
