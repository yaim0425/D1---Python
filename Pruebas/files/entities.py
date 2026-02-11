import pygame
import math
from config import TILE_SIZE, PLAYER_COLOR, ENEMY_COLOR, OBSTACLE_COLOR, ITEM_COLOR, ENEMY_DETECTION_RADIUS
from ship_sprites import ShipSprite


class Entity:
    """Clase base para todas las entidades del juego"""
    
    def __init__(self, grid_x, grid_y, color):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.x = grid_x * TILE_SIZE
        self.y = grid_y * TILE_SIZE
        self.color = color
        self.active = True
    
    def update_position(self):
        """Actualiza las coordenadas del mundo basadas en la posición del grid"""
        self.x = self.grid_x * TILE_SIZE
        self.y = self.grid_y * TILE_SIZE
    
    def move(self, dx, dy):
        """Mueve la entidad en el grid"""
        self.grid_x += dx
        self.grid_y += dy
        self.update_position()
    
    def draw(self, screen, camera):
        """Dibuja la entidad en pantalla"""
        if not self.active:
            return
        
        screen_x, screen_y = camera.apply(self)
        scaled_tile_size = camera.get_scaled_tile_size()
        pygame.draw.rect(screen, self.color, (screen_x, screen_y, scaled_tile_size, scaled_tile_size))
        
        # Borde blanco para mejor visibilidad
        pygame.draw.rect(screen, (255, 255, 255), (screen_x, screen_y, scaled_tile_size, scaled_tile_size), 1)


class Enemy(Entity):
    """Enemigo que se mueve y persigue al jugador"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, ENEMY_COLOR)
        self.move_counter = 0
        self.move_delay = 30  # Frames entre movimientos
        self.direction_x = 1  # Dirección horizontal
        self.direction_y = 0  # Dirección vertical
        self.ship_sprite = ShipSprite()
        self.sprite_direction = ShipSprite.RIGHT
        self.is_chasing = False
    
    def update(self, player_pos, obstacles):
        """Actualiza el enemigo (movimiento e IA)"""
        self.move_counter += 1
        
        if self.move_counter >= self.move_delay:
            self.move_counter = 0
            
            # Calcular distancia al jugador
            player_grid_x, player_grid_y = player_pos
            distance = math.sqrt((self.grid_x - player_grid_x)**2 + (self.grid_y - player_grid_y)**2)
            
            dx = 0
            dy = 0
            
            # Si está dentro del radio, perseguir
            if distance <= ENEMY_DETECTION_RADIUS:
                self.is_chasing = True
                
                # Calcular dirección hacia el jugador
                if abs(player_grid_x - self.grid_x) > abs(player_grid_y - self.grid_y):
                    # Moverse horizontalmente
                    if player_grid_x > self.grid_x:
                        dx = 1
                    elif player_grid_x < self.grid_x:
                        dx = -1
                else:
                    # Moverse verticalmente
                    if player_grid_y > self.grid_y:
                        dy = 1
                    elif player_grid_y < self.grid_y:
                        dy = -1
            else:
                # Fuera del radio, seguir ruta probable (patrón de patrulla)
                self.is_chasing = False
                dx = self.direction_x
                dy = self.direction_y
                
                # Cambiar dirección ocasionalmente
                if self.grid_x % 10 == 0:
                    self.direction_x *= -1
                    self.direction_y = 0
            
            # Verificar colisión con obstáculos antes de moverse
            new_grid_x = self.grid_x + dx
            new_grid_y = self.grid_y + dy
            
            can_move = True
            for obstacle in obstacles:
                if obstacle.grid_x == new_grid_x and obstacle.grid_y == new_grid_y:
                    can_move = False
                    # Si chocó con obstáculo, cambiar dirección
                    if not self.is_chasing:
                        self.direction_x *= -1
                        self.direction_y *= -1
                    break
            
            if can_move and (dx != 0 or dy != 0):
                self.move(dx, dy)
                # Actualizar dirección del sprite
                self.sprite_direction = self.ship_sprite.get_direction_from_movement(dx, dy)
    
    def draw(self, screen, camera):
        """Dibuja el enemigo usando el sprite de nave"""
        if not self.active:
            return
        
        self.ship_sprite.draw_ship(screen, self.x, self.y, self.sprite_direction, self.color, camera)


class Obstacle(Entity):
    """Obstáculo estático"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, OBSTACLE_COLOR)
    
    def update(self, player_pos=None, obstacles=None):
        """Los obstáculos no se mueven"""
        pass


class Item(Entity):
    """Item coleccionable"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, ITEM_COLOR)
        self.pulse = 0
    
    def update(self, player_pos=None, obstacles=None):
        """Efecto de pulso para items"""
        self.pulse += 0.1
    
    def draw(self, screen, camera):
        """Dibuja el item con efecto de pulso centrado en el cuadro"""
        if not self.active:
            return
        
        scale = 1 + math.sin(self.pulse) * 0.2
        scaled_tile_size = camera.get_scaled_tile_size()
        size = scaled_tile_size * scale
        
        # Calcular offset para mantener centrado
        offset = (scaled_tile_size - size) / 2
        
        screen_x, screen_y = camera.apply(self)
        
        pygame.draw.rect(screen, self.color, 
                        (screen_x + offset, screen_y + offset, size, size))
        pygame.draw.rect(screen, (255, 255, 255), 
                        (screen_x + offset, screen_y + offset, size, size), 1)
