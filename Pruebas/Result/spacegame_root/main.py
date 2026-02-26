"""
main.py - Entry point and main game loop.
"""
import sys, os, time
import pygame
from constants import GAME_TITLE, DEFAULT_WIDTH, DEFAULT_HEIGHT, FPS_TARGET, FONT_NAME, FONT_SMALL
from game_state import game, State
from camera import Camera
from input_handler import InputHandler

def make_font(size):
    try:    return pygame.font.SysFont(FONT_NAME, size)
    except: return pygame.font.Font(None, size)

def init_display(game_state):
    flags = pygame.FULLSCREEN if game_state.settings.fullscreen else 0
    screen = pygame.display.set_mode((game_state.screen_width, game_state.screen_height), flags)
    pygame.display.set_caption(GAME_TITLE)
    return screen

def main():
    pygame.init()
    pygame.joystick.init()

    os.makedirs("saves", exist_ok=True)
    os.makedirs("logs",  exist_ok=True)

    screen = init_display(game)
    game.camera = Camera(game.screen_width, game.screen_height)
    clock   = pygame.time.Clock()
    handler = InputHandler()
    font_s  = make_font(FONT_SMALL)

    # Initial menu
    from ui.menu_main import MainMenu
    game.active_menu = MainMenu(game)
    game.state = State.MAIN_MENU

    fps_samples = []

    while game.running:
        dt = clock.tick(FPS_TARGET)
        fps_samples.append(clock.get_fps())
        if len(fps_samples) > 30: fps_samples.pop(0)
        game._fps_display = sum(fps_samples) / max(len(fps_samples), 1)

        events = pygame.event.get()

        # ── Route events to active menu or game ───────────
        if game.state in (State.MAIN_MENU, State.SOLO_SUBMENU, State.NEW_GAME,
                          State.LOAD_GAME, State.SETTINGS, State.MULTIPLAYER_MSG,
                          State.PAUSED, State.GAME_OVER):
            if game.active_menu:
                for e in events:
                    if e.type == pygame.QUIT: game.running = False
                game.active_menu.handle_event(pygame.event.Event(pygame.USEREVENT))
                for e in events:
                    game.active_menu.handle_event(e)
        elif game.state == State.PLAYING:
            handler.process_events(events, game, game.camera)

        # ── Update ────────────────────────────────────────
        if game.state == State.PLAYING:
            _update_playing(game)
        elif game.active_menu and hasattr(game.active_menu, "update"):
            game.active_menu.update()

        # ── Draw ──────────────────────────────────────────
        bg = game.settings.color("background")
        screen.fill(bg)

        if game.state == State.PLAYING:
            _draw_playing(screen, game, font_s)
        elif game.active_menu and hasattr(game.active_menu, "draw"):
            game.active_menu.draw(screen)
        elif game.state == State.MULTIPLAYER_MSG:
            _draw_mp_msg(screen, game, font_s)
        elif game.state == State.GAME_OVER:
            _draw_game_over(screen, game, font_s)

        pygame.display.flip()

    # Cleanup
    if game.game_log: game.game_log.flush()
    pygame.quit()
    sys.exit(0)

# ── Playing update ────────────────────────────────────────
def _update_playing(game):
    game.tick += 1
    game.update_play_time()
    game.update_notifications()
    game.camera.update(game)

    # Autosave
    if game.autosave_timer > 0:
        game.autosave_timer -= 1
    else:
        _autosave(game)
        game.autosave_timer = game.settings.autosave_minutes * FPS_TARGET * 60

    # World
    if game.world: game.world.update(game)

    # Groups (AI)
    for g in game.groups: g.update(game)

    # Ships
    for s in game.ships:
        if s.alive: s.update(game)

    # Shipyards
    for sy in game.shipyards:
        if sy.alive: sy.update(game)

    # Projectiles / explosions
    for p in game.projectiles:
        if p.alive: p.update(game)
    for e in game.explosions:
        if e.alive: e.update(game)

    # Mines / probes
    for m in game.mines:
        if m.alive: m.update(game)
    for p in game.probes:
        if p.alive: p.update(game)

    # Asteroids
    for a in game.asteroids:
        if a.alive: a.update(game)

    # Rebuild HUD actions every 30 ticks
    if game.tick % 30 == 0 and game.hud:
        game.hud.rebuild_actions(game.controlled_entity, game)

    # Win/lose check
    _check_game_result(game)

    # Prune dead entities
    game.ships       = [e for e in game.ships       if e.alive]
    game.shipyards   = [e for e in game.shipyards   if e.alive]
    game.projectiles = [e for e in game.projectiles if e.alive]
    game.explosions  = [e for e in game.explosions  if e.alive]
    game.mines       = [e for e in game.mines       if e.alive]
    game.probes      = [e for e in game.probes      if e.alive]
    game.asteroids   = [e for e in game.asteroids   if e.alive]

