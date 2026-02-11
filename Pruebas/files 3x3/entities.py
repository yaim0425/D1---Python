import pygame
import math
import random
from config import TILE_SIZE, PLAYER_COLOR, ENEMY_COLOR, OBSTACLE_COLOR, ITEM_COLOR, ENEMY_DETECTION_RADIUS, MAP_WIDTH, MAP_HEIGHT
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
    
    def wrap_position(self):
        """Envuelve la posición en el mapa toroidal 3x3"""
        if self.grid_x < 0:
            self.grid_x = MAP_WIDTH - 1
        elif self.grid_x >= MAP_WIDTH:
            self.grid_x = 0
        
        if self.grid_y < 0:
            self.grid_y = MAP_HEIGHT - 1
        elif self.grid_y >= MAP_HEIGHT:
            self.grid_y = 0
        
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
        self.direction_x = random.choice([-1, 1])  # Dirección horizontal
        self.direction_y = random.choice([-1, 0, 1])  # Dirección vertical
        self.ship_sprite = ShipSprite()
        self.sprite_direction = ShipSprite.RIGHT
        self.is_chasing = False
        self.stuck_counter = 0  # Contador para detectar si está atascado
        self.last_position = (grid_x, grid_y)
    
    def get_wrapped_distance(self, x1, y1, x2, y2):
        """Calcula la distancia más corta considerando el wrap del mapa"""
        # Distancia horizontal considerando wrap
        dx1 = abs(x2 - x1)
        dx2 = MAP_WIDTH - dx1
        dx = min(dx1, dx2)
        
        # Distancia vertical considerando wrap
        dy1 = abs(y2 - y1)
        dy2 = MAP_HEIGHT - dy1
        dy = min(dy1, dy2)
        
        return math.sqrt(dx * dx + dy * dy)
    
    def get_direction_to_target(self, target_x, target_y):
        """Obtiene la mejor dirección para llegar al objetivo considerando wrap"""
        dx = 0
        dy = 0
        
        # Calcular dirección horizontal
        diff_x = target_x - self.grid_x
        if abs(diff_x) <= MAP_WIDTH / 2:
            # Camino directo es más corto
            if diff_x > 0:
                dx = 1
            elif diff_x < 0:
                dx = -1
        else:
            # Camino por wrap es más corto
            if diff_x > 0:
                dx = -1
            else:
                dx = 1
        
        # Calcular dirección vertical
        diff_y = target_y - self.grid_y
        if abs(diff_y) <= MAP_HEIGHT / 2:
            # Camino directo es más corto
            if diff_y > 0:
                dy = 1
            elif diff_y < 0:
                dy = -1
        else:
            # Camino por wrap es más corto
            if diff_y > 0:
                dy = -1
            else:
                dy = 1
        
        return dx, dy
    
    def is_position_blocked(self, x, y, obstacles):
        """Verifica si una posición está bloqueada por un obstáculo"""
        for obstacle in obstacles:
            if obstacle.grid_x == x and obstacle.grid_y == y:
                return True
        return False
    
    def find_alternative_move(self, obstacles):
        """Encuentra un movimiento alternativo cuando está bloqueado"""
        # Probar movimientos en orden de prioridad
        possible_moves = [
            (1, 0), (-1, 0), (0, 1), (0, -1),  # Cardinales
            (1, 1), (1, -1), (-1, 1), (-1, -1)  # Diagonales
        ]
        
        random.shuffle(possible_moves)
        
        for dx, dy in possible_moves:
            new_x = (self.grid_x + dx) % MAP_WIDTH
            new_y = (self.grid_y + dy) % MAP_HEIGHT
            
            if not self.is_position_blocked(new_x, new_y, obstacles):
                return dx, dy
        
        return 0, 0  # No hay movimiento posible
    
    def update(self, player_pos, obstacles):
        """Actualiza el enemigo (movimiento e IA mejorada)"""
        self.move_counter += 1
        
        if self.move_counter >= self.move_delay:
            self.move_counter = 0
            
            # Detectar si está atascado
            if (self.grid_x, self.grid_y) == self.last_position:
                self.stuck_counter += 1
            else:
                self.stuck_counter = 0
            
            self.last_position = (self.grid_x, self.grid_y)
            
            # Calcular distancia al jugador (considerando wrap)
            player_grid_x, player_grid_y = player_pos
            distance = self.get_wrapped_distance(self.grid_x, self.grid_y, player_grid_x, player_grid_y)
            
            dx = 0
            dy = 0
            
            # Si está dentro del radio, perseguir
            if distance <= ENEMY_DETECTION_RADIUS:
                self.is_chasing = True
                
                # Obtener dirección hacia el jugador
                dx, dy = self.get_direction_to_target(player_grid_x, player_grid_y)
                
                # Decidir si moverse horizontal o verticalmente
                if abs(player_grid_x - self.grid_x) > abs(player_grid_y - self.grid_y):
                    dy = 0  # Priorizar movimiento horizontal
                else:
                    dx = 0  # Priorizar movimiento vertical
                
            else:
                # Fuera del radio, patrullar
                self.is_chasing = False
                dx = self.direction_x
                dy = self.direction_y
            
            # Calcular nueva posición con wrap
            new_grid_x = (self.grid_x + dx) % MAP_WIDTH
            new_grid_y = (self.grid_y + dy) % MAP_HEIGHT
            
            # Verificar colisión con obstáculos
            if self.is_position_blocked(new_grid_x, new_grid_y, obstacles) or self.stuck_counter > 2:
                # Está bloqueado o atascado, buscar ruta alternativa
                if self.is_chasing:
                    # Intentar el otro eje
                    if dy == 0:
                        # Estaba intentando horizontal, probar vertical
                        dx_alt, dy_alt = self.get_direction_to_target(player_grid_x, player_grid_y)
                        new_grid_x = (self.grid_x + dx_alt) % MAP_WIDTH
                        new_grid_y = (self.grid_y + dy_alt) % MAP_HEIGHT
                        
                        if not self.is_position_blocked(new_grid_x, new_grid_y, obstacles):
                            dx = dx_alt
                            dy = dy_alt
                        else:
                            dx, dy = self.find_alternative_move(obstacles)
                    else:
                        # Estaba intentando vertical, probar horizontal
                        dx_alt, dy_alt = self.get_direction_to_target(player_grid_x, player_grid_y)
                        new_grid_x = (self.grid_x + dx_alt) % MAP_WIDTH
                        new_grid_y = (self.grid_y + dy_alt) % MAP_HEIGHT
                        
                        if not self.is_position_blocked(new_grid_x, new_grid_y, obstacles):
                            dx = dx_alt
                            dy = dy_alt
                        else:
                            dx, dy = self.find_alternative_move(obstacles)
                else:
                    # En patrulla, cambiar dirección aleatoriamente
                    dx, dy = self.find_alternative_move(obstacles)
                    self.direction_x = dx if dx != 0 else self.direction_x
                    self.direction_y = dy if dy != 0 else self.direction_y
                
                self.stuck_counter = 0
                new_grid_x = (self.grid_x + dx) % MAP_WIDTH
                new_grid_y = (self.grid_y + dy) % MAP_HEIGHT
            
            # Mover si hay movimiento válido
            if dx != 0 or dy != 0:
                self.move(dx, dy)
                self.wrap_position()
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
