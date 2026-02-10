from config import *

def draw_hud(screen, camera, ship, font, fps):
    lines = [
        f"FPS : {fps:.1f}",
        f"Zoom: {int(camera.zoom * 100)}%",
        f"Chunk: {ship.gx // CHUNK_SIZE}x{ship.gy // CHUNK_SIZE}",
        f"Ship: {ship.gx}x{ship.gy}"
    ]

    y = 0
    for line in lines:
        surface = font.render(line, True, (255, 255, 255), (0, 0, 0))
        screen.blit(surface, (0, y))
        y += font.get_height()
