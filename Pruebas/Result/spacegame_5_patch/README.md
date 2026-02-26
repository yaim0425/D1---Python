# It's a simple game: Exploration spaceship v0.0.1

## Requisitos

- Python 3.10+
- pygame 2.x

```
pip install pygame
```

## Ejecutar

```
cd spacegame/
python main.py
```

## Estructura de carpetas

```
spacegame/
├── main.py              ← Punto de entrada
├── constants.py         ← Todas las constantes
├── localization.py      ← Textos EN/ES (función t())
├── settings.py          ← Config del usuario (JSON)
├── game_state.py        ← Objeto global `game`, estados
├── camera.py            ← Zoom, arrastre, conversión mundo↔pantalla
├── input_handler.py     ← Teclado/ratón/gamepad, acciones codificadas
│
├── entities/
│   ├── entity.py        ← Clase base abstracta + interfaces
│   ├── group.py         ← Grupos de facción
│   ├── ship.py          ← Nave: módulos, rotación, movimiento, batalla
│   ├── shipyard.py      ← Astillero: grilla grande, construye naves
│   ├── projectile.py    ← Bullet, PlasmaBullet, Missile, Mine, Probe
│   └── explosion.py     ← Explosión en rombo con daño decreciente
│
├── modules/
│   ├── module_base.py   ← 15 tipos de módulos + factory
│   └── upgrade.py       ← Cola de mejoras y síntesis/descomposición
│
├── world/
│   ├── world.py         ← Generación determinista del mapa toroidal 199×199
│   ├── sector.py        ← Metadatos de sector
│   ├── asteroid.py      ← Asteroid, BlackHole, Sun
│   └── gravity.py       ← Campo gravitacional en rombo (ciclos 45 ticks)
│
├── ai/
│   ├── enemy_ai.py      ← EnemyAI (5 niveles) + DirectorAI (Muy Difícil)
│   └── pathfinding.py   ← Navegación Manhattan
│
├── saves/
│   └── save_manager.py  ← Guardar/cargar partida en JSON
│
├── network/
│   ├── action_encoder.py← Codificación de acciones (base multijugador)
│   └── game_log.py      ← Log de partida a disco
│
└── ui/
    ├── widgets.py        ← Button, TabBar, TextInput, Slider, ColorPicker
    ├── hud.py            ← Barra superior + barra de acciones inferior
    ├── menu_main.py      ← Menú principal (título animado, estrellas)
    ├── menu_saves.py     ← Nueva partida / Cargar partida
    ├── menu_settings.py  ← Configuración (Colores, Controles, Otros)
    ├── menu_ingame.py    ← Menú pausa en overlay
    └── menu_synthesis.py ← Menú entidad [E]: módulos, mejoras, almacenes
```

## Controles por defecto

| Acción          | Tecla              |
|-----------------|--------------------|
| Mover           | WASD / Flechas     |
| Disparar        | Espacio / Clic izq |
| Menú entidad    | E                  |
| Menú pausa/salir| ESC                |
| Cambiar entidad | TAB                |
| Confirmar       | F / Enter          |
| Zoom            | Rueda ratón / ±    |
| Reset zoom      | Ctrl+0             |
| Toggle FPS      | F4                 |
| Toggle grilla   | F5                 |
| Arrastrar cámara| Clic derecho+arras.|
| Selec. acción   | 1-9                |

## Dificultad

| Nivel     | Error IA | Agresión | Recursos iniciales |
|-----------|----------|----------|--------------------|
| Muy Fácil | 70%      | 0%       | 50/20/20/20/30     |
| Fácil     | 45%      | 10%      | 80/35/35/35/50     |
| Media     | 20%      | 30%      | 120/50/50/50/80    |
| Difícil   | 8%       | 65%      | 150/70/70/70/100   |
| Muy Difícil| 0%      | 100%     | 200/100/100/100/150|

Recursos: minerales / metales / metaloides / no metales / energía

## Objetivo

- **Ganar:** Destruir todos los astilleros enemigos.
- **Perder:** Tu astillero es destruido.

## Cómo unir los ZIPs

Descomprime cada ZIP y copia el contenido en la misma carpeta raíz `spacegame/`:

```
spacegame_1_root/      → spacegame/
spacegame_2_entities/  → spacegame/entities/, modules/, network/
spacegame_3_world/     → spacegame/world/, ai/, saves/
spacegame_4_ui/        → spacegame/ui/
spacegame_5_final/     → spacegame/ (contiene constants.py corregido + README)
```
