"""
ui/menu_ingame.py - In-game pause menu overlay.
"""
from __future__ import annotations
import pygame
from localization import t
from ui.widgets import Button
from constants import FONT_NAME

def _font(size):
    try:    return pygame.font.SysFont(FONT_NAME, size)
    except: return pygame.font.Font(None, size)

class PauseMenu:
    def __init__(self, game):
        self.game = game
        self._f   = _font(22)
        self._fs  = _font(14)
        w, h = game.screen_width, game.screen_height
        bw, bh = 240, 44
        cx = w//2 - bw//2
        sy = h//2 - 110
        sp = 54
        defs = [
            (t("pause_continue"),  self._continue),
            (t("pause_save"),      self._save),
            (t("pause_save_as"),   self._save_as),
            (t("pause_settings"),  self._settings),
            (t("pause_main_menu"), self._main_menu),
        ]
        self.buttons = [
            Button(pygame.Rect(cx, sy+i*sp, bw, bh), lbl,
                   font=self._f, on_click=cb,
                   color_bg=(35,35,55), color_hover=(75,75,135))
            for i,(lbl,cb) in enumerate(defs)
        ]
        self._sel = 0; self.buttons[0].selected = True
        self._ask_name   = False
        self._name_input = None

    # ── Callbacks ─────────────────────────────────────────
    def _continue(self):
        from game_state import State
        self.game.pop_state()
        self.game.active_menu = None

    def _save(self):
        from saves.save_manager import SaveManager
        g = self.game
        if not g.save_name:
            g.save_name = (g.ship_name or "save").replace(" ", "_")
        SaveManager.save(g)

    def _save_as(self):
        # Toggle save-as input
        self._ask_name = not self._ask_name
        if self._ask_name:
            w, h = self.game.screen_width, self.game.screen_height
            self._name_input = __import__("ui.widgets", fromlist=["TextInput"]).TextInput(
                pygame.Rect(w//2-120, h//2+140, 240, 28), self._fs,
                initial=self.game.save_name)

    def _settings(self):
        from game_state import State
        from ui.menu_settings import SettingsMenu
        self.game.active_menu = SettingsMenu(self.game, back_state=State.PAUSED)
        self.game.push_state(State.SETTINGS)

    def _main_menu(self):
        from game_state import State
        from ui.menu_main import MainMenu
        self.game.active_menu = MainMenu(self.game)
        self.game.state = State.MAIN_MENU

    # ── Event / update / draw ─────────────────────────────
    def handle_event(self, event):
        if self._ask_name and self._name_input:
            self._name_input.handle_event(event)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                self.game.save_name = self._name_input.text or self.game.save_name
                from saves.save_manager import SaveManager
                SaveManager.save(self.game, self.game.save_name)
                self._ask_name = False; return True
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_DOWN, pygame.K_s):
                self._move(1); return True
            if event.key in (pygame.K_UP, pygame.K_w):
                self._move(-1); return True
            if event.key in (pygame.K_RETURN, pygame.K_f):
                cb = self.buttons[self._sel].on_click
                if cb: cb(); return True
            if event.key == pygame.K_ESCAPE:
                self._continue(); return True
        for b in self.buttons: b.handle_event(event)
        return False

    def _move(self, d):
        self._sel = (self._sel + d) % len(self.buttons)
        for i,b in enumerate(self.buttons): b.selected = (i==self._sel)

    def update(self): pass

    def draw(self, surface):
        g  = self.game
        w, h = g.screen_width, g.screen_height
        # Dark overlay
        ov = pygame.Surface((w, h), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 160))
        surface.blit(ov, (0, 0))
        # Panel
        pw, ph = 300, 340
        px, py = w//2-pw//2, h//2-ph//2-20
        pygame.draw.rect(surface, (20,20,35), pygame.Rect(px,py,pw,ph))
        pygame.draw.rect(surface, (80,80,120), pygame.Rect(px,py,pw,ph), 2)
        ts = self._f.render("PAUSED", True, (200,200,200))
        surface.blit(ts, (w//2-ts.get_width()//2, py+14))
        for b in self.buttons: b.draw(surface)
        if self._ask_name and self._name_input:
            ls = self._fs.render(t("pause_save_as")+":", True, g.settings.color("info"))
            surface.blit(ls, (w//2-ls.get_width()//2, h//2+120))
            self._name_input.draw(surface)
