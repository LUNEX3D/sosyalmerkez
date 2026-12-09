"""Dashtock "Yılbaşına 23 gün. Müşterin hediye arıyor, ne alacağını bilmiyor. Ne yapar?" ~30 sn dikey kısa (1080x1920).
Konu: kendi web sitesi (Web + Mağaza) + hediye kartı; yılbaşı kancası.
Akış: YILBAŞINA 23 GÜN -> ürün kartları "?" -> quiz A/B + 3-2-1 -> "Kapatır." sekme kapanır, sepet 0
-> siten + Hediye Kartı sayfası, Satın al tıkı -> sipariş + "harcamak için sitene gelir" -> slogan -> logo.
Arayüz çizim, veriler ÖRNEK. Anlatım Sosyal Merkez'de eklenir.
Kullanım: python3 render_hediye.py <çıktı.mp4> | kare <sn> <png> | meta
"""
import sys, math, json, subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yardimci import *
from PIL import Image, ImageDraw

DUR = 29.8
T_K = 1.9      # "Müşterin hediye arıyor"
T_Q = 6.2      # quiz
T_CD = 8.8     # geri sayım
T_REV = 12.0   # Kapatır
T_FIX = 15.6   # hediye kartı
T_OK = 18.0    # Satın al tıkı
T_S = 22.4     # slogan
T_END = 25.4
T_LOOP = DUR - 0.3

PRODS = [("Kupa", CORAL), ("Atkı", PURPLE), ("Mum", AMBER), ("Kulaklık", BLUE), ("Saat", TEAL), ("Kitap", PINK)]

