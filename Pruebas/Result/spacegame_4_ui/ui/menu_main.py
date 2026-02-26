"""
ui/menu_main.py - Main menu: animated title (gray ↔ random vivid),
moving diagonal stars, 4 buttons, version bottom-right.
"""
from __future__ import annotations
import random, math
import pygame
from localization import t
from constants import GAME_TITLE_BASE, GAME_VERSION, MENU_STAR_COUNT, FONT_NAME
from ui.widgets import Button

def _vivid(rng):
    h = rng.uniform(0, 360); s = rng.uniform(0.7,1.0); v = rng.uniform(0.8,1.0)
    c = v*s; x = c*(1-abs((h/60)%2-1)); m = v-c
    if   h<60:  r,g,b = c,x,0
    elif h<120: r,g,b = x,c,0
    elif h<180: r,g,b = 0,c,x
    elif h<240: r,g,b = 0,x,c
    elif h<300: r,g,b = x,0,c
    else:       r,g,b = c,0,x
    return (int((r+m)*255), int((g+m)*255), int((b+m)*255))

def _font(size):
    try:    return pygame.font.SysFont(FONT_NAME, size)
    except: return pygame.font.Font(None, size)

class Star:
    def __init__(self, w, h, rng):
        self.w=w; self.h=h
        self.x=rng.uniform(0,w); self.y=rng.uniform(0,h)
        self.spd=rng.uniform(1.0,3.5); self.sz=rng.randint(1,3)
        self.col=_vivid(rng)
    def update(self):
        self.x+=self.spd; self.y+=self.spd
        if self.x>self.w: self.x-=self.w
        if self.y>self.h: self.y-=self.h
    def draw(self, surface):
        pygame.draw.circle(surface, self.col, (int(self.x),int(self.y)), self.sz)

class MainMenu:
    TOGGLE = 60   # ticks between title color swaps

    def __init__(self, game):
        self.game = game
        self._rng  = random.Random()
        w,h = game.screen_width, game.screen_height
        self.stars = [Star(w,h,self._rng) for _ in range(MENU_STAR_COUNT)]

        self._gray     = True
        self._timer    = 0
        self._title_col = (155,155,155)
        self._alt_col   = _vivid(self._rng)

        self._font_title = _font(56)
        self._font_btn   = _font(22)
        self._font_ver   = _font(14)

        bw,bh = 260,46; cx = w//2-bw//2; sy0 = h//2+20
        sp = 58
        defs = [
            (t("menu_play_solo"),   self._solo),
            (t("menu_multiplayer"), self._mp),
            (t("menu_settings"),    self._settings),
            (t("menu_quit"),        self._quit),
        ]
        self.buttons = [
            Button(pygame.Rect(cx, sy0+i*sp, bw, bh), lbl,
                   font=self._font_btn, on_click=cb,
                   color_bg=(35,35,55), color_hover=(75,75,135))
            for i,(lbl,cb) in enumerate(defs)
        ]
        self._sel = 0; self.buttons[0].selected = True

    # ── Callbacks ─────────────────────────────────────────
    def _solo(self):
        from game_state import State
        from ui.menu_saves import SoloSubmenu
        self.game.active_menu = SoloSubmenu(self.game)
        self.game.push_state(State.SOLO_SUBMENU)

    def _mp(self):
        from game_state import State
        self.game.push_state(State.MULTIPLAYER_MSG)

    def _settings(self):
        from game_state import State
        from ui.menu_settings import SettingsMenu
        self.game.active_menu = SettingsMenu(self.game, back_state=State.MAIN_MENU)
        self.game.push_state(State.SETTINGS)

    def _quit(self): self.game.running = False

    # ── Event / update / draw ─────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_DOWN, pygame.K_s, pygame.K_TAB):
                self._move_sel(1); return True
            if event.key in (pygame.K_UP, pygame.K_w):
                self._move_sel(-1); return True
            if event.key in (pygame.K_RETURN, pygame.K_f):
                cb = self.buttons[self._sel].on_click
                if cb: cb(); return True
        for btn in self.buttons: btn.handle_event(event)
        return False

    def _move_sel(self, d):
        self._sel = (self._sel + d) % len(self.buttons)
        for i,b in enumerate(self.buttons): b.selected = (i==self._sel)

    def update(self):
        for s in self.stars: s.update()
        self._timer += 1
        if self._timer >= self.TOGGLE:
            self._timer = 0
            if self._gray:
                self._title_col = self._alt_col; self._gray = False
            else:
                self._title_col = (155,155,155); self._gray = True
                self._alt_col   = _vivid(self._rng)

    def draw(self, surface):
        g = self.game
        surface.fill(g.settings.color("background"))
        for s in self.stars: s.draw(surface)
        w,h = g.screen_width, g.screen_height

        # Title
        ts = self._font_title.render(GAME_TITLE_BASE, True, self._title_col)
        surface.blit(ts, (w//2 - ts.get_width()//2, h//4 - ts.get_height()//2))

        # Buttons
        for btn in self.buttons: btn.draw(surface)

        # Version
        vs = self._font_ver.render(GAME_VERSION, True, g.settings.color("neutral"))
        surface.blit(vs, (w - vs.get_width()-10, h - vs.get_height()-8))
