import random
from entities import Enemy, Obstacle, Item
from config import MAP_WIDTH, MAP_HEIGHT


class World:
    """Gestiona el mundo del juego y todas las entidades"""
    
    def __init__(self):
        self.entities = []
        self.items = []
        self.enemies = []
        self.obstacles = []
        self.generate_world()
    
    def generate_world(self):
        """Genera el mundo con entidades aleatorias en mapa 3x3"""
        # Generar 1 obstáculo (no en el centro)
        positions_used = [(1, 1)]  # Centro reservado para jugador
        
        obstacle_pos = self.get_random_free_position(positions_used)
        if obstacle_pos:
            obstacle = Obstacle(obstacle_pos[0], obstacle_pos[1])
            self.obstacles.append(obstacle)
            self.entities.append(obstacle)
            positions_used.append(obstacle_pos)
        
        # Generar 2 enemigos
        for i in range(2):
            enemy_pos = self.get_random_free_position(positions_used)
            if enemy_pos:
                enemy = Enemy(enemy_pos[0], enemy_pos[1])
                self.enemies.append(enemy)
                self.entities.append(enemy)
                positions_used.append(enemy_pos)
        
        # Generar 3 items
        for i in range(3):
            item_pos = self.get_random_free_position(positions_used)
            if item_pos:
                item = Item(item_pos[0], item_pos[1])
                self.items.append(item)
                self.entities.append(item)
                positions_used.append(item_pos)
    
    def get_random_free_position(self, used_positions):
        """Obtiene una posición aleatoria libre en el mapa 3x3"""
        available_positions = []
        
        for x in range(MAP_WIDTH):
            for y in range(MAP_HEIGHT):
                if (x, y) not in used_positions:
                    available_positions.append((x, y))
        
        if available_positions:
            return random.choice(available_positions)
        return None
    
    def add_entity(self, entity):
        """Añade una entidad al mundo"""
        self.entities.append(entity)
    
    def update(self, player_pos):
        """Actualiza todas las entidades"""
        for entity in self.entities:
            if hasattr(entity, 'update'):
                entity.update(player_pos, self.obstacles)
    
    def draw(self, screen, camera):
        """Dibuja todas las entidades"""
        for entity in self.entities:
            entity.draw(screen, camera)
    
    def get_active_items(self):
        """Retorna todos los items activos"""
        return [item for item in self.items if item.active]
    
    def get_active_enemies(self):
        """Retorna todos los enemigos activos"""
        return [enemy for enemy in self.enemies if enemy.active]
