import tkinter as tk
import random
from config import WIDTH, HEIGHT, MAX_HP, BASE_DMG, TEXTS
from audio import play_sfx
from ui import GameUI
from gfx import GameGFX

root = tk.Tk()
root.title("Beat Dadsuki - DDLC Mod Edition")
root.geometry(f"{WIDTH}x{HEIGHT}")
root.resizable(False, False)

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#FFE6F0", highlightthickness=0)
canvas.pack(fill="both", expand=True)

ui = GameUI(root, canvas, lang="EN")
gfx = GameGFX(canvas)

current_hp = MAX_HP
base_x, base_y = WIDTH // 2, 260
shake_x, shake_y = 0.0, 0.0
squash = 0.0
combo = 0
combo_timer = 0

def get_char_y():
    return base_y + (1.0 - max(0.0, current_hp / MAX_HP)) * 28 + 35

def is_inside(x, y):
    cy = get_char_y()
    if (x - base_x) ** 2 + (y - (cy - 115)) ** 2 <= 62 ** 2:
        return True
    if (base_x - 82 <= x <= base_x + 82) and (cy - 55 <= y <= cy + 160):
        return True
    return False

def toggle_language():
    ui.lang = "RU" if ui.lang == "EN" else "EN"
    t = TEXTS[ui.lang]
    canvas.itemconfig(ui.name_label, text=t["name"] if current_hp > 0 else t["result"])
    ui.say(t["start_msg"] if current_hp == MAX_HP else (t["ko_msg"] if current_hp == 0 else random.choice(t["mid"])))
    ui.update_hud(current_hp, combo)

def restart_game():
    global current_hp, combo
    t = TEXTS[ui.lang]
    current_hp = MAX_HP
    combo = 0
    canvas.itemconfig(ui.name_label, text=t["name"])
    ui.say(t["restart_msg"])
    gfx.clear_decals()
    ui.update_hud(current_hp, combo)

def on_hit(event):
    global current_hp, shake_x, shake_y, squash, combo, combo_timer
    t = TEXTS[ui.lang]

    if event.y >= ui.dlg_y1 or not is_inside(event.x, event.y):
        return

    squash = 1.0
    shake_x = random.randint(-16, 16)
    shake_y = random.randint(-12, 12)
    cur_cx, cur_cy = base_x + shake_x, get_char_y() + shake_y

    ui.spawn_punch(event.x, event.y)

    if current_hp <= 0:
        play_sfx("hit")
        gfx.spawn_hit(event.x, event.y, cur_cx, cur_cy, 12)
        gfx.spawn_text(t["finish"], event.x, event.y - 18, "#8B0000", 16)
        if random.random() < 0.25:
            ui.say(random.choice(t["ko_quotes"]))
        return

    combo += 1
    combo_timer = 50
    dmg = int(BASE_DMG * (1.0 + min(combo * 0.05, 1.5)))
    current_hp = max(0, current_hp - dmg)

    gfx.spawn_hit(event.x, event.y, cur_cx, cur_cy, 10 + min(combo, 12))
    if combo % 12 == 0:
        ui.flash()

    gfx.spawn_text(f"-{dmg}!", event.x + random.randint(-15, 15), event.y - 18, "#D90429", 18)
    ui.update_hud(current_hp, combo)

    ratio = current_hp / MAX_HP
    if current_hp == 0:
        play_sfx("ko")
        canvas.itemconfig(ui.name_label, text=t["result"])
        ui.say(t["ko_msg"])
        ui.flash()
    else:
        play_sfx("hit")
        if combo == 1 or random.random() < 0.28:
            if ratio > 0.7:
                ui.say(random.choice(t["high"]))
            elif ratio > 0.35:
                ui.say(random.choice(t["mid"]))
            else:
                ui.say(random.choice(t["low"]))

canvas.tag_bind("btn_restart", "<Button-1>", lambda e: restart_game())
canvas.tag_bind("btn_restart", "<Enter>", lambda e: canvas.itemconfig(ui.rst_bg, fill="#FFE6F2"))
canvas.tag_bind("btn_restart", "<Leave>", lambda e: canvas.itemconfig(ui.rst_bg, fill="#FFF0F6"))

canvas.tag_bind("btn_lang", "<Button-1>", lambda e: toggle_language())
canvas.tag_bind("btn_lang", "<Enter>", lambda e: canvas.itemconfig(ui.lang_bg, fill="#FFE6F2"))
canvas.tag_bind("btn_lang", "<Leave>", lambda e: canvas.itemconfig(ui.lang_bg, fill="#FFF0F6"))

canvas.bind("<Button-1>", on_hit)

def game_loop():
    global shake_x, shake_y, squash, combo, combo_timer

    if combo > 0:
        combo_timer -= 1
        if combo_timer <= 0:
            combo = 0
            ui.update_hud(current_hp, combo)

    shake_x *= 0.65
    shake_y *= 0.65
    squash *= 0.72

    cur_cx = base_x + shake_x
    cur_cy = get_char_y() + shake_y

    gfx.draw_dadsuki(cur_cx, base_y + shake_y, max(0.0, current_hp / MAX_HP), squash)
    gfx.step_decals(cur_cx, cur_cy)
    ui.step_punches()
    gfx.step_particles()

    root.after(16, game_loop)

ui.update_hud(current_hp, combo)
game_loop()
root.mainloop()
