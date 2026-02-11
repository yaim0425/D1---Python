import random
from entities import Enemy, Obstacle, Item


class World:
    """Gestiona el mundo del juego y todas las entidades"""
    
    def __init__(self):
        self.entities = []
        self.items = []
        self.enemies = []
        self.obstacles = []
        self.generate_world()
    
    def generate_world(self):
        """Genera el mundo con entidades aleatorias"""
        # Generar obstáculos
        for i in range(20):
            grid_x = random.randint(-30, 30)
            grid_y = random.randint(-30, 30)
            # Evitar generar en el centro donde aparece el jugador
            if abs(grid_x) < 3 and abs(grid_y) < 3:
                continue
            obstacle = Obstacle(grid_x, grid_y)
            self.obstacles.append(obstacle)
            self.entities.append(obstacle)
        
        # Generar enemigos
        for i in range(10):
            grid_x = random.randint(-25, 25)
            grid_y = random.randint(-25, 25)
            if abs(grid_x) < 5 and abs(grid_y) < 5:
                continue
            enemy = Enemy(grid_x, grid_y)
            self.enemies.append(enemy)
            self.entities.append(enemy)
        
        # Generar items
        for i in range(15):
            grid_x = random.randint(-35, 35)
            grid_y = random.randint(-35, 35)
            if abs(grid_x) < 3 and abs(grid_y) < 3:
                continue
            item = Item(grid_x, grid_y)
            self.items.append(item)
            self.entities.append(item)
    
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
