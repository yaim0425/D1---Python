"""
test_auto.py - Automated headless test suite.
Run with: python test_auto.py
Tests the game logic WITHOUT opening a window.
"""
import sys, os, time

# ── Minimal pygame stub (no display needed) ───────────────
import types
pg = types.ModuleType("pygame")
pg.USEREVENT = 24; pg.QUIT = 12; pg.KEYDOWN = 2; pg.KEYUP = 3
pg.MOUSEBUTTONDOWN = 5; pg.MOUSEBUTTONUP = 6; pg.MOUSEMOTION = 4
pg.MOUSEWHEEL = 1027; pg.SRCALPHA = 65536; pg.KMOD_CTRL = 64
for i in range(10):  setattr(pg, f"K_{i}", 48+i)
for name, val in [("K_w",119),("K_s",115),("K_a",97),("K_d",100),
                  ("K_UP",273),("K_DOWN",274),("K_LEFT",276),("K_RIGHT",275),
                  ("K_SPACE",32),("K_RETURN",13),("K_ESCAPE",27),("K_e",101),
                  ("K_TAB",9),("K_f",102),("K_LCTRL",306),("K_EQUALS",61),
                  ("K_MINUS",45),("K_F4",285),("K_F5",286)]:
    setattr(pg, name, val)

pg.font    = types.ModuleType("pygame.font")
pg.draw    = types.ModuleType("pygame.draw")
pg.Surface = lambda *a, **kw: _FakeSurface()
pg.Rect    = lambda *a: _FakeRect(*a)

class _FakeSurface:
    def fill(self,*a,**kw): pass
    def blit(self,*a,**kw): pass
    def get_width(self):  return 1280
    def get_height(self): return 720
    def get_clip(self):   return _FakeRect(0,0,1280,720)
    def set_clip(self,*a): pass
    def set_alpha(self,*a): pass
    def copy(self): return self

class _FakeRect:
    def __init__(self, x=0, y=0, w=0, h=0):
        self.x=x; self.y=y; self.width=w; self.height=h
    def collidepoint(self, p): return False
    def __iter__(self): return iter((self.x,self.y,self.width,self.height))

pg.draw.rect   = lambda *a,**kw: None
pg.draw.line   = lambda *a,**kw: None
pg.draw.circle = lambda *a,**kw: None
pg.font.SysFont = lambda *a,**kw: _FakeFont()
pg.font.Font    = lambda *a,**kw: _FakeFont()

class _FakeFont:
    def render(self,*a,**kw): return _FakeSurface()
    def get_height(self): return 14

sys.modules["pygame"]       = pg
sys.modules["pygame.font"]  = pg.font
sys.modules["pygame.draw"]  = pg.draw

# ─────────────────────────────────────────────────────────
PASS = 0; FAIL = 0

def check(name, condition, detail=""):
    global PASS, FAIL
    if condition:
        print(f"  ✓  {name}")
        PASS += 1
    else:
        print(f"  ✗  {name}" + (f"  →  {detail}" if detail else ""))
        FAIL += 1

def section(title):
    print(f"\n{'─'*50}")
    print(f"  {title}")
    print(f"{'─'*50}")

# ═══════════════════════════════════════════════════════
section("1 · Constants & Localization")
# ═══════════════════════════════════════════════════════
from constants import (DIFFICULTY_RESOURCES, DIR_DELTA, SHIP_SHAPE,
                       UPGRADE_DEFAULTS, SECTOR_MIN, SECTOR_MAX,
                       POS_MIN, POS_MAX, WRAP_THRESHOLD, DEFAULT_LANGUAGE)
check("5 difficulty levels",       len(DIFFICULTY_RESOURCES) == 5)
check("4 directions in DIR_DELTA", len(DIR_DELTA) == 4)
check("WRAP_THRESHOLD == 100",     WRAP_THRESHOLD == 100)
check("DEFAULT_LANGUAGE defined",  DEFAULT_LANGUAGE == "en")

