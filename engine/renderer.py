# engine/renderer.py
import os
import math
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from typing import Optional, Dict, Any
from .particles import ParticleManager

class CompanionRenderer:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        self.assets_dir = os.path.join(base_dir, "assets")

        # Load fonts
        self.font_sanskrit = None
        self.font_title = None
        self.font_body = None
        self._init_fonts()

        # Load raw assets
        self.raw_chibi = Image.open(os.path.join(self.assets_dir, "chibi_balaji.png")).convert("RGBA")
        darshan_p = os.path.join(self.assets_dir, "darshan_vigraha.png")
        self.raw_darshan = Image.open(darshan_p).convert("RGBA") if os.path.exists(darshan_p) else self.raw_chibi

        self.raw_diya = Image.open(os.path.join(self.assets_dir, "diya_lamp.png")).convert("RGBA")
        self.raw_laddu = Image.open(os.path.join(self.assets_dir, "laddu_prasad.png")).convert("RGBA")

        # Load petals
        petals_dir = os.path.join(self.assets_dir, "petals")
        self.petal_imgs = []
        if os.path.exists(petals_dir):
            for f in sorted(os.listdir(petals_dir)):
                if f.endswith(".png"):
                    self.petal_imgs.append(Image.open(os.path.join(petals_dir, f)).convert("RGBA"))

        self.particles = ParticleManager(self.petal_imgs)

        # State
        self.form = "chibi"
        self.scale = 1.0
        self.show_diya = False
        self.show_laddu = False

        # Shloka banner state
        self.active_shloka: Optional[Dict[str, str]] = None
        self.shloka_start_time = 0.0
        self.shloka_duration = 12.0

        # Blessing animation state
        self.blessing_timer = 0.0

        # Aura pulse phase
        self.time_elapsed = 0.0

        # Cached scaled assets
        self.cached_scale = 0.0
        self.cached_form = ""
        self._rebuild_scaled_cache()

    def _init_fonts(self):
        font_paths = [
            r"C:\Windows\Fonts\Nirmala.ttc",
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf"
        ]
        # Devanagari font
        for p in font_paths:
            if os.path.exists(p):
                try:
                    self.font_sanskrit = ImageFont.truetype(p, 15, index=0)
                    self.font_title = ImageFont.truetype(p, 14, index=0)
                    self.font_body = ImageFont.truetype(p, 12, index=0)
                    break
                except Exception:
                    continue
        if self.font_sanskrit is None:
            self.font_sanskrit = ImageFont.load_default()
            self.font_title = ImageFont.load_default()
            self.font_body = ImageFont.load_default()

    def set_config(self, form: str, scale: float, show_diya: bool, show_laddu: bool):
        scale_changed = (scale != self.scale)
        form_changed = (form != self.form)
        self.form = form
        self.scale = scale
        self.show_diya = show_diya
        self.show_laddu = show_laddu
        if scale_changed or form_changed:
            self._rebuild_scaled_cache()

    def _rebuild_scaled_cache(self):
        # Base canvas dimensions
        self.win_w = int(380 * self.scale)
        self.win_h = int(490 * self.scale)

        # Scale main companion
        target_char_h = int(320 * self.scale)
        target_char_w = int(280 * self.scale)

        src_char = self.raw_chibi if self.form == "chibi" else self.raw_darshan
        char_copy = src_char.copy()
        char_copy.thumbnail((target_char_w, target_char_h), Image.Resampling.LANCZOS)
        self.scaled_char = char_copy

        # Scale Diya
        diya_copy = self.raw_diya.copy()
        diya_h = int(95 * self.scale)
        diya_copy.thumbnail((diya_h, diya_h), Image.Resampling.LANCZOS)
        self.scaled_diya = diya_copy

        # Scale Laddu
        laddu_copy = self.raw_laddu.copy()
        laddu_h = int(90 * self.scale)
        laddu_copy.thumbnail((laddu_h, laddu_h), Image.Resampling.LANCZOS)
        self.scaled_laddu = laddu_copy

        self.cached_scale = self.scale
        self.cached_form = self.form

    def trigger_blessing(self):
        self.blessing_timer = 3.5
        cx = self.win_w // 2
        cy = int(210 * self.scale)
        self.particles.trigger_pushparchana((20, self.win_w - 20), count=25)
        self.particles.trigger_sparkles(cx, cy, count=30)

    def trigger_pushparchana(self):
        self.particles.trigger_pushparchana((10, self.win_w - 10), count=35)

    def show_shloka(self, shloka_data: Dict[str, str]):
        self.active_shloka = shloka_data
        self.shloka_start_time = time.time()

    def update(self, dt: float):
        self.time_elapsed += dt
        if self.blessing_timer > 0:
            self.blessing_timer -= dt
        self.particles.update(dt, self.win_h)

    def render(self) -> (int, int, bytes):
        """Renders the current frame and returns (width, height, premultiplied_bgra_bytes)"""
        canvas = Image.new("RGBA", (self.win_w, self.win_h), (0, 0, 0, 0))

        # 1. Divine Aura behind head
        head_cx = self.win_w // 2
        head_cy = int((190 + math.sin(self.time_elapsed * 2.0) * 3.0) * self.scale)
        aura_rad = int((105 + math.sin(self.time_elapsed * 2.5) * 12.0) * self.scale)

        # Blessing intensifies aura
        if self.blessing_timer > 0:
            aura_rad += int(25 * (self.blessing_timer / 3.5))

        aura = Image.new("RGBA", (self.win_w, self.win_h), (0, 0, 0, 0))
        draw_aura = ImageDraw.Draw(aura)
        for r in range(aura_rad, int(15 * self.scale), -int(12 * self.scale)):
            alpha = int(18 * (1.0 - r / aura_rad))
            if self.blessing_timer > 0:
                alpha = min(255, int(alpha * 1.8))
            draw_aura.ellipse(
                [head_cx - r, head_cy - r, head_cx + r, head_cy + r],
                fill=(255, 215, 0, alpha)
            )
        aura = aura.filter(ImageFilter.GaussianBlur(int(12 * self.scale)))
        canvas.alpha_composite(aura)

        # 2. Main Character (with gentle floating vertical float)
        cw, ch = self.scaled_char.size
        cx = (self.win_w - cw) // 2
        cy = int(120 * self.scale) + int(math.sin(self.time_elapsed * 2.0) * 3.0)
        canvas.alpha_composite(self.scaled_char, (cx, cy))

        # 3. Diya Lamp (if active)
        if self.show_diya:
            dw, dh = self.scaled_diya.size
            dx = int(10 * self.scale)
            dy = self.win_h - dh - int(10 * self.scale)
            # Gentle flame flicker
            canvas.alpha_composite(self.scaled_diya, (dx, dy))

        # 4. Laddu Prasad (if active)
        if self.show_laddu:
            lw, lh = self.scaled_laddu.size
            lx = self.win_w - lw - int(10 * self.scale)
            ly = self.win_h - lh - int(10 * self.scale)
            canvas.alpha_composite(self.scaled_laddu, (lx, ly))

        # 5. Render Sparkle Dust
        if self.particles.sparkles:
            draw_sp = ImageDraw.Draw(canvas)
            for sp in self.particles.sparkles:
                col = (*sp.color, int(255 * sp.life))
                draw_sp.ellipse([sp.x - sp.size, sp.y - sp.size, sp.x + sp.size, sp.y + sp.size], fill=col)

        # 6. Render Falling Petals
        for pt in self.particles.petals:
            if pt.alpha <= 0:
                continue
            p_img = pt.img
            rot_img = p_img.rotate(pt.angle, resample=Image.Resampling.BILINEAR, expand=True)
            if pt.alpha < 0.99:
                # Apply alpha
                r, g, b, a = rot_img.split()
                a = a.point(lambda p: int(p * pt.alpha))
                rot_img = Image.merge("RGBA", (r, g, b, a))
            canvas.alpha_composite(rot_img, (int(pt.x), int(pt.y)))

        # 7. Render Shloka Card / Speech Bubble
        if self.active_shloka:
            elapsed = time.time() - self.shloka_start_time
            if elapsed < self.shloka_duration:
                # Calculate fade
                fade = 1.0
                if elapsed < 0.5:
                    fade = elapsed / 0.5
                elif elapsed > (self.shloka_duration - 1.0):
                    fade = (self.shloka_duration - elapsed) / 1.0
                fade = max(0.0, min(1.0, fade))
                self._draw_shloka_card(canvas, self.active_shloka, fade)
            else:
                self.active_shloka = None

        # Convert to Premultiplied 32-bit BGRA bytes for Win32
        arr = np.array(canvas, dtype=np.uint8)
        r = arr[:, :, 0].astype(np.uint16)
        g = arr[:, :, 1].astype(np.uint16)
        b = arr[:, :, 2].astype(np.uint16)
        a = arr[:, :, 3].astype(np.uint16)

        r_pre = (r * a // 255).astype(np.uint8)
        g_pre = (g * a // 255).astype(np.uint8)
        b_pre = (b * a // 255).astype(np.uint8)

        bgra = np.dstack((b_pre, g_pre, r_pre, arr[:, :, 3]))
        return self.win_w, self.win_h, bgra.tobytes()

    def _draw_shloka_card(self, canvas: Image.Image, data: Dict[str, str], alpha_factor: float):
        card_w = self.win_w - int(24 * self.scale)
        card_h = int(115 * self.scale)
        card_x = int(12 * self.scale)
        card_y = int(8 * self.scale)

        card = Image.new("RGBA", (self.win_w, self.win_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(card)

        base_alpha = int(220 * alpha_factor)
        border_alpha = int(255 * alpha_factor)

        # Translucent sacred gold-tinted card background
        draw.rounded_rectangle(
            [card_x, card_y, card_x + card_w, card_y + card_h],
            radius=int(12 * self.scale),
            fill=(28, 20, 10, base_alpha),
            outline=(218, 165, 32, border_alpha),
            width=max(1, int(2 * self.scale))
        )

        title = data.get("title", "Om Namo Venkateshaya")
        sanskrit = data.get("sanskrit", "").split("\n")[0]
        meaning = data.get("meaning", "")
        if len(meaning) > 65:
            meaning = meaning[:62] + "..."

        text_x = card_x + int(10 * self.scale)
        gold_color = (255, 220, 80, border_alpha)
        white_color = (255, 255, 240, border_alpha)
        cream_color = (235, 225, 205, border_alpha)

        # Title
        draw.text((text_x, card_y + int(8 * self.scale)), f"✦ {title}", font=self.font_title, fill=gold_color)
        # Sanskrit verse
        draw.text((text_x, card_y + int(32 * self.scale)), sanskrit, font=self.font_sanskrit, fill=white_color)
        # Meaning
        draw.text((text_x, card_y + int(65 * self.scale)), meaning, font=self.font_body, fill=cream_color)

        canvas.alpha_composite(card)
