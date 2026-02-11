import pygame
from entities import Entity
from config import PLAYER_COLOR, TILE_SIZE
from ship_sprites import ShipSprite


class Player(Entity):
    """Clase del jugador (nave)"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, PLAYER_COLOR)
        self.score = 0
        self.ship_sprite = ShipSprite()
        self.direction = ShipSprite.UP
    
    def handle_input(self, keys, obstacles):
        """Maneja el input del jugador para moverse en la cuadrícula"""
        dx = 0
        dy = 0
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -1
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = 1
        
        # Solo permitir movimiento en una dirección a la vez
        if dx != 0:
            dy = 0
        
        if dx != 0 or dy != 0:
            # Verificar colisión con obstáculos antes de moverse
            new_grid_x = self.grid_x + dx
            new_grid_y = self.grid_y + dy
            
            # Verificar si hay un obstáculo en la nueva posición
            can_move = True
            for obstacle in obstacles:
                if obstacle.grid_x == new_grid_x and obstacle.grid_y == new_grid_y:
                    can_move = False
                    break
            
            if can_move:
                self.move(dx, dy)
                # Actualizar dirección
                self.direction = self.ship_sprite.get_direction_from_movement(dx, dy)
    
    def draw(self, screen, camera):
        """Dibuja al jugador usando el sprite de la nave"""
        self.ship_sprite.draw_ship(screen, self.x, self.y, self.direction, self.color, camera)
    
    def check_collision(self, entities):
        """Verifica colisiones con otras entidades"""
        for entity in entities:
            if not entity.active:
                continue
            
            if self.grid_x == entity.grid_x and self.grid_y == entity.grid_y:
                return entity
        
        return None
