import threading
import queue
import numpy as np
from faster_whisper import WhisperModel


SUPPORTED_LANGUAGES = {
    "English": {"code": "en", "name": "English"},
    "Japanese": {"code": "ja", "name": "日本語 (Japanese)"},
    "Spanish": {"code": "es", "name": "Español (Spanish)"},
    "French": {"code": "fr", "name": "Français (French)"},
    "German": {"code": "de", "name": "Deutsch (German)"},
    "Chinese": {"code": "zh", "name": "中文 (Chinese)"},
    "Korean": {"code": "ko", "name": "한국어 (Korean)"},
    "Portuguese": {"code": "pt", "name": "Português (Portuguese)"},
    "Russian": {"code": "ru", "name": "Русский (Russian)"},
    "Italian": {"code": "it", "name": "Italiano (Italian)"},
    "Auto-detect": {"code": None, "name": "Auto-detect"}
}


class Transcriber:
    def __init__(self, model_size="base", device="cpu", compute_type="int8", language="English", translate_to_english=False):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.language = language
        self.translate_to_english = translate_to_english
        self.model = None
        self.input_queue = queue.Queue()
        self.output_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.transcribe_thread = None
        self.is_running = False
        self.model_loaded = False

    def load_model(self):
        if self.model_loaded:
            return True

        try:
            print(f"Loading Whisper model '{self.model_size}'...")
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )
            self.model_loaded = True
            print("Model loaded successfully.")
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False

    def change_model(self, model_size):
        if self.is_running:
            return False

        self.model_size = model_size
        self.model = None
        self.model_loaded = False
        return self.load_model()

    def start(self):
        if self.is_running:
            return False

        if not self.model_loaded:
            if not self.load_model():
                return False

        self.stop_event.clear()
        self.is_running = True
        self.transcribe_thread = threading.Thread(target=self._transcribe_loop, daemon=True)
        self.transcribe_thread.start()
        return True

    def stop(self):
        if not self.is_running:
            return

        self.stop_event.set()
        if self.transcribe_thread:
            self.transcribe_thread.join(timeout=3.0)
        self.is_running = False

    def add_audio_chunk(self, audio_data):
        if self.is_running:
            self.input_queue.put(audio_data)

    def _transcribe_loop(self):
        while not self.stop_event.is_set():
            try:
                audio_data = self.input_queue.get(timeout=0.5)

                if audio_data is None:
                    continue

                if len(audio_data) < 1600:
                    continue

                language_code = SUPPORTED_LANGUAGES[self.language]["code"]

                if self.translate_to_english:
                    original_segments, _ = self.model.transcribe(
                        audio_data,
                        beam_size=5,
                        language=language_code,
                        task="transcribe",
                        condition_on_previous_text=False
                    )

                    original_parts = []
                    for segment in original_segments:
                        original_parts.append(segment.text.strip())
                    original_text = " ".join(original_parts).strip()

                    translated_segments, _ = self.model.transcribe(
                        audio_data,
                        beam_size=5,
                        language=language_code,
                        task="translate",
                        condition_on_previous_text=False
                    )

                    translated_parts = []
                    for segment in translated_segments:
                        translated_parts.append(segment.text.strip())
                    translated_text = " ".join(translated_parts).strip()

                    if original_text and translated_text:
                        combined_text = f"{original_text}\n[EN] {translated_text}"
                        self.output_queue.put(combined_text)
                    elif original_text:
                        self.output_queue.put(original_text)
                    elif translated_text:
                        self.output_queue.put(f"[EN] {translated_text}")

                else:
                    segments, _ = self.model.transcribe(
                        audio_data,
                        beam_size=5,
                        language=language_code,
                        task="transcribe",
                        condition_on_previous_text=False
                    )

                    text_parts = []
                    for segment in segments:
                        text_parts.append(segment.text.strip())

                    full_text = " ".join(text_parts).strip()

                    if full_text:
                        self.output_queue.put(full_text)

            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error transcribing audio: {e}")

    def get_transcription(self, timeout=0.1):
        try:
            return self.output_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def set_language(self, language, translate_to_english=False):
        if self.is_running:
            return False

        if language not in SUPPORTED_LANGUAGES:
            return False

        self.language = language
        self.translate_to_english = translate_to_english
        return True

    def clear_queues(self):
        while not self.input_queue.empty():
            try:
                self.input_queue.get_nowait()
            except queue.Empty:
                break

        while not self.output_queue.empty():
            try:
                self.output_queue.get_nowait()
            except queue.Empty:
                break