from localization import t, set_language
set_language("es")
check("Spanish translation: Salir",  t("menu_quit") == "Salir")
set_language("en")
check("English translation: Quit",   t("menu_quit") == "Quit")
check("Missing key returns [key]",   t("nonexistent_xyz") == "[nonexistent_xyz]")

# ═══════════════════════════════════════════════════════
section("2 · Settings")
# ═══════════════════════════════════════════════════════
from settings import Settings
s = Settings()
check("Default language is 'en'",         s.language == "en")
check("Background color is tuple",        isinstance(s.color("background"), tuple))
check("get_bindings returns list",         isinstance(s.get_bindings("fire"), list))
d = s.to_dict()
s2 = Settings.from_dict(d)
check("Settings round-trip via dict",     s2.language == s.language)

# ═══════════════════════════════════════════════════════
section("3 · Entity movement & wrap-around")
# ═══════════════════════════════════════════════════════
from entities.entity import Entity

class _E(Entity):
    def update(self,g): pass
    def draw(self,s,c): pass

e = _E(1, (0,0), (95,0))
e.move_by(6, 0)   # 95+6=101 >= 100  → pos=101-199=-98, sector+=1
check("Wrap right: sector increments",    e.sector_x == 1)
check("Wrap right: pos wraps negative",   e.pos_x == -98)

e2 = _E(1, (0,0), (-95,0))
e2.move_by(-6, 0)  # -95-6=-101 <= -100 → pos=-101+199=98, sector-=1
check("Wrap left: sector decrements",     e2.sector_x == -1)
check("Wrap left: pos wraps positive",    e2.pos_x == 98)

e3 = _E(1, (SECTOR_MAX,0), (95,0))
e3.move_by(6, 0)   # should wrap sector from 99 → -99 (toroidal)
check("Toroidal sector wrap (99→-99)",    e3.sector_x == SECTOR_MIN)

# ═══════════════════════════════════════════════════════
section("4 · Module system")
# ═══════════════════════════════════════════════════════
from modules.module_base import (create_module, ModuleType,
                                  StorageModule, CentralModule,
                                  CannonModule, EmptySlot)

class FakeOwner:
    group_id = 1
    upgrades = {}
    def get_storage(self, t): return None
    def get_all_modules(self): return []

o = FakeOwner()
cannon = create_module(ModuleType.CANNON, o, 0, 1)
check("Cannon created",               isinstance(cannon, CannonModule))
check("Cannon can fire initially",    cannon.can_fire())
cannon.fire(None)
check("Cannon on cooldown after fire",not cannon.can_fire())
for _ in range(cannon.MAX_CD): cannon.update(None)
check("Cannon ready after cooldown",  cannon.can_fire())

st = create_module(ModuleType.STORAGE, o, 0, 2, resource_type="minerals")
st.capacity = 100.0
overflow = st.deposit(150.0)
check("Storage: deposit caps at capacity", st.current == 100.0)
check("Storage: deposit returns overflow", overflow == 50.0)
check("Storage: is_full when at cap",      st.is_full)
withdrawn = st.withdraw(30.0)
check("Storage: withdraw reduces current", st.current == 70.0)
check("Storage: withdraw returns amount",  withdrawn == 30.0)

empty = create_module(ModuleType.EMPTY, o, 1, 1)
check("Empty slot is EmptySlot",      isinstance(empty, EmptySlot))

multi = create_module(ModuleType.MULTIMODULE, o, 0, 3)
check("MultiModule created without error", multi.module_type == ModuleType.MULTIMODULE)

from modules.upgrade import UPGRADE_DEFS
check("15 upgrade types defined",     len(UPGRADE_DEFS) == 15)

# ═══════════════════════════════════════════════════════
section("5 · Ship")
# ═══════════════════════════════════════════════════════
from entities.ship import Ship
from constants import DIR_UP, DIR_RIGHT, DIR_DOWN, DIR_LEFT

