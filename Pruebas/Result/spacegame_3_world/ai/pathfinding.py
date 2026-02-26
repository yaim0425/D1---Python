"""
ai/pathfinding.py - Basic pathfinding for enemy ships.
Uses simple Manhattan distance heuristic (sector + tile level).
"""
from __future__ import annotations

class Pathfinder:
    """
    Simple pathfinding used by AI to navigate between sectors.
    At the tile level, movement is always towards the target
    (Manhattan optimal for a grid with no impassable tiles).
    """

    @staticmethod
    def next_step(ship, target_sx: int, target_sy: int,
                  target_tx: int, target_ty: int) -> tuple:
        """
        Returns (dx, dy) for the next move step toward (target_sx/sy, target_tx/ty).
        Returns (0, 0) if already there.
        """
        from constants import POS_COUNT

        # Convert to absolute world coords for comparison
        ship_wx = ship.sector_x * POS_COUNT + ship.pos_x
        ship_wy = ship.sector_y * POS_COUNT + ship.pos_y
        tgt_wx  = target_sx    * POS_COUNT + target_tx
        tgt_wy  = target_sy    * POS_COUNT + target_ty

        diff_x = tgt_wx - ship_wx
        diff_y = tgt_wy - ship_wy

        if diff_x == 0 and diff_y == 0:
            return (0, 0)

        # Move along the larger axis first
        if abs(diff_x) >= abs(diff_y):
            return (1 if diff_x > 0 else -1, 0)
        else:
            return (0, 1 if diff_y > 0 else -1)

    @staticmethod
    def manhattan_distance(ship, target) -> int:
        from constants import POS_COUNT
        wx1 = ship.sector_x   * POS_COUNT + ship.pos_x
        wy1 = ship.sector_y   * POS_COUNT + ship.pos_y
        wx2 = target.sector_x * POS_COUNT + target.pos_x
        wy2 = target.sector_y * POS_COUNT + target.pos_y
        return abs(wx1 - wx2) + abs(wy1 - wy2)
