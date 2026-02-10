import pygame
from config import *

class Asteroid:
    def __init__(self, lx, ly):
        self.lx = lx
        self.ly = ly

    def draw(self, screen, camera, ship, cx, cy):
        gx = cx * CHUNK_SIZE + self.lx
        gy = cy * CHUNK_SIZE + self.ly

        wx = gx * BLOCK
        wy = gy * BLOCK

        sx, sy = camera.world_to_screen(
            wx, wy,
            ship.gx * BLOCK,
            ship.gy * BLOCK
        )

        size = BLOCK * camera.zoom
        pygame.draw.rect(
            screen,
            ASTEROID_COLOR,
            pygame.Rect(sx, sy, size, size)
        )
