"""
entities/explosion.py - Explosion expanding in diamond shape, damages all entities.
"""
from __future__ import annotations
from entities.entity import Entity

class Explosion(Entity):
    EXPAND_TICKS = 3

    def __init__(self, group_id, sector, pos, power=1, radius=1):
        super().__init__(group_id, sector, pos)
        self.power          = max(0, power)
        self.radius         = max(0, radius)
        self.current_radius = 0
        self._expand_timer  = self.EXPAND_TICKS
        self._done          = False
        self._hit_tiles: set  = set()
        self._render: list    = []   # (wx, wy, alpha)

    def update(self, game):
        if self._done: self.alive = False; return
        self._expand_timer -= 1
        if self._expand_timer > 0: return
        self._expand_timer = self.EXPAND_TICKS
        self.current_radius += 1
        if self.current_radius > self.radius: self._done = True; return

        r = self.current_radius
        ring = []
        for dr in range(-r, r+1):
            dc_max = r - abs(dr)
            for dc in ([-dc_max, dc_max] if dc_max != 0 else [0]):
                ring.append((self.pos_x + dc, self.pos_y + dr))

        dmg = max(0, self.power - self.current_radius + 1)
        for wx, wy in ring:
            if (wx, wy) in self._hit_tiles: continue
            self._hit_tiles.add((wx, wy))
            self._render.append((wx, wy, 220))
            if dmg > 0: self._damage_at(wx, wy, dmg, game)

    def _damage_at(self, wx, wy, dmg, game):
        if game is None: return
        for ent in game.ships + game.shipyards + game.asteroids:
            if not ent.alive: continue
            for tx, ty, sx, sy in ent.get_tiles():
                if sx == self.sector_x and sy == self.sector_y and tx == wx and ty == wy:
                    ent.take_damage(dmg, (wx, wy))

    def draw(self, surface, camera):
        import pygame
        tp = camera.tile_px
        new_render = []
        for wx, wy, alpha in self._render:
            alpha = max(0, alpha - 10)
            if alpha == 0: continue
            new_render.append((wx, wy, alpha))
            sx, sy = camera.world_to_screen(self.sector_x, self.sector_y, wx, wy)
            if not camera.on_screen(sx, sy, tp): continue
            s = pygame.Surface((tp, tp), pygame.SRCALPHA)
            g = min(255, int(120 * alpha / 220))
            s.fill((255, g, 0, alpha))
            surface.blit(s, (sx, sy))
        self._render = new_render
