"""
Masaustu orumcek evcil hayvani (desktop pet) - videodaki davranisin klonu.

Nasıl çalışır (analiz):
- Ekranın tamamını kaplayan, CERÇEVESİZ, ŞEFFAF ve TIKLAMA-GEÇİREN bir pencere
  masaüstünün ve görev çubuğunun EN ÜSTÜNDE durur (topmost + click-through).
  Altındaki masaüstü ikonlarına/görev çubuğuna tıklamayı engellemez.
- Örümcek sol-alttaki ağında bekler. Sol tık = fare konumunda yem (solucan) bırak.
  Solucan kendi başına gezinir; örümcek ona yönelip (sınırlı dönüş hızıyla)
  kovalar, yakalayınca önüne alıp ağına taşır, XP kazanır, "Lv X" rozeti çıkar.
- Yem yoksa örümcek ağına döner ve bekler. ESC = çıkış.

Bağımlılık: sadece Python standart kütüphanesi (tkinter + ctypes/win32).
Çalıştır:  python spider_pet.py
"""
import ctypes
import math
import random
import time
import tkinter as tk

# ---------- Win32: fare konumu / tıklama / ESC (global, pencere odaklı değil) ----------
user32 = ctypes.windll.user32

class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

def mouse_pos():
    p = POINT()
    user32.GetCursorPos(ctypes.byref(p))
    return p.x, p.y

def key_down(vk):  # 0x01 sol tık, 0x1B ESC
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)

# ---------- Pencere: tam ekran, şeffaf, tıklama-geçiren, her zaman üstte ----------
root = tk.Tk()
root.title("Desktop Spider Pet")
W, H = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{W}x{H}+0+0")
root.overrideredirect(True)                       # çerçeve yok
root.wm_attributes("-topmost", True)              # görev çubuğunun bile üstünde
root.wm_attributes("-transparentcolor", "#ff00ff")  # macenta = tamamen şeffaf
root.configure(bg="#ff00ff")

canvas = tk.Canvas(root, width=W, height=H, bg="#ff00ff", highlightthickness=0)
canvas.pack()

# Tıklama-geçiren yap: WS_EX_TRANSPARENT | WS_EX_LAYERED
hwnd = user32.GetParent(root.winfo_id())
GWL_EXSTYLE, WS_EX_LAYERED, WS_EX_TRANSPARENT = -20, 0x00080000, 0x00000020
style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED | WS_EX_TRANSPARENT)

# ---------- Durum ----------
HOME = (110, H - 110)              # sol-alt köşedeki ağ
spider = {"x": HOME[0], "y": HOME[1], "a": -0.6, "speed": 0.0}  # a = yön (radyan)
worm = None        # {"x","y","a", "ph"} ; yakalanınca örümceğin önüne takılır
carrying = False
xp, level = 0, 1
badge_until = 0.0
prev_click = False
next_worm_at = time.time() + 1.0   # ilk yem 1 sn sonra gelsin (demo kolaylığı)
t0 = time.time()

def steer(cur_a, target_a, max_turn):
    d = (target_a - cur_a + math.pi) % (2 * math.pi) - math.pi
    return cur_a + max(-max_turn, min(max_turn, d))