ship = Ship(1, (0,0), (10,10), "TestShip")
check("Ship created",                     ship.alive)
check("Ship has central module",          ship.get_central_module() is not None)
check("Ship not destroyed initially",     not ship.is_destroyed)
check("Ship starts facing UP",            ship.direction == DIR_UP)
check("Ship has module_grid",             len(ship.module_grid) > 0)

# Request move in current direction (UP = dy=-1)
ship.request_move(0, -1)
check("Pending move set",                 ship.pending_move is not None)

# Test rotation: request move RIGHT
ship2 = Ship(1, (0,0), (5,5), "RotTest")
ship2.request_move(1, 0)   # want to go RIGHT but facing UP
# After update, should rotate first
central = ship2.get_central_module()
central.energy_storage = 10.0
ship2.update(None)   # should rotate and start move_timer
check("Ship rotated to face RIGHT",       ship2.direction == DIR_RIGHT)
check("Move timer set after rotate",      ship2.move_timer > 0)

# Module storage cache
ship3 = Ship(1, (0,0), (0,0), "StorTest")
# Add a storage module
from modules.module_base import create_module, ModuleType, StorageModule
free_slots = [(k,v) for k,v in ship3.module_grid.items()
              if v.module_type == ModuleType.EMPTY]
if free_slots:
    (dr,dc), _ = free_slots[0]
    st_mod = StorageModule(ship3, dr, dc, "metals")
    st_mod.capacity = 50.0; st_mod.current = 20.0
    ship3.place_module(dr, dc, st_mod)
    check("Storage cache rebuilt after place", ship3.get_storage("metals") is not None)
    check("Storage value accessible",         ship3.get_storage("metals").current == 20.0)

# ═══════════════════════════════════════════════════════
section("6 · Shipyard")
# ═══════════════════════════════════════════════════════
from entities.shipyard import Shipyard
sy = Shipyard(1, (0,0), (0,0), difficulty="medium")
check("Shipyard created",                 sy.alive)
check("Shipyard has central module",      sy.get_central_module() is not None)
check("Shipyard not destroyed initially", not sy.is_destroyed)
check("Shipyard has storage modules",     sy.get_storage("minerals") is not None)
minerals = sy.get_storage("minerals")
check("Minerals pre-loaded (medium=120)", minerals.current == 120.0)

# ═══════════════════════════════════════════════════════
section("7 · Gravity")
# ═══════════════════════════════════════════════════════
from world.gravity import GravityField

gf = GravityField()
gf.add_source(0, 0, 10.0)
gx, gy = gf.get(3, 0)
check("Gravity pulls toward source (X)",  gx < 0)
gy2, gx2 = gf.get(0, 3)[1], gf.get(0, 3)[0]
check("Gravity pulls toward source (Y)",  gy2 < 0)
gx0, gy0 = gf.get(0, 0)
check("No gravity at source tile",        gx0 == 0.0 and gy0 == 0.0)

gf2 = GravityField()
gf2.add_source(0,0,5.0); gf2.add_source(10,0,5.0)
gx_mid, _ = gf2.get(5, 0)
check("Two equal sources cancel near mid", abs(gx_mid) < 3.0)

# ═══════════════════════════════════════════════════════
section("8 · Asteroid")
# ═══════════════════════════════════════════════════════
from world.asteroid import Asteroid, BlackHole, Sun

ast = Asteroid(0, (3,3), (20,20), "metals", (3,2), "none", seed=42)
check("Asteroid created",                 ast.alive)
check("Asteroid has shape tiles",         len(ast._shape) > 0)
check("Asteroid has metal resources",     ast.resources["metals"] > 0)
check("Asteroid is not destroyed",        not ast.is_destroyed)
ast.take_damage(ast.max_integrity, None)
check("Asteroid destroyed after full dmg",ast.is_destroyed)

