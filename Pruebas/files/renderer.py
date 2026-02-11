import pygame
from config import WHITE, BLACK, SCREEN_WIDTH, SCREEN_HEIGHT, RED, GREEN


class Renderer:
    """Sistema de renderizado y UI"""
    
    def __init__(self):
        self.font = None
    
    def init_font(self):
        """Inicializa la fuente"""
        pygame.font.init()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
    
    def draw_background(self, screen):
        """Dibuja el fondo del juego"""
        screen.fill(BLACK)
    
    def get_color_for_value(self, value):
        """Retorna el color basado en el valor (rojo negativo, blanco cero, verde positivo)"""
        if value < 0:
            return RED
        elif value > 0:
            return GREEN
        else:
            return WHITE
    
    def draw_ui(self, screen, player, items_collected, total_items, camera):
        """Dibuja la interfaz de usuario"""
        if not self.font:
            self.init_font()
        
        # Panel de información superior
        panel_height = 50
        pygame.draw.rect(screen, (20, 20, 20), (0, 0, SCREEN_WIDTH, panel_height))
        pygame.draw.line(screen, WHITE, (0, panel_height), (SCREEN_WIDTH, panel_height), 2)
        
        # Score
        score_text = self.font.render(f"Score: {player.score}", True, WHITE)
        screen.blit(score_text, (20, 10))
        
        # Posición del jugador con colores
        pos_label = self.small_font.render("Pos: (", True, WHITE)
        screen.blit(pos_label, (250, 15))
        
        # Coordenada X (sin signo, con color)
        x_value = abs(player.grid_x)
        x_color = self.get_color_for_value(player.grid_x)
        x_text = self.small_font.render(str(x_value), True, x_color)
        screen.blit(x_text, (300, 15))
        
        # Coma
        comma_text = self.small_font.render(", ", True, WHITE)
        x_width = x_text.get_width()
        screen.blit(comma_text, (300 + x_width, 15))
        
        # Coordenada Y (sin signo, con color)
        y_value = abs(player.grid_y)
        y_color = self.get_color_for_value(player.grid_y)
        y_text = self.small_font.render(str(y_value), True, y_color)
        screen.blit(y_text, (300 + x_width + comma_text.get_width(), 15))
        
        # Paréntesis de cierre
        y_width = y_text.get_width()
        close_paren = self.small_font.render(")", True, WHITE)
        screen.blit(close_paren, (300 + x_width + comma_text.get_width() + y_width, 15))
        
        # Items recolectados
        items_text = self.small_font.render(
            f"Items: {items_collected}/{total_items}", 
            True, WHITE
        )
        screen.blit(items_text, (500, 15))
        
        # Zoom level
        zoom_percentage = int(camera.zoom * 100)
        zoom_text = self.small_font.render(
            f"Zoom: {zoom_percentage}%", 
            True, WHITE
        )
        screen.blit(zoom_text, (650, 15))
        
        # Controles (esquina inferior)
        controls = self.small_font.render(
            "WASD/Flechas: Mover | Rueda: Zoom | ESC: Salir", 
            True, (150, 150, 150)
        )
        screen.blit(controls, (20, SCREEN_HEIGHT - 30))
    
    def draw_game_over(self, screen, player):
        """Dibuja la pantalla de game over"""
        if not self.font:
            self.init_font()
        
        # Overlay semi-transparente
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        # Texto de game over
        game_over_font = pygame.font.Font(None, 72)
        game_over_text = game_over_font.render("GAME OVER", True, (255, 100, 100))
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(game_over_text, text_rect)
        
        # Score final
        score_text = self.font.render(f"Score Final: {player.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        screen.blit(score_text, score_rect)
        
        # Instrucciones
        restart_text = self.small_font.render("Presiona R para reiniciar o ESC para salir", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        screen.blit(restart_text, restart_rect)
    
    def draw_victory(self, screen, player):
        """Dibuja la pantalla de victoria"""
        if not self.font:
            self.init_font()
        
        # Overlay semi-transparente
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        # Texto de victoria
        victory_font = pygame.font.Font(None, 72)
        victory_text = victory_font.render("¡VICTORIA!", True, (100, 255, 100))
        text_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(victory_text, text_rect)
        
        # Score final
        score_text = self.font.render(f"Score Final: {player.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        screen.blit(score_text, score_rect)
        
        # Instrucciones
        restart_text = self.small_font.render("Presiona R para reiniciar o ESC para salir", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        screen.blit(restart_text, restart_rect)
