import numpy as np
import pygame
from config import TILE_SIZE

# Diseño de la nave mirando hacia arriba (5x3)
SHIP_UP = np.array([
    [0, 0, 1, 0, 0],
    [0, 1, 1, 1, 0],
    [1, 1, 1, 1, 1]
])


class ShipSprite:
    """Gestiona los sprites de la nave con rotación"""
    
    # Direcciones
    UP = 0
    RIGHT = 1
    DOWN = 2
    LEFT = 3
    
    def __init__(self):
        # Pre-calcular las rotaciones de la nave
        self.ship_matrices = {
            self.UP: SHIP_UP,
            self.RIGHT: np.rot90(SHIP_UP, k=-1),  # 90° horario
            self.DOWN: np.rot90(SHIP_UP, k=2),     # 180°
            self.LEFT: np.rot90(SHIP_UP, k=1)      # 90° antihorario
        }
    
    def get_direction_from_movement(self, dx, dy):
        """Determina la dirección basada en el movimiento"""
        if dy < 0:
            return self.UP
        elif dy > 0:
            return self.DOWN
        elif dx > 0:
            return self.RIGHT
        elif dx < 0:
            return self.LEFT
        return self.UP  # Por defecto
    
    def draw_ship(self, screen, x, y, direction, color, camera):
        """Dibuja la nave en la posición especificada con la dirección dada"""
        # Obtener la matriz de la nave según la dirección
        ship_matrix = self.ship_matrices[direction]
        
        # Aplicar cámara y zoom
        screen_x, screen_y = camera.apply_coords(x, y)
        scaled_tile_size = camera.get_scaled_tile_size()
        
        # Obtener dimensiones de la nave
        rows, cols = ship_matrix.shape
        
        # Calcular tamaño de cada píxel de la nave para que ocupe todo el tile
        pixel_width = scaled_tile_size / cols
        pixel_height = scaled_tile_size / rows
        
        # Dibujar cada píxel de la nave
        for row in range(rows):
            for col in range(cols):
                if ship_matrix[row][col] == 1:
                    pixel_x = screen_x + col * pixel_width
                    pixel_y = screen_y + row * pixel_height
                    
                    pygame.draw.rect(
                        screen, 
                        color, 
                        (pixel_x, pixel_y, pixel_width, pixel_height)
                    )
