import pygame
from config import TILE_SIZE, GRID_COLOR, SCREEN_WIDTH, SCREEN_HEIGHT, DRAW_GRID


class Grid:
    """Sistema de cuadrícula para el juego"""
    
    def __init__(self):
        self.tile_size = TILE_SIZE
    
    def world_to_grid(self, x, y):
        """Convierte coordenadas del mundo a posición de grid"""
        grid_x = x // self.tile_size
        grid_y = y // self.tile_size
        return grid_x, grid_y
    
    def grid_to_world(self, grid_x, grid_y):
        """Convierte posición de grid a coordenadas del mundo"""
        x = grid_x * self.tile_size
        y = grid_y * self.tile_size
        return x, y
    
    def snap_to_grid(self, x, y):
        """Ajusta coordenadas a la cuadrícula más cercana"""
        grid_x, grid_y = self.world_to_grid(x, y)
        return self.grid_to_world(grid_x, grid_y)
    
    def draw(self, screen, camera):
        """Dibuja la cuadrícula en pantalla"""
        if not DRAW_GRID:
            return
        
        # Calcular qué parte del grid es visible
        start_x = int(camera.offset_x // self.tile_size) * self.tile_size
        start_y = int(camera.offset_y // self.tile_size) * self.tile_size
        
        # Líneas verticales
        for x in range(start_x, start_x + SCREEN_WIDTH + self.tile_size, self.tile_size):
            screen_x = x - camera.offset_x
            pygame.draw.line(screen, GRID_COLOR, (screen_x, 0), (screen_x, SCREEN_HEIGHT), 1)
        
        # Líneas horizontales
        for y in range(start_y, start_y + SCREEN_HEIGHT + self.tile_size, self.tile_size):
            screen_y = y - camera.offset_y
            pygame.draw.line(screen, GRID_COLOR, (0, screen_y), (SCREEN_WIDTH, screen_y), 1)
