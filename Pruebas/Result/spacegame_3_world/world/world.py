"""
world/world.py - World generation and management.
Toroidal 199x199 sector map. Content generated on demand, deterministically.
"""
from __future__ import annotations
import random, math
from world.sector import Sector
from world.gravity import GravitySystem
from world.asteroid import Asteroid, BlackHole, Sun
from constants import (
    SECTOR_MIN, SECTOR_MAX, POS_MIN, POS_MAX,
    SECTOR_00_AST_MIN, SECTOR_00_AST_MAX,
    GROUP_NATURE, GROUP_PLAYER, GROUP_ENEMY_BASE
)

class World:
    def __init__(self, seed: int, difficulty: str = "medium"):
        self.seed       = seed
        self.difficulty = difficulty
        self.gravity    = GravitySystem()
        self._sectors: dict = {}

    # ── Sector access ─────────────────────────────────────
    def get_sector(self, sx: int, sy: int) -> Sector:
        key = (sx, sy)
        if key not in self._sectors:
            self._sectors[key] = Sector(sx, sy)
        return self._sectors[key]

    def ensure_generated(self, sx: int, sy: int, game):
        sec = self.get_sector(sx, sy)
        if not sec.generated:
            sec.generated = True
            self._generate(sec, game)

    # ── Generation ────────────────────────────────────────
    def _generate(self, sec: Sector, game):
        sx, sy = sec.sx, sec.sy
        # Per-sector RNG seeded from world seed + coords (deterministic)
        rng = random.Random(self.seed ^ (sx * 73856093) ^ (sy * 19349663))

        dist  = sec.distance_from_center()
        base  = rng.randint(SECTOR_00_AST_MIN, SECTOR_00_AST_MAX)
        count = base if (sx == 0 and sy == 0) else min(500, int(base * max(1.0, dist * 0.5)))

        placed = set()
        for i in range(count):
            atype    = rng.choice(Asteroid.TYPES)
            w        = rng.randint(1, 4)
            h        = rng.randint(1, 3)
            movement = rng.choice(Asteroid.MOVES)
            ax = rng.randint(POS_MIN + 5, POS_MAX - 5)
            ay = rng.randint(POS_MIN + 5, POS_MAX - 5)
            if (ax, ay) in placed: continue
            placed.add((ax, ay))
            aseed = self.seed ^ (sx * 1000 + sy * 100 + i)
            ast   = Asteroid(GROUP_NATURE, (sx, sy), (ax, ay),
                             atype, (w, h), movement, aseed)
            game.asteroids.append(ast)
            sec.asteroid_ids.append(ast.entity_id)

        # Black hole (distant sectors only, rare)
        if dist > 20 and rng.random() < 0.05:
            bx  = rng.randint(POS_MIN + 10, POS_MAX - 10)
            by  = rng.randint(POS_MIN + 10, POS_MAX - 10)
            sz  = rng.randint(1, 3)
            bh  = BlackHole(GROUP_NATURE, (sx, sy), (bx, by), sz,
                            self.seed ^ sx ^ sy)
            game.black_holes.append(bh)
            sec.black_hole_ids.append(bh.entity_id)
            self.gravity.mark_dirty((sx, sy))

        # Sun (near-centre sectors, rare)
        if dist < 30 and rng.random() < 0.08:
            sunx = rng.randint(POS_MIN + 15, POS_MAX - 15)
            suny = rng.randint(POS_MIN + 15, POS_MAX - 15)
            sz   = rng.randint(5, 10)
            sun  = Sun(GROUP_NATURE, (sx, sy), (sunx, suny), sz,
                       self.seed ^ sx ^ sy ^ 1)
            game.suns.append(sun)
            sec.sun_ids.append(sun.entity_id)
            self.gravity.mark_dirty((sx, sy))

    # ── Group/shipyard setup ──────────────────────────────
    def setup_groups(self, game):
        from entities.group import Group
        from entities.ship import Ship
        from entities.shipyard import Shipyard

        # Nature
        game.groups.append(Group(GROUP_NATURE, "Nature"))

        # Player
        player_group = Group(GROUP_PLAYER, "Player")
        player_sy    = Shipyard(GROUP_PLAYER, (0, 0), (0, 0),
                                difficulty=game.difficulty)
        game.shipyards.append(player_sy)
        player_group.add_shipyard(player_sy)
        game.groups.append(player_group)

        # Player's starting ship
        player_ship = Ship(GROUP_PLAYER, (0, 0), (0, 4),
                           ship_name=game.ship_name)
        game.ships.append(player_ship)
        player_group.add_ship(player_ship)

        # Enemies
        rng = random.Random(game.seed + 999)
        diff = game.difficulty
        if diff in ("very_easy", "easy", "medium"):
            self._spawn_enemy(0, rng, game)
        elif diff == "hard":
            for i in range(3): self._spawn_enemy(i, rng, game)
        else:  # very_hard
            enemy_groups = []
            for i in range(5):
                eg = self._spawn_enemy(i, rng, game)
                enemy_groups.append(eg)
            # Director AI coordinates all enemy groups
            from ai.enemy_ai import DirectorAI
            director = DirectorAI(enemy_groups)
            for eg in enemy_groups: eg.ai.director = director

    def _spawn_enemy(self, idx: int, rng: random.Random, game):
        from entities.group import Group
        from entities.shipyard import Shipyard
        from ai.enemy_ai import EnemyAI

        gid = GROUP_ENEMY_BASE + idx
        ex  = rng.randint(30, SECTOR_MAX)
        ey  = rng.randint(30, SECTOR_MAX)
        if rng.random() < 0.5: ex = -ex
        if rng.random() < 0.5: ey = -ey
        ep_x = rng.randint(POS_MIN + 10, POS_MAX - 10)
        ep_y = rng.randint(POS_MIN + 10, POS_MAX - 10)

        grp  = Group(gid, f"Enemy_{idx}")
        sy   = Shipyard(gid, (ex, ey), (ep_x, ep_y),
                        difficulty=game.difficulty)
        game.shipyards.append(sy)
        grp.add_shipyard(sy)
        grp.ai = EnemyAI(grp, game.difficulty)
        game.groups.append(grp)
        return grp

    # ── Update ────────────────────────────────────────────
    def update(self, game):
        self.gravity.update(game)

        # Ensure 3×3 area around controlled entity is generated
        e = game.controlled_entity
        if e:
            span = SECTOR_MAX - SECTOR_MIN + 1
            for dsx in range(-1, 2):
                for dsy in range(-1, 2):
                    sx = SECTOR_MIN + (e.sector_x + dsx - SECTOR_MIN) % span
                    sy = SECTOR_MIN + (e.sector_y + dsy - SECTOR_MIN) % span
                    self.ensure_generated(sx, sy, game)
