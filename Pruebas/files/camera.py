from config import SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, DEFAULT_ZOOM, MIN_ZOOM, MAX_ZOOM


class Camera:
    """Cámara que mantiene al jugador centrado en pantalla con zoom"""
    
    def __init__(self):
        self.offset_x = 0
        self.offset_y = 0
        self.zoom = DEFAULT_ZOOM
    
    def update(self, target_entity):
        """Actualiza la cámara para centrar en la entidad objetivo (jugador)"""
        # Centrar la cámara en el jugador
        self.offset_x = target_entity.x - SCREEN_WIDTH // 2 + TILE_SIZE // 2
        self.offset_y = target_entity.y - SCREEN_HEIGHT // 2 + TILE_SIZE // 2
    
    def apply(self, entity):
        """Aplica el offset y zoom de la cámara a una entidad para obtener su posición en pantalla"""
        # Posición relativa a la cámara
        rel_x = entity.x - self.offset_x
        rel_y = entity.y - self.offset_y
        
        # Aplicar zoom desde el centro de la pantalla
        screen_x = (rel_x - SCREEN_WIDTH // 2) * self.zoom + SCREEN_WIDTH // 2
        screen_y = (rel_y - SCREEN_HEIGHT // 2) * self.zoom + SCREEN_HEIGHT // 2
        
        return screen_x, screen_y
    
    def apply_coords(self, x, y):
        """Aplica el offset y zoom de la cámara a coordenadas específicas"""
        # Posición relativa a la cámara
        rel_x = x - self.offset_x
        rel_y = y - self.offset_y
        
        # Aplicar zoom desde el centro de la pantalla
        screen_x = (rel_x - SCREEN_WIDTH // 2) * self.zoom + SCREEN_WIDTH // 2
        screen_y = (rel_y - SCREEN_HEIGHT // 2) * self.zoom + SCREEN_HEIGHT // 2
        
        return screen_x, screen_y
    
    def get_scaled_tile_size(self):
        """Retorna el tamaño del tile escalado por el zoom"""
        return TILE_SIZE * self.zoom
    
    def adjust_zoom(self, delta):
        """Ajusta el nivel de zoom"""
        self.zoom += delta
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, self.zoom))
