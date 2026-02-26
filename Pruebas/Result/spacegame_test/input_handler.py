"""
input_handler.py - All player input → encoded actions → game mutations.
Supports keyboard, mouse, gamepad. All remappable via settings.controls.
"""
from __future__ import annotations
import pygame
from network.action_encoder import ActionType, encode_action
from constants import GROUP_PLAYER

class InputHandler:
    def __init__(self):
        self._keys_held   = set()
        self._mouse_held  = set()
        self._ctrl        = False
        self._gamepad     = None
        try:
            if pygame.joystick.get_count() > 0:
                self._gamepad = pygame.joystick.Joystick(0); self._gamepad.init()
        except Exception: pass

    def process_events(self, events, game, camera):
        actions = []
        for event in events:
            if event.type == pygame.QUIT:
                game.running = False

            elif event.type == pygame.KEYDOWN:
                self._keys_held.add(event.key)
                self._ctrl = bool(pygame.key.get_mods() & pygame.KMOD_CTRL)
                a = self._on_keydown(event, game, camera)
                if a: actions.append(a)

            elif event.type == pygame.KEYUP:
                self._keys_held.discard(event.key)
                self._ctrl = bool(pygame.key.get_mods() & pygame.KMOD_CTRL)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._mouse_held.add(event.button)
                a = self._on_mousedown(event, game, camera)
                if a: actions.append(a)

            elif event.type == pygame.MOUSEBUTTONUP:
                self._mouse_held.discard(event.button)
                if event.button == 3: camera.stop_drag()

            elif event.type == pygame.MOUSEMOTION:
                if camera.dragging: camera.update_drag(event.pos)

            elif event.type == pygame.MOUSEWHEEL:
                a = self._on_scroll(event, game, camera)
                if a: actions.append(a)

        # held-key movement
        from game_state import State
        if game.state == State.PLAYING:
            a = self._held_move(game)
            if a: actions.append(a)

        for a in actions:
            a["tick"] = game.tick
            game.action_log.append(a)
            if game.game_log: game.game_log.record(a, game.tick)
            self._execute(a, game, camera)

        return actions

    # ── Key down ──────────────────────────────────────────
    def _on_keydown(self, event, game, camera):
        k  = event.key
        ct = game.settings
        from game_state import State

        # Always-on toggles
        if self._match_key(k, ct.get_bindings("show_fps")):
            game.fps_visible = not game.fps_visible; return None
        if self._match_key(k, ct.get_bindings("show_grid")):
            game.grid_visible = not game.grid_visible; return None
        if self._ctrl and k == pygame.K_0:
            camera.zoom_reset(game); return None
        if self._match_key(k, [b for b in ct.get_bindings("zoom_in")  if b and b.get("type")=="key"]):
            camera.zoom_in(game);  return None
        if self._match_key(k, [b for b in ct.get_bindings("zoom_out") if b and b.get("type")=="key"]):
            camera.zoom_out(game); return None

        if game.state == State.PLAYING:
            if self._match_key(k, ct.get_bindings("entity_menu")):
                return encode_action(ActionType.OPEN_ENTITY_MENU, game.local_player_id)
            if self._match_key(k, ct.get_bindings("exit_menu")):
                return encode_action(ActionType.OPEN_PAUSE_MENU, game.local_player_id)
            if self._match_key(k, ct.get_bindings("switch_entity")):
                return encode_action(ActionType.SWITCH_ENTITY, game.local_player_id)
            if self._match_key(k, ct.get_bindings("fire")):
                return encode_action(ActionType.FIRE, game.local_player_id)
            if self._match_key(k, ct.get_bindings("confirm")):
                return encode_action(ActionType.CONFIRM, game.local_player_id)
            for i in range(1, 10):
                if self._match_key(k, ct.get_bindings(f"action_{i}")):
                    return encode_action(ActionType.SELECT_ACTION, game.local_player_id, slot=i-1)
        return None

    def _held_move(self, game):
        ct = game.settings
        for name,(dx,dy) in [("move_up",(0,-1)),("move_down",(0,1)),
                              ("move_left",(-1,0)),("move_right",(1,0))]:
            for b in ct.get_bindings(name):
                if b and b.get("type")=="key" and b["value"] in self._keys_held:
                    return encode_action(ActionType.MOVE, game.local_player_id, dx=dx, dy=dy)
        return None

    def _on_mousedown(self, event, game, camera):
        from game_state import State
        if event.button == 3 and game.state == State.PLAYING:
            camera.start_drag(event.pos); return None
        ct = game.settings
        if game.state == State.PLAYING:
            for b in ct.get_bindings("fire"):
                if b and b.get("type")=="mouse" and b["value"]==event.button:
                    return encode_action(ActionType.FIRE, game.local_player_id)
        return None

    def _on_scroll(self, event, game, camera):
        if self._ctrl:
            from game_state import State
            if game.state == State.PLAYING:
                at = ActionType.SELECT_ACTION_PREV if event.y > 0 else ActionType.SELECT_ACTION_NEXT
                return encode_action(at, game.local_player_id)
        if event.y > 0: camera.zoom_in(game)
        else:           camera.zoom_out(game)
        return None

    # ── Execute ───────────────────────────────────────────
    def _execute(self, action, game, camera):
        from game_state import State
        at = action.get("action")

        if at == ActionType.MOVE:
            e = game.controlled_entity
            if e and hasattr(e, "request_move"):
                if not camera.centered:
                    camera.centered = True; return
                e.request_move(action.get("dx",0), action.get("dy",0))

        elif at == ActionType.FIRE:
            e = game.controlled_entity
            if e and game.hud:
                act = game.hud.get_active_action()
                # Never trigger menu-open actions via mouse click
                from ui.hud import OpenMenuAction, ExitMenuAction
                if act and not isinstance(act, (OpenMenuAction, ExitMenuAction)):
                    act.execute(e, game)

        elif at == ActionType.SWITCH_ENTITY:
            pg = next((g for g in game.groups if g.group_id == GROUP_PLAYER), None)
            if pg:
                count = len(pg.controllable_entities())
                if count: game.controlled_entity_index = (game.controlled_entity_index+1)%count

        elif at == ActionType.OPEN_ENTITY_MENU:
            from ui.menu_synthesis import SynthesisMenu
            game.active_menu = SynthesisMenu(game)
            game.push_state(State.PAUSED)

        elif at == ActionType.OPEN_PAUSE_MENU:
            from ui.menu_ingame import PauseMenu
            game.active_menu = PauseMenu(game)
            game.push_state(State.PAUSED)

        elif at == ActionType.SELECT_ACTION:
            if game.hud: game.hud.select_action(action.get("slot",0))
        elif at == ActionType.SELECT_ACTION_PREV:
            if game.hud: game.hud.prev_action()
        elif at == ActionType.SELECT_ACTION_NEXT:
            if game.hud: game.hud.next_action()
        elif at == ActionType.CONFIRM:
            if game.active_menu and hasattr(game.active_menu,"confirm"):
                game.active_menu.confirm()

    def _match_key(self, key, bindings) -> bool:
        for b in (bindings or []):
            if b and b.get("type")=="key" and b.get("value")==key: return True
        return False
