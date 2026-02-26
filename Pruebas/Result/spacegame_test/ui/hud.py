"""
ui/hud.py - HUD top bar (position/sector/energy/damage/storage) and
bottom bar (action buttons with cooldown indicators).
"""
from __future__ import annotations
import pygame
from localization import t
from constants import (
    HUD_TOP_HEIGHT, HUD_BOTTOM_HEIGHT, HUD_PADDING, HUD_BTN_WIDTH, HUD_BTN_HEIGHT,
    FONT_NAME, GROUP_PLAYER
)
from modules.module_base import ModuleType

def _font(size):
    try:    return pygame.font.SysFont(FONT_NAME, size)
    except: return pygame.font.Font(None, size)


# ── Action definitions ────────────────────────────────────
class HUDAction:
    def __init__(self, label: str, key_hint: str, cooldown_ticks=0):
        self.label         = label
        self.key_hint      = key_hint
        self.cooldown_ticks = cooldown_ticks
        self._cd_remaining  = 0
        self.enabled        = True

    @property
    def cooldown_frac(self):
        if self.cooldown_ticks <= 0: return 0.0
        return self._cd_remaining / self.cooldown_ticks

    def tick(self):
        if self._cd_remaining > 0: self._cd_remaining -= 1

    def execute(self, entity, game): pass   # override per action


class FireAction(HUDAction):
    def __init__(self):
        super().__init__(t("act_fire"), "LMB/SPC", 10)
    def execute(self, entity, game):
        if self._cd_remaining > 0: return
        from entities.projectile import Bullet, PlasmaBullet
        from constants import UPGRADE_DEFAULTS, DIR_DELTA
        cannons = entity.get_modules_of_type(ModuleType.CANNON)
        plasma  = entity.get_modules_of_type(ModuleType.PLASMA_CANNON)
        fired   = False
        for cannon in cannons:
            if cannon.fire(game):
                dist = entity.upgrades.get("shot_distance", UPGRADE_DEFAULTS["shot_distance"])
                b = Bullet(entity.group_id, entity.sector,
                           (entity.pos_x, entity.pos_y),
                           entity.direction, dist, 1.0, entity)
                game.projectiles.append(b)
                fired = True; break
        if not fired:
            for cannon in plasma:
                if cannon.fire(game):
                    dist = entity.upgrades.get("shot_distance", UPGRADE_DEFAULTS["shot_distance"])
                    b = PlasmaBullet(entity.group_id, entity.sector,
                                     (entity.pos_x, entity.pos_y),
                                     entity.direction, dist, 2.0, entity)
                    game.projectiles.append(b)
                    break
        if fired: self._cd_remaining = self.cooldown_ticks


class MissileAction(HUDAction):
    def __init__(self):
        super().__init__(t("act_missile"), "M", 20)
    def execute(self, entity, game):
        if self._cd_remaining > 0: return
        launchers = entity.get_modules_of_type(ModuleType.MISSILE)
        plasma    = entity.get_modules_of_type(ModuleType.PLASMA_MISSILE)
        from entities.projectile import Missile
        from constants import UPGRADE_DEFAULTS, MISSILE_DISTANCE_DEFAULT
        for lnch in launchers + plasma:
            if lnch.fire(game):
                dist = entity.upgrades.get("shot_distance", UPGRADE_DEFAULTS["shot_distance"])
                ep   = entity.upgrades.get("explosive_power", 0)
                m = Missile(entity.group_id, entity.sector,
                            (entity.pos_x, entity.pos_y),
                            entity.direction, dist, 3.0, entity, ep)
                game.projectiles.append(m)
                self._cd_remaining = self.cooldown_ticks
                break


class MineAction(HUDAction):
    def __init__(self):
        super().__init__(t("act_mine"), "N", 30)
    def execute(self, entity, game):
        if self._cd_remaining > 0: return
        layers = entity.get_modules_of_type(ModuleType.MINE_LAYER)
        if not layers: return
        from entities.projectile import Mine
        from constants import DIR_DELTA
        dx, dy = DIR_DELTA[entity.direction]
        m = Mine(entity.group_id, entity.sector,
                 (entity.pos_x - dx, entity.pos_y - dy),
                 entity.direction,
                 entity.upgrades.get("explosive_power", 0))
        game.mines.append(m)
        self._cd_remaining = self.cooldown_ticks


