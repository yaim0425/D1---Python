"""
ai/enemy_ai.py - Enemy AI with 5 difficulty tiers.
Simulates neural-network behavior via probability weights + noise.
Also contains DirectorAI for Very Hard mode.
"""
from __future__ import annotations
import random
from abc import ABC, abstractmethod

class AIBase(ABC):
    @abstractmethod
    def update(self, game): ...
    @abstractmethod
    def decide_action(self, ship, game) -> dict: ...


class EnemyAI(AIBase):
    """
    Per-shipyard AI. Behavior modulated by difficulty parameters.
    Weights simulate the effect of a neural network without the overhead.
    """
    PARAMS = {
        "very_easy": {"error": 0.70, "aggression": 0.00, "attack_sight": False, "forget": 60,  "patrol": True},
        "easy":      {"error": 0.45, "aggression": 0.10, "attack_sight": False, "forget": -1,  "patrol": True},
        "medium":    {"error": 0.20, "aggression": 0.30, "attack_sight": True,  "forget": -1,  "patrol": True},
        "hard":      {"error": 0.08, "aggression": 0.65, "attack_sight": True,  "forget": -1,  "patrol": True},
        "very_hard": {"error": 0.00, "aggression": 1.00, "attack_sight": True,  "forget": -1,  "patrol": True},
    }

    def __init__(self, group, difficulty: str):
        self.group      = group
        self.difficulty = difficulty
        self.params     = self.PARAMS.get(difficulty, self.PARAMS["medium"])
        self._rng       = random.Random()
        self._patrol_tick = 0
        self._unseen_ticks = 0
        self.director   = None   # set by DirectorAI in very_hard

    # ── Public ────────────────────────────────────────────
    def update(self, game):
        if self.group.defeated: return
        for ship in self.group.ships:
            if ship.alive:
                action = self.decide_action(ship, game)
                self._execute(ship, action, game)
        # Periodically queue a new ship
        for sy in self.group.shipyards:
            if sy.alive and not sy.build_queue and self._rng.random() < 0.005:
                sy.queue_ship("basic")

    def decide_action(self, ship, game) -> dict:
        p = self.params
        # Random error: makes suboptimal decisions
        if self._rng.random() < p["error"]:
            return {"type": "idle"}

        player = self._find_player_ship(game)
        if player is None:
            return self._patrol(ship)

        same = (player.sector_x == ship.sector_x and
                player.sector_y == ship.sector_y)
        dist = (abs(player.pos_x - ship.pos_x) +
                abs(player.pos_y - ship.pos_y)) if same else 999

        # Battle or sight triggers aggression
        if ship.in_battle or (p["attack_sight"] and same):
            self._unseen_ticks = 0
            if dist <= 2:
                return {"type": "fire", "target": player}
            return {"type": "chase", "target": player}

        # Very easy: stop attacking after unseen for N ticks
        if p["forget"] > 0:
            self._unseen_ticks += 1
            if self._unseen_ticks > p["forget"]:
                return self._patrol(ship)

        if same and self._rng.random() < p["aggression"]:
            return {"type": "chase", "target": player}

        return self._patrol(ship)

    # ── Helpers ───────────────────────────────────────────
    def _patrol(self, ship) -> dict:
        self._patrol_tick += 1
        if self._patrol_tick % 40 == 0:
            d = (self._patrol_tick // 40) % 4
            return {"type": "move", "direction": d}
        return {"type": "idle"}

    def _find_player_ship(self, game):
        from constants import GROUP_PLAYER
        for s in game.ships:
            if s.group_id == GROUP_PLAYER and s.alive: return s
        return None

    def _execute(self, ship, action: dict, game):
        at = action.get("type", "idle")
        if at == "idle": return
        if at == "move":
            from constants import DIR_DELTA
            dx, dy = DIR_DELTA[action.get("direction", 0)]
            ship.request_move(dx, dy)
        elif at == "chase":
            t = action.get("target")
            if t: self._move_toward(ship, t)
        elif at == "fire":
            t = action.get("target")
            if t: self._fire_at(ship, t, game)
        elif at == "retreat":
            t = action.get("target")
            if t: self._move_away(ship, t)

    def _move_toward(self, ship, target):
        dx = (1 if target.pos_x > ship.pos_x else
             (-1 if target.pos_x < ship.pos_x else 0))
        dy = (1 if target.pos_y > ship.pos_y else
             (-1 if target.pos_y < ship.pos_y else 0))
        if dx: ship.request_move(dx, 0)
        elif dy: ship.request_move(0, dy)

    def _move_away(self, ship, threat):
        dx = -1 if threat.pos_x >= ship.pos_x else 1
        ship.request_move(dx, 0)

    def _fire_at(self, ship, target, game):
        from modules.module_base import ModuleType
        from constants import UPGRADE_DEFAULTS
        for cannon in ship.get_modules_of_type(ModuleType.CANNON):
            if cannon.fire(game):
                from entities.projectile import Bullet
                dist = ship.upgrades.get("shot_distance",
                                         UPGRADE_DEFAULTS["shot_distance"])
                b = Bullet(ship.group_id, ship.sector,
                           (ship.pos_x, ship.pos_y),
                           ship.direction, dist, 1.0, ship)
                game.projectiles.append(b)
                break


class DirectorAI(AIBase):
    """
    Very Hard only: coordinates all enemy AIs for maximum lethality.
    Sends coordinated assault waves every 120 ticks.
    """
    def __init__(self, groups: list):
        self.groups  = groups
        self._tick   = 0

    def update(self, game):
        self._tick += 1
        if self._tick % 120 == 0:
            # Simultaneous assault: mark all enemy ships as in-battle
            player_sy = self._find_player_sy(game)
            if player_sy:
                for grp in self.groups:
                    for ship in grp.ships:
                        if ship.alive: ship.mark_as_target()

    def decide_action(self, ship, game): return {"type": "idle"}

    def _find_player_sy(self, game):
        from constants import GROUP_PLAYER
        for sy in game.shipyards:
            if sy.group_id == GROUP_PLAYER and sy.alive: return sy
        return None