def rot(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c

def draw_web(cx, cy):
    # köşedeki ağ (videonun sol altındaki gibi yarı saydam çizgiler)
    col = "#9a9a9a"
    for k in range(7):
        ang = -math.pi / 2 + (k - 3) * 0.32
        x2, y2 = cx + 260 * math.cos(ang), cy + 260 * math.sin(ang)
        canvas.create_line(cx, cy, x2, y2, fill=col, width=1)
    for r in (50, 90, 135, 185, 240):
        pts = []
        for k in range(7):
            ang = -math.pi / 2 + (k - 3) * 0.32
            sag = 6 * math.sin(k * 2.1)
            pts += [cx + (r + sag) * math.cos(ang), cy + (r + sag) * math.sin(ang)]
        canvas.create_line(pts, fill=col, width=1)

def draw_worm(w, t):
    # sinüs dalgası gibi kıvrılan turuncu solucan (segment segment)
    a = w["a"]
    for i in range(9):
        local_x = -34 + i * 8.5
        local_y = 7 * math.sin(t * 9 - i * 0.9 + w["ph"])
        dx, dy = rot(local_x, local_y, a)
        x, y = w["x"] + dx, w["y"] + dy
        r = 7.5 - abs(i - 4) * 0.55
        canvas.create_oval(x - r, y - r * 0.8, x + r, y + r * 0.8,
                           fill="#e0952a" if i % 2 else "#c97a1e", outline="#8a5510")

def draw_spider(s, t, moving):
    a = s["a"]; x, y = s["x"], s["y"]
    # bacaklar: 8 adet, yürürken faz kaymasıyla hareket eder
    for side in (-1, 1):
        for i in range(4):
            hip_x, hip_y = rot(6 - i * 5, side * 8, a)
            sway = math.sin(t * 14 + i * 1.7 + (0 if side < 0 else math.pi)) * (9 if moving else 1.5)
            knee_x, knee_y = rot(-6 - i * 4, side * 30, a)
            foot_x, foot_y = rot(2 - i * 9 + sway, side * 44, a)
            canvas.create_line(x + hip_x, y + hip_y, x + hip_x + knee_x * 0.6, y + hip_y + knee_y * 0.6,
                               x + hip_x + foot_x, y + hip_y + foot_y, fill="#2b1a12", width=3)
    # gövde: karın (büyük, kırmızımsı) + sefalotoraks (küçük) + gözler
    bx, by = rot(-12, 0, a)
    canvas.create_oval(x + bx - 17, y + by - 13, x + bx + 17, y + by + 13, fill="#7a2d16", outline="#3a1408", width=2)
    hx, hy = rot(11, 0, a)
    canvas.create_oval(x + hx - 11, y + hy - 10, x + hx + 11, y + hy + 10, fill="#4a2313", outline="#2b1a12", width=2)
    for side in (-1, 1):
        ex, ey = rot(19, side * 4, a)
        canvas.create_oval(x + ex - 2.5, y + ey - 2.5, x + ex + 2.5, y + ey + 2.5, fill="#0d0d0d", outline="")

def draw_badge(x, y):
    canvas.create_rectangle(x - 34, y - 58, x + 34, y - 32, fill="#161616", outline="")
    canvas.create_text(x - 30, y - 45, text=f"Lv {level}", fill="white",
                       font=("Segoe UI", 11, "bold"), anchor="w")
    canvas.create_rectangle(x - 30, y - 38, x + 30, y - 34, fill="#333333", outline="")
    canvas.create_rectangle(x - 30, y - 38, x - 30 + 60 * ((xp % 3) / 3), y - 34, fill="#57c84b", outline="")

def step():
    global worm, carrying, xp, level, badge_until, prev_click, next_worm_at
    if key_down(0x1B):  # ESC
        root.destroy(); return
    t = time.time() - t0

    # sol tık = yem bırak (videodaki ilk karelerde imlecin altında beliren solucan)
    click = key_down(0x01)
    if click and not prev_click and not carrying:
        mx, my = mouse_pos()
        worm = {"x": mx, "y": my, "a": random.uniform(0, 6.28), "ph": random.uniform(0, 6)}
    prev_click = click

    # yem yoksa bir süre sonra kendiliğinden belirsin
    if worm is None and not carrying and time.time() >= next_worm_at:
        worm = {"x": random.uniform(200, W - 200), "y": random.uniform(120, H - 200),
                "a": random.uniform(0, 6.28), "ph": random.uniform(0, 6)}

    canvas.delete("all")
    draw_web(W - 10, 10)   # sağ-üstte de soluk ağ (görsel denge) - hafif
    draw_web(6, H - 6)     # sol-alt: örümceğin evi

    # --- solucan davranışı: rastgele gezin, kenarlardan sek ---
    if worm is not None and not carrying:
        worm["a"] += random.uniform(-0.06, 0.06)
        worm["x"] += 1.6 * math.cos(worm["a"]); worm["y"] += 1.6 * math.sin(worm["a"])
        if not (30 < worm["x"] < W - 30): worm["a"] = math.pi - worm["a"]; worm["x"] = max(30, min(W - 30, worm["x"]))
        if not (30 < worm["y"] < H - 60): worm["a"] = -worm["a"]; worm["y"] = max(30, min(H - 60, worm["y"]))
        draw_worm(worm, t)

    # --- örümcek davranışı: hedefe yönel (sınırlı dönüş), yakala, eve taşı ---
    if carrying:
        target = HOME
        sp = spider
        sp["a"] = steer(sp["a"], math.atan2(target[1] - sp["y"], target[0] - sp["x"]), 0.07)
        sp["x"] += 2.6 * math.cos(sp["a"]); sp["y"] += 2.6 * math.sin(sp["a"])
        fx, fy = rot(30, 0, sp["a"])
        worm["x"], worm["y"], worm["a"] = sp["x"] + fx, sp["y"] + fy, sp["a"] + 1.2
        draw_worm(worm, t)
        if math.hypot(sp["x"] - HOME[0], sp["y"] - HOME[1]) < 45:  # eve var = ye, XP kazan
            carrying = False; worm = None
            xp += 1; level = 1 + xp // 3; badge_until = time.time() + 2.2
            next_worm_at = time.time() + random.uniform(4, 8)
    elif worm is not None:
        sp = spider
        sp["a"] = steer(sp["a"], math.atan2(worm["y"] - sp["y"], worm["x"] - sp["x"]), 0.06)
        sp["speed"] = min(sp["speed"] + 0.08, 3.4)
        sp["x"] += sp["speed"] * math.cos(sp["a"]); sp["y"] += sp["speed"] * math.sin(sp["a"])
        if math.hypot(sp["x"] - worm["x"], sp["y"] - worm["y"]) < 38:
            carrying = True
    else:
        sp = spider
        sp["speed"] = max(sp["speed"] - 0.08, 0.0)
        sp["a"] = steer(sp["a"], math.atan2(HOME[1] - sp["y"], HOME[0] - sp["x"]) if math.hypot(sp["x"]-HOME[0], sp["y"]-HOME[1]) > 50 else sp["a"] + 0.004 * math.sin(t), 0.05)
        if math.hypot(sp["x"] - HOME[0], sp["y"] - HOME[1]) > 24:
            sp["x"] += 1.8 * math.cos(sp["a"]); sp["y"] += 1.8 * math.sin(sp["a"])

    draw_spider(spider, t, moving=spider["speed"] > 0.2 or carrying)
    if time.time() < badge_until:
        draw_badge(spider["x"], spider["y"])

    root.after(16, step)

root.after(16, step)
root.mainloop()
