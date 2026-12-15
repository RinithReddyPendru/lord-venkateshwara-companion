# main.py
import os
import sys
import time
import random
import gc
import ctypes

# Add project root to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from config import load_config, save_config
from data.shlokas import SACRED_SHLOKAS, DIVINE_QUOTES
from engine.audio import SoundManager
from engine.renderer import CompanionRenderer
from engine.window import DesktopCompanionWindow

def trim_memory():
    """Trims working set and frees unreferenced memory for ultra-low RAM footprint"""
    try:
        gc.collect()
        ctypes.windll.psapi.EmptyWorkingSet(ctypes.windll.kernel32.GetCurrentProcess())
    except Exception:
        pass

class VenkateshwaraCompanionApp:
    def __init__(self):
        self.cfg = load_config()
        self.shloka_index = 0
        self.last_trim_time = time.time()

        # Sound Manager
        self.sound = SoundManager(BASE_DIR)
        self.sound.set_mute(not self.cfg.get("sound_enabled", True))

        # Renderer
        self.renderer = CompanionRenderer(BASE_DIR)
        self.renderer.set_config(
            form=self.cfg.get("form", "chibi"),
            scale=self.cfg.get("scale", 1.0),
            show_diya=self.cfg.get("show_diya", False),
            show_laddu=self.cfg.get("show_laddu", False)
        )

        # Window
        icon_path = os.path.join(BASE_DIR, "assets", "icon.ico")
        self.window = DesktopCompanionWindow(
            title="Lord Venkateshwara Companion",
            on_click=self.on_click,
            on_menu_action=self.on_menu_action,
            icon_path=icon_path
        )

        # Restore Position if saved
        saved_x = self.cfg.get("pos_x", -1)
        saved_y = self.cfg.get("pos_y", -1)
        if saved_x >= 0 and saved_y >= 0:
            self.window.set_position(saved_x, saved_y)

        # Apply Window properties
        self.window.set_topmost(self.cfg.get("always_on_top", True))
        self.window.set_click_through(self.cfg.get("click_through", False))

        # Initial blessing
        self.renderer.show_shloka(SACRED_SHLOKAS[0])
        trim_memory()

    def on_click(self):
        """User clicked / petted Lord Venkateshwara"""
        self.renderer.trigger_blessing()
        self.sound.play_bell()
        if random.random() < 0.45:
            s = random.choice(SACRED_SHLOKAS)
            self.renderer.show_shloka(s)

    def on_menu_action(self, cmd: int):
        if cmd == 100: # Blessing
            self.renderer.trigger_blessing()
            self.sound.play_bell()
            s = random.choice(SACRED_SHLOKAS)
            self.renderer.show_shloka(s)

        elif cmd == 101: # Pushparchana
            self.renderer.trigger_pushparchana()
            self.sound.play_bell()

        elif cmd == 102: # Aarti / Diya
            new_diya = not self.cfg.get("show_diya", False)
            self.cfg["show_diya"] = new_diya
            self.renderer.show_diya = new_diya
            save_config(self.cfg)
            if new_diya:
                self.sound.play_om()
                cx = int(25 * self.renderer.scale)
                cy = self.renderer.win_h - int(70 * self.renderer.scale)
                self.renderer.particles.trigger_sparkles(cx, cy, count=20)

        elif cmd == 103: # Naivedyam (Laddu)
            new_laddu = not self.cfg.get("show_laddu", False)
            self.cfg["show_laddu"] = new_laddu
            self.renderer.show_laddu = new_laddu
            save_config(self.cfg)
            if new_laddu:
                self.sound.play_bell()

        elif cmd == 104: # Daily Shloka
            self.shloka_index = (self.shloka_index + 1) % len(SACRED_SHLOKAS)
            self.renderer.show_shloka(SACRED_SHLOKAS[self.shloka_index])
            self.sound.play_bell()

        elif cmd == 105: # Temple Bell
            self.sound.play_bell()

        elif cmd == 106: # Switch Form
            curr_form = self.cfg.get("form", "chibi")
            new_form = "darshan" if curr_form == "chibi" else "chibi"
            self.cfg["form"] = new_form
            self.renderer.set_config(
                form=new_form,
                scale=self.cfg.get("scale", 1.0),
                show_diya=self.cfg.get("show_diya", False),
                show_laddu=self.cfg.get("show_laddu", False)
            )
            save_config(self.cfg)
            self.sound.play_bell()
            trim_memory()

        elif cmd == 107: # Toggle Sound
            muted = self.sound.toggle_mute()
            self.cfg["sound_enabled"] = not muted
            save_config(self.cfg)

        elif cmd == 108: # Always on Top
            curr_top = self.cfg.get("always_on_top", True)
            new_top = not curr_top
            self.cfg["always_on_top"] = new_top
            self.window.set_topmost(new_top)
            save_config(self.cfg)

        elif cmd == 109: # Click-Through Ghost Mode
            curr_ct = self.cfg.get("click_through", False)
            new_ct = not curr_ct
            self.cfg["click_through"] = new_ct
            self.window.set_click_through(new_ct)
            save_config(self.cfg)

        elif cmd in (110, 111, 112, 113): # Scale
            scales = {110: 0.75, 111: 1.0, 112: 1.25, 113: 1.5}
            scale_val = scales[cmd]
            self.cfg["scale"] = scale_val
            self.renderer.set_config(
                form=self.cfg.get("form", "chibi"),
                scale=scale_val,
                show_diya=self.cfg.get("show_diya", False),
                show_laddu=self.cfg.get("show_laddu", False)
            )
            save_config(self.cfg)
            trim_memory()

        elif cmd == 199: # Exit
            self.cfg["pos_x"] = self.window.win_x
            self.cfg["pos_y"] = self.window.win_y
            save_config(self.cfg)
            self.window.running = False

    def run(self):
        last_time = time.perf_counter()

        while self.window.running:
            now = time.perf_counter()
            dt = now - last_time
            last_time = now

            # Process Windows messages
            self.window.pump_messages()
            if not self.window.running:
                break

            # Update animations
            self.renderer.update(dt)

            # Render frame
            w, h, bgra_data = self.renderer.render()
            self.window.update_frame(w, h, bgra_data)

            # Dynamic FPS: 30 FPS when active, 15 FPS when idle
            is_active = (
                self.renderer.particles.has_active_particles() or
                self.renderer.blessing_timer > 0 or
                self.renderer.active_shloka is not None or
                self.window.is_dragging
            )
            target_fps = 30 if is_active else 15
            frame_time = 1.0 / target_fps

            # Periodic memory trimming every 20 seconds
            if now - self.last_trim_time > 20.0:
                trim_memory()
                self.last_trim_time = now

            # Sleep
            elapsed = time.perf_counter() - now
            sleep_time = frame_time - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

if __name__ == "__main__":
    app = VenkateshwaraCompanionApp()
    app.run()
