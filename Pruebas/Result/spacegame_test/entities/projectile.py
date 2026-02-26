"""
entities/projectile.py - Bullets, plasma bullets, missiles, mines, probes.
All use the same distance-decay / collision model.
"""
from __future__ import annotations
from entities.entity import Entity, IDestructible

class Projectile(Entity, IDestructible):
    def __init__(self, group_id, sector, pos, direction, max_dist, damage, source):
        super().__init__(group_id, sector, pos)
        self.direction      = direction
        self.max_distance   = max_dist
        self.damage         = damage
        self.source_entity  = source
        self.dist_traveled  = 0
        self.integrity      = 1.0

    @property
    def is_destroyed(self): return not self.alive

    def take_damage(self, amount, source):
        self.integrity -= amount
        if self.integrity <= 0: self.alive = False

    def get_tiles(self):
        return [(self.pos_x, self.pos_y, self.sector_x, self.sector_y)]

    def _advance(self) -> bool:
        from constants import DIR_DELTA
        dx, dy = DIR_DELTA[self.direction]
        self.move_by(dx, dy)
        self.dist_traveled += 1
        return self.dist_traveled < self.max_distance


class Bullet(Projectile):
    MOVE_TICKS = 2
    def __init__(self, group_id, sector, pos, direction, max_dist, damage, source):
        super().__init__(group_id, sector, pos, direction, max_dist, damage, source)
        self._timer = self.MOVE_TICKS

    def update(self, game):
        if not self.alive: return
        self._timer -= 1
        if self._timer > 0: return
        self._timer = self.MOVE_TICKS
        if not self._advance(): self.alive = False; return
        self._check_hit(game)

    def _check_hit(self, game):
        for ent in game.ships + game.shipyards + game.asteroids:
            if not ent.alive: continue
            if hasattr(ent, "group_id") and ent.group_id == self.group_id: continue
            for tx, ty, sx, sy in ent.get_tiles():
                if sx == self.sector_x and sy == self.sector_y \
                   and tx == self.pos_x and ty == self.pos_y:
                    ent.take_damage(self.damage, (tx, ty))
                    self.alive = False; return

    def draw(self, surface, camera):
        import pygame
        sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                        self.pos_x, self.pos_y)
        tp = camera.tile_px
        r  = max(2, tp // 4)
        pygame.draw.circle(surface, (255, 220, 60),
                           (sx + tp//2, sy + tp//2), r)


class PlasmaBullet(Bullet):
    def draw(self, surface, camera):
        import pygame
        sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                        self.pos_x, self.pos_y)
        tp = camera.tile_px
        r  = max(2, tp // 3)
        pygame.draw.circle(surface, (220, 80, 255),
                           (sx + tp//2, sy + tp//2), r)


class Missile(Projectile):
    MOVE_TICKS = 3
    def __init__(self, group_id, sector, pos, direction, max_dist,
                 damage, source, explosive_power=0):
        super().__init__(group_id, sector, pos, direction, max_dist, damage, source)
        self.explosive_power = explosive_power
        self._timer = self.MOVE_TICKS

    def update(self, game):
        if not self.alive: return
        self._timer -= 1
        if self._timer > 0: return
        self._timer = self.MOVE_TICKS
        if not self._advance(): self._explode(game); return
        self._check_hit(game)

    def _check_hit(self, game):
        for ent in game.ships + game.shipyards + game.asteroids:
            if not ent.alive: continue
            if hasattr(ent, "group_id") and ent.group_id == self.group_id: continue
            for tx, ty, sx, sy in ent.get_tiles():
                if sx == self.sector_x and sy == self.sector_y \
                   and tx == self.pos_x and ty == self.pos_y:
                    self._explode(game); return

    def _explode(self, game):
        self.alive = False
        from entities.explosion import Explosion
        game.explosions.append(
            Explosion(self.group_id, self.sector, self.pos,
                      power=self.explosive_power, radius=self.explosive_power))

    def draw(self, surface, camera):
        import pygame
        sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                        self.pos_x, self.pos_y)
        tp = camera.tile_px
        r  = max(3, tp // 3)
        cx, cy = sx + tp//2, sy + tp//2
        pygame.draw.circle(surface, (255, 120, 20), (cx, cy), r)
        pygame.draw.circle(surface, (255, 200, 80), (cx, cy), r//2)


class Mine(Projectile):
    def __init__(self, group_id, sector, pos, direction, explosive_power=0):
        super().__init__(group_id, sector, pos, direction, 0, 0.0, None)
        self.explosive_power = explosive_power
        self.armed     = False
        self._arm_timer = 60

    def update(self, game):
        if not self.alive: return
        if self._arm_timer > 0: self._arm_timer -= 1
        else: self.armed = True
        if self.armed: self._check_trigger(game)

    def _check_trigger(self, game):
        if game is None: return
        from constants import DIR_DELTA
        for dx, dy in DIR_DELTA.values():
            cx, cy = self.pos_x + dx, self.pos_y + dy
            for ent in game.ships + game.shipyards:
                if not ent.alive or ent.group_id == self.group_id: continue
                for tx, ty, sx, sy in ent.get_tiles():
                    if sx == self.sector_x and sy == self.sector_y \
                       and tx == cx and ty == cy:
                        self._explode(game); return

    def _explode(self, game):
        self.alive = False
        from entities.explosion import Explosion
        game.explosions.append(
            Explosion(self.group_id, self.sector, self.pos,
                      power=self.explosive_power, radius=self.explosive_power))

    def draw(self, surface, camera):
        import pygame
        sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                        self.pos_x, self.pos_y)
        tp   = camera.tile_px
        size = max(2, tp // 4)
        cx, cy = sx + tp//2, sy + tp//2
        col = (200,40,40) if self.armed else (150,150,40)
        pygame.draw.rect(surface, col,
                         pygame.Rect(cx-size, cy-size, size*2, size*2))


class Probe(Entity, IDestructible):
    def __init__(self, group_id, sector, pos, parent_ship):
        super().__init__(group_id, sector, pos)
        self.parent_ship = parent_ship
        self.integrity   = 5.0
        self.max_integrity = 5.0
        self._visibility_range = 3

    @property
    def is_destroyed(self): return not self.alive

    def take_damage(self, amount, source):
        self.integrity = max(0.0, self.integrity - amount)
        if self.integrity <= 0:
            self.alive = False
            if self.parent_ship and hasattr(self.parent_ship, "on_probe_destroyed"):
                self.parent_ship.on_probe_destroyed(self)

    def get_tiles(self):
        return [(self.pos_x, self.pos_y, self.sector_x, self.sector_y)]

    def update(self, game): pass   # stationary

    def draw(self, surface, camera):
        import pygame
        sx, sy = camera.world_to_screen(self.sector_x, self.sector_y,
                                        self.pos_x, self.pos_y)
        tp = camera.tile_px
        r  = max(2, tp // 3)
        pygame.draw.circle(surface, (40, 200, 200),
                           (sx + tp//2, sy + tp//2), r)
        pygame.draw.circle(surface, (20, 100, 100),
                           (sx + tp//2, sy + tp//2), r, 1)
