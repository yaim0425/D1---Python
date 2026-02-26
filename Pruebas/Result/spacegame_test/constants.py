"""
constants.py - All fixed game constants.
"""

GAME_VERSION   = "v0.0.1"
GAME_TITLE_BASE = "It's a simple game: Exploration spaceship"
GAME_TITLE      = f"{GAME_TITLE_BASE} {GAME_VERSION}"

# --- Screen ---
DEFAULT_WIDTH  = 1280
DEFAULT_HEIGHT = 720
FPS_TARGET     = 60

# --- World ---
SECTOR_MIN   = -99
SECTOR_MAX   =  99
SECTOR_COUNT = 199
POS_MIN      = -99
POS_MAX      =  99
POS_COUNT    = 199
WRAP_THRESHOLD = 100   # abs(pos) >= 100 => wrap to next sector

# --- Tile / Zoom ---
TILE_SIZE_DEFAULT = 16   # pixels per tile at 100 %
ZOOM_DEFAULT = 1.0
ZOOM_MIN     = 0.25
ZOOM_MAX     = 3.0
ZOOM_STEP    = 0.10
ZOOM_DISPLAY_TICKS = 3 * FPS_TARGET   # 3 s

# --- Camera ---
CAMERA_DRAG_BUTTON = 3   # right mouse button

# --- Ticks ---
TICKS_PER_SECOND      = FPS_TARGET
SHIP_MOVE_TICKS       = 20
SHIP_ENERGY_GEN_TICKS = 20
GRAVITY_CYCLE_TICKS   = 45
JUMP_RECHARGE_TICKS   = 90
BATTLE_EXIT_TICKS     = 90
SHIELD_REPAIR_DELAY   = 90
AUTOSAVE_DEFAULT_MIN  = 15

# --- HUD ---
HUD_TOP_HEIGHT    = 30
HUD_BOTTOM_HEIGHT = 50
HUD_PADDING       = 6
HUD_BTN_WIDTH     = 110
HUD_BTN_HEIGHT    = 38

# --- Asteroids ---
SECTOR_00_AST_MIN = 10
SECTOR_00_AST_MAX = 99

# --- Module shapes (0=empty, 1=slot, 'X'=center, 'A'=alt-slot) ---
SHIP_SHAPE = [
    [0, 0, 1, 0, 0],
    [0, 1,'X', 1, 0],
    [1, 1, 1, 1, 1],
]
PROBE_SHAPE = [
    [0, 1, 0],
    [1,'X', 1],
    [0, 1, 0],
]
SHIPYARD_SHAPE = [
    [1, 1, 1, 1, 1],
    [1, 1,'A', 1, 1],
    [1, 1,'X', 1, 1],
    [1,'A', 1,'A', 1],
    [1, 1, 1, 1, 1],
]

# --- Module base stats ---
MODULE_INTEGRITY_BASE  = 10
CENTRAL_ENERGY_STORAGE = 10
STORAGE_BASE           = 10

# --- Default upgrade levels ---
UPGRADE_DEFAULTS = {
    "module_slots":      1,
    "module_integrity":  1,
    "shot_distance":     3,
    "explosive_power":   0,
    "probe_count":       0,
    "mine_count":        0,
    "camouflage":        0,
    "storage":           1,
    "energy_gen":        0,
    "shield_gen":        0,
    "mineral_processor": 0,
    "surveillance":      5,
    "repair_speed":      0,
    "jumps":             0,
    "conversion_list":   1,
}

# --- Difficulty starting resources ---
DIFFICULTY_RESOURCES = {
    "very_easy": {"minerals": 50,  "metals": 20,  "metalloids": 20,  "nonmetals": 20,  "energy": 30},
    "easy":      {"minerals": 80,  "metals": 35,  "metalloids": 35,  "nonmetals": 35,  "energy": 50},
    "medium":    {"minerals": 120, "metals": 50,  "metalloids": 50,  "nonmetals": 50,  "energy": 80},
    "hard":      {"minerals": 150, "metals": 70,  "metalloids": 70,  "nonmetals": 70,  "energy": 100},
    "very_hard": {"minerals": 200, "metals": 100, "metalloids": 100, "nonmetals": 100, "energy": 150},
}

# --- Groups ---
GROUP_NATURE     = 0
GROUP_PLAYER     = 1
GROUP_ENEMY_BASE = 2

# --- Projectiles ---
BULLET_DISTANCE_DEFAULT  = 3
MISSILE_DISTANCE_DEFAULT = 3
MINE_DISTANCE_DEFAULT    = 3

# --- Big entities ---
BLACK_HOLE_MIN_INTEGRITY = 10_000_000
SUN_MIN_INTEGRITY        = 10_000

# --- Shield ---
SHIELD_OFFSET = 3

# --- Camouflage energy ---
CAMOUFLAGE_ACTIVATE_COST   = 1
CAMOUFLAGE_MAINTAIN_DIVISOR = 4

# --- Menu stars ---
MENU_STAR_COUNT    = 120
MENU_STAR_SPEED_MIN = 1.0
MENU_STAR_SPEED_MAX = 3.5

# --- Fonts (fixed-width) ---
FONT_NAME  = "Courier New"
FONT_HUGE  = 64
FONT_LARGE = 48
FONT_MED   = 24
FONT_SMALL = 16
FONT_TINY  = 12

# --- Directions ---
DIR_UP    = 0
DIR_RIGHT = 1
DIR_DOWN  = 2
DIR_LEFT  = 3
DIR_DELTA = {
    DIR_UP:    ( 0, -1),
    DIR_RIGHT: ( 1,  0),
    DIR_DOWN:  ( 0,  1),
    DIR_LEFT:  (-1,  0),
}

# --- Paths ---
LOG_DIR  = "logs"
SAVE_DIR = "saves"

# Language
DEFAULT_LANGUAGE = 'en'
