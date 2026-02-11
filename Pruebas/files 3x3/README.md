# 🎮 Juego de Nave - Grid 3x3

Juego desarrollado en Python usando Pygame con sistema de cuadrícula toroidal.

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

- Recolecta todos los items dorados para ganar
- Evita a los enemigos rojos (naves enemigas)
- Los obstáculos grises bloquean el camino
- El mapa es toroidal: los bordes se conectan (arriba↔abajo, izquierda↔derecha)

## 🕹️ Controles

- **WASD** o **Flechas**: Mover la nave
- **Rueda del Mouse**: Zoom (40% - 300%, cambia de 10% en 10%)
- **ESC**: Salir del juego
- **R**: Reiniciar (cuando termina el juego)

## 🏗️ Arquitectura

El juego está organizado en módulos separados:

- `main.py` - Bucle principal del juego
- `config.py` - Configuración y constantes
- `grid.py` - Sistema de cuadrícula 16x16 píxeles
- `camera.py` - Mantiene la nave centrada con zoom
- `player.py` - Nave del jugador con wraparound
- `entities.py` - Enemigos, obstáculos e items
- `world.py` - Gestión del mundo 3x3
- `renderer.py` - Renderizado y UI
- `ship_sprites.py` - Sistema de sprites de naves con rotación

## 🎨 Características

- ✅ Mapa toroidal 3x3 (los bordes se conectan)
- ✅ Sistema de cuadrícula de 16x16 píxeles por tile
- ✅ Nave siempre centrada en pantalla
- ✅ Cámara con zoom (40% a 300%, incrementos de 10%)
- ✅ Sprites de nave 5x3 con rotación según dirección
- ✅ Enemigos con IA mejorada:
  - Persecución dentro de radio de 10 cuadros
  - Evitan quedarse atascados con obstáculos
  - Buscan rutas alternativas automáticamente
  - Consideran el wraparound del mapa
- ✅ Enemigos usan el mismo sprite que el jugador
- ✅ Items coleccionables con efecto de pulso centrado
- ✅ Obstáculos sólidos que bloquean el movimiento
- ✅ HUD minimalista con posición coloreada y zoom
- ✅ Pantallas de victoria y game over
- ✅ Sin recursos externos (solo código)

## 📊 HUD

- **Posición**: Coordenadas del jugador con código de colores:
  - 🔴 Rojo: Valores negativos
  - ⚪ Blanco: Valor cero (centro del mapa)
  - 🟢 Verde: Valores positivos
- **Zoom**: Nivel de zoom actual (%)

## 🤖 IA de Enemigos

- Los enemigos patrullan el mapa 3x3
- Si el jugador entra en un radio de 10 cuadros, el enemigo lo persigue
- La IA considera el wraparound del mapa para calcular la ruta más corta
- Si encuentran un obstáculo, buscan automáticamente rutas alternativas
- Pueden moverse en todas las direcciones
- Al salir del radio, vuelven a su patrón de patrulla
- Los enemigos rotan según su dirección de movimiento

## 🌍 Mundo Toroidal

El mapa es un espacio toroidal 3x3 donde:
- Salir por arriba te lleva abajo
- Salir por abajo te lleva arriba
- Salir por la izquierda te lleva a la derecha
- Salir por la derecha te lleva a la izquierda

Esto crea un espacio continuo sin bordes reales.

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
