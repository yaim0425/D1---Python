"""
settings.py - User config (colors, controls, options). Saved to settings.json.
"""
import json, os, pygame
from constants import AUTOSAVE_DEFAULT_MIN, DEFAULT_LANGUAGE

SETTINGS_FILE = "settings.json"

DEFAULT_COLORS = {
    "background": (0,   0,   0),
    "enemy":      (220, 30,  30),
    "player":     (30,  220, 30),
    "positive":   (30,  220, 30),
    "negative":   (220, 30,  30),
    "neutral":    (160, 160, 160),
    "info":       (160, 60,  220),
    "grid":       (35,  35,  35),
}

# Binding format: {"type":"key"|"mouse"|"mouse_wheel"|"key_combo", "value": int or [int,int]}
DEFAULT_CONTROLS = {
    "move_up":        [{"type":"key","value":pygame.K_w},     {"type":"key","value":pygame.K_UP}],
    "move_down":      [{"type":"key","value":pygame.K_s},     {"type":"key","value":pygame.K_DOWN}],
    "move_left":      [{"type":"key","value":pygame.K_a},     {"type":"key","value":pygame.K_LEFT}],
    "move_right":     [{"type":"key","value":pygame.K_d},     {"type":"key","value":pygame.K_RIGHT}],
    "fire":           [{"type":"key","value":pygame.K_SPACE}, {"type":"mouse","value":1}],
    "confirm":        [{"type":"key","value":pygame.K_f},     {"type":"key","value":pygame.K_RETURN}],
    "zoom_in":        [{"type":"mouse_wheel","value":1},      {"type":"key","value":pygame.K_EQUALS}],
    "zoom_out":       [{"type":"mouse_wheel","value":-1},     {"type":"key","value":pygame.K_MINUS}],
    "zoom_reset":     [{"type":"key_combo","value":[pygame.K_LCTRL,pygame.K_0]}, None],
    "show_fps":       [{"type":"key","value":pygame.K_F4},    None],
    "show_grid":      [{"type":"key","value":pygame.K_F5},    None],
    "entity_menu":    [{"type":"key","value":pygame.K_e},     None],
    "exit_menu":      [{"type":"key","value":pygame.K_ESCAPE},None],
    "switch_entity":  [{"type":"key","value":pygame.K_TAB},   None],
    "action_scroll_prev": [{"type":"key_combo","value":[pygame.K_LCTRL,-1]}, None],
    "action_scroll_next": [{"type":"key_combo","value":[pygame.K_LCTRL, 1]}, None],
    "action_1": [{"type":"key","value":pygame.K_1}, None],
    "action_2": [{"type":"key","value":pygame.K_2}, None],
    "action_3": [{"type":"key","value":pygame.K_3}, None],
    "action_4": [{"type":"key","value":pygame.K_4}, None],
    "action_5": [{"type":"key","value":pygame.K_5}, None],
    "action_6": [{"type":"key","value":pygame.K_6}, None],
    "action_7": [{"type":"key","value":pygame.K_7}, None],
    "action_8": [{"type":"key","value":pygame.K_8}, None],
    "action_9": [{"type":"key","value":pygame.K_9}, None],
}

class Settings:
    def __init__(self):
        self.colors          = {k: list(v) for k, v in DEFAULT_COLORS.items()}
        self.controls        = {k: list(v) for k, v in DEFAULT_CONTROLS.items()}
        self.language        = DEFAULT_LANGUAGE
        self.sfx_volume      = 0.8
        self.music_volume    = 0.5
        self.autosave_minutes= AUTOSAVE_DEFAULT_MIN
        self.fullscreen      = True

    def color(self, name: str) -> tuple:
        return tuple(self.colors.get(name, [255, 0, 255]))

    def get_bindings(self, action: str) -> list:
        return self.controls.get(action, [None, None])

    def set_binding(self, action: str, slot: int, binding):
        if action not in self.controls:
            self.controls[action] = [None, None]
        self.controls[action][slot] = binding

    def save(self):
        data = {"colors":self.colors,"controls":self.controls,
                "language":self.language,"sfx_volume":self.sfx_volume,
                "music_volume":self.music_volume,
                "autosave_minutes":self.autosave_minutes,"fullscreen":self.fullscreen}
        try:
            with open(SETTINGS_FILE,"w",encoding="utf-8") as f: json.dump(data,f,indent=2)
        except OSError: pass

    def load(self):
        if not os.path.exists(SETTINGS_FILE): return
        try:
            with open(SETTINGS_FILE,"r",encoding="utf-8") as f: data = json.load(f)
            self.colors           = data.get("colors",          self.colors)
            self.controls         = data.get("controls",        self.controls)
            self.language         = data.get("language",        self.language)
            self.sfx_volume       = data.get("sfx_volume",      self.sfx_volume)
            self.music_volume     = data.get("music_volume",    self.music_volume)
            self.autosave_minutes = data.get("autosave_minutes",self.autosave_minutes)
            self.fullscreen       = data.get("fullscreen",      self.fullscreen)
        except (OSError, json.JSONDecodeError): pass

    def to_dict(self):
        return {"colors":self.colors,"controls":self.controls,
                "language":self.language,"sfx_volume":self.sfx_volume,
                "music_volume":self.music_volume,
                "autosave_minutes":self.autosave_minutes,"fullscreen":self.fullscreen}

    @classmethod
    def from_dict(cls, data: dict):
        s = cls()
        s.colors           = data.get("colors",          s.colors)
        s.controls         = data.get("controls",        s.controls)
        s.language         = data.get("language",        s.language)
        s.sfx_volume       = data.get("sfx_volume",      s.sfx_volume)
        s.music_volume     = data.get("music_volume",    s.music_volume)
        s.autosave_minutes = data.get("autosave_minutes",s.autosave_minutes)
        s.fullscreen       = data.get("fullscreen",      s.fullscreen)
        return s