class ProbeAction(HUDAction):
    def __init__(self):
        super().__init__(t("act_probe"), "P", 60)
    def execute(self, entity, game):
        if self._cd_remaining > 0: return
        launchers = entity.get_modules_of_type(ModuleType.PROBE_LAUNCHER)
        if not launchers: return
        from entities.projectile import Probe
        from constants import DIR_DELTA
        dx, dy = DIR_DELTA[entity.direction]
        p = Probe(entity.group_id, entity.sector,
                  (entity.pos_x + dx*2, entity.pos_y + dy*2), entity)
        game.probes.append(p)
        self._cd_remaining = self.cooldown_ticks


class CloakAction(HUDAction):
    def __init__(self):
        super().__init__(t("act_cloak"), "C", 0)
    def execute(self, entity, game):
        camos = entity.get_modules_of_type(ModuleType.CAMOUFLAGE)
        if not camos: return
        c = camos[0]
        if c.active_cloak: c.deactivate()
        else: c.activate(game)


class JumpAction(HUDAction):
    def __init__(self):
        super().__init__(t("act_jump"), "J", 0)
    def execute(self, entity, game):
        entity.attempt_jump(game)


class OpenMenuAction(HUDAction):
    def __init__(self):
        super().__init__(t("act_entity_menu"), "[E]", 0)
    def execute(self, entity, game):
        from ui.menu_synthesis import SynthesisMenu
        from game_state import State
        game.active_menu = SynthesisMenu(game)
        game.push_state(State.PAUSED)


class ExitMenuAction(HUDAction):
    def __init__(self):
        super().__init__(t("act_exit_menu"), "[ESC]", 0)
    def execute(self, entity, game):
        from ui.menu_ingame import PauseMenu
        from game_state import State
        game.active_menu = PauseMenu(game)
        game.push_state(State.PAUSED)


