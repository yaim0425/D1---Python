import pygame
from entities import Entity
from config import PLAYER_COLOR, TILE_SIZE, MAP_WIDTH, MAP_HEIGHT
from ship_sprites import ShipSprite


class Player(Entity):
    """Clase del jugador (nave)"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, PLAYER_COLOR)
        self.score = 0
        self.ship_sprite = ShipSprite()
        self.direction = ShipSprite.UP
    
    def wrap_position(self):
        """Envuelve la posición del jugador en el mapa toroidal 3x3"""
        # Wrap horizontal
        if self.grid_x < 0:
            self.grid_x = MAP_WIDTH - 1
        elif self.grid_x >= MAP_WIDTH:
            self.grid_x = 0
        
        # Wrap vertical
        if self.grid_y < 0:
            self.grid_y = MAP_HEIGHT - 1
        elif self.grid_y >= MAP_HEIGHT:
            self.grid_y = 0
        
        self.update_position()
    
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
            # Calcular nueva posición con wrap
            new_grid_x = self.grid_x + dx
            new_grid_y = self.grid_y + dy
            
            # Aplicar wrap
            if new_grid_x < 0:
                new_grid_x = MAP_WIDTH - 1
            elif new_grid_x >= MAP_WIDTH:
                new_grid_x = 0
            
            if new_grid_y < 0:
                new_grid_y = MAP_HEIGHT - 1
            elif new_grid_y >= MAP_HEIGHT:
                new_grid_y = 0
            
            # Verificar si hay un obstáculo en la nueva posición
            can_move = True
            for obstacle in obstacles:
                if obstacle.grid_x == new_grid_x and obstacle.grid_y == new_grid_y:
                    can_move = False
                    break
            
            if can_move:
                self.move(dx, dy)
                self.wrap_position()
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
