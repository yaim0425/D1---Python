"""
localization.py - Loads translations from lang/<code>.json at startup.
To add a new language: create lang/fr.json copying lang/en.json and translate.
Usage: from localization import t; t("menu_quit")
"""
from __future__ import annotations
import json, os, glob

LANG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lang")

DEFAULT_LANGUAGE  = "en"
_current_language = DEFAULT_LANGUAGE

# { code: {key: str} }
_translations: dict[str, dict[str, str]] = {}
_available:    list[str] = []


def _load_all():
    """Scan lang/*.json and load every file. Called once at import time."""
    global _translations, _available
    _translations = {}
    _available    = []
    os.makedirs(LANG_DIR, exist_ok=True)

    for path in sorted(glob.glob(os.path.join(LANG_DIR, "*.json"))):
        code = os.path.splitext(os.path.basename(path))[0].lower()
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                _translations[code] = {str(k): str(v) for k, v in data.items()}
                _available.append(code)
        except (OSError, json.JSONDecodeError) as e:
            print(f"[localization] Could not load {path}: {e}")

    # Guarantee English is always present (fallback)
    if "en" not in _translations:
        _translations["en"] = {"lang_display_name": "English"}
    if "en" not in _available:
        _available.insert(0, "en")


_load_all()   # run at import time


# ── Public API ────────────────────────────────────────────────────────────────

def available_languages() -> list[str]:
    """Sorted list of language codes found in lang/*.json."""
    return list(_available)


def language_display_name(code: str) -> str:
    """Human-readable name stored in the JSON as 'lang_display_name'."""
    return _translations.get(code, {}).get("lang_display_name", code.upper())


def set_language(lang: str):
    global _current_language
    if lang in _translations:
        _current_language = lang
    elif _available:
        _current_language = _available[0]


def get_language() -> str:
    return _current_language


def reload_languages():
    """Hot-reload all lang/*.json without restarting Python."""
    _load_all()
    # Keep current language if it still exists, else fall back
    set_language(_current_language)


def t(key: str) -> str:
    """Translate key → current language, fallback to EN, fallback to [key]."""
    val = _translations.get(_current_language, {}).get(key)
    if val is not None:
        return val
    val = _translations.get("en", {}).get(key)
    if val is not None:
        return val
    return f"[{key}]"