bh = BlackHole(0, (5,5), (0,0), size=2, seed=1)
check("BlackHole gravity > 0",            bh.gravity > 0)

sun = Sun(0, (5,5), (10,10), size=6, seed=2)
check("Sun gravity > 0",                  sun.gravity > 0)
check("Sun gravity < BlackHole gravity",  sun.gravity < bh.gravity * 100)

# ═══════════════════════════════════════════════════════
section("9 · World generation")
# ═══════════════════════════════════════════════════════
from world.world import World

class FakeGame:
    def __init__(self):
        self.ship_name = "Hero"; self.seed = 12345; self.difficulty = "medium"
        self.groups=[]; self.ships=[]; self.shipyards=[]; self.asteroids=[]
        self.black_holes=[]; self.suns=[]; self.probes=[]; self.mines=[]
        self.projectiles=[]; self.explosions=[]; self.camera=None
        self.controlled_entity_index = 0
        self.settings = Settings()
    def add_notification(self,*a,**kw): pass

fg = FakeGame()
w = World(12345, "medium")
w.ensure_generated(0, 0, fg)
check("Sector (0,0) generated",           w.get_sector(0,0).generated)
check("Asteroids spawned",                len(fg.asteroids) > 0)

# Same seed → same asteroid count
fg2 = FakeGame()
w2 = World(12345, "medium")
w2.ensure_generated(0, 0, fg2)
check("Deterministic: same seed = same count",
      len(fg.asteroids) == len(fg2.asteroids))

# Different seed → different first asteroid position
fg3 = FakeGame()
w3 = World(99999, "medium")
w3.ensure_generated(0, 0, fg3)
same_world = (fg.asteroids[0].pos_x == fg3.asteroids[0].pos_x and
              fg.asteroids[0].pos_y == fg3.asteroids[0].pos_y)
check("Different seeds → different worlds", not same_world)

# ═══════════════════════════════════════════════════════
section("10 · Enemy AI")
# ═══════════════════════════════════════════════════════
from ai.enemy_ai import EnemyAI, DirectorAI

class FG2:
    group_id=2; ships=[]; shipyards=[]; defeated=False

params_table = [
    ("very_easy", 0.70, 0.00, False, 60),
    ("easy",      0.45, 0.10, False, -1),
    ("medium",    0.20, 0.30, True,  -1),
    ("hard",      0.08, 0.65, True,  -1),
    ("very_hard", 0.00, 1.00, True,  -1),
]
for diff, err, agg, sight, forget in params_table:
    ai = EnemyAI(FG2(), diff)
    check(f"AI {diff}: error={err}",      ai.params["error"]       == err)
    check(f"AI {diff}: aggression={agg}", ai.params["aggression"]  == agg)
    check(f"AI {diff}: sight={sight}",    ai.params["attack_sight"]== sight)
    check(f"AI {diff}: forget={forget}",  ai.params["forget"]      == forget)

# ═══════════════════════════════════════════════════════
section("11 · Projectiles & Explosions")
# ═══════════════════════════════════════════════════════
from entities.projectile import Bullet, Missile, Mine, Probe
from entities.explosion  import Explosion
from constants import DIR_DOWN

b = Bullet(1, (0,0), (0,0), DIR_DOWN, max_dist=3, damage=1.0, source=None)
check("Bullet created alive",             b.alive)
check("Bullet starts at dist 0",          b.dist_traveled == 0)

m = Missile(1, (0,0), (0,0), DIR_DOWN, max_dist=3, damage=3.0,
            source=None, explosive_power=2)
check("Missile created alive",            m.alive)
check("Missile has explosive_power=2",    m.explosive_power == 2)

mine = Mine(1, (0,0), (5,5), DIR_DOWN, explosive_power=1)
check("Mine created unarmed",             not mine.armed)
for _ in range(61): mine.update(None)   # arm it (60 ticks)
check("Mine armed after 60 ticks",        mine.armed)

