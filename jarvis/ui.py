"""Fullscreen JARVIS interface. Esc or Q to quit."""
import math
import random
import tkinter as tk

from jarvis.core.state import ui_state, IDLE, LISTENING, THINKING, SPEAKING

FPS = 60
FRAME_MS = int(1000 / FPS)

PALETTE = {
    IDLE:      {"main": (200, 30, 45),   "accent": (110, 15, 25),  "core": (255, 90, 90)},
    LISTENING: {"main": (255, 45, 60),   "accent": (170, 20, 35),  "core": (255, 150, 140)},
    THINKING:  {"main": (255, 100, 30),  "accent": (190, 45, 20),  "core": (255, 190, 120)},
    SPEAKING:  {"main": (255, 70, 70),   "accent": (200, 30, 40),  "core": (255, 210, 200)},
}

LABELS = {IDLE: "PRATIKSHA // STANDBY", LISTENING: "SUN RAHA HOON // LISTENING",
          THINKING: "SOCH RAHA HOON // PROCESSING", SPEAKING: "BOL RAHA HOON // SPEAKING"}


def _hex(rgb, scale=1.0):
    r, g, b = (max(0, min(255, int(c * scale))) for c in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def _lerp(a, b, t):
    return a + (b - a) * t


def _lerp_rgb(c1, c2, t):
    return tuple(_lerp(a, b, t) for a, b in zip(c1, c2))


class JarvisUI:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg="black")
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", self.quit)
        self.root.bind("q", self.quit)

        self.canvas = tk.Canvas(root, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.t = 0.0
        self.smooth_level = 0.0
        self.colour = PALETTE[IDLE]["main"]
        self.accent = PALETTE[IDLE]["accent"]
        self.core_col = PALETTE[IDLE]["core"]
        self.bins = [0.0] * 96
        self.particles = [
            {"a": random.uniform(0, math.tau), "r": random.uniform(0.55, 1.15),
             "s": random.uniform(0.15, 0.5) * random.choice([-1, 1]),
             "z": random.uniform(0.4, 1.0)}
            for _ in range(48)
        ]

        # three parallax star layers -- far stars are dim, slow, tiny
        self.stars = []
        for layer, count in ((0, 190), (1, 110), (2, 55)):
            for _ in range(count):
                self.stars.append({
                    "x": random.random(), "y": random.random(),
                    "layer": layer,
                    "sz": 0.6 + layer * 0.75 + random.random() * 0.9,
                    "tw": random.uniform(0, math.tau),
                    "tws": random.uniform(0.7, 2.6),
                    "base": 0.28 + layer * 0.24 + random.random() * 0.22,
                })

        # slow-drifting nebula blobs, drawn as soft concentric ovals
        self.nebulae = [
            {"x": random.random(), "y": random.random(),
             "r": random.uniform(0.18, 0.42),
             "dx": random.uniform(-0.004, 0.004),
             "dy": random.uniform(-0.003, 0.003),
             "hue": random.choice([(120, 20, 25), (90, 15, 30), (140, 45, 15)]),
             "ph": random.uniform(0, math.tau)}
            for _ in range(4)
        ]

        self.meteors = []
        self.next_meteor = 2.0
        self.root.after(FRAME_MS, self.tick)

    def quit(self, _event=None):
        ui_state.stop()
        self.root.destroy()

    def ring(self, cx, cy, r, colour, width=2, start=0, extent=359):
        self.canvas.create_arc(cx - r, cy - r, cx + r, cy + r, outline=colour,
                               width=width, style="arc", start=start, extent=extent)

    def segmented_ring(self, cx, cy, r, colour, segments, gap, rot, width=2):
        span = 360.0 / segments
        for i in range(segments):
            self.canvas.create_arc(cx - r, cy - r, cx + r, cy + r, outline=colour,
                                   width=width, style="arc",
                                   start=rot + i * span, extent=span - gap)

    def tick(self):
        if not ui_state.running:
            return
        self.t += 1.0 / FPS
        mode = ui_state.mode
        target = PALETTE.get(mode, PALETTE[IDLE])
        self.colour = _lerp_rgb(self.colour, target["main"], 0.08)
        self.accent = _lerp_rgb(self.accent, target["accent"], 0.08)
        self.core_col = _lerp_rgb(self.core_col, target["core"], 0.08)

        raw = ui_state.level
        if mode == THINKING:
            raw = 0.35 + 0.25 * abs(math.sin(self.t * 3.1))
        elif mode == IDLE:
            raw = 0.10 + 0.05 * math.sin(self.t * 1.2)
        self.smooth_level = _lerp(self.smooth_level, raw, 0.18)

        w = self.canvas.winfo_width() or self.root.winfo_screenwidth()
        h = self.canvas.winfo_height() or self.root.winfo_screenheight()
        cx, cy = w / 2, h / 2
        base = min(w, h) * 0.20

        self.canvas.delete("all")
        self.draw_space(w, h)
        self.draw_orb(cx, cy, base, mode)
        self.draw_hud(w, h, cx, cy, base, mode)
        self.root.after(FRAME_MS, self.tick)

    def draw_space(self, w, h):
        t = self.t
        lvl = self.smooth_level

        # --- nebula clouds: layered ovals, very low alpha, slow drift ---
        for neb in self.nebulae:
            neb["x"] = (neb["x"] + neb["dx"] / FPS) % 1.0
            neb["y"] = (neb["y"] + neb["dy"] / FPS) % 1.0
            breathe = 1 + 0.10 * math.sin(t * 0.35 + neb["ph"])
            nx, ny = neb["x"] * w, neb["y"] * h
            rad = neb["r"] * min(w, h) * breathe
            for i in range(7, 0, -1):
                rr = rad * (i / 7)
                self.canvas.create_oval(nx - rr * 1.5, ny - rr, nx + rr * 1.5, ny + rr,
                                        fill=_hex(neb["hue"], 0.09 + (7 - i) * 0.012),
                                        outline="")

        # --- parallax starfield with twinkle; layers drift at different speeds ---
        for st in self.stars:
            drift = (0.004 + st["layer"] * 0.012) * t
            sx = ((st["x"] + drift) % 1.0) * w
            sy = ((st["y"] + drift * 0.35) % 1.0) * h
            tw = 0.55 + 0.45 * math.sin(t * st["tws"] + st["tw"])
            bright = st["base"] * tw * (1 + lvl * 0.5)
            sz = st["sz"] * (1 + lvl * 0.25)
            col = _hex((255, 140, 110), bright)
            self.canvas.create_oval(sx - sz, sy - sz, sx + sz, sy + sz,
                                    fill=col, outline="")
            # brightest foreground stars get a cross flare
            if st["layer"] == 2 and tw > 0.9:
                fl = sz * 3.6
                fc = _hex((255, 180, 150), bright * 0.6)
                self.canvas.create_line(sx - fl, sy, sx + fl, sy, fill=fc)
                self.canvas.create_line(sx, sy - fl, sx, sy + fl, fill=fc)

        # --- occasional meteor streaks ---
        if t > self.next_meteor:
            self.next_meteor = t + random.uniform(2.5, 7.0)
            self.meteors.append({
                "x": random.uniform(-0.1, 0.9), "y": random.uniform(-0.05, 0.55),
                "vx": random.uniform(0.35, 0.6), "vy": random.uniform(0.18, 0.34),
                "life": 1.0,
            })
        for m in self.meteors[:]:
            m["x"] += m["vx"] / FPS
            m["y"] += m["vy"] / FPS
            m["life"] -= 0.55 / FPS
            if m["life"] <= 0 or m["x"] > 1.3 or m["y"] > 1.3:
                self.meteors.remove(m)
                continue
            mx, my = m["x"] * w, m["y"] * h
            tail = 130
            for k in range(6):
                f = k / 6
                self.canvas.create_line(
                    mx - m["vx"] * tail * f, my - m["vy"] * tail * f,
                    mx - m["vx"] * tail * (f + 0.17), my - m["vy"] * tail * (f + 0.17),
                    fill=_hex((255, 130, 90), m["life"] * (1 - f) * 0.85),
                    width=max(1, int(3 * (1 - f))),
                )

        # --- horizon scanline sweep behind the orb ---
        sweep_y = (t * 0.11 % 1.0) * h
        self.canvas.create_line(0, sweep_y, w, sweep_y,
                                fill=_hex(self.colour, 0.14))

        # --- faint HUD grid on top of space, much subtler now ---
        col = _hex(self.accent, 0.13)
        for x in range(0, w, 120):
            self.canvas.create_line(x, 0, x, h, fill=col)
        for y in range(0, h, 120):
            self.canvas.create_line(0, y, w, y, fill=col)
        mark = _hex(self.colour, 0.55)
        pad, ln = 40, 46
        for (x, y, dx, dy) in ((pad, pad, 1, 1), (w - pad, pad, -1, 1),
                                (pad, h - pad, 1, -1), (w - pad, h - pad, -1, -1)):
            self.canvas.create_line(x, y, x + dx * ln, y, fill=mark, width=2)
            self.canvas.create_line(x, y, x, y + dy * ln, fill=mark, width=2)

    def draw_orb(self, cx, cy, base, mode):
        lvl, t = self.smooth_level, self.t
        for i in range(6):
            rr = base * (2.05 + i * 0.16) + lvl * base * 0.5
            self.ring(cx, cy, rr, _hex(self.colour, 0.34 - i * 0.045), width=2)

        speed = {IDLE: 12, LISTENING: 26, THINKING: 95, SPEAKING: 34}.get(mode, 12)
        self.segmented_ring(cx, cy, base * 1.95, _hex(self.colour, 0.75), 3, 26, t * speed, 3)
        self.segmented_ring(cx, cy, base * 1.72, _hex(self.accent, 0.9), 6, 14, -t * speed * 0.7, 2)
        self.segmented_ring(cx, cy, base * 1.45, _hex(self.colour, 0.6), 12, 8, t * speed * 0.45, 2)

        for i in range(72):
            a = math.radians(i * 5 + t * speed * 0.25)
            inner = base * 1.28
            outer = inner + (10 if i % 6 == 0 else 5) * (1 + lvl)
            self.canvas.create_line(cx + math.cos(a) * inner, cy + math.sin(a) * inner,
                                    cx + math.cos(a) * outer, cy + math.sin(a) * outer,
                                    fill=_hex(self.colour, 0.5 if i % 6 else 0.95),
                                    width=2 if i % 6 == 0 else 1)

        n = len(self.bins)
        for i in range(n):
            a = math.tau * i / n
            if mode in (LISTENING, SPEAKING, THINKING):
                wob = (math.sin(a * 5 + t * 7) + math.sin(a * 11 - t * 4)) * 0.5
                target_amp = lvl * (0.55 + 0.45 * wob) + random.uniform(0, 0.05)
            else:
                target_amp = 0.10 * (0.6 + 0.4 * math.sin(a * 3 + t * 1.6))
            self.bins[i] = _lerp(self.bins[i], max(0.0, target_amp), 0.25)
            r0 = base * 0.92
            r1 = r0 + self.bins[i] * base * 1.05
            self.canvas.create_line(cx + math.cos(a) * r0, cy + math.sin(a) * r0,
                                    cx + math.cos(a) * r1, cy + math.sin(a) * r1,
                                    fill=_hex(self.colour, 0.55 + self.bins[i]), width=2)

        for p in self.particles:
            p["a"] += p["s"] * (0.006 + lvl * 0.02)
            pr = base * (p["r"] + 0.9) + math.sin(t * 1.7 + p["a"] * 3) * base * 0.05
            px, py = cx + math.cos(p["a"]) * pr, cy + math.sin(p["a"]) * pr
            sz = 1.5 + p["z"] * (1.6 + lvl * 2.4)
            self.canvas.create_oval(px - sz, py - sz, px + sz, py + sz,
                                    fill=_hex(self.colour, 0.35 + p["z"] * 0.6), outline="")

        pulse = 1 + 0.14 * math.sin(t * (2.4 if mode == IDLE else 6.5)) + lvl * 0.42
        for i in range(9, 0, -1):
            rr = base * 0.62 * pulse * (i / 9)
            self.canvas.create_oval(cx - rr, cy - rr, cx + rr, cy + rr,
                                    fill=_hex(self.core_col, 0.16 + (1 - i / 9) * 0.9),
                                    outline="")
        self.ring(cx, cy, base * 0.64 * pulse, _hex(self.core_col, 1.0), width=2)
        self.ring(cx, cy, base * 1.12, _hex(self.core_col, 0.9), width=3,
                  start=(t * speed * 2.2) % 360, extent=48)

    def draw_hud(self, w, h, cx, cy, base, mode):
        col = _hex(self.colour, 1.0)
        dim = _hex(self.colour, 0.55)
        self.canvas.create_text(cx, cy - base * 2.62, text="R U D R A",
                                fill=col, font=("Helvetica Neue", 30, "bold"))
        self.canvas.create_text(cx, cy + base * 2.62, text=LABELS.get(mode, ""),
                                fill=col, font=("Helvetica Neue", 17, "bold"))
        caption = ui_state.caption
        if caption:
            self.canvas.create_text(cx, h - 118, text=caption, fill=dim, width=w * 0.72,
                                    justify="center", font=("Helvetica Neue", 15))
        self.canvas.create_text(w - 46, h - 40, text="ESC // BAND KARO", anchor="e",
                                fill=_hex(self.accent, 0.8), font=("Helvetica Neue", 12))
        if mode in (LISTENING, SPEAKING):
            glow = 0.30 + 0.30 * math.sin(self.t * 5)
            for edge_y in (3, h - 4):
                self.canvas.create_line(0, edge_y, w, edge_y,
                                        fill=_hex(self.colour, glow), width=5)

        bar_w, bar_h, bx, by = 190, 5, 46, h - 44
        self.canvas.create_rectangle(bx, by, bx + bar_w, by + bar_h,
                                     outline=_hex(self.accent, 0.55))
        self.canvas.create_rectangle(bx, by, bx + bar_w * self.smooth_level,
                                     by + bar_h, fill=col, outline="")


def run_ui():
    root = tk.Tk()
    root.title("RUDRA")
    JarvisUI(root)
    root.mainloop()
