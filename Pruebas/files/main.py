import pygame
import sys
from config import *
# from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK, ZOOM_STEP
from grid import Grid
from camera import Camera
from player import Player
from world import World
from renderer import Renderer
from entities import Enemy, Item


class Game:
    """Clase principal del juego"""
    
    def __init__(self):
        # Inicializar pygame
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Juego de Nave - Grid 16x16")
        self.clock = pygame.time.Clock()
        
        # Inicializar sistemas
        self.grid = Grid()
        self.camera = Camera()
        self.renderer = Renderer()
        
        # Estado del juego
        self.running = True
        self.game_over = False
        self.victory = False
        
        # Input control (para evitar movimiento continuo)
        self.last_key_time = 0
        self.key_delay = 100  # milisegundos
        
        # Inicializar mundo y jugador
        self.reset_game()
    
    def reset_game(self):
        """Reinicia el juego"""
        self.player = Player(0, 0)  # Jugador empieza en (0, 0) del grid
        self.world = World()
        self.game_over = False
        self.victory = False
        self.total_items = len(self.world.get_active_items())
        self.camera.zoom = 1.0  # Reset zoom
    
    def handle_events(self):
        """Maneja eventos de pygame"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                
                # Reiniciar juego
                if event.key == pygame.K_r and (self.game_over or self.victory):
                    self.reset_game()
            
            # Zoom con rueda del mouse
            if event.type == pygame.MOUSEWHEEL:
                if event.y > 0:  # Scroll up - acercar
                    self.camera.adjust_zoom(ZOOM_STEP)
                elif event.y < 0:  # Scroll down - alejar
                    self.camera.adjust_zoom(-ZOOM_STEP)
    
    def update(self):
        """Actualiza el estado del juego"""
        if self.game_over or self.victory:
            return
        
        # Input del jugador con delay
        current_time = pygame.time.get_ticks()
        if current_time - self.last_key_time > self.key_delay:
            keys = pygame.key.get_pressed()
            old_pos = (self.player.grid_x, self.player.grid_y)
            self.player.handle_input(keys, self.world.obstacles)
            
            # Si el jugador se movió, actualizar timer
            if (self.player.grid_x, self.player.grid_y) != old_pos:
                self.last_key_time = current_time
        
        # Actualizar mundo (pasar posición del jugador)
        player_pos = (self.player.grid_x, self.player.grid_y)
        self.world.update(player_pos)
        
        # Verificar colisiones
        self.check_collisions()
        
        # Actualizar cámara para mantener al jugador centrado
        self.camera.update(self.player)
        
        # Verificar condición de victoria
        if len(self.world.get_active_items()) == 0:
            self.victory = True
    
    def check_collisions(self):
        """Verifica colisiones del jugador"""
        collision = self.player.check_collision(self.world.entities)
        
        if collision:
            # Colisión con item
            if isinstance(collision, Item):
                collision.active = False
                self.player.score += 100
            
            # Colisión con enemigo
            elif isinstance(collision, Enemy):
                self.game_over = True
    
    def render(self):
        """Renderiza todo en pantalla"""
        # Fondo
        self.renderer.draw_background(self.screen)
        
        # Grid
        self.grid.draw(self.screen, self.camera)
        
        # Mundo (entidades)
        self.world.draw(self.screen, self.camera)
        
        # Jugador (siempre se dibuja arriba de todo)
        self.player.draw(self.screen, self.camera)
        
        # UI
        items_collected = self.total_items - len(self.world.get_active_items())
        self.renderer.draw_ui(self.screen, self.player, items_collected, self.total_items, self.camera)
        
        # Pantallas de game over o victoria
        if self.game_over:
            self.renderer.draw_game_over(self.screen, self.player)
        elif self.victory:
            self.renderer.draw_victory(self.screen, self.player)
        
        # Actualizar pantalla
        pygame.display.flip()
    
    def run(self):
        """Bucle principal del juego"""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
