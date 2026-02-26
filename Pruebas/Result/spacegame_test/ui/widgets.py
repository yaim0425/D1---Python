"""
ui/widgets.py - Reusable UI widgets. All support mouse click AND keyboard navigation.
"""
from __future__ import annotations
import pygame
from typing import Callable, Optional

class Button:
    def __init__(self, rect: pygame.Rect, text: str,
                 color_bg=(50,50,70), color_hover=(90,90,150),
                 color_text=(220,220,220), color_disabled=(35,35,45),
                 font=None, enabled=True, on_click: Callable=None):
        self.rect           = rect
        self.text           = text
        self.color_bg       = color_bg
        self.color_hover    = color_hover
        self.color_text     = color_text
        self.color_disabled = color_disabled
        self.font           = font
        self.enabled        = enabled
        self.on_click       = on_click
        self.hovered        = False
        self.selected       = False
        self.cooldown: float = 0.0   # 0.0-1.0

    def handle_event(self, event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.enabled and self.rect.collidepoint(event.pos):
                if self.on_click: self.on_click()
                return True
        elif event.type == pygame.KEYDOWN and self.selected and self.enabled:
            if event.key in (pygame.K_RETURN, pygame.K_f, pygame.K_SPACE):
                if self.on_click: self.on_click()
                return True
        return False

    def draw(self, surface, font=None):
        f = font or self.font
        if not self.enabled:
            bg = self.color_disabled
        elif self.selected or self.hovered:
            bg = self.color_hover
        else:
            bg = self.color_bg
        if self.cooldown > 0:
            bg = tuple(int(c * (1.0 - self.cooldown * 0.6)) for c in bg)
        pygame.draw.rect(surface, bg, self.rect)
        pygame.draw.rect(surface, (130, 130, 160), self.rect, 1)
        if f:
            col = self.color_text if self.enabled else (70,70,80)
            ts  = f.render(self.text, True, col)
            tx  = self.rect.x + (self.rect.width  - ts.get_width())  // 2
            ty  = self.rect.y + (self.rect.height - ts.get_height()) // 2
            surface.blit(ts, (tx, ty))


class TabBar:
    def __init__(self, rect: pygame.Rect, tabs: list, font,
                 color_active=(90,90,170), color_inactive=(40,40,60),
                 color_text=(220,220,220)):
        self.rect            = rect
        self.tab_names       = tabs
        self.font            = font
        self.color_active    = color_active
        self.color_inactive  = color_inactive
        self.color_text      = color_text
        self.active_index    = 0
        tw = rect.width // max(len(tabs), 1)
        self.tab_rects = [pygame.Rect(rect.x + i*tw, rect.y, tw, rect.height)
                          for i in range(len(tabs))]

    def handle_event(self, event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.tab_rects):
                if r.collidepoint(event.pos):
                    self.active_index = i; return True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.active_index = max(0, self.active_index - 1); return True
            if event.key == pygame.K_RIGHT:
                self.active_index = min(len(self.tab_names)-1, self.active_index+1); return True
        return False

    @property
    def active_tab(self): return self.tab_names[self.active_index]

    def draw(self, surface):
        for i, (name, r) in enumerate(zip(self.tab_names, self.tab_rects)):
            bg = self.color_active if i == self.active_index else self.color_inactive
            pygame.draw.rect(surface, bg, r)
            pygame.draw.rect(surface, (140, 140, 190), r, 1)
            s = self.font.render(name, True, self.color_text)
            surface.blit(s, (r.x + (r.width - s.get_width())//2,
                              r.y + (r.height - s.get_height())//2))


class TextInput:
    def __init__(self, rect: pygame.Rect, font, max_len=24,
                 placeholder="", initial=""):
        self.rect        = rect
        self.font        = font
        self.max_len     = max_len
        self.placeholder = placeholder
        self.text        = initial
        self.focused     = False
        self._cursor     = 0

    def handle_event(self, event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.focused = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.focused:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.focused = False
            elif len(self.text) < self.max_len and event.unicode.isprintable():
                self.text += event.unicode
            return True
        return False

    def draw(self, surface, color_bg=(15,15,25),
             color_fg=(220,220,220), color_border=(90,90,150)):
        pygame.draw.rect(surface, color_bg, self.rect)
        border_col = color_border if self.focused else (55,55,75)
        pygame.draw.rect(surface, border_col, self.rect,
                         2 if self.focused else 1)
        display = self.text if self.text else self.placeholder
        col     = color_fg if self.text else (70,70,90)
        s = self.font.render(display, True, col)
        surface.blit(s, (self.rect.x+5,
                         self.rect.y+(self.rect.height-s.get_height())//2))
        if self.focused:
            self._cursor = (self._cursor + 1) % 60
            if self._cursor < 30:
                cx = self.rect.x + 5 + s.get_width() + 2
                cy = self.rect.y + 4
                pygame.draw.line(surface, color_fg,
                                 (cx, cy), (cx, cy+self.rect.height-8), 2)


class Slider:
    def __init__(self, rect: pygame.Rect, min_val, max_val, value, font, step=0.1):
        self.rect     = rect
        self.min_val  = min_val
        self.max_val  = max_val
        self.value    = value
        self.font     = font
        self.step     = step
        self.dragging = False

    def handle_event(self, event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True; self._set(event.pos[0]); return True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._set(event.pos[0]); return True
        return False

    def _set(self, mx):
        f = (mx - self.rect.x) / max(self.rect.width, 1)
        f = max(0.0, min(1.0, f))
        raw = self.min_val + f * (self.max_val - self.min_val)
        self.value = max(self.min_val, min(self.max_val,
                         round(raw / self.step) * self.step))

    def draw(self, surface, color_bg=(25,25,40),
             color_fill=(70,110,200), color_handle=(170,170,210)):
        pygame.draw.rect(surface, color_bg, self.rect)
        f  = (self.value - self.min_val) / max(self.max_val - self.min_val, 0.001)
        fw = int(self.rect.width * f)
        pygame.draw.rect(surface, color_fill,
                         pygame.Rect(self.rect.x, self.rect.y, fw, self.rect.height))
        pygame.draw.rect(surface, (90,90,130), self.rect, 1)
        hx = self.rect.x + fw
        pygame.draw.rect(surface, color_handle,
                         pygame.Rect(hx-3, self.rect.y, 6, self.rect.height))
        vs = self.font.render(f"{self.value:.1f}", True, (190,190,190))
        surface.blit(vs, (self.rect.x + self.rect.width + 6,
                          self.rect.y + (self.rect.height - vs.get_height())//2))


class ColorPicker:
    """RGB picker using 3 sliders."""
    def __init__(self, x, y, color: tuple, font, label=""):
        self.label = label
        self.font  = font
        h, pad = 18, 4
        self.sliders = [
            Slider(pygame.Rect(x+14, y+i*(h+pad), 140, h),
                   0, 255, float(color[i]), font, 1.0)
            for i in range(3)
        ]

    @property
    def color(self): return tuple(int(s.value) for s in self.sliders)

    def handle_event(self, event):
        changed = False
        for s in self.sliders:
            if s.handle_event(event): changed = True
        return changed

    def draw(self, surface):
        for s, lbl in zip(self.sliders, ("R","G","B")):
            s.draw(surface)
            ls = self.font.render(lbl, True, (160,160,160))
            surface.blit(ls, (s.rect.x - 14, s.rect.y))
        # Preview swatch
        r = self.sliders[0].rect
        prev = pygame.Rect(r.x+155, r.y-6, 28, 28)
        pygame.draw.rect(surface, self.color, prev)
        pygame.draw.rect(surface, (130,130,130), prev, 1)
        if self.label:
            ls = self.font.render(self.label, True, (160,160,160))
            surface.blit(ls, (r.x, r.y - 18))
