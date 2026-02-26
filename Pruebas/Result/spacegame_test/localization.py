"""
localization.py - ALL in-game text. Edit here to translate.
Two languages: EN (default) and ES.
Usage: from localization import t; t("menu_quit")
"""

LANGUAGES        = ["en", "es"]
DEFAULT_LANGUAGE = "en"
_current_language = DEFAULT_LANGUAGE

STRINGS = {
    # ── Main Menu ──────────────────────────────────────────────────
    "menu_play_solo":        {"en": "Play Solo",           "es": "Jugar Solo"},
    "menu_multiplayer":      {"en": "Multiplayer",         "es": "Multijugador"},
    "menu_settings":         {"en": "Settings",            "es": "Configuración"},
    "menu_quit":             {"en": "Quit",                "es": "Salir"},
    "multiplayer_not_ready": {"en": "This option is not ready yet.",
                              "es": "Esta opción aún no está lista."},
    # ── Solo sub-menu ──────────────────────────────────────────────
    "menu_new_game":         {"en": "New Game",            "es": "Nueva Partida"},
    "menu_load_game":        {"en": "Load Game",           "es": "Cargar Partida"},
    "menu_back":             {"en": "Back",                "es": "Atrás"},
    # ── New game form ──────────────────────────────────────────────
    "new_ship_name":         {"en": "Ship Name:",          "es": "Nombre de nave:"},
    "new_seed":              {"en": "Seed:",               "es": "Semilla:"},
    "new_random_seed":       {"en": "Random Seed",         "es": "Semilla Aleatoria"},
    "new_difficulty":        {"en": "Difficulty:",         "es": "Dificultad:"},
    "new_start":             {"en": "Start Game",          "es": "Iniciar Partida"},
    "diff_very_easy":        {"en": "VERY Easy",           "es": "MUY Fácil"},
    "diff_easy":             {"en": "Easy",                "es": "Fácil"},
    "diff_medium":           {"en": "Medium",              "es": "Media"},
    "diff_hard":             {"en": "Hard",                "es": "Difícil"},
    "diff_very_hard":        {"en": "VERY Hard",           "es": "MUY Difícil"},
    # ── Load game ──────────────────────────────────────────────────
    "load_ship_name":        {"en": "Ship",                "es": "Nave"},
    "load_created":          {"en": "Created",             "es": "Creado"},
    "load_playtime":         {"en": "Play Time",           "es": "Tiempo Jugado"},
    "load_no_saves":         {"en": "No saved games found.",
                              "es": "No se encontraron partidas guardadas."},
    # ── Settings tabs ──────────────────────────────────────────────
    "tab_colors":            {"en": "Colors",              "es": "Colores"},
    "tab_controls":          {"en": "Controls",            "es": "Controles"},
    "tab_other":             {"en": "Other",               "es": "Otros"},
    # ── Color labels ───────────────────────────────────────────────
    "col_background":        {"en": "Background",          "es": "Fondo"},
    "col_enemy":             {"en": "Enemy",               "es": "Enemigo"},
    "col_player":            {"en": "Player",              "es": "Jugador"},
    "col_positive":          {"en": "Positive",            "es": "Afirmativo"},
    "col_negative":          {"en": "Negative",            "es": "Negativo"},
    "col_neutral":           {"en": "Neutral",             "es": "Neutral"},
    "col_info":              {"en": "Info",                "es": "Información"},
    # ── Other settings ─────────────────────────────────────────────
    "set_language":          {"en": "Language:",           "es": "Idioma:"},
    "set_sfx":               {"en": "SFX Volume:",         "es": "Volumen Efectos:"},
    "set_music":             {"en": "Music Volume:",       "es": "Volumen Música:"},
    "set_autosave":          {"en": "Autosave (min):",     "es": "Autoguardado (min):"},
    "set_window":            {"en": "Window Mode:",        "es": "Tipo de Ventana:"},
    "opt_fullscreen":        {"en": "Fullscreen",          "es": "Pantalla Completa"},
    "opt_windowed":          {"en": "Windowed",            "es": "Ventana"},
    "btn_apply":             {"en": "Apply",               "es": "Aplicar"},
    # ── Controls ───────────────────────────────────────────────────
    "ctrl_move_up":          {"en": "Move Up",             "es": "Mover Arriba"},
    "ctrl_move_down":        {"en": "Move Down",           "es": "Mover Abajo"},
    "ctrl_move_left":        {"en": "Move Left",           "es": "Mover Izquierda"},
    "ctrl_move_right":       {"en": "Move Right",          "es": "Mover Derecha"},
    "ctrl_fire":             {"en": "Fire",                "es": "Disparar"},
    "ctrl_confirm":          {"en": "Confirm",             "es": "Confirmar"},
    "ctrl_zoom_in":          {"en": "Zoom In",             "es": "Acercar"},
    "ctrl_zoom_out":         {"en": "Zoom Out",            "es": "Alejar"},
    "ctrl_zoom_reset":       {"en": "Zoom Reset",          "es": "Zoom por Defecto"},
    "ctrl_show_fps":         {"en": "Toggle FPS",          "es": "Mostrar FPS"},
    "ctrl_show_grid":        {"en": "Toggle Grid",         "es": "Mostrar Grilla"},
    "ctrl_entity_menu":      {"en": "Entity Menu (E)",     "es": "Menú Entidad (E)"},
    "ctrl_exit_menu":        {"en": "Exit Menu (ESC)",     "es": "Menú Salida (ESC)"},
    "ctrl_switch_entity":    {"en": "Switch Entity (TAB)", "es": "Cambiar Entidad (TAB)"},
    "ctrl_press_any":        {"en": "Press any key or click...",
                              "es": "Presione una tecla o haga clic..."},
    # ── HUD labels ─────────────────────────────────────────────────
    "hud_pos":               {"en": "Pos:",                "es": "Pos:"},
    "hud_sec":               {"en": "Sec:",                "es": "Sec:"},
    "hud_energy":            {"en": "Energy:",             "es": "Energía:"},
    "hud_damage":            {"en": "Dmg:",                "es": "Daño:"},
    "hud_storage":           {"en": "Stor:",               "es": "Almacén:"},
    "hud_x":                 {"en": "X",                   "es": "X"},
    "hud_y":                 {"en": "Y",                   "es": "Y"},
    # ── Zoom label ─────────────────────────────────────────────────
    "zoom_label":            {"en": "Zoom:",               "es": "Zoom:"},
    # ── Pause menu ─────────────────────────────────────────────────
    "pause_continue":        {"en": "Continue",            "es": "Continuar"},
    "pause_save":            {"en": "Save",                "es": "Guardar"},
    "pause_save_as":         {"en": "Save As",             "es": "Guardar Como"},
    "pause_settings":        {"en": "Settings",            "es": "Configuración"},
    "pause_main_menu":       {"en": "Main Menu",           "es": "Menú Principal"},
    # ── Entity / synthesis menu ────────────────────────────────────
    "tab_synth":             {"en": "Synthesize",          "es": "Sintetizar"},
    "tab_decomp":            {"en": "Decompose",           "es": "Descomponer"},
    "tab_upgrades":          {"en": "Upgrades",            "es": "Mejoras"},
    "tab_storage":           {"en": "Storage",             "es": "Almacenes"},
    "tab_modules":           {"en": "Modules",             "es": "Módulos"},
    "btn_cancel":            {"en": "Cancel",              "es": "Cancelar"},
    "btn_close":             {"en": "Close",               "es": "Cerrar"},
    # ── Module names ───────────────────────────────────────────────
    "mod_central":           {"en": "Central Module",      "es": "Módulo Central"},
    "mod_engine":            {"en": "Engine",              "es": "Motor"},
    "mod_generator":         {"en": "Energy Generator",    "es": "Generador Energía"},
    "mod_shield_gen":        {"en": "Shield Generator",    "es": "Generador Escudos"},
    "mod_cannon":            {"en": "Cannon",              "es": "Cañón"},
    "mod_plasma_cannon":     {"en": "Plasma Cannon",       "es": "Cañón Plasma"},
    "mod_missile":           {"en": "Missile Launcher",    "es": "Lanzamisiles"},
    "mod_plasma_missile":    {"en": "Plasma Missiles",     "es": "Misiles Plasma"},
    "mod_mine":              {"en": "Mine Layer",          "es": "Lanzaminas"},
    "mod_probe":             {"en": "Probe Launcher",      "es": "Lanzasondas"},
    "mod_camouflage":        {"en": "Camouflage",          "es": "Camuflaje"},
    "mod_storage":           {"en": "Storage",             "es": "Almacén"},
    "mod_mineral_proc":      {"en": "Mineral Processor",   "es": "Procesador Minerales"},
    "mod_surveillance":      {"en": "Surveillance",        "es": "Vigilancia"},
    "mod_repair":            {"en": "Repair Module",       "es": "Módulo Reparación"},
    "mod_multimodule":       {"en": "Multimodule",         "es": "Multimódulo"},
    "mod_empty":             {"en": "Empty Slot",          "es": "Espacio Vacío"},
    # ── HUD bottom actions ─────────────────────────────────────────
    "act_exit_menu":         {"en": "[ESC]Menu",           "es": "[ESC]Menú"},
    "act_entity_menu":       {"en": "[E]Entity",           "es": "[E]Entidad"},
    "act_fire":              {"en": "Fire",                "es": "Disparar"},
    "act_missile":           {"en": "Missile",             "es": "Misil"},
    "act_mine":              {"en": "Mine",                "es": "Mina"},
    "act_probe":             {"en": "Probe",               "es": "Sonda"},
    "act_cloak":             {"en": "Cloak",               "es": "Camuflaje"},
    "act_jump":              {"en": "Jump",                "es": "Salto"},
    # ── Resources ──────────────────────────────────────────────────
    "res_minerals":          {"en": "Minerals",            "es": "Minerales"},
    "res_metals":            {"en": "Metals",              "es": "Metales"},
    "res_metalloids":        {"en": "Metalloids",          "es": "Metaloides"},
    "res_nonmetals":         {"en": "Non-metals",          "es": "No metales"},
    "res_energy":            {"en": "Energy",              "es": "Energía"},
    "res_bullets":           {"en": "Bullets",             "es": "Balas"},
    "res_missiles":          {"en": "Missiles",            "es": "Misiles"},
    "res_mines":             {"en": "Mines",               "es": "Minas"},
    "res_probes":            {"en": "Probes",              "es": "Sondas"},
    "res_modules":           {"en": "Modules",             "es": "Módulos"},
    # ── Upgrades ───────────────────────────────────────────────────
    "upg_module_slots":      {"en": "Upgrade Module Slots",      "es": "Mejorar Ranuras Módulos"},
    "upg_module_integrity":  {"en": "Upgrade Module Integrity",  "es": "Mejorar Integridad Módulos"},
    "upg_shot_distance":     {"en": "Upgrade Shot Distance",     "es": "Mejorar Distancia Disparos"},
    "upg_explosive_power":   {"en": "Upgrade Explosive Power",   "es": "Mejorar Potencia Explosivos"},
    "upg_probe_count":       {"en": "Increase Probe Count",      "es": "Aumentar Cantidad Sondas"},
    "upg_mine_count":        {"en": "Increase Mine Count",       "es": "Aumentar Cantidad Minas"},
    "upg_camouflage":        {"en": "Improve Camouflage",        "es": "Mejorar Camuflaje"},
    "upg_storage":           {"en": "Upgrade Storage",           "es": "Mejorar Almacenes"},
    "upg_energy_gen":        {"en": "Upgrade Energy Generator",  "es": "Mejorar Generador Energía"},
    "upg_shield_gen":        {"en": "Upgrade Shield Generator",  "es": "Mejorar Generador Escudos"},
    "upg_mineral_processor": {"en": "Upgrade Mineral Processor", "es": "Mejorar Procesador Minerales"},
    "upg_surveillance":      {"en": "Upgrade Surveillance",      "es": "Mejorar Vigilancia"},
    "upg_repair_speed":      {"en": "Upgrade Repair Speed",      "es": "Mejorar Velocidad Reparación"},
    "upg_jumps":             {"en": "Upgrade Jump Drive",        "es": "Mejorar Motor Salto"},
    "upg_conversion_list":   {"en": "Upgrade Conversion List",   "es": "Mejorar Lista Conversión"},
    # ── Game over ──────────────────────────────────────────────────
    "you_win":               {"en": "VICTORY!",                  "es": "¡VICTORIA!"},
    "you_lose":              {"en": "DEFEAT!",                   "es": "¡DERROTA!"},
    "win_desc":              {"en": "All enemy shipyards destroyed.",
                              "es": "Todos los astilleros enemigos destruidos."},
    "lose_desc":             {"en": "Your shipyard was destroyed.",
                              "es": "Tu astillero fue destruido."},
    # ── Misc ───────────────────────────────────────────────────────
    "saving":                {"en": "Saving...",                  "es": "Guardando..."},
    "saved":                 {"en": "Saved!",                     "es": "¡Guardado!"},
    "btn_level":             {"en": "Lv.",                        "es": "Nv."},
    "insufficient":          {"en": "Insufficient resources.",    "es": "Recursos insuficientes."},
    "in_progress":           {"en": "In progress...",             "es": "En proceso..."},
}


def set_language(lang: str):
    global _current_language
    if lang in LANGUAGES:
        _current_language = lang

def get_language() -> str:
    return _current_language

def t(key: str) -> str:
    """Translate key to the current language."""
    entry = STRINGS.get(key)
    if entry is None:
        return f"[{key}]"
    return entry.get(_current_language, entry.get(DEFAULT_LANGUAGE, f"[{key}]"))
