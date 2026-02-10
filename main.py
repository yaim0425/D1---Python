import pygame
from config import *
from camera import Camera
from ship import Ship
from world import World
from hud import draw_hud

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("Ship explorer")

    clock = pygame.time.Clock()
    font = pygame.font.SysFont(
        ["consolas", "courier new", "dejavu sans mono", "monospace"], 12
    )

    camera = Camera()
    ship = Ship()
    world = World()

    show_debug = False
    show_grid = False
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if event.key == pygame.K_g:
                    show_grid = not show_grid

                if event.key == pygame.K_m:
                    show_debug = not show_debug

            camera.handle_event(event)

        keys = pygame.key.get_pressed()
        ship.handle_input(keys)

        screen.fill(BACKGROUND_COLOR)

        ship_cx = ship.gx // CHUNK_SIZE
        ship_cy = ship.gy // CHUNK_SIZE

        for dy in range(-VIEW_DISTANCE, VIEW_DISTANCE + 1):
            for dx in range(-VIEW_DISTANCE, VIEW_DISTANCE + 1):
                cx = ship_cx + dx
                cy = ship_cy + dy
                chunk = world.get_chunk(cx, cy)

                if show_grid:
                    world.draw_grid(screen, camera, ship, cx, cy)

                for asteroid in chunk.asteroids:
                    asteroid.draw(screen, camera, ship, cx, cy)

        ship.draw(screen, camera)

        if show_debug:
            draw_hud(screen, camera, ship, font, clock.get_fps())

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
