import soundcard as sc
import numpy as np
import threading
import queue
import time


class AudioCapture:
    def __init__(self, chunk_duration=3.0, sample_rate=16000):
        self.chunk_duration = chunk_duration
        self.sample_rate = sample_rate
        self.audio_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.capture_thread = None
        self.is_running = False

    def start(self):
        if self.is_running:
            return False

        self.stop_event.clear()
        self.is_running = True
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()
        return True

    def stop(self):
        if not self.is_running:
            return

        self.stop_event.set()
        if self.capture_thread:
            self.capture_thread.join(timeout=2.0)
        self.is_running = False

    def _capture_loop(self):
        try:
            default_speaker = sc.default_speaker()

            with sc.get_microphone(
                id=str(default_speaker.name),
                include_loopback=True
            ).recorder(samplerate=self.sample_rate) as mic:

                chunk_size = int(self.sample_rate * self.chunk_duration)

                while not self.stop_event.is_set():
                    try:
                        audio_data = mic.record(numframes=chunk_size)

                        if audio_data.ndim > 1:
                            audio_data = audio_data.mean(axis=1)

                        audio_data = audio_data.astype(np.float32)

                        self.audio_queue.put(audio_data)

                    except Exception as e:
                        print(f"Error capturing audio chunk: {e}")
                        time.sleep(0.1)

        except Exception as e:
            print(f"Error initializing audio capture: {e}")
            self.is_running = False

    def get_audio_chunk(self, timeout=0.1):
        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def clear_queue(self):
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
