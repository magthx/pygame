<div align="center">
  <h1>Pygame Arcade</h1>
  <p>Dos juegos locales para dos jugadores hechos con Python y Pygame.</p>
  <p>
    <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
    <img alt="Python 3.10-3.13" src="https://img.shields.io/badge/python-3.10--3.13-3776AB?logo=python&logoColor=white">
    <img alt="pygame 2.6+" src="https://img.shields.io/badge/pygame-2.6%2B-2EA043">
    <img alt="2 local players" src="https://img.shields.io/badge/players-2%20local-orange">
  </p>
  <p><a href="README.md">English</a> · <b>Español</b> · <a href="README.zh-CN.md">简体中文</a></p>
  <img src="docs/bomber-title.png" alt="Mini Bomber Friends" width="760">
</div>

## Juegos

| Juego | Descripción | Carpeta |
|---|---|---|
| **Mini Bomber Friends** | Duelo estilo Bomberman: un mapa, bombas, potenciadores, enemigos neutrales, 6 personajes y control por voz opcional. | [`bomber_friends/`](bomber_friends/) |
| **Juego clásico** | El primer prototipo: dos jugadores se mueven por una pantalla sin bordes; la ronda termina cuando se tocan. | raíz del repositorio |

<div align="center">
  <img src="docs/bomber-match.png" alt="Mini Bomber Friends" width="760">
</div>

## Características de Mini Bomber Friends

- **Versus local** para dos jugadores en un mismo teclado
- **Control por voz** para el jugador 1, con reconocimiento sin conexión (en español)
- **Potenciadores:** más bombas, más alcance, más velocidad
- **Efectos de sonido** y música de fondo
- Ventana redimensionable y pantalla completa

Reglas y comandos de voz: [guía del juego](bomber_friends/README.md).

## Instalación

Necesitas Python 3.10 a 3.13 (pygame 2.6 no tiene paquetes para 3.14).

```bash
git clone https://github.com/magthx/pygame.git
cd pygame
python -m venv .venv
# Windows:       .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Jugar

```bash
# Mini Bomber Friends
python bomber_friends/main.py

# Juego clásico
python main.py
```

El control por voz es opcional. Para activarlo instala además las librerías de voz; la primera vez se descarga un modelo de reconocimiento (unos 38 MB).

```bash
pip install -r bomber_friends/requirements.txt
```

## Controles

### Mini Bomber Friends

| Acción | Jugador 1 | Jugador 2 |
|---|---|---|
| Moverse | `W` `A` `S` `D` | `↑` `←` `↓` `→` |
| Poner bomba | `Espacio` | `Enter` |

`Esc` pausa · `R` reiniciar · `C` elegir personaje · `F11` pantalla completa

### Juego clásico

El jugador 1 se mueve con `W` `A` `S` `D`, el jugador 2 con las flechas, `Esc` pausa y el menú se usa con el ratón.

## Estructura del proyecto

```
.
├── main.py, game.py, player.py, menu.py, settings.py   # Juego clásico
├── assets/            # sprites
├── bomber_friends/    # Mini Bomber Friends
└── docs/              # capturas
```

## Licencia

Código bajo [licencia MIT](LICENSE). Las imágenes y el audio no están cubiertos por ella y pertenecen a sus autores. Fuentes: Press Start 2P y VT323 ([SIL OFL](bomber_friends/assets/fonts/)). Música: pistas CC0 de [OpenGameArt](https://opengameart.org).
