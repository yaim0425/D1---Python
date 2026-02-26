"""
network/action_encoder.py - Encodes every player action as a dict.
Foundation for future multiplayer and replay logging.
"""
import time

class ActionType:
    MOVE               = "move"
    ROTATE             = "rotate"
    JUMP               = "jump"
    FIRE               = "fire"
    DEPLOY_MINE        = "deploy_mine"
    DEPLOY_PROBE       = "deploy_probe"
    TOGGLE_CLOAK       = "toggle_cloak"
    SWITCH_ENTITY      = "switch_entity"
    SELECT_ACTION      = "select_action"
    SELECT_ACTION_PREV = "select_action_prev"
    SELECT_ACTION_NEXT = "select_action_next"
    OPEN_ENTITY_MENU   = "open_entity_menu"
    OPEN_PAUSE_MENU    = "open_pause_menu"
    CONFIRM            = "confirm"
    CANCEL             = "cancel"
    START_UPGRADE      = "start_upgrade"
    CANCEL_UPGRADE     = "cancel_upgrade"
    QUEUE_SYNTH        = "queue_synth"
    QUEUE_DECOMP       = "queue_decomp"
    PLACE_MODULE       = "place_module"
    REMOVE_MODULE      = "remove_module"
    SAVE               = "save"
    QUIT               = "quit"

def encode_action(action_type: str, player_id: int, **kwargs) -> dict:
    return {"action": action_type, "player_id": player_id,
            "tick": 0, "timestamp": time.time(), **kwargs}

def decode_action(data: dict) -> dict:
    return data
