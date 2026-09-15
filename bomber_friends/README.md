# Mini Bomber Friends

Estilo Bomberman, un solo mapa, **2 jugadores locales** compitiendo entre
sí (más enemigos neutrales de por medio), con dos formas de mover al
Jugador 1 (teclado y voz) que usan exactamente la misma lógica de
movimiento.

## Ejecutar

```
pip install -r requirements.txt
python main.py
```

La primera vez que corras el juego con voz habilitada, se descarga
automáticamente un modelo de reconocimiento offline en español (~38 MB,
carpeta `models/`, solo una vez, requiere internet esa vez). Después de
eso el reconocimiento es 100% local (no depende de la red ni de un
servicio en la nube), por eso responde casi al instante.

Si `pip install` de `PyAudio`/`vosk` falla, o no hay micrófono, el juego
igual corre: la voz queda deshabilitada automáticamente y solo funciona
el teclado.

La interfaz usa dos tipografías retro-arcade (`assets/fonts/`, incluidas
en el repo): "Press Start 2P" (pixelada, para títulos) y "VT323"
(monoespaciada tipo terminal, para el HUD y los textos largos).

El juego tiene efectos de sonido 8-bit generados en el momento (sin
archivos de audio ni librerías extra, `sounds.py`): poner bomba,
explosión, pasos, recoger potenciador y fin de partida. Si el sistema no
tiene salida de audio disponible, el juego sigue jugable en silencio.

## Controles

- Pantalla de personajes (dos pasos, cada uno con sus propias teclas):
  1. Jugador 1 elige con `A`/`D` y confirma con `ESPACIO`.
  2. Jugador 2 elige con `←`/`→` y confirma con `ENTER`. No puede quedarse
     con el personaje que ya eligió el Jugador 1 (aparece atenuado y no
     se puede seleccionar).

**Jugador 1**
- `W A S D`: mover
- Voz: mover con "arriba"/"sube"/"subir", "abajo"/"baja"/"bajar",
  "izquierda" o "derecha"; poner bomba con "bomba"/"explota"/"detona";
  cancelar todo lo pendiente con "alto"/"detente". Los comandos se
  encolan en orden (hasta 10 pendientes) y se ejecutan uno por uno, así
  que podés decir varios seguidos ("derecha derecha bomba arriba") o
  repetir la misma dirección varias veces para moverte más lejos. El
  reconocimiento está limitado a este vocabulario (no a todo el
  español), lo que lo hace más rápido y preciso.
- `ESPACIO`: colocar bomba

**Jugador 2**
- Flechas (`↑ ↓ ← →`): mover
- `ENTER`: colocar bomba

**Ambos**
- `ESC`: pausar / reanudar
- `R`: reiniciar partida
- `C`: volver a la pantalla de personajes
- `F11`: pantalla completa / ventana. La ventana también es redimensionable
  a mano y responde al botón de maximizar del sistema operativo.

## Reglas

- El mapa es de 21×15 celdas (antes 15×11): más espacio para maniobrar,
  esconderse y tender emboscadas.
- Una bomba **no se puede atravesar** mientras está activa: bloquea a
  ambos jugadores y a los enemigos, incluido quien la puso (una vez que
  se aleja de esa celda). Se puede usar para cortar un pasillo o acorralar
  al rival.
- Cada bomba explota en cruz tras un par de segundos. La explosión
  destruye bloques destructibles, se detiene en paredes, y puede alcanzar
  a cualquiera de los dos jugadores (no importa quién la haya puesto) o
  a los enemigos.
- El mapa, las bombas y las explosiones son compartidos: cualquiera de
  los dos jugadores puede quedar atrapado en la bomba del otro. El límite
  de bombas simultáneas sí es individual (cada uno tiene el suyo).
- **La partida termina cuando un jugador muere** (por una explosión o por
  tocar a un enemigo): gana el otro. Si ambos mueren en la misma
  explosión, es empate.
- Hay 4 enemigos repartidos por el mapa (las dos esquinas libres más dos
  puntos a media altura) como amenaza neutral para ambos; se eliminan
  atrapándolos en una explosión de cualquiera.
- Al destruir una caja, a veces (35%) aparece un potenciador: más bombas
  simultáneas, más alcance de explosión, o más velocidad. Se recoge
  caminando sobre esa celda y **solo mejora al jugador que lo recogió**
  (no se comparte con el otro, aunque compitan en el mismo mapa).
- El HUD respeta el espacio de cada uno: stats del Jugador 1 arriba a la
  izquierda (con su color), stats del Jugador 2 arriba a la derecha, e
  info compartida (enemigos, voz, controles) centrada abajo.
