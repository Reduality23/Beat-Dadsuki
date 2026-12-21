import random
import math
from config import WIDTH, HEIGHT, MAX_HP, TEXTS

class GameUI:
    def __init__(self, root, canvas, lang="EN"):
        self.root = root
        self.canvas = canvas
        self.lang = lang
        self.typing_job = None
        self.punches = []
        self._build_bg()
        self._build_hud()

    def _build_bg(self):
        c = self.canvas
        c.create_rectangle(0, 0, WIDTH, 430, fill="#F5DCE6", outline="")
        c.create_rectangle(0, 430, WIDTH, HEIGHT, fill="#C89B7B", outline="")
        c.create_line(0, 430, WIDTH, 430, fill="#8C6245", width=4)
        c.create_rectangle(70, 80, 230, 280, fill="#BFE6FF", outline="#FFFFFF", width=6)
        c.create_line(150, 80, 150, 280, fill="#FFFFFF", width=5)
        c.create_line(70, 180, 230, 180, fill="#FFFFFF", width=5)

    def _build_hud(self):
        c = self.canvas
        t = TEXTS[self.lang]
        self.rst_bg = c.create_rectangle(16, 14, 130, 50, fill="#FFF0F6", outline="#FF85B8", width=2, tags="btn_restart")
        self.rst_txt = c.create_text(73, 32, text=t["restart"], fill="#BB5588", font=("Arial", 11, "bold"), tags="btn_restart")

        self.bar_w, self.bar_h = 440, 28
        self.bar_x = WIDTH // 2 - self.bar_w // 2
        c.create_rectangle(self.bar_x - 3, 14, self.bar_x + self.bar_w + 3, 14 + self.bar_h + 6, fill="#FFF0F6", outline="#FF85B8", width=3)
        c.create_rectangle(self.bar_x, 17, self.bar_x + self.bar_w, 17 + self.bar_h, fill="#4A2538", outline="")
        self.hp_fill = c.create_rectangle(self.bar_x, 17, self.bar_x + self.bar_w, 17 + self.bar_h, fill="#FF4D88", outline="")
        self.hp_gloss = c.create_rectangle(self.bar_x, 17, self.bar_x + self.bar_w, 17 + self.bar_h // 2, fill="#FF7AA8", outline="")
        self.hp_text = c.create_text(WIDTH // 2, 17 + self.bar_h // 2, text=f"HP: {MAX_HP} / {MAX_HP}", fill="white", font=("Arial", 11, "bold"))

        self.lang_bg = c.create_rectangle(WIDTH - 95, 14, WIDTH - 16, 50, fill="#FFF0F6", outline="#FF85B8", width=2, tags="btn_lang")
        self.lang_txt = c.create_text(WIDTH - 55, 32, text=f"🌐 {self.lang}", fill="#BB5588", font=("Arial", 11, "bold"), tags="btn_lang")
        self.combo_text = c.create_text(WIDTH - 20, 68, anchor="e", text="", fill="#D90429", font=("Arial", 15, "bold"))

        self.dlg_y1 = 435
        x1, y1, x2, y2 = 65, self.dlg_y1, WIDTH - 65, 570
        c.create_rectangle(x1 + 4, y1 + 4, x2 + 4, y2 + 4, fill="#E0A8C0", outline="", tags="dialog_ui")
        c.create_rectangle(x1, y1, x2, y2, fill="#FFE6F2", outline="#FF85B8", width=4, tags="dialog_ui")
        c.create_rectangle(x1 + 4, y1 + 4, x2 - 4, y2 - 4, fill="", outline="#FFFFFF", width=2, tags="dialog_ui")

        for gx in range(x1 + 22, x2 - 18, 30):
            for gy in range(y1 + 20, y2 - 16, 26):
                c.create_oval(gx - 4, gy - 4, gx + 4, gy + 4, fill="#FFFFFF", outline="", tags="dialog_ui")

        c.create_rectangle(x1 + 22, y1 - 24, x1 + 195, y1 + 4, fill="#FFFFFF", outline="#FF85B8", width=3, tags="dialog_ui")
        self.name_label = c.create_text(x1 + 108, y1 - 10, text=t["name"], fill="#BB5588", font=("Arial", 12, "bold"), tags="dialog_ui")
        self.dialog_text = c.create_text(x1 + 26, y1 + 18, anchor="nw", width=x2 - x1 - 55, text=t["start_msg"], fill="#3D2632", font=("Arial", 13, "bold"), tags="dialog_ui")
        c.create_text(x2 - 22, y2 - 18, text="▼", fill="#FF85B8", font=("Arial", 12, "bold"), tags="dialog_ui")

        self.flash_rect = c.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#FF0000", state="hidden", outline="")

    def spawn_punch(self, x, y):
        c = self.canvas
        if len(self.punches) > 6:
            for item_id in self.punches.pop(0)["ids"]:
                c.delete(item_id)

        side = -1 if x < WIDTH // 2 else 1
        ids = []

        # Случайный угол поворота вспышки, чтобы каждый удар выглядел уникально
        base_angle = random.uniform(0, math.pi)
        outer_pts = []
        inner_pts = []

        for i in range(8):
            ang = base_angle + i * (math.pi / 4)
            # Чередуем длинные острые лучи и глубокие впадины
            if i % 2 == 0:
                r_out = random.uniform(48, 68)
                r_in = r_out * 0.55
            else:
                r_out = random.uniform(10, 15)
                r_in = r_out * 0.5

            outer_pts.extend([x + math.cos(ang) * r_out, y + math.sin(ang) * r_out])
            inner_pts.extend([x + math.cos(ang) * r_in, y + math.sin(ang) * r_in])

        # 1. Вспышка начинается ослепительно-белой (импакт-фрейм)
        star_out = c.create_polygon(outer_pts, fill="#FFFFFF", outline="#800F2F", width=3, tags="top_ui")
        star_in = c.create_polygon(inner_pts, fill="#FF4D88", outline="", tags="top_ui")
        ids.extend([star_out, star_in])

        # 2. Резкие скоростные линии удара (слэш)
        for offset in (-20, 0, 20):
            l_id = c.create_line(
                x + side * 150, y + 85 + offset,
                x + side * 15, y + 8 + offset,
                fill="#FFFFFF", width=5 if offset == 0 else 2, capstyle="round", tags="top_ui"
            )
            ids.append(l_id)

        # 3. Вылетающие острые искры импакта
        sparks = []
        for _ in range(5):
            s_ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(14, 24)
            sx, sy = x + math.cos(s_ang) * 15, y + math.sin(s_ang) * 15
            sp_id = c.create_line(
                sx, sy, sx + math.cos(s_ang) * 18, sy + math.sin(s_ang) * 18,
                fill=random.choice(["#FFFFFF", "#FF85B8"]), width=3, capstyle="round", tags="top_ui"
            )
            ids.append(sp_id)
            sparks.append((sp_id, math.cos(s_ang) * spd, math.sin(s_ang) * spd))

        self.punches.append({
            "ids": ids,
            "star_out": star_out,
            "star_in": star_in,
            "sparks": sparks,
            "cx": x,
            "cy": y,
            "dx": -side * 8,
            "dy": -5,
            "life": 6
        })

    def step_punches(self):
        c = self.canvas
        c.tag_raise("dialog_ui")
        for pn in self.punches[:]:
            pn["life"] -= 1
            if pn["life"] <= 0:
                for item_id in pn["ids"]:
                    c.delete(item_id)
                self.punches.remove(pn)
            else:
                # На 2-м кадре меняем цвета вспышки (эффект ударной волны) и резко расширяем её
                if pn["life"] == 4:
                    c.itemconfig(pn["star_out"], fill="#FF4D88", outline="#FFFFFF")
                    c.itemconfig(pn["star_in"], fill="#FFFFFF")
                    c.scale(pn["star_out"], pn["cx"], pn["cy"], 1.25, 1.25)
                    c.scale(pn["star_in"], pn["cx"], pn["cy"], 1.15, 1.15)
                elif pn["life"] <= 2:
                    # В конце быстро схлопываем звезду
                    c.scale(pn["star_out"], pn["cx"], pn["cy"], 0.7, 0.7)
                    c.scale(pn["star_in"], pn["cx"], pn["cy"], 0.7, 0.7)

                # Двигаем искры в разные стороны
                for sp_id, vx, vy in pn["sparks"]:
                    c.move(sp_id, vx, vy)
                    c.tag_raise(sp_id)

                c.tag_raise(pn["star_out"])
                c.tag_raise(pn["star_in"])





    def say(self, phrase):
        if self.typing_job is not None:
            self.root.after_cancel(self.typing_job)

        def step(idx=1):
            if idx <= len(phrase):
                self.canvas.itemconfig(self.dialog_text, text=phrase[:idx])
                self.typing_job = self.root.after(18, step, idx + 1)
            else:
                self.typing_job = None
        step()

    def flash(self):
        self.canvas.tag_raise(self.flash_rect)
        self.canvas.itemconfig(self.flash_rect, state="normal")
        self.root.after(40, lambda: self.canvas.itemconfig(self.flash_rect, state="hidden"))

    def update_hud(self, hp, combo):
        t = TEXTS[self.lang]
        fill_w = int(self.bar_w * max(0.0, hp / MAX_HP))
        self.canvas.coords(self.hp_fill, self.bar_x, 17, self.bar_x + fill_w, 17 + self.bar_h)
        self.canvas.coords(self.hp_gloss, self.bar_x, 17, self.bar_x + fill_w, 17 + self.bar_h // 2)
        self.canvas.itemconfig(self.hp_text, text=f"HP: {hp} / {MAX_HP}")
        self.canvas.itemconfig(self.combo_text, text=f"{t['rage']} x{combo}!" if combo > 1 else "")
        self.canvas.itemconfig(self.rst_txt, text=t["restart"])
        self.canvas.itemconfig(self.lang_txt, text=f"🌐 {self.lang}")
