"""
ui/menu_synthesis.py - Entity menu (same as E key):
Tabs: Modules, Synthesize, Decompose, Upgrades, Storage.
"""
from __future__ import annotations
import pygame
from localization import t
from ui.widgets import Button, TabBar
from modules.module_base import ModuleType, StorageModule, EmptySlot
from modules.upgrade import UPGRADE_DEFS
from constants import FONT_NAME, UPGRADE_DEFAULTS

def _font(size):
    try:    return pygame.font.SysFont(FONT_NAME, size)
    except: return pygame.font.Font(None, size)


class SynthesisMenu:
    """
    Full-screen entity management overlay.
    Shows info for the currently controlled entity.
    """
    TAB_MODULES  = 0
    TAB_SYNTH    = 1
    TAB_DECOMP   = 2
    TAB_UPGRADES = 3
    TAB_STORAGE  = 4

    def __init__(self, game):
        self.game    = game
        self._f      = _font(18)
        self._fs     = _font(13)
        self._ft     = _font(11)
        w, h = game.screen_width, game.screen_height

        # Panel dimensions
        self.pw, self.ph = 700, h - 120
        self.px = w//2 - self.pw//2
        self.py = 60

        self.tab_bar = TabBar(
            pygame.Rect(self.px, self.py+36, self.pw, 30),
            [t("tab_modules"), t("tab_synth"), t("tab_decomp"),
             t("tab_upgrades"), t("tab_storage")],
            self._fs
        )
        self.btn_close = Button(
            pygame.Rect(self.px+self.pw-90, self.py+4, 86, 28),
            t("btn_close"), font=self._fs, on_click=self._close,
            color_bg=(60,30,30), color_hover=(120,50,50)
        )
        self._scroll   = 0
        self._sel_upg  = None   # selected upgrade name

        # Module placement state
        self._sel_slot  = None   # (dr,dc) selected slot
        self._sel_mod   = None   # ModuleType string to place

        # Click-rect lists — populated on first draw of each tab
        self._slot_rects    = []
        self._modtype_rects = []
        self._synth_rects   = []
        self._decomp_rects  = []
        self._upg_rects     = []

    # ── Close ─────────────────────────────────────────────
    def _close(self):
        from game_state import State
        self.game.pop_state()
        self.game.active_menu = None

    # ── Event ─────────────────────────────────────────────
    def handle_event(self, event):
        self.tab_bar.handle_event(event)
        self.btn_close.handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._close(); return True

        tab = self.tab_bar.active_index
        g   = self.game
        e   = g.controlled_entity

        if tab == self.TAB_UPGRADES and e is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, name in self._upg_rects:
                    if rect.collidepoint(event.pos):
                        self._sel_upg = name; return True
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN,pygame.K_f):
                if self._sel_upg and e:
                    e.upgrade_queue.start(self._sel_upg, g)
                    return True

        if tab == self.TAB_SYNTH and e is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, mtype in self._synth_rects:
                    if rect.collidepoint(event.pos):
                        e.synth_queue.add_synth(mtype, g); return True

        if tab == self.TAB_DECOMP and e is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, mod in self._decomp_rects:
                    if rect.collidepoint(event.pos):
                        e.synth_queue.add_decomp(mod, g); return True

        if tab == self.TAB_MODULES and e is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # slot click
                for rect, key in self._slot_rects:
                    if rect.collidepoint(event.pos):
                        self._sel_slot = key; return True
                # mod-type click in sidebar
                for rect, mtype in self._modtype_rects:
                    if rect.collidepoint(event.pos):
                        self._sel_mod = mtype
                        if self._sel_slot and mtype:
                            from modules.module_base import create_module
                            dr,dc = self._sel_slot
                            mod = create_module(mtype, e, dr, dc)
                            e.place_module(dr, dc, mod)
                            self._sel_slot = None
                        return True

        if event.type == pygame.MOUSEWHEEL:
            self._scroll = max(0, self._scroll - event.y)

        return False

    def update(self): pass

    # ── Draw ──────────────────────────────────────────────
    def draw(self, surface):
        g  = self.game
        w, h = g.screen_width, g.screen_height

        # Dark overlay
        ov = pygame.Surface((w, h), pygame.SRCALPHA)
        ov.fill((0,0,0,170))
        surface.blit(ov, (0,0))

        # Panel
        panel_rect = pygame.Rect(self.px, self.py, self.pw, self.ph)
        pygame.draw.rect(surface, (18,18,30), panel_rect)
        pygame.draw.rect(surface, (80,80,120), panel_rect, 2)

        # Title: entity name
        e = g.controlled_entity
        ename = getattr(e,"ship_name",None) or type(e).__name__ if e else "---"
        ts = self._f.render(ename, True, g.settings.color("info"))
        surface.blit(ts, (self.px+8, self.py+8))

        self.btn_close.draw(surface)
        self.tab_bar.draw(surface)

        # Content area
        content_y = self.py + 74
        content_h = self.ph - 78
        cr = pygame.Rect(self.px+4, content_y, self.pw-8, content_h)

        # Clip drawing to panel
        old_clip = surface.get_clip()
        surface.set_clip(cr)

        tab = self.tab_bar.active_index
        if   tab == self.TAB_MODULES:  self._draw_modules(surface, g, e, cr)
        elif tab == self.TAB_SYNTH:    self._draw_synth(surface, g, e, cr)
        elif tab == self.TAB_DECOMP:   self._draw_decomp(surface, g, e, cr)
        elif tab == self.TAB_UPGRADES: self._draw_upgrades(surface, g, e, cr)
        elif tab == self.TAB_STORAGE:  self._draw_storage(surface, g, e, cr)

        surface.set_clip(old_clip)

    # ── Tab: Modules ──────────────────────────────────────
    def _draw_modules(self, surface, g, e, cr):
        self._slot_rects    = []
        self._modtype_rects = []
        if e is None: return

        # Draw module grid on left side
        grid_x = cr.x + 10
        grid_y = cr.y + 10
        tp = 28   # tile pixels for menu grid
        grid_mods = e.module_grid
        for (dr,dc), mod in grid_mods.items():
            sx = grid_x + (dc + 4) * (tp+2)
            sy = grid_y + (dr + 4) * (tp+2)
            mod.draw_tile(surface, sx, sy, tp, None)
            r = pygame.Rect(sx, sy, tp, tp)
            self._slot_rects.append((r, (dr,dc)))
            # Highlight selected
            if self._sel_slot == (dr,dc):
                pygame.draw.rect(surface,(255,255,0),r,2)

        # Module type sidebar
        avail_types = [
            ModuleType.ENGINE, ModuleType.GENERATOR, ModuleType.SHIELD_GEN,
            ModuleType.CANNON, ModuleType.PLASMA_CANNON, ModuleType.MISSILE,
            ModuleType.PLASMA_MISSILE, ModuleType.MINE_LAYER, ModuleType.PROBE_LAUNCHER,
            ModuleType.CAMOUFLAGE, ModuleType.SURVEILLANCE, ModuleType.REPAIR,
            ModuleType.STORAGE, ModuleType.MINERAL_PROC, ModuleType.MULTIMODULE,
        ]
        sx2 = cr.x + 280
        sy2 = cr.y + 10
        for i, mtype in enumerate(avail_types):
            row = i // 3; col = i % 3
            bx = sx2 + col * 120
            by = sy2 + row * 28
            r  = pygame.Rect(bx, by, 114, 24)
            bg = (60,60,100) if self._sel_mod == mtype else (35,35,55)
            pygame.draw.rect(surface, bg, r)
            pygame.draw.rect(surface,(100,100,130),r,1)
            label_key = f"mod_{mtype}" if f"mod_{mtype}" in __import__("localization").STRINGS else "mod_empty"
            lbl = self._ft.render(t(label_key) if label_key != "mod_empty" else mtype,
                                  True, (200,200,200))
            surface.blit(lbl,(bx+4, by+(24-lbl.get_height())//2))
            self._modtype_rects.append((r, mtype))

    # ── Tab: Synthesize ───────────────────────────────────
    def _draw_synth(self, surface, g, e, cr):
        self._synth_rects = []
        if e is None: return
        ic = g.settings.color("info")
        wc = (200,200,200)
        # Queue status
        sq = e.synth_queue
        if sq.proc_synth:
            msg = f"{t('in_progress')} ({sq.proc_synth['type']}) T:{sq.proc_synth['timer']}"
            surface.blit(self._fs.render(msg, True, ic),(cr.x+8,cr.y+8))
        for i,item in enumerate(sq.synth_queue):
            s=self._fs.render(f"  {i+1}. {item['type']}",True,wc)
            surface.blit(s,(cr.x+8, cr.y+30+i*20))

        # Synthesizable modules
        types = [ModuleType.ENGINE, ModuleType.GENERATOR, ModuleType.SHIELD_GEN,
                 ModuleType.CANNON, ModuleType.MISSILE, ModuleType.MINE_LAYER,
                 ModuleType.PROBE_LAUNCHER, ModuleType.CAMOUFLAGE,
                 ModuleType.STORAGE, ModuleType.SURVEILLANCE, ModuleType.REPAIR]
        bw,bh = 180,28; cols=3; pad=6
        base_y = cr.y + 100
        for i,mtype in enumerate(types):
            row=i//cols; col=i%cols
            bx = cr.x + 8 + col*(bw+pad)
            by = base_y + row*(bh+pad)
            r  = pygame.Rect(bx,by,bw,bh)
            pygame.draw.rect(surface,(35,35,55),r)
            pygame.draw.rect(surface,(90,90,130),r,1)
            lbl = self._fs.render(mtype.replace("_"," ").title(), True,wc)
            surface.blit(lbl,(bx+6,by+(bh-lbl.get_height())//2))
            self._synth_rects.append((r, mtype))

    # ── Tab: Decompose ────────────────────────────────────
    def _draw_decomp(self, surface, g, e, cr):
        self._decomp_rects = []
        if e is None: return
        wc = (200,200,200); ic=g.settings.color("info")
        sq = e.synth_queue
        if sq.proc_decomp:
            msg = f"{t('in_progress')} T:{sq.proc_decomp['timer']}"
            surface.blit(self._fs.render(msg,True,ic),(cr.x+8,cr.y+8))
        # List non-empty, non-central modules available to decompose
        mods = [m for m in e.get_all_modules()
                if m.module_type not in (ModuleType.EMPTY, ModuleType.CENTRAL)]
        bh = 26; pad = 4
        for i, mod in enumerate(mods[self._scroll:self._scroll+18]):
            by = cr.y + 8 + i*(bh+pad)
            r  = pygame.Rect(cr.x+8, by, 320, bh)
            pygame.draw.rect(surface,(35,35,55),r)
            pygame.draw.rect(surface,(80,80,110),r,1)
            integrity_pct = mod.integrity/max(mod.max_integrity,1)*100
            lbl = self._fs.render(
                f"{mod.module_type.replace('_',' ').title()}  {integrity_pct:.0f}%",
                True, wc)
            surface.blit(lbl,(r.x+6, r.y+(bh-lbl.get_height())//2))
            self._decomp_rects.append((r, mod))

    # ── Tab: Upgrades ─────────────────────────────────────
    def _draw_upgrades(self, surface, g, e, cr):
        self._upg_rects = []
        if e is None: return
        ic = g.settings.color("info"); wc=(200,200,200)

        # Active upgrade progress
        uq = e.upgrade_queue
        if uq.current:
            pct = 1.0 - uq.current["timer"] / max(
                UPGRADE_DEFS.get(uq.current["name"],{}).get("ticks",1) *
                (uq.current["target_level"]), 1)
            bar_w = int(300 * pct)
            bar_r = pygame.Rect(cr.x+8, cr.y+8, 300, 18)
            pygame.draw.rect(surface,(30,60,30),bar_r)
            pygame.draw.rect(surface,(50,180,50),pygame.Rect(cr.x+8,cr.y+8,bar_w,18))
            pygame.draw.rect(surface,(80,120,80),bar_r,1)
            lbl = self._fs.render(
                f"{t('in_progress')} {uq.current['name']} Lv.{uq.current['target_level']}",
                True,wc)
            surface.blit(lbl,(cr.x+8,cr.y+30))

        bh=28; pad=5; base_y=cr.y+60
        for i,(name,defn) in enumerate(UPGRADE_DEFS.items()):
            by = base_y + i*(bh+pad)
            if by > cr.y+cr.height-40: break
            cur_lv = e.upgrades.get(name, UPGRADE_DEFAULTS.get(name,0))
            can    = e.upgrade_queue.can_afford(name,g)
            bg = (30,60,30) if can else (35,35,55)
            sel= (name == self._sel_upg)
            if sel: bg = (60,100,60) if can else (55,55,80)
            r  = pygame.Rect(cr.x+8, by, self.pw-20, bh)
            pygame.draw.rect(surface, bg, r)
            pygame.draw.rect(surface,(90,90,130) if not sel else (180,200,100),r,1)
            lbl = self._fs.render(
                f"Lv.{cur_lv}  {t('upg_'+name) if 'upg_'+name in __import__('localization').STRINGS else name}",
                True, wc)
            surface.blit(lbl,(r.x+6, r.y+(bh-lbl.get_height())//2))
            # Cost hint on right
            cost_parts=[]
            for res in ("minerals","metals","metalloids","nonmetals","energy"):
                v=defn.get(res,0)
                if v: cost_parts.append(f"{res[:3].upper()}:{v*(cur_lv+1)}")
            cs = self._ft.render("  ".join(cost_parts), True, ic)
            surface.blit(cs,(r.x+r.width-cs.get_width()-4, r.y+(bh-cs.get_height())//2))
            self._upg_rects.append((r, name))

    # ── Tab: Storage ──────────────────────────────────────
    def _draw_storage(self, surface, g, e, cr):
        if e is None: return
        ic = g.settings.color("info"); wc=(200,200,200)
        storages = [m for m in e.get_all_modules() if isinstance(m, StorageModule)]
        bh = 32; pad = 6; base_y = cr.y + 10
        for i, st in enumerate(storages):
            by = base_y + i*(bh+pad)
            if by > cr.y+cr.height-40: break
            r  = pygame.Rect(cr.x+8, by, self.pw-20, bh)
            pygame.draw.rect(surface,(25,25,40),r)
            pygame.draw.rect(surface,(70,70,100),r,1)
            # Fill bar
            frac = st.fill_pct
            bar_col = g.settings.color("positive") if frac>0.75 else (
                      g.settings.color("negative") if frac<0.25 else g.settings.color("neutral"))
            bw = int((self.pw-24)*frac)
            pygame.draw.rect(surface, (*bar_col,80),
                             pygame.Rect(cr.x+8, by, bw, bh))
            # Labels
            rname = t(f"res_{st.resource_type}") if f"res_{st.resource_type}" in __import__("localization").STRINGS else st.resource_type
            lbl = self._fs.render(f"{rname}: {st.current:.1f} / {st.capacity:.1f}", True, wc)
            surface.blit(lbl,(r.x+6, r.y+(bh-lbl.get_height())//2))
            pct_s = self._ft.render(f"{frac*100:.1f}%", True, bar_col)
            surface.blit(pct_s,(r.x+r.width-pct_s.get_width()-6, r.y+(bh-pct_s.get_height())//2))