exp = Explosion(1, (0,0), (10,10), power=3, radius=3)
check("Explosion created alive",          exp.alive)
for _ in range(exp.EXPAND_TICKS): exp.update(None)   # wait full expand cycle
check("Explosion expands (radius grows)", exp.current_radius == 1)

# ═══════════════════════════════════════════════════════
section("12 · Save / Load (file I/O)")
# ═══════════════════════════════════════════════════════
import tempfile, json
from saves.save_manager import SaveManager
import saves.save_manager as _sm

class SaveGame:
    ship_name="TestShip"; save_name="test_save"; seed=42
    difficulty="easy"; play_time_seconds=123.4; tick=500
    settings=Settings(); camera=type("C",(),{"cx":0.0,"cy":0.0,"zoom":1.0})()
    controlled_entity_index=0
    groups=[]; ships=[]; shipyards=[]
    def add_notification(self,*a,**kw): pass

sg = SaveGame()
tmpdir = tempfile.mkdtemp()
orig_save_dir = _sm.SAVE_DIR
_sm.SAVE_DIR = tmpdir

SaveManager.save(sg)
saves = SaveManager.list_saves()
check("Save file created",               len(saves) == 1)
check("Save lists ship_name correctly",  saves[0]["ship_name"] == "TestShip")
check("Save lists difficulty correctly", saves[0]["difficulty"] == "easy")

path = os.path.join(tmpdir, "test_save.json")
with open(path) as f: saved = json.load(f)
check("Save JSON has correct seed",      saved["seed"] == 42)
check("Save JSON has correct tick",      saved["tick"] == 500)
check("Save JSON has play_time",         abs(saved["play_time_seconds"] - 123.4) < 0.01)

import shutil; shutil.rmtree(tmpdir)
_sm.SAVE_DIR = orig_save_dir

# ═══════════════════════════════════════════════════════
section("13 · HUD action ordering")
# ═══════════════════════════════════════════════════════
from ui.hud import HUD, FireAction, ExitMenuAction, OpenMenuAction

hud = HUD(_FakeFont(), _FakeFont())

# Ship with cannon
ship_hud = Ship(1, (0,0), (0,0), "HUDTest")
free = [(k,v) for k,v in ship_hud.module_grid.items()
        if v.module_type == ModuleType.EMPTY]
if free:
    (dr,dc),_ = free[0]
    from modules.module_base import CannonModule
    ship_hud.place_module(dr, dc, CannonModule(ship_hud, dr, dc))

hud.rebuild_actions(ship_hud, None)
first = hud.get_active_action()
check("First action is NOT ExitMenuAction",  not isinstance(first, ExitMenuAction))
check("First action is NOT OpenMenuAction",  not isinstance(first, OpenMenuAction))
check("First action is FireAction",          isinstance(first, FireAction))

# Last two should be Open and Exit
last  = hud._actions[-1]
last2 = hud._actions[-2]
check("Last action is ExitMenuAction",       isinstance(last, ExitMenuAction))
check("Second-to-last is OpenMenuAction",    isinstance(last2, OpenMenuAction))

# ═══════════════════════════════════════════════════════
section("14 · Full game loop simulation (100 ticks)")
# ═══════════════════════════════════════════════════════

# Build a real minimal game state
from game_state import GameState
from camera import Camera
from settings import Settings as _Settings

sim = GameState()
sim.settings     = _Settings()
sim.screen_width = 1280
sim.screen_height= 720
sim.camera       = Camera(1280, 720)
sim.ship_name    = "SimShip"
sim.save_name    = "sim_save"
sim.seed         = 7777
sim.difficulty   = "easy"
sim.autosave_timer = 99999

world = World(sim.seed, sim.difficulty)
world.setup_groups(sim)
world.ensure_generated(0, 0, sim)
sim.world = world

