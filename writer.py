import os
from datetime import datetime


class TranscriptWriter:
    def __init__(self, output_file="transcript.txt"):
        self.output_file = output_file
        self.file_handle = None
        self.is_open = False

    def start_session(self):
        try:
            self.file_handle = open(self.output_file, 'a', encoding='utf-8')
            self.is_open = True

            session_header = f"\n{'='*60}\n"
            session_header += f"Session started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            session_header += f"{'='*60}\n\n"

            self.file_handle.write(session_header)
            self.file_handle.flush()

            return True
        except Exception as e:
            print(f"Error opening file: {e}")
            return False

    def write_text(self, text):
        if not self.is_open or not self.file_handle:
            return False

        try:
            timestamp = datetime.now().strftime('%H:%M:%S')
            line = f"[{timestamp}] {text}\n"

            self.file_handle.write(line)
            self.file_handle.flush()

            return True
        except Exception as e:
            print(f"Error writing to file: {e}")
            return False

    def end_session(self):
        if not self.is_open or not self.file_handle:
            return

        try:
            session_footer = f"\nSession ended: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            self.file_handle.write(session_footer)
            self.file_handle.flush()
            self.file_handle.close()
        except Exception as e:
            print(f"Error closing file: {e}")
        finally:
            self.is_open = False
            self.file_handle = None

    def get_file_path(self):
        return os.path.abspath(self.output_file)

    def file_exists(self):
        return os.path.exists(self.output_file)
