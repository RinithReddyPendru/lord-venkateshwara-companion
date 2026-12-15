# engine/audio.py
import os
import winsound
import threading

class SoundManager:
    def __init__(self, base_dir: str):
        self.sounds_dir = os.path.join(base_dir, "assets", "sounds")
        self.muted = False
        self.bell_file = os.path.join(self.sounds_dir, "temple_bell.wav")
        self.om_file = os.path.join(self.sounds_dir, "om_resonance.wav")

    def toggle_mute(self) -> bool:
        self.muted = not self.muted
        return self.muted

    def set_mute(self, muted: bool):
        self.muted = muted

    def play_bell(self):
        if self.muted:
            return
        threading.Thread(target=self._play_file, args=(self.bell_file,), daemon=True).start()

    def play_om(self):
        if self.muted:
            return
        threading.Thread(target=self._play_file, args=(self.om_file,), daemon=True).start()

    def _play_file(self, filepath: str):
        if os.path.exists(filepath):
            try:
                winsound.PlaySound(filepath, winsound.SND_FILENAME | winsound.SND_ASYNC)
            except Exception as e:
                pass
