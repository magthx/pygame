import json
import threading
import time
import zipfile
from collections import deque
from pathlib import Path
from urllib.request import urlretrieve

from direction import Direction
from settings import VOICE_PULSE_SECONDS

MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip"
MODEL_DIR_NAME = "vosk-model-small-es-0.42"
MODELS_ROOT = Path(__file__).parent / "models"

SAMPLE_RATE = 16000
CHUNK_SIZE = 2000

MAX_QUEUE_SIZE = 10

KEYWORD_TO_DIRECTION = {
    "arriba": Direction.UP,
    "sube": Direction.UP,
    "subir": Direction.UP,
    "abajo": Direction.DOWN,
    "baja": Direction.DOWN,
    "bajar": Direction.DOWN,
    "izquierda": Direction.LEFT,
    "derecha": Direction.RIGHT,
}

BOMB_KEYWORDS = {"bomba", "explota", "detona"}
STOP_KEYWORDS = {"alto", "detente"}

BOMB_COMMAND = "BOMB"

RECOGNIZED_WORDS = sorted(set(KEYWORD_TO_DIRECTION) | BOMB_KEYWORDS | STOP_KEYWORDS)
GRAMMAR = json.dumps(RECOGNIZED_WORDS + ["[unk]"])


class VoiceInput:
    def __init__(self):
        self.available = False
        self._queue = deque(maxlen=MAX_QUEUE_SIZE)
        self._current_direction = None
        self._current_expire_at = 0.0
        self._bomb_signal = False
        self._lock = threading.Lock()
        self._model = None
        self._pyaudio_module = None

        try:
            import vosk
            import pyaudio
        except Exception as exc:
            print(f"[voz] deshabilitada ({exc}); usa WASD.")
            return

        model_path = self._ensure_model()
        if model_path is None:
            print("[voz] no se pudo obtener el modelo de voz; usa WASD.")
            return

        try:
            vosk.SetLogLevel(-1)
            self._model = vosk.Model(str(model_path))
            self._pyaudio_module = pyaudio
            self.available = True
        except Exception as exc:
            print(f"[voz] no se pudo cargar el modelo ({exc}); usa WASD.")
            return

        threading.Thread(target=self._listen_loop, daemon=True).start()

    def _ensure_model(self):
        model_path = MODELS_ROOT / MODEL_DIR_NAME
        if model_path.exists():
            return model_path

        try:
            MODELS_ROOT.mkdir(parents=True, exist_ok=True)
            zip_path = MODELS_ROOT / "model.zip"
            print("[voz] descargando modelo de reconocimiento (solo la primera vez)...")
            urlretrieve(MODEL_URL, zip_path)
            with zipfile.ZipFile(zip_path) as downloaded_zip:
                downloaded_zip.extractall(MODELS_ROOT)
            zip_path.unlink(missing_ok=True)
            return model_path if model_path.exists() else None
        except Exception as exc:
            print(f"[voz] fallo la descarga del modelo ({exc})")
            return None

    def get_direction(self):
        current_time = time.time()
        with self._lock:
            self._advance_locked(current_time)
            return self._current_direction

    def consume_bomb_action(self):
        with self._lock:
            requested = self._bomb_signal
            self._bomb_signal = False
            return requested

    def queue_length(self):
        with self._lock:
            return len(self._queue)

    def _advance_locked(self, current_time):
        if self._current_direction is not None and current_time < self._current_expire_at:
            return

        self._current_direction = None
        if not self._queue:
            return

        next_command = self._queue.popleft()
        if next_command == BOMB_COMMAND:
            self._bomb_signal = True
            return

        self._current_direction = next_command
        self._current_expire_at = current_time + VOICE_PULSE_SECONDS

    def _enqueue(self, command):
        with self._lock:
            self._queue.append(command)

    def _stop(self):
        with self._lock:
            self._queue.clear()
            self._current_direction = None
            self._bomb_signal = False

    def _listen_loop(self):
        import vosk

        recognizer = vosk.KaldiRecognizer(self._model, SAMPLE_RATE, GRAMMAR)

        audio_interface = self._pyaudio_module.PyAudio()
        try:
            stream = audio_interface.open(
                format=self._pyaudio_module.paInt16,
                channels=1,
                rate=SAMPLE_RATE,
                input=True,
                frames_per_buffer=CHUNK_SIZE,
            )
        except Exception as exc:
            print(f"[voz] no se pudo abrir el microfono ({exc}); deshabilitada.")
            self.available = False
            return

        consumed_words = 0

        while True:
            try:
                data = stream.read(CHUNK_SIZE, exception_on_overflow=False)
            except Exception:
                continue

            if recognizer.AcceptWaveform(data):
                final_text = json.loads(recognizer.Result()).get("text", "")
                self._process_new_words(final_text.split(), consumed_words)
                consumed_words = 0
                continue

            partial = json.loads(recognizer.PartialResult()).get("partial", "")
            words_now = partial.split()
            if len(words_now) < consumed_words:
                consumed_words = 0
            self._process_new_words(words_now, consumed_words)
            consumed_words = len(words_now)

    def _process_new_words(self, words, start_index):
        for word in words[start_index:]:
            direction = KEYWORD_TO_DIRECTION.get(word)
            if direction is not None:
                self._enqueue(direction)
            elif word in BOMB_KEYWORDS:
                self._enqueue(BOMB_COMMAND)
            elif word in STOP_KEYWORDS:
                self._stop()
