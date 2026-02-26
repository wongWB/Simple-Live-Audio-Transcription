import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import os
import threading
from capture import AudioCapture
from transcriber import Transcriber, SUPPORTED_LANGUAGES
from writer import TranscriptWriter


class TranscriberGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Live Audio Transcriber")
        self.root.geometry("700x600")
        self.root.resizable(True, True)

        self.capture = AudioCapture(chunk_duration=3.0, sample_rate=16000)
        self.transcriber = Transcriber(model_size="base")
        self.writer = TranscriptWriter(output_file="transcript.txt")

        self.is_recording = False
        self.processing_thread = None
        self.current_chunk_duration = 3.0
        self.current_language = "English"
        self.translate_enabled = False

        self._create_widgets()
        self._setup_polling()

    def _create_widgets(self):
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.grid(row=0, column=0, sticky="ew")

        ttk.Label(top_frame, text="Model:").grid(row=0, column=0, padx=5, sticky="w")
        self.model_var = tk.StringVar(value="base")
        model_combo = ttk.Combobox(
            top_frame,
            textvariable=self.model_var,
            values=["tiny", "base", "small"],
            state="readonly",
            width=10
        )
        model_combo.grid(row=0, column=1, padx=5, sticky="w")
        model_combo.bind("<<ComboboxSelected>>", self._on_model_change)

        ttk.Label(top_frame, text="Chunk:").grid(row=0, column=2, padx=(20, 5), sticky="w")
        self.chunk_var = tk.StringVar(value="3.0")
        chunk_combo = ttk.Combobox(
            top_frame,
            textvariable=self.chunk_var,
            values=["2.0", "3.0", "4.0", "5.0"],
            state="readonly",
            width=8
        )
        chunk_combo.grid(row=0, column=3, padx=5, sticky="w")
        chunk_combo.bind("<<ComboboxSelected>>", self._on_chunk_change)
        ttk.Label(top_frame, text="sec").grid(row=0, column=4, padx=(0, 5), sticky="w")

        ttk.Label(top_frame, text="Output:").grid(row=0, column=5, padx=(20, 5), sticky="w")
        self.output_label = ttk.Label(top_frame, text="transcript.txt", foreground="blue")
        self.output_label.grid(row=0, column=6, padx=5, sticky="w")

        language_frame = ttk.Frame(self.root, padding="10")
        language_frame.grid(row=1, column=0, sticky="ew")

        ttk.Label(language_frame, text="Language:").grid(row=0, column=0, padx=5, sticky="w")
        self.language_var = tk.StringVar(value="English")
        language_names = list(SUPPORTED_LANGUAGES.keys())
        language_combo = ttk.Combobox(
            language_frame,
            textvariable=self.language_var,
            values=language_names,
            state="readonly",
            width=25
        )
        language_combo.grid(row=0, column=1, padx=5, sticky="w")
        language_combo.bind("<<ComboboxSelected>>", self._on_language_change)

        self.translate_var = tk.BooleanVar(value=False)
        self.translate_check = ttk.Checkbutton(
            language_frame,
            text="Translate to English",
            variable=self.translate_var,
            command=self._on_translate_toggle
        )
        self.translate_check.grid(row=0, column=2, padx=20, sticky="w")

        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.grid(row=2, column=0, sticky="ew")

        self.start_button = ttk.Button(
            control_frame,
            text="▶ Start Recording",
            command=self._toggle_recording
        )
        self.start_button.grid(row=0, column=0, padx=5)

        self.clear_button = ttk.Button(
            control_frame,
            text="🗑 Clear",
            command=self._clear_text
        )
        self.clear_button.grid(row=0, column=1, padx=5)

        self.status_var = tk.StringVar(value="● Idle")
        self.status_label = ttk.Label(control_frame, textvariable=self.status_var)
        self.status_label.grid(row=0, column=2, padx=20, sticky="w")

        text_frame = ttk.Frame(self.root, padding="10")
        text_frame.grid(row=3, column=0, sticky="nsew")
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)

        self.text_area = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            state=tk.DISABLED
        )
        self.text_area.grid(row=0, column=0, sticky="nsew")

        bottom_frame = ttk.Frame(self.root, padding="10")
        bottom_frame.grid(row=4, column=0, sticky="ew")

        self.open_file_button = ttk.Button(
            bottom_frame,
            text="📂 Open File",
            command=self._open_file
        )
        self.open_file_button.grid(row=0, column=0, padx=5)

        self.file_path_label = ttk.Label(
            bottom_frame,
            text=f"Saved: {self.writer.get_file_path()}",
            foreground="gray"
        )
        self.file_path_label.grid(row=0, column=1, padx=5, sticky="w")

        self.root.grid_rowconfigure(3, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

    def _setup_polling(self):
        self.root.after(100, self._poll_transcriptions)

    def _poll_transcriptions(self):
        if self.is_recording:
            text = self.transcriber.get_transcription(timeout=0.01)
            if text:
                self._append_text(text)
                self.writer.write_text(text)

        self.root.after(100, self._poll_transcriptions)

    def _toggle_recording(self):
        if not self.is_recording:
            self._start_recording()
        else:
            self._stop_recording()

    def _start_recording(self):
        if not self.transcriber.model_loaded:
            self.status_var.set("● Loading model...")
            self.root.update()

            load_thread = threading.Thread(target=self._load_model_and_start, daemon=True)
            load_thread.start()
        else:
            self._begin_recording()

    def _load_model_and_start(self):
        if self.transcriber.load_model():
            self.root.after(0, self._begin_recording)
        else:
            self.root.after(0, lambda: self.status_var.set("● Error loading model"))
            self.root.after(0, lambda: messagebox.showerror("Error", "Failed to load Whisper model"))

    def _begin_recording(self):
        self.capture = AudioCapture(chunk_duration=self.current_chunk_duration, sample_rate=16000)
        self.transcriber = Transcriber(
            model_size=self.model_var.get(),
            language=self.current_language,
            translate_to_english=self.translate_enabled
        )

        if not self.transcriber.load_model():
            messagebox.showerror("Error", "Failed to load transcriber model")
            self.status_var.set("● Error")
            return

        if not self.writer.start_session():
            messagebox.showerror("Error", "Failed to open output file")
            self.status_var.set("● Error")
            return

        if not self.capture.start():
            messagebox.showerror("Error", "Failed to start audio capture")
            self.status_var.set("● Error")
            return

        if not self.transcriber.start():
            self.capture.stop()
            messagebox.showerror("Error", "Failed to start transcriber")
            self.status_var.set("● Error")
            return

        self.is_recording = True
        self.start_button.config(text="⏸ Stop Recording")
        self.status_var.set("● Recording...")
        self.model_var.set(self.transcriber.model_size)

        self.processing_thread = threading.Thread(target=self._process_audio, daemon=True)
        self.processing_thread.start()

    def _process_audio(self):
        while self.is_recording:
            audio_chunk = self.capture.get_audio_chunk(timeout=0.1)
            if audio_chunk is not None:
                self.transcriber.add_audio_chunk(audio_chunk)

    def _stop_recording(self):
        self.is_recording = False
        self.status_var.set("● Stopping...")

        self.capture.stop()
        self.transcriber.stop()
        self.writer.end_session()

        if self.processing_thread:
            self.processing_thread.join(timeout=2.0)

        self.start_button.config(text="▶ Start Recording")
        self.status_var.set("● Idle")

    def _append_text(self, text):
        self.text_area.config(state=tk.NORMAL)
        self.text_area.insert(tk.END, text + "\n")
        self.text_area.see(tk.END)
        self.text_area.config(state=tk.DISABLED)

    def _clear_text(self):
        self.text_area.config(state=tk.NORMAL)
        self.text_area.delete(1.0, tk.END)
        self.text_area.config(state=tk.DISABLED)

    def _open_file(self):
        file_path = self.writer.get_file_path()
        if os.path.exists(file_path):
            os.startfile(file_path)
        else:
            messagebox.showinfo("Info", "No transcript file exists yet. Start recording to create one.")

    def _on_model_change(self, event):
        if self.is_recording:
            messagebox.showwarning("Warning", "Cannot change model while recording")
            self.model_var.set(self.transcriber.model_size)
            return

        new_model = self.model_var.get()
        self.status_var.set("● Loading model...")
        self.root.update()

        def load_model():
            if self.transcriber.change_model(new_model):
                self.root.after(0, lambda: self.status_var.set("● Idle"))
            else:
                self.root.after(0, lambda: self.status_var.set("● Error loading model"))
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to load {new_model} model"))

        threading.Thread(target=load_model, daemon=True).start()

    def _on_chunk_change(self, event):
        if self.is_recording:
            messagebox.showwarning("Warning", "Cannot change chunk duration while recording")
            self.chunk_var.set(str(self.current_chunk_duration))
            return

        self.current_chunk_duration = float(self.chunk_var.get())

    def _on_language_change(self, event):
        if self.is_recording:
            messagebox.showwarning("Warning", "Cannot change language while recording")
            self.language_var.set(self.current_language)
            return

        self.current_language = self.language_var.get()

        if self.current_language == "English":
            self.translate_var.set(False)
            self.translate_check.config(state="disabled")
            self.translate_enabled = False
        else:
            self.translate_check.config(state="normal")

    def _on_translate_toggle(self):
        if self.is_recording:
            messagebox.showwarning("Warning", "Cannot change translation setting while recording")
            self.translate_var.set(self.translate_enabled)
            return

        self.translate_enabled = self.translate_var.get()

    def on_closing(self):
        if self.is_recording:
            if messagebox.askokcancel("Quit", "Recording in progress. Stop and quit?"):
                self._stop_recording()
                self.root.destroy()
        else:
            self.root.destroy()