def prod_card(nm, col, w=280, h=300, q=False):
    def mk():
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=CARD2 + (250,), outline=DIM + (255,), width=3)
        d.rounded_rectangle((20, 20, w - 20, h - 90), 20, fill=col + (255,))
        if q:
            qi = native_text("?", 130, WHITE); im.alpha_composite(qi, ((w - qi.size[0]) // 2, (h - 70 - qi.size[1]) // 2))
        ti = text_img(nm, font(DB, 40)); im.alpha_composite(ti, ((w - ti.size[0]) // 2, h - 70))
        return im
    return tc(("pc", nm, col, q), mk)

def s_hook(c, t):
    a = 1 - clamp((t - T_Q + 0.1) / 0.12)
    if a <= 0.01: return
    up = ease_io(clamp((t - T_K) / 0.35))
    y1 = lerp(560, 230, up); y2 = lerp(860, 420, up)
    place(c, native_text("YILBAŞINA", 130, WHITE), W / 2, y1, a, "c", lerp(1.6, 1, ease_out(t / 0.2)) * lerp(1, 0.75, up))
    place(c, native_text("23 GÜN", 250, GOLD), W / 2, y2, clamp((t - 0.25) / 0.08) * a, "c",
          lerp(1.8, 1, ease_out((t - 0.25) / 0.25)) * lerp(1, 0.66, up))
    if t < T_K:
        place(c, text_img("1 Ocak 2027", font(DB, 56), (205, 210, 232)), W / 2, 1100, clamp((t - 0.7) / 0.2) * a, "c")
    u = t - T_K
    if u >= 0:
        place(c, native_text("Müşterin hediye arıyor.", 84, WHITE), W / 2, 610, clamp(u / 0.1) * a, "c", lerp(1.4, 1, ease_out(u / 0.2)))
        for i, (nm, col) in enumerate(PRODS):
            v = u - 0.35 - i * 0.12
            if v < 0: continue
            x = 220 + (i % 3) * 320; y = 930 + (i // 3) * 340
            wob = 6 * math.sin(t * 5 + i) if u > 1.6 else 0
            place(c, prod_card(nm, col, q=u > 1.6 + i * 0.1), x + wob, y, clamp(v / 0.1) * a, "c", back_out(v / 0.3))
        w2 = u - 2.0
        if w2 >= 0:
            place(c, native_text("Ne alacağını bilmiyor.", 92, GOLD), W / 2, 1640, clamp(w2 / 0.1) * a, "c", lerp(1.5, 1, ease_out(w2 / 0.2)))

OPTS = [("A", "Rastgele bir şey alır"), ("B", "Sekmeyi kapatır")]
def opt_card(L, s, st, w=960, h=200):
    def mk():
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        oc = RED if st == "win" else DIM
        d.rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=CARD2 + (250,), outline=oc + (255,), width=10 if st == "win" else 3)
        d.rounded_rectangle((26, 35, 156, 165), 30, fill=(RED + (255,)) if st == "win" else (255, 255, 255, 30))
        f = font(DX, 80); b = d.textbbox((0, 0), L, font=f)
        d.text((91 - (b[2] - b[0]) / 2 - b[0], 100 - (b[3] - b[1]) / 2 - b[1]), L, font=f, fill=WHITE if st == "win" else GOLD)
        ti = text_img(s, font(DB, 60))
        im.alpha_composite(ti, (190, (h - ti.size[1]) // 2))
        return im
    return tc(("opt", L, st), mk)

def browser(w=900, h=560, k=0.0):
    """Sekme kapanma animasyonu için küçük tarayıcı. k: 0 açık -> 1 kapandı."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(236, 238, 246, 255))
    d.rounded_rectangle((0, 0, w - 1, 80), 26, fill=(205, 210, 226, 255)); d.rectangle((0, 50, w - 1, 80), fill=(205, 210, 226, 255))
    d.rounded_rectangle((30, 18, 420, 80), 16, fill=(236, 238, 246, 255))
    im.alpha_composite(text_img("Hediye fikirleri", font(DB, 30), (40, 44, 64)), (56, 32))
    xc = 380; d.line((xc - 12, 37, xc + 12, 61), fill=(60, 64, 90), width=5); d.line((xc - 12, 61, xc + 12, 37), fill=(60, 64, 90), width=5)
    for i in range(3):
        d.rounded_rectangle((40 + i * 280, 120, 290 + i * 280, 370), 20, fill=PRODS[i][1] + (255,))
    im.alpha_composite(text_img("Sepetim: 0 ürün", font(DB, 40), (40, 44, 64)), (40, 420))
    return im

def s_quiz(c, t):
    a = clamp((t - T_Q) / 0.12) * (1 - clamp((t - T_FIX + 0.1) / 0.12))
    if a <= 0.01: return
    u = t - T_Q
    if t < T_REV:
        place(c, native_text("Sonra", 110, WHITE), W / 2, 260, a, "c", lerp(1.5, 1, ease_out(u / 0.2)))
        place(c, native_text("ne yapar?", 140, GOLD), W / 2, 410, clamp((u - 0.35) / 0.1) * a, "c", lerp(1.5, 1, ease_out((u - 0.35) / 0.2)))
        for i, (L, s) in enumerate(OPTS):
            v = u - 0.9 - i * 0.25
            place(c, opt_card(L, s, "n"), W / 2 - 700 * (1 - ease_out(v / 0.35)), 760 + i * 260, clamp(v / 0.1) * a, "c")
        if t >= T_CD:
            seg = (T_REV - T_CD) / 3
            n = 3 - int((t - T_CD) / seg)
            place(c, native_text(str(max(1, n)), 200, GOLD), W / 2, 1450, a, "c", 1 + 0.2 * math.exp(-((t - T_CD) % seg) * 8))
            place(c, text_img("Yoruma yaz: A mı, B mi?", font(DB, 46), (205, 210, 232)), W / 2, 1650, a, "c")
    else:
        v = t - T_REV
        place(c, native_text("B. Kapatır.", 150, RED), W / 2, 250, a, "c", lerp(1.7, 1, ease_out(v / 0.22)))
        place(c, opt_card("B", OPTS[1][1], "win"), W / 2, 500, a * (1 - clamp((v - 0.6) / 0.2)), "c", 1.03)
        k = ease_io(clamp((v - 0.6) / 0.5))
        br = browser()
        sc = lerp(1.0, 0.05, k); ba = a * (1 - clamp((v - 0.95) / 0.15))
        place(c, br, W / 2, 900 + 120 * k, ba, "c", sc)
        if 0.3 < v < 0.75:
            draw_cursor(c, W / 2 - 450 + 380, 900 - 280 + 49, a, (v - 0.45) / 0.3 if v > 0.45 else -1)
        if v >= 1.0:
            place(c, native_text("Yanlış hediye", 100, WHITE), W / 2, 1120, clamp((v - 1.0) / 0.1) * a, "c", lerp(1.4, 1, ease_out((v - 1.0) / 0.2)))
            place(c, native_text("almaktan korkar.", 100, WHITE), W / 2, 1250, clamp((v - 1.3) / 0.1) * a, "c", lerp(1.4, 1, ease_out((v - 1.3) / 0.2)))
            place(c, pill("Sepet: 0", font(DX, 64), WHITE, RED + (255,), 30, 12), W / 2, 1480, clamp((v - 1.8) / 0.1) * a, "c",
                  back_out((v - 1.8) / 0.3))

AMTS = ["₺250", "₺500", "₺1.000"]
def s_fix(c, t):
    a = clamp((t - T_FIX) / 0.15) * (1 - clamp((t - T_S) / 0.1))
    if a <= 0.01: return
    u = t - T_FIX
    place(c, native_text("Sitende", 96, WHITE), W / 2, 150, a, "c", back_out(u / 0.3))
    place(c, native_text("hediye kartı olsaydı?", 92, GOLD), W / 2, 270, clamp((u - 0.35) / 0.1) * a, "c",
          lerp(1.5, 1, ease_out((u - 0.35) / 0.2)))
    x0, y0, w = 60, 380, 960
    put_card(c, x0, y0, w, 900, None, a, (240, 241, 248), 0, 36)
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + 90), 36, fill=(222, 224, 238, int(255 * a)))
    d.rectangle((x0, y0 + 50, x0 + w, y0 + 90), fill=(222, 224, 238, int(255 * a)))
    place(c, text_img("seninmagazan.com", font(DB, 34), (60, 64, 90)), x0 + 40, y0 + 46, a, "l")
    place(c, pill("ÖRNEK", font(IB, 28), (30, 22, 4), GOLD + (255,), 16, 5), x0 + w - 30, y0 + 46, a, "r")
    # hediye kartı görseli
    gk = back_out(clamp((u - 0.4) / 0.4))
    def gift():
        def mk():
            gw, gh = 640, 380
            im = Image.new("RGBA", (gw, gh), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
            for yy in range(gh):
                col = mixc(INDIGO, PINK, yy / gh); dd.line((0, yy, gw, yy), fill=col + (255,))
            m = Image.new("L", (gw, gh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, gw - 1, gh - 1), 34, fill=255)
            out = Image.new("RGBA", (gw, gh), (0, 0, 0, 0)); out.paste(im, (0, 0), m); dd = ImageDraw.Draw(out)
            dd.rectangle((gw * 0.68, 0, gw * 0.68 + 34, gh), fill=(255, 210, 90, 255))
            out.alpha_composite(text_img("HEDİYE KARTI", font(DX, 52), WHITE), (40, 40))
            out.alpha_composite(text_img("Mağazanın adı", font(DB, 34), (240, 236, 255)), (40, 112))
            out.alpha_composite(emoji("🎁", 120), (int(gw * 0.68) - 40, gh - 170))
            return out
        return tc("gift", mk)
    place(c, gift(), W / 2, y0 + 340, a * clamp((u - 0.4) / 0.15), "c", gk)
    # tutar seçimi
    for i, s in enumerate(AMTS):
        v = u - 0.9 - i * 0.12
        if v < 0: continue
        sel = i == 1 and t >= T_OK - 0.6
        p = pill(s, font(DX, 52), WHITE if sel else (40, 44, 64), (INDIGO if sel else (214, 216, 232)) + (255,), 34, 12)
        place(c, p, x0 + 190 + i * 290, y0 + 640, clamp(v / 0.1) * a, "c", back_out(v / 0.3))
    ok = t >= T_OK
    btn = pill("Hediye kartı satın al" if not ok else "Satın alındı", font(DB, 46), WHITE if not ok else (8, 30, 18),
               (TEAL if not ok else GREEN) + (255,), 44, 16)
    place(c, btn, W / 2, y0 + 790, clamp((u - 1.3) / 0.15) * a, "c", back_out((t - T_OK) / 0.3) if ok else 1)
    if T_FIX + 1.3 <= t < T_OK + 0.6:
        v = clamp((t - T_FIX - 1.3) / (T_OK - T_FIX - 1.4))
        pts = [(800, 1500), (x0 + 190 + 290, y0 + 640), (W / 2 + 120, y0 + 790)]
        if v < 0.5:
            cx = lerp(pts[0][0], pts[1][0], ease_io(v * 2)); cy = lerp(pts[0][1], pts[1][1], ease_io(v * 2))
        else:
            cx = lerp(pts[1][0], pts[2][0], ease_io(v * 2 - 1)); cy = lerp(pts[1][1], pts[2][1], ease_io(v * 2 - 1))
        tcl = (t - T_OK) / 0.4 if t >= T_OK else ((t - (T_OK - 0.6)) / 0.4 if T_OK - 0.6 <= t < T_OK - 0.2 else -1)
        draw_cursor(c, cx, cy, a, tcl)
    if ok:
        v = t - T_OK
        for j, (ic, col, s1, s2) in enumerate((("bell", INDIGO, "Dashtock · Yeni sipariş", "Hediye kartı · web siten"),
                                              ("mail", TEAL, "Kartı alan, harcamak için", "senin sitene gelir"))):
            k = v - 0.5 - j * 1.4
            if k < 0: continue
            yy = 1330 + j * 210 + 120 * (1 - ease_out(k / 0.3))
            na = clamp(k / 0.15) * a
            put_card(c, 70, yy, 940, 180, None, na, CARD2, 0, 34)
            place(c, icon_circle(ic, 100, col, WHITE), 110, yy + 90, na, "l", back_out(k / 0.3))
            place(c, text_img(s1, font(DB, 46), WHITE), 240, yy + 60, na, "l")
            place(c, text_img(s2, font(IM, 40), (190, 196, 220)), 240, yy + 122, na, "l")

def slogan(c, t):
    a = clamp((t - T_S) / 0.08) * (1 - clamp((t - T_END) / 0.1))
    if a <= 0.01: return
    c.alpha_composite(Image.new("RGBA", (W, H), (6, 6, 14, int(240 * a))))
    u = t - T_S
    place(c, native_text("Kararsız müşteri", 120, (205, 210, 232)), W / 2, 700, a, "c", lerp(1.5, 1, ease_out(u / 0.18)))
    place(c, native_text("kaçmasın.", 160, WHITE), W / 2, 870, clamp((u - 0.35) / 0.1) * a, "c", lerp(1.5, 1, ease_out((u - 0.35) / 0.18)))
    place(c, native_text("Hediye kartı", 160, GOLD), W / 2, 1060, clamp((u - 1.0) / 0.1) * a, "c", lerp(1.5, 1, ease_out((u - 1.0) / 0.18)))
    place(c, native_text("alsın.", 170, GOLD), W / 2, 1240, clamp((u - 1.4) / 0.1) * a, "c", lerp(1.5, 1, ease_out((u - 1.4) / 0.18)))

def end_scene(c, t):
    a = clamp((t - T_END) / 0.15) * (1 - clamp((t - T_LOOP) / 0.12))
    if a <= 0.01: return
    c.alpha_composite(Image.new("RGBA", (W, H), (6, 6, 14, int(244 * a))))
    place(c, logo(120), W / 2, 470, a, "c", back_out((t - T_END) / 0.4))
    la = clamp((t - T_END - 0.25) / 0.25) * a
    place(c, text_img("Kendi web siten + pazaryerlerin", font(DB, 56), WHITE), W / 2, 650, la, "c")
    place(c, text_img("hediye kartı, kupon, sipariş tek panelde", font(DB, 44), (205, 210, 232)), W / 2, 725, la, "c")
    ra = clamp((t - T_END - 0.55) / 0.2) * a
    place(c, native_text("Sen A mı dedin,", 84, GOLD), W / 2, 920, ra, "c")
    place(c, rich([("B mi?", GOLD), ("emo", "👇")], 84, GOLD), W / 2, 1030, ra, "c")
    fa = clamp((t - T_END - 0.9) / 0.25) * a
    place(c, text_img("14 gün ücretsiz · kredi kartı gerekmez", font(DB, 42), (200, 196, 232)), W / 2, 1230, fa, "c")
    place(c, text_img("dashtock.com", font(DX, 84), GOLD), W / 2, 1340, fa, "c")

def snow(c, t):
    d = ImageDraw.Draw(c)
    for (x, y, s, ph) in DUST:
        yy = (y + t * 90 * s) % H; xx = x + 18 * math.sin(t * 0.8 + ph)
        r = 2 + 4 * s; d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, int(110 * s)))

def bgfx(c, t):
    alt = RED if T_REV <= t < T_FIX else (TEAL if t >= T_FIX else GOLD)
    for i, (col, cx, cy) in enumerate(((INDIGO, 200, 400), (alt, 900, 1500))):
        b, r = blob(col, 380)
        place(c, b, cx + 60 * math.sin(t * 0.6 + i * 2), cy + 50 * math.cos(t * 0.5 + i), 0.6, "c")
    snow(c, t)

FLASH = (0.0, T_K, T_Q, T_REV, T_FIX, T_OK, T_S, T_END)
def frame(t):
    c = BG.copy()
    bgfx(c, t)
    s_hook(c, t); s_quiz(c, t); s_fix(c, t); slogan(c, t); end_scene(c, t)
    for tc_ in FLASH:
        if 0 <= t - tc_ < 0.15: c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - tc_) / 0.15) * 0.14))))
    out = c.convert("RGB")
    sh = 0
    for x in [0.25, T_REV, T_REV + 1.8, T_OK, T_S, T_S + 1.0]:
        if 0 <= t - x < 0.25: sh += 9 * math.exp(-(t - x) * 14)
    if sh > 0.5:
        s = 1 + sh / 300; nw, nh = int(W * s), int(H * s)
        out = out.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
    if t >= T_LOOP:
        out = Image.blend(out, frame(0.7), clamp((t - T_LOOP) / 0.3))
    return out

if __name__ == "__main__":
    if sys.argv[1] == "meta":
        print(json.dumps(dict(dur=DUR, k=T_K, q=T_Q, cd=T_CD, rev=T_REV, fix=T_FIX, ok=T_OK,
                              s=T_S, end=T_END, loop=T_LOOP))); sys.exit()
    if sys.argv[1] == "kare":
        frame(float(sys.argv[2])).save(sys.argv[3]); sys.exit()
    outp = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    for n in range(int(round(DUR * FPS))):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