def _check_game_result(game):
    from constants import GROUP_PLAYER, GROUP_ENEMY_BASE
    if game.game_result: return
    # Player loses if their shipyard is gone
    player_sy = [sy for sy in game.shipyards if sy.group_id == GROUP_PLAYER and sy.alive]
    if not player_sy:
        game.game_result = "lose"
        game.push_state(State.GAME_OVER); return
    # Player wins if ALL enemy shipyards are gone
    enemy_sy = [sy for sy in game.shipyards if sy.group_id >= GROUP_ENEMY_BASE and sy.alive]
    if not enemy_sy:
        game.game_result = "win"
        game.push_state(State.GAME_OVER)

def _autosave(game):
    if not game.save_name: return
    from saves.save_manager import SaveManager
    SaveManager.save(game)

# ── Playing draw ──────────────────────────────────────────
def _draw_playing(screen, game, font_s):
    cam = game.camera
    e   = game.controlled_entity

    # Grid
    cam.draw_grid(screen, game)

    # Entities (back to front)
    for a in game.asteroids:
        if a.alive: a.draw(screen, cam)
    for bh in game.black_holes:
        if bh.alive: bh.draw(screen, cam)
    for sun in game.suns:
        if sun.alive: sun.draw(screen, cam)
    for sy in game.shipyards:
        if sy.alive: sy.draw(screen, cam)
    for ship in game.ships:
        if ship.alive: ship.draw(screen, cam)
    for probe in game.probes:
        if probe.alive: probe.draw(screen, cam)
    for mine in game.mines:
        if mine.alive: mine.draw(screen, cam)
    for proj in game.projectiles:
        if proj.alive: proj.draw(screen, cam)
    for exp in game.explosions:
        if exp.alive: exp.draw(screen, cam)

    # Zoom label
    cam.draw_zoom_label(screen, game, font_s)

    # HUD
    if game.hud:
        game.hud.draw_top(screen, game)
        game.hud.draw_bottom(screen, game)

    # Notifications
    _draw_notifications(screen, game, font_s)

    # Pause overlay
    if game.state == State.PAUSED and game.active_menu:
        game.active_menu.draw(screen)

def _draw_notifications(screen, game, font):
    y = game.camera.play_top + 40
    for n in game.notifications:
        col = n.get("color") or game.settings.color("info")
        s = font.render(n["text"], True, col)
        a = min(255, n["timer"] * 2)
        s.set_alpha(a)
        screen.blit(s, (game.screen_width//2 - s.get_width()//2, y))
        y += s.get_height() + 4

def _draw_mp_msg(screen, game, font):
    from localization import t
    screen.fill(game.settings.color("background"))
    msg = font.render(t("multiplayer_not_ready"), True, game.settings.color("neutral"))
    screen.blit(msg, (game.screen_width//2 - msg.get_width()//2,
                      game.screen_height//2 - msg.get_height()//2))
    hint = font.render("(Press ESC)", True, (100,100,100))
    screen.blit(hint, (game.screen_width//2 - hint.get_width()//2,
                       game.screen_height//2 + 40))
    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        game.state = State.MAIN_MENU

def _draw_game_over(screen, game, font):
    from localization import t
    screen.fill(game.settings.color("background"))
    if game.game_result == "win":
        title = t("you_win"); desc = t("win_desc")
        col = game.settings.color("positive")
    else:
        title = t("you_lose"); desc = t("lose_desc")
        col = game.settings.color("negative")
    big = pygame.font.SysFont("Courier New", 64)
    ts = big.render(title, True, col)
    ds = font.render(desc, True, game.settings.color("neutral"))
    hs = font.render("(ESC = Main Menu)", True, (100,100,100))
    cx = game.screen_width//2
    cy = game.screen_height//2
    screen.blit(ts, (cx - ts.get_width()//2, cy - 80))
    screen.blit(ds, (cx - ds.get_width()//2, cy))
    screen.blit(hs, (cx - hs.get_width()//2, cy + 50))
    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        from ui.menu_main import MainMenu
        game.active_menu = MainMenu(game)
        game.state = State.MAIN_MENU

if __name__ == "__main__":
    main()
