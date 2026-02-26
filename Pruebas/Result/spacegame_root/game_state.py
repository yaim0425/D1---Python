"""
game_state.py - Global `game` object and state-machine constants.
Every subsystem reads/writes through this single object.
"""
from __future__ import annotations
import time
from dataclasses import dataclass, field
from typing import Optional, Any
from constants import DEFAULT_WIDTH, DEFAULT_HEIGHT, FPS_TARGET, ZOOM_DEFAULT, ZOOM_DISPLAY_TICKS
from settings import Settings

class State:
    MAIN_MENU       = "main_menu"
    SOLO_SUBMENU    = "solo_submenu"
    NEW_GAME        = "new_game"
    LOAD_GAME       = "load_game"
    SETTINGS        = "settings"
    PLAYING         = "playing"
    PAUSED          = "paused"
    GAME_OVER       = "game_over"
    MULTIPLAYER_MSG = "multiplayer_msg"

@dataclass
class CameraState:
    world_x: float = 0.0
    world_y: float = 0.0
    zoom: float = ZOOM_DEFAULT
    zoom_display_timer: int = 0
    zoom_display_alpha: int = 0
    dragging: bool = False
    drag_start_mouse: tuple = (0, 0)
    drag_start_world: tuple = (0.0, 0.0)
    centered: bool = True

@dataclass
class GameState:
    # ── Meta ──────────────────────────────────────────────
    running: bool = True
    state: str = State.MAIN_MENU
    prev_state: str = State.MAIN_MENU
    tick: int = 0
    fps_visible: bool = False
    grid_visible: bool = False
    screen_width:  int = DEFAULT_WIDTH
    screen_height: int = DEFAULT_HEIGHT
    _fps_display: float = 0.0

    # ── Settings ──────────────────────────────────────────
    settings: Settings = field(default_factory=Settings)

    # ── Camera (runtime object, not the dataclass above) ──
    camera: Any = None        # camera.Camera instance

    # ── World ─────────────────────────────────────────────
    world: Optional[Any] = None

    # ── Player control ────────────────────────────────────
    controlled_entity_index: int = 0

    # ── Entity flat lists (iterated every tick) ───────────
    groups:      list = field(default_factory=list)
    ships:       list = field(default_factory=list)
    shipyards:   list = field(default_factory=list)
    asteroids:   list = field(default_factory=list)
    projectiles: list = field(default_factory=list)
    explosions:  list = field(default_factory=list)
    probes:      list = field(default_factory=list)
    mines:       list = field(default_factory=list)
    black_holes: list = field(default_factory=list)
    suns:        list = field(default_factory=list)

    # ── Session ───────────────────────────────────────────
    save_name:          str   = ""
    ship_name:          str   = ""
    seed:               int   = 0
    difficulty:         str   = "medium"
    play_time_seconds:  float = 0.0
    session_start_time: float = field(default_factory=time.time)
    autosave_timer:     int   = 0

    # ── Notifications ─────────────────────────────────────
    notifications: list = field(default_factory=list)

    # ── Network / log ─────────────────────────────────────
    action_log:       list = field(default_factory=list)
    is_multiplayer:   bool = False
    local_player_id:  int  = 0
    game_log: Optional[Any] = None    # network.game_log.GameLog

    # ── UI ────────────────────────────────────────────────
    active_menu: Optional[Any] = None
    hud:         Optional[Any] = None

    # ── Result ────────────────────────────────────────────
    game_result: Optional[str] = None   # "win" | "lose"

    # ── Helpers ───────────────────────────────────────────
    def push_state(self, new_state: str):
        self.prev_state = self.state
        self.state = new_state

    def pop_state(self):
        self.state, self.prev_state = self.prev_state, self.state

    @property
    def controlled_entity(self):
        from constants import GROUP_PLAYER
        pg = next((g for g in self.groups if g.group_id == GROUP_PLAYER), None)
        if pg is None: return None
        entities = pg.controllable_entities()
        if not entities: return None
        return entities[self.controlled_entity_index % len(entities)]

    def add_notification(self, text: str, ticks: int = 180, color=None):
        self.notifications.append({"text": text, "timer": ticks, "color": color})

    def update_notifications(self):
        for n in self.notifications: n["timer"] -= 1
        self.notifications = [n for n in self.notifications if n["timer"] > 0]

    def update_play_time(self):
        self.play_time_seconds += 1.0 / FPS_TARGET

    def reset_session(self):
        self.tick = 0
        self.world = None
        for lst in [self.groups, self.ships, self.shipyards, self.asteroids,
                    self.projectiles, self.explosions, self.probes,
                    self.mines, self.black_holes, self.suns,
                    self.action_log, self.notifications]:
            lst.clear()
        self.controlled_entity_index = 0
        self.play_time_seconds = 0.0
        self.session_start_time = time.time()
        self.game_result = None
        self.autosave_timer = self.settings.autosave_minutes * 60 * FPS_TARGET
        from camera import Camera
        self.camera = Camera(self.screen_width, self.screen_height)

# ── Global singleton ───────────────────────────────────────────────────────────
game = GameState()
game.settings.load()
from localization import set_language
set_language(game.settings.language)
