"""
saves/save_manager.py - Save and load game sessions to/from JSON.
"""
from __future__ import annotations
import json, os, time
from constants import SAVE_DIR

class SaveManager:

    @staticmethod
    def save(game, filename: str = None):
        os.makedirs(SAVE_DIR, exist_ok=True)
        name = filename or (game.save_name + ".json")
        if not name.endswith(".json"): name += ".json"
        path = os.path.join(SAVE_DIR, name)
        data = {
            "ship_name":         game.ship_name,
            "save_name":         game.save_name,
            "seed":              game.seed,
            "difficulty":        game.difficulty,
            "play_time_seconds": game.play_time_seconds,
            "created":           time.strftime("%Y-%m-%d %H:%M"),
            "tick":              game.tick,
            "settings":          game.settings.to_dict(),
            "camera": {
                "cx":   game.camera.cx,
                "cy":   game.camera.cy,
                "zoom": game.camera.zoom,
            },
            "controlled_entity_index": game.controlled_entity_index,
            "groups":    [g.to_dict()  for g in game.groups],
            "ships":     [s.to_dict()  for s in game.ships],
            "shipyards": [sy.to_dict() for sy in game.shipyards],
        }
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            game.add_notification("Saved!", 120)
        except OSError as e:
            game.add_notification(f"Save failed: {e}", 180,
                                  color=game.settings.color("negative"))

    @staticmethod
    def load(filename: str, game):
        path = os.path.join(SAVE_DIR, filename)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            game.add_notification(f"Load failed: {e}", 180,
                                  color=game.settings.color("negative"))
            return

        from settings import Settings
        from camera import Camera
        from world.world import World
        from ui.hud import HUD
        import pygame

        game.reset_session()
        game.ship_name         = data.get("ship_name", "Explorer")
        game.save_name         = data.get("save_name", "save")
        game.seed              = data.get("seed", 0)
        game.difficulty        = data.get("difficulty", "medium")
        game.play_time_seconds = data.get("play_time_seconds", 0.0)
        game.tick              = data.get("tick", 0)
        game.controlled_entity_index = data.get("controlled_entity_index", 0)

        if "settings" in data:
            game.settings = Settings.from_dict(data["settings"])
            from localization import set_language
            set_language(game.settings.language)

        cam_data     = data.get("camera", {})
        game.camera  = Camera(game.screen_width, game.screen_height)
        game.camera.cx   = cam_data.get("cx", 0.0)
        game.camera.cy   = cam_data.get("cy", 0.0)
        game.camera.zoom = cam_data.get("zoom", 1.0)

        game.world = World(game.seed, game.difficulty)
        game.world.setup_groups(game)
        game.world.ensure_generated(0, 0, game)

        game.hud = HUD(
            pygame.font.SysFont("Courier New", 14),
            pygame.font.SysFont("Courier New", 11),
        )
        entity = game.controlled_entity
        if entity: game.hud.rebuild_actions(entity, game)

    @staticmethod
    def list_saves() -> list:
        os.makedirs(SAVE_DIR, exist_ok=True)
        saves = []
        for fname in os.listdir(SAVE_DIR):
            if not fname.endswith(".json"): continue
            path = os.path.join(SAVE_DIR, fname)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    d = json.load(f)
                saves.append({
                    "file":       fname,
                    "ship_name":  d.get("ship_name", "?"),
                    "created":    d.get("created", "?"),
                    "play_time":  d.get("play_time_seconds", 0),
                    "difficulty": d.get("difficulty", "?"),
                })
            except Exception:
                pass
        return sorted(saves, key=lambda s: s["file"], reverse=True)
