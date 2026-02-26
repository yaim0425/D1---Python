"""
camera.py - Camera: zoom 25-300 %, pan/drag, world↔screen conversion.
"""
from __future__ import annotations
import pygame
from constants import TILE_SIZE_DEFAULT, ZOOM_DEFAULT, ZOOM_MIN, ZOOM_MAX, ZOOM_STEP, ZOOM_DISPLAY_TICKS, POS_COUNT, HUD_TOP_HEIGHT, HUD_BOTTOM_HEIGHT

class Camera:
    def __init__(self, screen_w: int, screen_h: int):
        self.screen_w  = screen_w
        self.screen_h  = screen_h
        self.hud_top    = HUD_TOP_HEIGHT
        self.hud_bottom = HUD_BOTTOM_HEIGHT
        self.cx: float  = 0.0   # camera center in world-tile coords
        self.cy: float  = 0.0
        self.zoom: float = ZOOM_DEFAULT
        self.dragging   = False
        self._drag_start_mouse = (0, 0)
        self._drag_start_world = (0.0, 0.0)
        self.centered   = True
        self.zoom_display_timer = 0
        self.zoom_display_alpha = 0

    @property
    def tile_px(self) -> int:
        return max(1, int(TILE_SIZE_DEFAULT * self.zoom))

    @property
    def play_top(self):    return self.hud_top
    @property
    def play_bottom(self): return self.screen_h - self.hud_bottom
    @property
    def play_h(self):      return self.play_bottom - self.play_top
    @property
    def play_cx(self):     return self.screen_w // 2
    @property
    def play_cy(self):     return self.play_top + self.play_h // 2

    # ── Conversion ────────────────────────────────────────────────
    def world_to_screen(self, sec_x, sec_y, tx, ty):
        wx = sec_x * POS_COUNT + tx
        wy = sec_y * POS_COUNT + ty
        tp = self.tile_px
        sx = self.play_cx + int((wx - self.cx) * tp)
        sy = self.play_cy + int((wy - self.cy) * tp)
        return sx, sy

    def screen_to_world(self, sx, sy):
        tp = self.tile_px
        wx = self.cx + (sx - self.play_cx) / tp
        wy = self.cy + (sy - self.play_cy) / tp
        return wx, wy

    def on_screen(self, sx, sy, tp=None) -> bool:
        tp = tp or self.tile_px
        return sx + tp > 0 and sx < self.screen_w and sy + tp > self.play_top and sy < self.play_bottom

    # ── Zoom ──────────────────────────────────────────────────────
    def zoom_in(self, game):
        nz = min(ZOOM_MAX, round(self.zoom + ZOOM_STEP, 2))
        if nz != self.zoom: self.zoom = nz; self._show_zoom()

    def zoom_out(self, game):
        nz = max(ZOOM_MIN, round(self.zoom - ZOOM_STEP, 2))
        if nz != self.zoom: self.zoom = nz; self._show_zoom()

    def zoom_reset(self, game):
        self.zoom = ZOOM_DEFAULT; self._show_zoom()

    def _show_zoom(self):
        self.zoom_display_timer = ZOOM_DISPLAY_TICKS
        self.zoom_display_alpha = 255

    # ── Drag ──────────────────────────────────────────────────────
    def start_drag(self, mouse_pos):
        self.dragging = True; self.centered = False
        self._drag_start_mouse = mouse_pos
        self._drag_start_world = (self.cx, self.cy)

    def update_drag(self, mouse_pos):
        if not self.dragging: return
        tp = self.tile_px
        dx = (mouse_pos[0] - self._drag_start_mouse[0]) / tp
        dy = (mouse_pos[1] - self._drag_start_mouse[1]) / tp
        self.cx = self._drag_start_world[0] - dx
        self.cy = self._drag_start_world[1] - dy

    def stop_drag(self): self.dragging = False

    # ── Center ────────────────────────────────────────────────────
    def center_on(self, sec_x, sec_y, tx, ty):
        self.cx = float(sec_x * POS_COUNT + tx)
        self.cy = float(sec_y * POS_COUNT + ty)
        self.centered = True

    # ── Update ────────────────────────────────────────────────────
    def update(self, game):
        if self.centered:
            e = game.controlled_entity
            if e: self.center_on(e.sector_x, e.sector_y, e.pos_x, e.pos_y)
        if self.zoom_display_timer > 0:
            self.zoom_display_timer -= 1
            if self.zoom_display_timer < 60:
                self.zoom_display_alpha = int(255 * self.zoom_display_timer / 60)

    # ── Draw grid ─────────────────────────────────────────────────
    def draw_grid(self, surface, game):
        if not game.grid_visible: return
        tp = self.tile_px
        if tp < 4: return
        gc = game.settings.color("grid")
        lw, tw = self.screen_to_world(0, self.play_top)
        rw, bw = self.screen_to_world(self.screen_w, self.play_bottom)
        for tx_i in range(int(lw)-1, int(rw)+2):
            sx = self.play_cx + int((tx_i - self.cx) * tp)
            if 0 <= sx <= self.screen_w:
                pygame.draw.line(surface, gc, (sx, self.play_top), (sx, self.play_bottom), 1)
        for ty_i in range(int(tw)-1, int(bw)+2):
            sy = self.play_cy + int((ty_i - self.cy) * tp)
            if self.play_top <= sy <= self.play_bottom:
                pygame.draw.line(surface, gc, (0, sy), (self.screen_w, sy), 1)

    # ── Draw zoom label ───────────────────────────────────────────
    def draw_zoom_label(self, surface, game, font):
        if self.zoom_display_timer <= 0: return
        from localization import t
        s = game.settings
        pct = int(self.zoom * 100)
        vc = s.color("positive") if pct > 100 else (s.color("negative") if pct < 100 else s.color("neutral"))
        ic = s.color("info")
        bg = s.color("background")
        a  = self.zoom_display_alpha
        lbl = font.render(t("zoom_label"), True, ic)
        val = font.render(str(pct), True, vc)
        pcs = font.render("%", True, ic)
        tw = lbl.get_width() + val.get_width() + pcs.get_width() + 8
        th = max(lbl.get_height(), val.get_height()) + 4
        x  = self.screen_w - tw - 14
        y  = self.play_bottom - th - 10
        bg_s = pygame.Surface((tw + 4, th), pygame.SRCALPHA)
        bg_s.fill((*bg, min(220, a)))
        surface.blit(bg_s, (x-2, y-2))
        def ba(sf, pos):
            t2 = sf.copy(); t2.set_alpha(a); surface.blit(t2, pos)
        cx = x
        ba(lbl, (cx, y)); cx += lbl.get_width() + 4
        ba(val, (cx, y)); cx += val.get_width()
        ba(pcs, (cx, y))
