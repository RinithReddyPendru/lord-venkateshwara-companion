# config.py
import json
import os

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

DEFAULT_CONFIG = {
    "form": "chibi",            # "chibi" or "darshan"
    "scale": 1.0,               # 0.75, 1.0, 1.25, 1.5
    "sound_enabled": True,
    "always_on_top": True,
    "click_through": False,
    "show_diya": False,
    "show_laddu": False,
    "pos_x": -1,                # -1 means bottom right corner
    "pos_y": -1
}

def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                res = DEFAULT_CONFIG.copy()
                res.update(cfg)
                return res
        except Exception:
            pass
    return DEFAULT_CONFIG.copy()

def save_config(cfg: dict):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4)
    except Exception:
        pass
