# Live Audio Transcriber

A Python desktop application that captures system audio (loopback) in real-time, transcribes it using Whisper AI, and saves the output to a text file with timestamps.

## Features

- Real-time system audio capture and transcription
- **Multi-language support**: English, Japanese, Spanish, French, German, Chinese, Korean, Portuguese, Russian, Italian, and Auto-detect
- **Translation mode**: Transcribe foreign language audio and translate to English in real-time
- Support for multiple Whisper model sizes (tiny, base, small)
- Adjustable audio chunk duration (2-5 seconds) for latency/accuracy tradeoff
- Live transcription display in GUI
- Automatic timestamped text file output
- Simple tkinter-based interface

## Tech Stack

| Purpose | Library | Why |
|---------|---------|-----|
| GUI | tkinter | Built-in, no install needed |
| Audio capture | soundcard | Can capture system output/loopback audio |
| Audio buffering | numpy | Handles raw audio arrays |
| Transcription | faster-whisper | Local, fast, accurate Whisper model |
| Threading | threading | Keeps GUI responsive during recording |

## System Requirements

- **Windows 10/11** (native WASAPI loopback support)
- **Python 3.8+**
- ~500MB disk space (for Whisper models)
- Microphone/system audio permissions

> **Note for macOS users**: Requires a virtual audio driver like [BlackHole](https://github.com/ExistentialAudio/BlackHole) or Soundflower for loopback audio capture.
>
> **Note for Linux users**: Works with PulseAudio monitor devices.

## Installation & Setup (Windows)

### Step 1: Install Python

1. Download Python 3.8 or newer from [python.org](https://www.python.org/downloads/)
2. During installation, check **"Add Python to PATH"**
3. Verify installation by opening Command Prompt and running:
   ```cmd
   python --version
   ```

### Step 2: Clone or Download the Project

Download this repository to your local machine, or clone it:
```cmd
git clone <repository-url>
cd live-audio-transcribe
```

### Step 3: Create a Virtual Environment

A virtual environment keeps your project dependencies isolated from other Python projects.

1. Open Command Prompt or PowerShell in the project folder
2. Create the virtual environment:
   ```cmd
   python -m venv venv
   ```

3. Activate the virtual environment:

   **Command Prompt:**
   ```cmd
   venv\Scripts\activate
   ```

   **PowerShell:**
   ```powershell
   venv\Scripts\Activate.ps1
   ```

   > If you get a PowerShell execution policy error, run:
   > ```powershell
   > Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   > ```

4. You should see `(venv)` at the beginning of your command line prompt

### Step 4: Install Dependencies

With the virtual environment activated, install required packages:

```cmd
pip install -r requirements.txt
```

This will install:
- `soundcard` - for audio capture
- `numpy` - for audio processing
- `faster-whisper` - for transcription

**Note:** The first time you run the app, it will download the Whisper model (~150MB for base model). This happens automatically.

### Step 5: Run the Application

```cmd
python main.py
```

## Usage

1. **Select Model**: Choose between `tiny`, `base`, or `small` models
   - **tiny**: Fastest, least accurate (~75MB)
   - **base**: Balanced speed/accuracy (~150MB) - **Recommended**
   - **small**: More accurate, slower (~500MB)

2. **Set Chunk Duration**: Choose audio chunk size (2.0 - 5.0 seconds)
   - **2.0s**: Lower latency, less context for transcription
   - **3.0s**: Balanced (recommended)
   - **5.0s**: Higher latency, better accuracy

3. **Select Language**: Choose the language of the audio being captured
   - **English**: For English audio
   - **Japanese (日本語)**: For Japanese audio
   - **Spanish, French, German, Chinese, Korean, Portuguese, Russian, Italian**: Other supported languages
   - **Auto-detect**: Let Whisper automatically detect the language

4. **Enable Translation** (optional): Check "Translate to English" to translate non-English audio to English
   - Only available when a non-English language is selected
   - Example: Select "Japanese" + check "Translate to English" → Japanese audio will be transcribed AND translated to English

5. **Start Recording**: Click "▶ Start Recording"
   - System audio will be captured and transcribed in real-time
   - Transcriptions appear in the text area with timestamps

6. **Stop Recording**: Click "⏸ Stop Recording" to end the session

7. **View Output**: Click "📂 Open File" to view the saved transcript

### Language & Translation Examples

**Example 1: Japanese Transcription Only**
- Language: Japanese
- Translate to English: ❌ (unchecked)
- Output:
  ```
  こんにちは、今日は良い天気ですね
  ```

**Example 2: Japanese with English Translation (Dual Output)**
- Language: Japanese
- Translate to English: ✅ (checked)
- Output:
  ```
  こんにちは、今日は良い天気ですね
  [EN] Hello, the weather is nice today
  ```
- Note: Both original Japanese and English translation are shown

**Example 3: Auto-detect Language**
- Language: Auto-detect
- Translate to English: ❌
- Output: Transcription in detected language

## File Structure

```
live-audio-transcribe/
├── main.py          # Entry point, launches GUI
├── gui.py           # tkinter GUI class
├── capture.py       # Loopback audio capture logic
├── transcriber.py   # faster-whisper wrapper
├── writer.py        # File output handler
├── requirements.txt # Python dependencies
└── README.md        # This file
```

## Output Format

Transcriptions are saved to `transcript.txt` with the following format:

**English Only:**
```
============================================================
Session started: 2026-02-25 14:32:01
============================================================

[14:32:05] Hello and welcome to the presentation.
[14:32:08] Today we're going to discuss quarterly results.
[14:32:15] The revenue increased by 15 percent this quarter.

Session ended: 2026-02-25 14:35:22
```

**With Translation Enabled (Dual Output):**
```
============================================================
Session started: 2026-02-25 14:32:01
============================================================

[14:32:05] こんにちは、プレゼンテーションへようこそ
[EN] Hello and welcome to the presentation.
[14:32:08] 今日は四半期の結果について議論します
[EN] Today we're going to discuss quarterly results.
[14:32:15] 収益は今四半期15パーセント増加しました
[EN] The revenue increased by 15 percent this quarter.

Session ended: 2026-02-25 14:35:22
```

## Troubleshooting

### "Failed to start audio capture"

- **Cause**: No audio output device detected or loopback not accessible
- **Solution**:
  - Make sure your speakers/headphones are plugged in
  - Try running as Administrator
  - Check Windows Sound Settings → Playback devices

### "Failed to load Whisper model"

- **Cause**: Insufficient disk space or internet connection issue
- **Solution**:
  - Ensure you have ~500MB free disk space
  - Check your internet connection (first-time model download)
  - Try running with a smaller model (tiny)

### Virtual environment not activating

- **PowerShell execution policy error**:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```

### No transcription appearing

- **Cause**: No audio playing or audio too quiet
- **Solution**:
  - Make sure audio is playing on your system
  - Increase system volume
  - Check that the correct audio device is set as default

### Wrong language transcription

- **Cause**: Wrong language selected or audio in different language
- **Solution**:
  - Select the correct language from the dropdown
  - Try using "Auto-detect" to let Whisper identify the language
  - Ensure the audio is clear and audible

### Translation not working

- **Cause**: "Translate to English" checkbox disabled
- **Solution**:
  - Translation only works for non-English languages
  - Select a language other than English first
  - Then check "Translate to English"

## Performance Tips

- Use **base** model for most use cases (good balance)
- Use **3.0s chunks** for balanced latency/accuracy
- Close other audio-heavy applications for better performance
- On slower machines, use **tiny** model with **2.0s chunks**
- For Japanese/Chinese/Korean: Use **base** or **small** model for better accuracy with non-Latin scripts

## Adding More Languages

The application is designed to be modular for adding new languages. To add a new language:

1. Open [transcriber.py](transcriber.py)
2. Find the `SUPPORTED_LANGUAGES` dictionary at the top of the file
3. Add a new entry following this format:

```python
SUPPORTED_LANGUAGES = {
    # ... existing languages ...
    "YourLanguage": {"code": "xx", "name": "Native Name (English Name)"},
}
```

**Example - Adding Arabic:**
```python
"Arabic": {"code": "ar", "name": "العربية (Arabic)"},
```

**Language Codes**: Use ISO 639-1 two-letter codes supported by Whisper:
- `ar` - Arabic
- `hi` - Hindi
- `th` - Thai
- `tr` - Turkish
- `vi` - Vietnamese
- `nl` - Dutch
- `pl` - Polish
- `uk` - Ukrainian
- See [Whisper documentation](https://github.com/openai/whisper) for full list

4. Save the file - the new language will appear in the dropdown automatically

## Deactivating the Virtual Environment

When you're done, deactivate the virtual environment:

```cmd
deactivate
```

## Uninstallation

1. Deactivate and delete the virtual environment:
   ```cmd
   rmdir /s venv
   ```

2. Delete the project folder

## License

This project is provided as-is for educational and personal use.

## Credits

- [faster-whisper](https://github.com/guillaumekln/faster-whisper) - Fast Whisper implementation
- [soundcard](https://github.com/bastibe/SoundCard) - Audio capture library
- [OpenAI Whisper](https://github.com/openai/whisper) - Original Whisper model
