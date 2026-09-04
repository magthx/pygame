# Mi Videojuego (Pygame)

Proyecto base en 2D desarrollado con Python y Pygame, diseñado con una arquitectura modular, limpia y fácil de mantener.

---

## Requisitos Previos

- **Python 3.10 o superior** instalado en el sistema.
  - Para verificar la versión instalada:
    ```bash
    python --version
    ```
- **Git** (opcional, para clonar y colaborar en el repositorio).

---

## Guía de Instalación y Ejecución

Sigue estos pasos en la terminal situada en la carpeta raíz del proyecto:

### 1. Crear el entorno virtual

Crear un entorno virtual permite aislar las dependencias del proyecto y evitar conflictos con otras instalaciones de Python.

- **En Windows:**
  ```powershell
  python -m venv .venv
  ```

- **En macOS / Linux:**
  ```bash
  python3 -m venv .venv
  ```

---

### 2. Activar el entorno virtual

- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
  *(Nota: si PowerShell bloquea la ejecución de scripts, ejecuta una vez: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y vuelve a intentarlo).*

- **Windows (Símbolo del sistema / CMD):**
  ```cmd
  .\.venv\Scripts\activate.bat
  ```

- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

Al activarse correctamente, verás el indicador `(.venv)` al inicio de la línea de comandos.

---

### 3. Instalar dependencias

Con el entorno virtual activado, instala los paquetes requeridos:

```bash
pip install -r requirements.txt
```

---

### 4. Ejecutar el juego

Inicia el juego ejecutando el archivo principal:

```bash
python main.py
```

---

## Controles del Juego

| Tecla / Acción | Descripción |
| :--- | :--- |
| `W` | Desplazarse hacia arriba |
| `S` | Desplazarse hacia abajo |
| `A` | Desplazarse hacia la izquierda |
| `D` | Desplazarse hacia la derecha |
| `ESC` | Pausar / Reanudar la partida |
| `Clic del ratón` | Interactuar con los botones del menú de pausa |

---

## Opciones del Menú de Pausa

- **CONTINUAR:** Reanuda la partida donde se dejó.
- **AJUSTES:** Acceso al panel de configuración.
- **SALIR:** Cierra la ventana y finaliza el juego.

---

## Estructura del Código

- [main.py](main.py): Punto de entrada oficial de la aplicación.
- [game.py](game.py): Administrador del bucle del juego (`events`, `update`, `draw`).
- [player.py](player.py): Manejo del jugador, carga de sprite y detección de teclado.
- [menu.py](menu.py): Componentes de interfaz gráfica (`Button` y `Menu`).
- [settings.py](settings.py): Centralización de constantes, colores, dimensiones y rutas.
- [assets/](assets/): Recursos multimedia (imágenes, sprites, sonidos).
- [requirements.txt](requirements.txt): Declaración de versiones de librerías necesarias.
