import random
import pygame
from config import *
from Asteroid import Asteroid

class Chunk:
    def __init__(self, cx, cy):
        self.cx = cx
        self.cy = cy
        self.asteroids = []

        for _ in range(random.randint(3, 10)):
            lx = random.randint(0, CHUNK_SIZE - 1)
            ly = random.randint(0, CHUNK_SIZE - 1)
            self.asteroids.append(Asteroid(lx, ly))

class World:
    def __init__(self):
        self.chunks = {}

    def get_chunk(self, cx, cy):
        key = (cx, cy)
        if key not in self.chunks:
            self.chunks[key] = Chunk(cx, cy)
        return self.chunks[key]

    def draw_grid(self, screen, camera, ship, cx, cy):
        base_gx = cx * CHUNK_SIZE
        base_gy = cy * CHUNK_SIZE

        ship_wx = ship.gx * BLOCK
        ship_wy = ship.gy * BLOCK

        # Líneas verticales
        for x in range(CHUNK_SIZE + 1):
            gx = base_gx + x
            wx = gx * BLOCK

            sx1, sy1 = camera.world_to_screen(wx, base_gy * BLOCK, ship_wx, ship_wy)
            sx2, sy2 = camera.world_to_screen(wx, (base_gy + CHUNK_SIZE) * BLOCK, ship_wx, ship_wy)

            pygame.draw.line(screen, GRID_COLOR, (sx1, sy1), (sx2, sy2), 1)

        # Líneas horizontales
        for y in range(CHUNK_SIZE + 1):
            gy = base_gy + y
            wy = gy * BLOCK

            sx1, sy1 = camera.world_to_screen(base_gx * BLOCK, wy, ship_wx, ship_wy)
            sx2, sy2 = camera.world_to_screen((base_gx + CHUNK_SIZE) * BLOCK, wy, ship_wx, ship_wy)

            pygame.draw.line(screen, GRID_COLOR, (sx1, sy1), (sx2, sy2), 1)
