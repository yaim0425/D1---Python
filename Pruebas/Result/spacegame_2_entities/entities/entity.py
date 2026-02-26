"""
entities/entity.py - Abstract base class and interfaces for all game entities.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, TYPE_CHECKING
if TYPE_CHECKING:
    import pygame
    from game_state import GameState

# ── Interfaces ────────────────────────────────────────────
class IRenderable(ABC):
    @abstractmethod
    def draw(self, surface, camera) -> None: ...

class IUpdatable(ABC):
    @abstractmethod
    def update(self, game) -> None: ...

class IDestructible(ABC):
    @abstractmethod
    def take_damage(self, amount: float, source) -> None: ...
    @property
    @abstractmethod
    def is_destroyed(self) -> bool: ...

class ICollidable(ABC):
    @abstractmethod
    def get_tiles(self) -> list: ...

# ── Abstract entity ───────────────────────────────────────
class Entity(IRenderable, IUpdatable, ABC):
    _id_counter = 0

    def __init__(self, group_id: int, sector: tuple, pos: tuple):
        Entity._id_counter += 1
        self.entity_id: int   = Entity._id_counter
        self.group_id:  int   = group_id
        self.sector_x:  int   = sector[0]
        self.sector_y:  int   = sector[1]
        self.pos_x:     int   = pos[0]
        self.pos_y:     int   = pos[1]
        self.alive:     bool  = True
        self.visible_to: set  = set()

    # ── Helpers ───────────────────────────────────────────
    def move_by(self, dx: int, dy: int):
        from constants import POS_MIN, POS_MAX, SECTOR_MIN, SECTOR_MAX, WRAP_THRESHOLD
        self.pos_x += dx
        self.pos_y += dy
        span = POS_MAX - POS_MIN + 1
        sspan = SECTOR_MAX - SECTOR_MIN + 1
        if self.pos_x >= WRAP_THRESHOLD:
            self.pos_x -= span; self.sector_x += 1
        elif self.pos_x <= -WRAP_THRESHOLD:
            self.pos_x += span; self.sector_x -= 1
        if self.pos_y >= WRAP_THRESHOLD:
            self.pos_y -= span; self.sector_y += 1
        elif self.pos_y <= -WRAP_THRESHOLD:
            self.pos_y += span; self.sector_y -= 1
        self.sector_x = SECTOR_MIN + (self.sector_x - SECTOR_MIN) % sspan
        self.sector_y = SECTOR_MIN + (self.sector_y - SECTOR_MIN) % sspan

    @property
    def sector(self): return (self.sector_x, self.sector_y)
    @property
    def pos(self):    return (self.pos_x, self.pos_y)

    def destroy(self): self.alive = False

    def to_dict(self) -> dict:
        return {"entity_id": self.entity_id, "group_id": self.group_id,
                "sector_x": self.sector_x, "sector_y": self.sector_y,
                "pos_x": self.pos_x, "pos_y": self.pos_y}

    @abstractmethod
    def update(self, game) -> None: ...
    @abstractmethod
    def draw(self, surface, camera) -> None: ...