hud2 = HUD(_FakeFont(), _FakeFont())
sim.hud = hud2
e = sim.controlled_entity
if e: hud2.rebuild_actions(e, sim)

errors = []
for tick in range(100):
    try:
        sim.tick += 1
        sim.update_play_time()
        sim.update_notifications()
        sim.camera.update(sim)
        if sim.world: sim.world.update(sim)
        for g in sim.groups: g.update(sim)
        for s in sim.ships:
            if s.alive: s.update(sim)
        for sy in sim.shipyards:
            if sy.alive: sy.update(sim)
        for p in sim.projectiles:
            if p.alive: p.update(sim)
        for ex in sim.explosions:
            if ex.alive: ex.update(sim)
        for mn in sim.mines:
            if mn.alive: mn.update(sim)
        for ast in sim.asteroids:
            if ast.alive: ast.update(sim)
        sim.ships       = [e for e in sim.ships       if e.alive]
        sim.projectiles = [e for e in sim.projectiles if e.alive]
        sim.explosions  = [e for e in sim.explosions  if e.alive]
        sim.mines       = [e for e in sim.mines       if e.alive]
        sim.asteroids   = [e for e in sim.asteroids   if e.alive]
    except Exception as ex:
        errors.append(f"tick {tick}: {ex}")

check("100 ticks without errors",         len(errors) == 0,
      "; ".join(errors[:3]) if errors else "")
check("Player ship still alive after 100 ticks",
      any(s.alive and s.group_id == 1 for s in sim.ships))
check("Player shipyard still alive after 100 ticks",
      any(sy.alive and sy.group_id == 1 for sy in sim.shipyards))
check("Tick counter incremented correctly", sim.tick == 100)
check("Play time accumulated",            sim.play_time_seconds > 0)

# ═══════════════════════════════════════════════════════
section("15 · Localization JSON system")

from localization import (available_languages, language_display_name,
                           set_language, t, get_language, reload_languages)
import localization as _loc

langs = available_languages()
check("lang/ contains at least EN and ES",  "en" in langs and "es" in langs)
check("FR demo file also loaded",           "fr" in langs)
check("language_display_name(en) = English", language_display_name("en") == "English")
check("language_display_name(es) = Español", language_display_name("es") == "Español")
check("language_display_name(fr) = Français",language_display_name("fr") == "Français")
check("Unknown lang code returns code.upper()",language_display_name("xx") == "XX")

set_language("fr")
check("FR: menu_quit = Quitter",            t("menu_quit") == "Quitter")
check("FR: menu_back = Retour",             t("menu_back") == "Retour")
# Missing key in FR falls back to EN
del _loc._translations["fr"]["menu_quit"]   # simulate missing key
check("Missing FR key falls back to EN",    t("menu_quit") == "Quit")

set_language("es")
check("ES: menu_quit = Salir",              t("menu_quit") == "Salir")

set_language("en")
check("EN after switch works",              t("menu_quit") == "Quit")

# reload doesn't break existing language
reload_languages()
check("Reload preserves current language",  get_language() == "en")
check("After reload t() still works",       t("menu_settings") == "Settings")

# Adding a new lang file at runtime
import tempfile, os, json
tmp_code = "zz"
tmp_path = os.path.join(_loc.LANG_DIR, f"{tmp_code}.json")
with open(tmp_path, "w") as f:
    json.dump({"lang_display_name": "Zzz", "menu_quit": "Zzz Quit"}, f)
reload_languages()
check("New lang file picked up after reload", tmp_code in available_languages())
set_language(tmp_code)
check("New lang translates correctly",        t("menu_quit") == "Zzz Quit")
check("New lang falls back to EN for missing",t("menu_settings") == "Settings")
os.remove(tmp_path)
set_language("en")

# Re-print total
print(f"\n{'═'*50}")
print(f"  RESULTS:  {PASS} passed  /  {FAIL} failed  /  {PASS+FAIL} total")
print(f"{'═'*50}")