# ── HUD ───────────────────────────────────────────────────
class HUD:
    def __init__(self, font_med, font_small):
        self._fm  = font_med
        self._fs  = font_small
        self._actions: list    = []
        self._active_idx: int  = 0

    def rebuild_actions(self, entity, game):
        """Build action list. Combat actions first; menu shortcuts at the end."""
        combat = []
        if entity is not None:
            if entity.get_modules_of_type(ModuleType.CANNON) or \
               entity.get_modules_of_type(ModuleType.PLASMA_CANNON):
                combat.append(FireAction())
            if entity.get_modules_of_type(ModuleType.MISSILE) or \
               entity.get_modules_of_type(ModuleType.PLASMA_MISSILE):
                combat.append(MissileAction())
            if entity.get_modules_of_type(ModuleType.MINE_LAYER):
                combat.append(MineAction())
            if entity.get_modules_of_type(ModuleType.PROBE_LAUNCHER):
                combat.append(ProbeAction())
            if entity.get_modules_of_type(ModuleType.CAMOUFLAGE):
                combat.append(CloakAction())
            upg = getattr(entity, "upgrades", {})
            if upg.get("jumps", 0) > 0:
                combat.append(JumpAction())
        # Menu shortcuts always at the END so index 0 is never a menu action
        self._actions = combat + [OpenMenuAction(), ExitMenuAction()]
        self._active_idx = min(self._active_idx, max(0, len(self._actions) - 1))
        for a in self._actions:
            a.tick()

    def get_active_action(self):
        if not self._actions: return None
        return self._actions[self._active_idx]

    def select_action(self, idx: int):
        if 0 <= idx < len(self._actions):
            self._active_idx = idx

    def prev_action(self):
        if self._actions:
            self._active_idx = (self._active_idx - 1) % len(self._actions)

    def next_action(self):
        if self._actions:
            self._active_idx = (self._active_idx + 1) % len(self._actions)

    # ── Top bar ───────────────────────────────────────────
    def draw_top(self, surface, game):
        g  = game
        w  = g.screen_width
        bg = g.settings.color("background")
        ic = g.settings.color("info")
        pc = g.settings.color("positive")
        nc = g.settings.color("negative")
        nc2= g.settings.color("neutral")

        pygame.draw.rect(surface, (12,12,20),
                         pygame.Rect(0, 0, w, HUD_TOP_HEIGHT))
        pygame.draw.line(surface, (60,60,90), (0, HUD_TOP_HEIGHT-1), (w, HUD_TOP_HEIGHT-1))

        e = g.controlled_entity
        x = HUD_PADDING

        def lbl(text, col, bold=False):
            s = self._fm.render(text, True, col)
            surface.blit(s, (x, (HUD_TOP_HEIGHT - s.get_height()) // 2))
            return s.get_width() + HUD_PADDING

        def field(label_key, val, col):
            nonlocal x
            x += lbl(t(label_key), ic)
            x += lbl(str(val), col)
            x += 8

        if e:
            field("hud_pos",    f"{e.pos_x:+04d},{e.pos_y:+04d}", nc2)
            field("hud_sec",    f"{e.sector_x:+03d},{e.sector_y:+03d}", nc2)
            ep = getattr(e, "energy_pct", 0)
            ec = pc if ep > 0.5 else (nc if ep < 0.2 else nc2)
            field("hud_energy", f"{ep*100:05.1f}%", ec)
            dp = getattr(e, "damage_pct", 0)
            dc = nc if dp > 0.5 else (nc2 if dp > 0.1 else pc)
            field("hud_damage", f"{dp*100:05.1f}%", dc)
            sp = getattr(e, "storage_pct", 0)
            sc = pc if sp > 0.75 else (nc if sp > 0.9 else nc2)
            field("hud_storage",f"{sp*100:05.1f}%", sc)

        # FPS (right aligned)
        if g.fps_visible:
            fps_s = self._fs.render(f"FPS:{g._fps_display:.0f}", True, (100,200,100))
            surface.blit(fps_s, (w - fps_s.get_width() - 6,
                                  (HUD_TOP_HEIGHT - fps_s.get_height()) // 2))

    # ── Bottom bar ────────────────────────────────────────
    def draw_bottom(self, surface, game):
        g  = game
        w  = g.screen_width
        h  = g.screen_height
        by = h - HUD_BOTTOM_HEIGHT

        pygame.draw.rect(surface, (12,12,20),
                         pygame.Rect(0, by, w, HUD_BOTTOM_HEIGHT))
        pygame.draw.line(surface, (60,60,90), (0, by), (w, by))

        if not self._actions: return

        # Center buttons
        total_w = len(self._actions) * (HUD_BTN_WIDTH + HUD_PADDING) - HUD_PADDING
        bx      = w // 2 - total_w // 2

        for i, act in enumerate(self._actions):
            act.tick()
            rect = pygame.Rect(bx + i*(HUD_BTN_WIDTH+HUD_PADDING),
                               by + (HUD_BOTTOM_HEIGHT - HUD_BTN_HEIGHT)//2,
                               HUD_BTN_WIDTH, HUD_BTN_HEIGHT)
            selected = (i == self._active_idx)

            # Background
            if selected:
                bg = (50, 80, 130)
            else:
                bg = (25, 25, 40)
            pygame.draw.rect(surface, bg, rect)

            # Cooldown overlay
            if act.cooldown_frac > 0:
                cd_h = int(rect.height * act.cooldown_frac)
                cd_r = pygame.Rect(rect.x, rect.y + rect.height - cd_h,
                                   rect.width, cd_h)
                pygame.draw.rect(surface, (70,30,30), cd_r)

            # Border
            border_col = (140,180,255) if selected else (60,60,90)
            pygame.draw.rect(surface, border_col, rect, 1 if not selected else 2)

            # Label + key hint
            ls = self._fs.render(act.label,    True, (210,210,210))
            ks = self._fs.render(act.key_hint, True, (120,120,160))
            idx_s = self._fs.render(str(i+1) if i < 9 else "-", True, (80,80,100))
            surface.blit(idx_s, (rect.x+3, rect.y+3))
            surface.blit(ls,    (rect.x+(rect.width-ls.get_width())//2,
                                  rect.y+8))
            surface.blit(ks,    (rect.x+(rect.width-ks.get_width())//2,
                                  rect.y+rect.height-ks.get_height()-4))
