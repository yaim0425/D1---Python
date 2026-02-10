import pygame
from config import *

class Camera:
    def __init__(self):
        self.zoom = 1.0
        self.min_zoom = 0.4
        self.max_zoom = 3.0

    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL:
            self.zoom += event.y * 0.1
            self.zoom = max(self.min_zoom, min(self.max_zoom, self.zoom))

    def world_to_screen(self, wx, wy, cx, cy):
        sx = (wx - cx) * self.zoom + WINDOW_W / 2
        sy = (wy - cy) * self.zoom + WINDOW_H / 2
        return sx, sy
