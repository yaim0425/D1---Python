import pygame
import numpy as np
from config import *
from pos import Pos

class Ship:
    def __init__(self):
        # Posición en grilla global
        self.position = Pos()
        self.chunk = Pos()

        self.direction = DIR_UP
        self.tick_counter = 0

        # Forma base (mirando ARRIBA)
            self.base_shape = np.array([
                [0, 0, 1, 0, 0],
                [0, 1, 1, 1, 0],
                [1, 1, 1, 1, 1]
            ])

    # =============================
    # Rotaciones por matriz
    # =============================
    def get_shape(self):
        if self.direction == DIR_UP:
            return self.base_shape

        elif self.direction == DIR_RIGHT:
            return np.rot90(self.base_shape, -1)

        elif self.direction == DIR_DOWN:
            return np.rot90(self.base_shape, 2)

        elif self.direction == DIR_LEFT:
            return np.rot90(self.base_shape, 1)

    # =============================
    # Input (4 direcciones)
    # =============================
    def handle_input(self, keys):
        ctrl = keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]

        moving = False
        dx, dy = 0, 0

        if keys[pygame.K_s]:
            self.direction = DIR_DOWN
            dy = self.speed
            moving = True

        elif keys[pygame.K_d]:
            self.direction = DIR_RIGHT
            dx = self.speed
            moving = True

        elif keys[pygame.K_a]:
            self.direction = DIR_LEFT
            dx = -self.speed
            moving = True

        elif keys[pygame.K_w]:
            self.direction = DIR_UP
            dy = -self.speed
            moving = True

        # CTRL → solo rotar, no mover
        if ctrl or not moving:
            self.tick_counter = 0
            return

        # Avanza ticks
        self.tick_counter += 1

        # ¿Es momento de moverse?
        if self.tick_counter >= SHIP_MOVE_TICKS:
            self.gx += dx
            self.gy += dy
            self.tick_counter = 0

    # =============================
    # Dibujado alineado a grilla
    # =============================
    def draw(self, screen, camera):
        shape = self.get_shape()
        h, w = shape.shape

        # Centro lógico de la nave (en bloques)
        base_gx = self.gx
        base_gy = self.gy

        ship_wx = base_gx * BLOCK
        ship_wy = base_gy * BLOCK

        for y in range(h):
            for x in range(w):
                if shape[y, x]:
                    # Offset para centrar la matriz
                    gx = base_gx + x - w // 2
                    gy = base_gy + y - h // 2

                    wx = gx * BLOCK
                    wy = gy * BLOCK

                    sx, sy = camera.world_to_screen(
                        wx, wy,
                        ship_wx, ship_wy
                    )

                    size = BLOCK * camera.zoom
                    pygame.draw.rect(
                        screen,
                        SHIP_COLOR,
                        pygame.Rect(sx, sy, size, size)
                    )
