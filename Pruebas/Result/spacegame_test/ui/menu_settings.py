"""
ui/menu_settings.py - Settings menu with 3 tabs: Colors, Controls, Other.
"""
from __future__ import annotations
import pygame
from localization import t, set_language, available_languages, language_display_name
from ui.widgets import Button, TabBar, Slider, ColorPicker, TextInput
from constants import FONT_NAME

def _font(size):
    try:    return pygame.font.SysFont(FONT_NAME, size)
    except: return pygame.font.Font(None, size)

class SettingsMenu:
    def __init__(self, game, back_state: str = "main_menu"):
        self.game       = game
        self.back_state = back_state
        self._f  = _font(20)
        self._fs = _font(13)
        w, h = game.screen_width, game.screen_height

        self.tab_bar = TabBar(
            pygame.Rect(w//2-300, 70, 600, 36),
            [t("tab_colors"), t("tab_controls"), t("tab_other")],
            self._fs
        )

        # ── Colors tab ──────────────────────────────────
        s = game.settings
        color_keys = ["background","enemy","player","positive","negative","neutral","info"]
        color_lbls = ["col_background","col_enemy","col_player",
                      "col_positive","col_negative","col_neutral","col_info"]
        self._pickers = []
        px = w//2-300; py = 130
        for i, (ck, cl) in enumerate(zip(color_keys, color_lbls)):
            col = s.color(ck)
            row = i // 2; half = i % 2
            cx = px + half * 310
            cy = py + row * 90
            self._pickers.append((ck, ColorPicker(cx, cy, col, self._fs, label=t(cl))))

        # ── Controls tab ────────────────────────────────
        self._binding_actions = [
            "move_up","move_down","move_left","move_right",
            "fire","confirm","zoom_in","zoom_out","zoom_reset",
            "show_fps","show_grid","entity_menu","exit_menu","switch_entity",
        ]
        self._binding_keys = [
            "ctrl_move_up","ctrl_move_down","ctrl_move_left","ctrl_move_right",
            "ctrl_fire","ctrl_confirm","ctrl_zoom_in","ctrl_zoom_out","ctrl_zoom_reset",
            "ctrl_show_fps","ctrl_show_grid","ctrl_entity_menu","ctrl_exit_menu","ctrl_switch_entity",
        ]
        self._remap_slot  = None   # (action, slot_index) waiting for key press
        self._ctrl_scroll = 0
        self._ctrl_rects  = []     # populated on first draw

        # ── Other tab ────────────────────────────────────
        oy = 140
        self._langs = available_languages()   # live list from lang/*.json
        cur_lang = s.language if s.language in self._langs else (self._langs[0] if self._langs else "en")
        self._lang_idx   = self._langs.index(cur_lang) if cur_lang in self._langs else 0
        self._orig_lang  = cur_lang              # to detect change on Apply
        self._orig_fs    = s.fullscreen          # to detect change on Apply
        self._btn_lang_l = Button(pygame.Rect(w//2-80, oy,    26, 26), "<", font=self._fs,
                                  on_click=self._lang_prev,
                                  color_bg=(35,50,75), color_hover=(65,90,140))
        self._btn_lang_r = Button(pygame.Rect(w//2+54, oy,    26, 26), ">", font=self._fs,
                                  on_click=self._lang_next,
                                  color_bg=(35,50,75), color_hover=(65,90,140))
        self._sfx_slider   = Slider(pygame.Rect(w//2-80, oy+50,  200, 20),
                                    0.0, 1.0, s.sfx_volume,   self._fs, 0.05)
        self._music_slider = Slider(pygame.Rect(w//2-80, oy+90,  200, 20),
                                    0.0, 1.0, s.music_volume, self._fs, 0.05)
        self._auto_slider  = Slider(pygame.Rect(w//2-80, oy+130, 200, 20),
                                    1, 60, float(s.autosave_minutes), self._fs, 1.0)
        self._fs_idx = 0 if s.fullscreen else 1
        self._btn_fs_l = Button(pygame.Rect(w//2-80, oy+170, 26, 26), "<", font=self._fs,
                                on_click=self._fs_prev,
                                color_bg=(35,50,75), color_hover=(65,90,140))
        self._btn_fs_r = Button(pygame.Rect(w//2+54, oy+170, 26, 26), ">", font=self._fs,
                                on_click=self._fs_next,
                                color_bg=(35,50,75), color_hover=(65,90,140))
        self._restart_pending = False   # shown after apply needs restart

        # Apply / back buttons
        self.btn_apply = Button(pygame.Rect(w//2+50, h-60, 130, 36), t("btn_apply"),
                                font=self._fs, on_click=self._apply,
                                color_bg=(30,70,30), color_hover=(50,130,50))
        self.btn_back  = Button(pygame.Rect(w//2-180, h-60, 120, 36), t("menu_back"),
                                font=self._fs, on_click=self._back,
                                color_bg=(35,35,55), color_hover=(65,65,110))

    # ── Language / fullscreen helpers ─────────────────────
    def _lang_prev(self): self._lang_idx = (self._lang_idx-1) % max(len(self._langs),1)
    def _lang_next(self): self._lang_idx = (self._lang_idx+1) % max(len(self._langs),1)
    def _fs_prev(self):   self._fs_idx   = (self._fs_idx-1) % 2
    def _fs_next(self):   self._fs_idx   = (self._fs_idx+1) % 2

    # ── Apply / back ──────────────────────────────────────
    def _apply(self):
        import sys, os
        s = self.game.settings

        # ── Always-safe changes (no restart needed) ────────
        for ck, picker in self._pickers:
            s.colors[ck] = list(picker.color)
        s.sfx_volume       = self._sfx_slider.value
        s.music_volume     = self._music_slider.value
        s.autosave_minutes = int(self._auto_slider.value)

        # ── Changes that require restart ───────────────────
        new_lang = self._langs[self._lang_idx] if self._langs else "en"
        new_fs   = (self._fs_idx == 0)
        needs_restart = (new_lang != self._orig_lang or new_fs != self._orig_fs)

        s.language   = new_lang
        s.fullscreen = new_fs
        s.save()

        if needs_restart:
            self._restart_pending = True
            self.game.add_notification(t("restarting"), 999)
            # Flush display so user sees the message briefly
            try:
                import pygame as _pg
                _pg.display.flip()
                _pg.time.delay(600)
            except Exception:
                pass
            # Restart the process with the same arguments
            try:
                os.execv(sys.executable, [sys.executable] + sys.argv)
            except Exception:
                # execv not available (Windows edge case) — exit and let user relaunch
                self.game.running = False
        else:
            set_language(s.language)
            self.game.add_notification(t("saved"), 120)

    def _back(self):
        self.game.state = self.back_state
        from ui.menu_main import MainMenu
        from game_state import State
        if self.back_state == State.MAIN_MENU:
            self.game.active_menu = MainMenu(self.game)
        else:
            self.game.pop_state()

    # ── Event ─────────────────────────────────────────────
    def handle_event(self, event):
        self.tab_bar.handle_event(event)

        tab = self.tab_bar.active_index

        if tab == 0:  # Colors
            for _, picker in self._pickers:
                picker.handle_event(event)

        elif tab == 1:  # Controls
            if self._remap_slot is not None:
                # Waiting for a key
                if event.type == pygame.KEYDOWN:
                    action, slot = self._remap_slot
                    self.game.settings.set_binding(
                        action, slot, {"type":"key","value":event.key})
                    self._remap_slot = None
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    action, slot = self._remap_slot
                    self.game.settings.set_binding(
                        action, slot, {"type":"mouse","value":event.button})
                    self._remap_slot = None
                return
            # Scroll through ctrl list
            if event.type == pygame.MOUSEWHEEL:
                self._ctrl_scroll = max(0, self._ctrl_scroll - event.y)
            # Click on binding button (detected in draw loop rects)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, action, slot in self._ctrl_rects:
                    if rect.collidepoint(event.pos):
                        self._remap_slot = (action, slot)
                        return

        elif tab == 2:  # Other
            for w in [self._btn_lang_l, self._btn_lang_r,
                      self._btn_fs_l,   self._btn_fs_r]:
                w.handle_event(event)
            for sl in [self._sfx_slider, self._music_slider, self._auto_slider]:
                sl.handle_event(event)

        self.btn_apply.handle_event(event)
        self.btn_back.handle_event(event)

    def update(self): pass

    # ── Draw ──────────────────────────────────────────────
    def draw(self, surface):
        g  = self.game
        bg = g.settings.color("background")
        surface.fill(bg)
        w, h = g.screen_width, g.screen_height
        ic   = g.settings.color("info")
        wc   = (210, 210, 210)

        # Title
        ts = self._f.render(t("menu_settings"), True, wc)
        surface.blit(ts, (w//2-ts.get_width()//2, 20))

        self.tab_bar.draw(surface)

        tab = self.tab_bar.active_index
        if   tab == 0: self._draw_colors(surface, g, ic, wc)
        elif tab == 1: self._draw_controls(surface, g, ic, wc)
        elif tab == 2: self._draw_other(surface, g, ic, wc)

        self.btn_apply.draw(surface)
        self.btn_back.draw(surface)

    def _draw_colors(self, surface, g, ic, wc):
        for _, picker in self._pickers:
            picker.draw(surface)

    def _draw_controls(self, surface, g, ic, wc):
        w, h = g.screen_width, g.screen_height
        self._ctrl_rects = []
        bw, bh = 160, 22; pad = 6
        base_y = 125
        vis = 12
        start = min(self._ctrl_scroll, max(0, len(self._binding_actions)-vis))
        lbl_x = w//2 - 340
        b1_x  = w//2 - 10
        b2_x  = w//2 + 178

        # Headers
        for txt, x in [(t("ctrl_move_up").split()[0]+"…", lbl_x),
                       ("Binding 1", b1_x), ("Binding 2", b2_x)]:
            s = self._fs.render(txt, True, ic)
            surface.blit(s, (x, base_y - 18))

        for i in range(vis):
            ai = start + i
            if ai >= len(self._binding_actions): break
            action = self._binding_actions[ai]
            key    = self._binding_keys[ai]
            y = base_y + i * (bh + pad)

            lbl = self._fs.render(t(key), True, (190,190,190))
            surface.blit(lbl, (lbl_x, y + (bh-lbl.get_height())//2))

            bindings = g.settings.get_bindings(action)
            for slot, (bx, b) in enumerate(zip([b1_x, b2_x], bindings)):
                btext = self._fmt_binding(b)
                # highlight if awaiting remap for this slot
                is_waiting = (self._remap_slot == (action, slot))
                bg = (100,50,50) if is_waiting else (35,35,55)
                hv = (160,80,80) if is_waiting else (65,65,110)
                rect = pygame.Rect(bx, y, bw, bh)
                pygame.draw.rect(surface, bg, rect)
                pygame.draw.rect(surface, (100,100,130), rect, 1)
                bs = self._fs.render(btext if not is_waiting else t("ctrl_press_any"),
                                     True, (210,210,210))
                surface.blit(bs, (rect.x+4, rect.y+(bh-bs.get_height())//2))
                self._ctrl_rects.append((rect, action, slot))

        if self._remap_slot:
            msg = self._fs.render(t("ctrl_press_any"), True, g.settings.color("info"))
            surface.blit(msg, (w//2-msg.get_width()//2, h-100))

    def _fmt_binding(self, b) -> str:
        if b is None: return "---"
        bt = b.get("type","")
        bv = b.get("value", 0)
        if bt == "key":
            try:   return pygame.key.name(bv).upper()
            except: return str(bv)
        if bt == "mouse":       return f"Mouse {bv}"
        if bt == "mouse_wheel": return f"Wheel {'+' if bv>0 else '-'}"
        if bt == "key_combo":
            try:
                parts = [pygame.key.name(k).upper() for k in bv if isinstance(k,int) and k>0]
                return "+".join(parts)
            except: return str(bv)
        return str(bv)

    def _draw_other(self, surface, g, ic, wc):
        w, h = g.screen_width, g.screen_height
        oy   = 140

        # Language display name from JSON
        lang_code = self._langs[self._lang_idx] if self._langs else "en"
        lang_label = language_display_name(lang_code)
        # Annotate if it differs from current (restart needed)
        if lang_code != self._orig_lang:
            lang_label += "  *"

        fs_label = t("opt_fullscreen") if self._fs_idx == 0 else t("opt_windowed")
        if (self._fs_idx == 0) != self._orig_fs:
            fs_label += "  *"

        items = [
            (t("set_language"),  oy,     lang_label),
            (t("set_sfx"),       oy+50,  None),
            (t("set_music"),     oy+90,  None),
            (t("set_autosave"),  oy+130, None),
            (t("set_window"),    oy+170, fs_label),
        ]
        for lbl, y, val in items:
            ls = self._fs.render(lbl, True, ic)
            surface.blit(ls, (w//2-280, y + 4))
            if val:
                vs = self._fs.render(val, True, wc)
                surface.blit(vs, (w//2-40, y + 4))

        self._btn_lang_l.draw(surface); self._btn_lang_r.draw(surface)
        self._sfx_slider.draw(surface)
        self._music_slider.draw(surface)
        self._auto_slider.draw(surface)
        self._btn_fs_l.draw(surface);  self._btn_fs_r.draw(surface)

        # Restart warning
        needs_restart = (lang_code != self._orig_lang or
                         (self._fs_idx == 0) != self._orig_fs)
        if needs_restart:
            warn = self._fs.render("*  " + t("restart_required"), True, g.settings.color("negative"))
            surface.blit(warn, (w//2 - warn.get_width()//2, oy + 215))

        # Available languages hint
        hint = self._fs.render(
            f"{len(self._langs)} language(s) found in lang/",
            True, (70, 70, 90))
        surface.blit(hint, (w//2 - hint.get_width()//2, h - 100))
