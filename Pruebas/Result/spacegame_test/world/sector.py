"""
world/sector.py - Sector metadata. Content lives in game flat lists.
"""
from __future__ import annotations
import math

class Sector:
    def __init__(self, sx: int, sy: int):
        self.sx = sx
        self.sy = sy
        self.generated     = False
        self.asteroid_ids: list    = []
        self.black_hole_ids: list  = []
        self.sun_ids: list         = []
        self.shipyard_ids: list    = []

    def distance_from_center(self) -> float:
        return math.sqrt(self.sx**2 + self.sy**2)

    def to_dict(self):
        return {"sx": self.sx, "sy": self.sy, "generated": self.generated}

    @classmethod
    def from_dict(cls, data: dict):
        s = cls(data["sx"], data["sy"])
        s.generated = data.get("generated", False)
        return s
