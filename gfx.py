import os
import random
import math
import tkinter as tk
from audio import BASE_DIR

def load_part(name):
    path = os.path.join(BASE_DIR, "sprites", name)
    if os.path.exists(path):
        return tk.PhotoImage(file=path).subsample(2, 2)
    return None

class GameGFX:
    def __init__(self, canvas):
        self.canvas = canvas
        self.particles = []
        self.decals = []
        self.rings = []
        self.floating_texts = []

        self.parts = {
            "head_normal": load_part("head.png"),
            "head_angry": load_part("head_angry.png"),
            "head_shout": load_part("head_shout.png"),
            "head_broken": load_part("head_broken.png"),
            "head_hit": load_part("head_hit.png"),
            "head_pain": load_part("head_pain.png"),
            "head_ko": load_part("head_ko.png"),
            "crossed": load_part("body_crossed.png"),
            "l_bottle": load_part("left_bottle.png"),
            "l_guard": load_part("left_guard.png"),
            "r_guard": load_part("right_guard.png"),
            "l_down": load_part("left_down.png"),
            "r_down": load_part("right_down.png"),
        }

    def draw_dadsuki(self, cx, cy, hp_ratio, sq):
        c = self.canvas
        c.delete("dadsuki")
        cy = cy + (1.0 - hp_ratio) * 28 + 35

        if self.parts["head_normal"] is None:
            c.create_text(cx, cy, text="Положи PNG-части в папку sprites/", fill="#3D2632", font=("Arial", 12, "bold"), tags="dadsuki")
            return

        if hp_ratio > 0.75 and self.parts["crossed"]:
            c.create_image(cx, cy, image=self.parts["crossed"], tags="dadsuki")
        elif hp_ratio > 0.45:
            if self.parts["l_bottle"]: c.create_image(cx, cy, image=self.parts["l_bottle"], tags="dadsuki")
            if self.parts["r_guard"]:  c.create_image(cx, cy, image=self.parts["r_guard"], tags="dadsuki")
        elif hp_ratio > 0.15:
            if self.parts["l_guard"]: c.create_image(cx, cy, image=self.parts["l_guard"], tags="dadsuki")
            if self.parts["r_guard"]: c.create_image(cx, cy, image=self.parts["r_guard"], tags="dadsuki")
        else:
            if self.parts["l_down"]: c.create_image(cx, cy, image=self.parts["l_down"], tags="dadsuki")
            if self.parts["r_down"]: c.create_image(cx, cy, image=self.parts["r_down"], tags="dadsuki")

        if hp_ratio == 0 and self.parts["head_ko"]:
            head_img = self.parts["head_ko"]
        elif sq > 0.18:
            if hp_ratio <= 0.35 and self.parts["head_pain"]:
                head_img = self.parts["head_pain"]
            elif self.parts["head_hit"]:
                head_img = self.parts["head_hit"]
            else:
                head_img = self.parts["head_normal"]
        elif hp_ratio <= 0.25 and self.parts["head_broken"]:
            head_img = self.parts["head_broken"]
        elif hp_ratio <= 0.45 and self.parts["head_shout"]:
            head_img = self.parts["head_shout"]
        elif hp_ratio <= 0.75 and self.parts["head_angry"]:
            head_img = self.parts["head_angry"]
        else:
            head_img = self.parts["head_normal"]

        ox = sq * random.choice([-10, 10]) if sq > 0.15 else 0
        oy = sq * 7 if sq > 0.15 else 0
        c.create_image(cx + ox, cy + oy, image=head_img, tags="dadsuki")

    def spawn_hit(self, x, y, cur_cx, cur_cy, count):
        c = self.canvas
        if len(self.rings) > 8:
            c.delete(self.rings.pop(0)["id"])
        r_id = c.create_oval(x - 10, y - 10, x + 10, y + 10, outline="#FFFFFF", width=4, tags="top_ui")
        self.rings.append({"id": r_id, "x": x, "y": y, "r": 10.0, "life": 8})

        if len(self.decals) >= 22:
            c.delete(self.decals.pop(0)["id"])
        colors = ["#9E0B0B", "#B80D2B", "#7A0618", "#D90429"]
        pts = []
        base_r = random.uniform(5.0, 9.5)
        for i in range(7):
            ang = (2 * math.pi / 7) * i
            rad = base_r * random.uniform(0.45, 1.55)
            pts.extend([x + math.cos(ang) * rad, y + math.sin(ang) * rad])

        d_id = c.create_polygon(pts, fill=random.choice(colors), outline="")
        self.decals.append({"id": d_id, "dx": x - cur_cx, "dy": y - cur_cy, "last_x": x, "last_y": y, "life": 80})

        if len(self.particles) > 80:
            for _ in range(len(self.particles) - 70):
                c.delete(self.particles.pop(0)["id"])

        for _ in range(count):
            pr = random.uniform(3.0, 5.5)
            p_id = c.create_oval(x - pr, y - pr, x + pr, y + pr, fill=random.choice(colors), outline="", tags="top_ui")
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(5.0, 16.0)
            self.particles.append({"id": p_id, "x": float(x), "y": float(y), "r": pr, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd - 4.0, "life": random.randint(15, 25)})

    def spawn_text(self, text, x, y, color="#D90429", size=18):
        if len(self.floating_texts) > 15:
            self.canvas.delete(self.floating_texts.pop(0)["id"])
        t_id = self.canvas.create_text(x, y, text=text, fill=color, font=("Arial", size, "bold"), tags="top_ui")
        self.floating_texts.append({"id": t_id, "vx": random.uniform(-1.2, 1.2), "vy": -3.2, "life": 24})

    def clear_decals(self):
        for d in self.decals:
            self.canvas.delete(d["id"])
        self.decals.clear()

    def step_decals(self, cur_cx, cur_cy):
        c = self.canvas
        for d in self.decals[:]:
            d["life"] -= 1
            if d["life"] <= 0:
                c.delete(d["id"])
                self.decals.remove(d)
            else:
                px, py = cur_cx + d["dx"], cur_cy + d["dy"]
                c.move(d["id"], px - d["last_x"], py - d["last_y"])
                d["last_x"], d["last_y"] = px, py
                if d["life"] < 20:
                    c.scale(d["id"], px, py, 0.85, 0.85)
                c.tag_raise(d["id"])

    def step_particles(self):
        c = self.canvas
        for r in self.rings[:]:
            r["life"] -= 1
            if r["life"] <= 0:
                c.delete(r["id"])
                self.rings.remove(r)
            else:
                r["r"] += 8.0
                c.coords(r["id"], r["x"] - r["r"], r["y"] - r["r"], r["x"] + r["r"], r["y"] + r["r"])
                c.tag_raise(r["id"])

        for p in self.particles[:]:
            p["vy"] += 1.1
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 1
            if p["life"] <= 0:
                c.delete(p["id"])
                self.particles.remove(p)
            else:
                c.coords(p["id"], p["x"] - p["r"], p["y"] - p["r"], p["x"] + p["r"], p["y"] + p["r"])
                c.tag_raise(p["id"])

        for ft in self.floating_texts[:]:
            ft["life"] -= 1
            if ft["life"] <= 0:
                c.delete(ft["id"])
                self.floating_texts.remove(ft)
            else:
                c.move(ft["id"], ft["vx"], ft["vy"])
                c.tag_raise(ft["id"])
