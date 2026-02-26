"""
entities/group.py - Faction groups: Nature, Player, Enemy_n.
"""
from __future__ import annotations
from constants import GROUP_NATURE

class Group:
    def __init__(self, group_id: int, name: str):
        self.group_id: int  = group_id
        self.name:     str  = name
        self.ships:     list = []
        self.shipyards: list = []
        self.probes:    list = []
        self.mines:     list = []
        self.defeated:  bool = False
        self.ai = None

    def add_ship(self, ship):       self.ships.append(ship)
    def remove_ship(self, ship):
        if ship in self.ships: self.ships.remove(ship)
    def add_shipyard(self, sy):     self.shipyards.append(sy)

    def controllable_entities(self) -> list:
        return [e for e in self.ships + self.shipyards if e.alive]

    def check_defeat(self):
        if self.group_id == GROUP_NATURE: return
        if all(not sy.alive for sy in self.shipyards):
            self.defeated = True
            for ship in self.ships: ship.ai_active = False

    def update(self, game):
        if self.ai: self.ai.update(game)

    def to_dict(self):
        return {"group_id": self.group_id, "name": self.name, "defeated": self.defeated}

    @classmethod
    def from_dict(cls, data: dict):
        g = cls(data["group_id"], data["name"])
        g.defeated = data.get("defeated", False)
        return g
