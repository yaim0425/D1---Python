# 🎮 Juego de Nave - Grid 16x16

Juego desarrollado en Python usando Pygame con sistema de cuadrícula.

## 📋 Requisitos

- Python 3.7 o superior
- Pygame
- NumPy

## 🚀 Instalación

1. Instala las dependencias:
```bash
pip install pygame numpy
```

## ▶️ Cómo jugar

Ejecuta el juego:
```bash
python main.py
```

## 🎯 Objetivo

- Recolecta todos los items dorados (⬜) para ganar
- Evita a los enemigos rojos (naves enemigas)
- Los obstáculos grises bloquean el camino

## 🕹️ Controles

- **WASD** o **Flechas**: Mover la nave
- **Rueda del Mouse**: Zoom (40% - 300%)
- **ESC**: Salir del juego
- **R**: Reiniciar (cuando termina el juego)

## 🏗️ Arquitectura

El juego está organizado en módulos separados:

- `main.py` - Bucle principal del juego
- `config.py` - Configuración y constantes
- `grid.py` - Sistema de cuadrícula 16x16
- `camera.py` - Mantiene la nave centrada con zoom
- `player.py` - Nave del jugador
- `entities.py` - Enemigos, obstáculos e items
- `world.py` - Gestión del mundo
- `renderer.py` - Renderizado y UI
- `ship_sprites.py` - Sistema de sprites de naves con rotación

## 🎨 Características

- ✅ Sistema de cuadrícula 16x16 píxeles
- ✅ Nave siempre centrada en pantalla
- ✅ Cámara con zoom (40% a 300%)
- ✅ Sprites de nave con rotación según dirección
- ✅ Enemigos con IA de persecución (radio de 10 cuadros)
- ✅ Enemigos usan el mismo sprite que el jugador
- ✅ Items coleccionables con efecto de pulso centrado
- ✅ Obstáculos sólidos que bloquean el movimiento
- ✅ Sistema de puntuación
- ✅ HUD con posición coloreada (rojo/blanco/verde)
- ✅ Pantallas de victoria y game over
- ✅ Sin recursos externos (solo código)

## 📊 HUD

- **Score**: Puntuación actual
- **Posición**: Coordenadas del jugador con código de colores:
  - 🔴 Rojo: Valores negativos
  - ⚪ Blanco: Valor cero
  - 🟢 Verde: Valores positivos
- **Items**: Items recolectados/total
- **Zoom**: Nivel de zoom actual (%)

## 🤖 IA de Enemigos

- Los enemigos patrullan en patrones predefinidos
- Si el jugador entra en un radio de 10 cuadros, el enemigo lo persigue
- Al salir del radio, el enemigo vuelve a su patrón de patrulla
- Los enemigos rotan según su dirección de movimiento

## 📦 Estructura del proyecto

```
mi_juego/
├── main.py
├── config.py
├── grid.py
├── camera.py
├── player.py
├── entities.py
├── world.py
├── renderer.py
├── ship_sprites.py
└── README.md
```

¡Diviértete jugando! 🚀
