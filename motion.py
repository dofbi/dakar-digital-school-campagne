#!/usr/bin/env python3
"""Intro et outro animées Dakar Digital School (1080×1920, 30 fps), faites hors IA.

La carte d'Afrique du logo est une grille de carrés (pas 16 px, carré 13 px dans logo-DDS.png) :
on la redessine carré par carré. Le carré orange (Dakar) s'allume avec une onde.

Usage :
  PYTHONPATH=<dossier avec qrcode> python3 motion.py [intro] [outro]
Sorties : motion/intro.mp4 (1,5 s), motion/outro.mp4 (4 s), motion/*_fin.png (dernière image).
CapCut : mention d'outil seulement (« Formation sur CapCut »), DDS n'est pas partenaire.
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
VERT = (0x94, 0xC1, 0x1F)
ORANGE = (0xEA, 0x5B, 0x0C)
BLANC = (255, 255, 255)
BLEU_H, BLEU_B = (8, 22, 70), (24, 72, 190)  # dégradé type kakémono
URL_INSCRIPTION = "https://dakardigitalschool.com/inscription/"
TEL = "33 860 92 92  ·  76 963 80 09"


def police(taille, poids="Bold"):
    f = ImageFont.truetype(str(ICI / "fonts/DMSans.ttf"), taille)
    f.set_variation_by_name(poids)
    return f


def ease(t):  # easeOutBack, borné
    t = max(0.0, min(1.0, t))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def lisse(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------- logo décomposé ----------
LOGO = Image.open(ICI / "logo/logo-DDS.png").convert("RGBA")
_A = np.array(LOGO).astype(int)


def cellules():
    """Carrés de la carte (x<150) : liste (col, lig, est_orange)."""
    out = []
    for j in range(0, 14):
        for i in range(0, 9):
            x, y = 9 + 16 * i + 6, 9 + 16 * j + 6
            if x >= 150 or y >= _A.shape[0]:
                continue
            r, g, b, a = _A[y, x]
            if a < 200:
                continue
            if r > 200 and g < 120:
                out.append((i, j, True))
            elif abs(r - VERT[0]) < 40 and abs(g - VERT[1]) < 40 and b < 90:
                out.append((i, j, False))
    return out


CELLS = cellules()
DAKAR = next((c for c in CELLS if c[2]), (0, 3, True))


def wordmark(couleur_texte=BLANC):
    """Partie texte du logo (x>=155), noir → blanc, vert conservé."""
    m = LOGO.crop((155, 0, LOGO.width, LOGO.height))
    a = np.array(m).astype(np.int16)
    noir = (a[..., 0] < 80) & (a[..., 1] < 80) & (a[..., 2] < 80) & (a[..., 3] > 0)
    a[noir, 0], a[noir, 1], a[noir, 2] = couleur_texte
    return Image.fromarray(a.astype(np.uint8), "RGBA")


WORD = wordmark()
CAPCUT = Image.open(ICI / "logo/capcut-icon.png").convert("RGBA")


def fond():
    y = np.linspace(0, 1, H)[:, None, None]
    h, b = np.array(BLEU_H), np.array(BLEU_B)
    img = (h + (b - h) * y) * np.ones((1, W, 1))
    # halo vert discret au centre
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - W / 2) ** 2 + (yy - H * 0.42) ** 2) / 700
    halo = np.clip(1 - d, 0, 1)[..., None] ** 2 * np.array(VERT) * 0.18
    return Image.fromarray(np.clip(img + halo, 0, 255).astype(np.uint8), "RGB")


FOND = fond()


def carte(d, cx, cy, s, t, t_dakar):
    """Dessine la carte centrée (cx, cy), échelle s ; t = progression d'arrivée des carrés (0..1+)."""
    di, dj = DAKAR[0], DAKAR[1]
    nmax = max(math.hypot(i - di, j - dj) for i, j, _ in CELLS) or 1
    w_tot, h_tot = 9 * 16 * s, 14 * 16 * s
    x0, y0 = cx - w_tot / 2, cy - h_tot / 2
    for i, j, orange in CELLS:
        retard = 0.55 * math.hypot(i - di, j - dj) / nmax
        k = ease((t - retard) / 0.45)
        if k <= 0:
            continue
        c = 13 * s * k
        x = x0 + (16 * i + 6.5) * s
        y = y0 + (16 * j + 6.5) * s + (1 - min(k, 1)) * 60
        col = ORANGE if orange and t_dakar > 0 else (VERT if not orange else BLANC)
        d.rectangle([x - c / 2, y - c / 2, x + c / 2, y + c / 2], fill=col)
    return x0 + (16 * di + 6.5) * s, y0 + (16 * dj + 6.5) * s


def onde(img, x, y, t):
    """Onde orange autour de Dakar (t 0..1)."""
    if not 0 < t < 1:
        return
    calque = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)
    for k in (0, 0.25):
        tt = t - k
        if 0 < tt < 1:
            r = 20 + 260 * tt
            d.ellipse([x - r, y - r, x + r, y + r], outline=ORANGE + (int(255 * (1 - tt)),), width=8)
    img.alpha_composite(calque)


def coller(img, logo, x, y, alpha=1.0, echelle=1.0):
    if alpha <= 0:
        return
    l = logo.resize((max(1, int(logo.width * echelle)), max(1, int(logo.height * echelle))), Image.LANCZOS)
    if alpha < 1:
        a = l.getchannel("A").point(lambda v: int(v * alpha))
        l.putalpha(a)
    img.alpha_composite(l, (int(x - l.width / 2), int(y - l.height / 2)))


def texte(img, x, y, txt, f, couleur, alpha=1.0):
    """Texte en fondu (calque séparé : ImageDraw seul n'additionne pas l'alpha)."""
    if alpha <= 0:
        return
    calque = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(calque).text((x, y), txt, font=f, fill=couleur + (int(255 * min(alpha, 1)),))
    img.alpha_composite(calque)


def texte_c(img, y, txt, taille, couleur=BLANC, poids="Bold", alpha=1.0):
    f = police(taille, poids)
    w = ImageDraw.Draw(img).textlength(txt, font=f)
    texte(img, (W - w) / 2, y, txt, f, couleur, alpha)


# ---------- intro 1,5 s ----------
def intro_frame(n, total):
    t = n / (total - 1)
    img = FOND.convert("RGBA")
    d = ImageDraw.Draw(img)
    dx, dy = carte(d, W / 2, 720, 4.2, t / 0.55, t - 0.45)
    onde(img, dx, dy, (t - 0.45) / 0.4)
    d = ImageDraw.Draw(img)
    k = lisse((t - 0.45) / 0.35)
    coller(img, WORD, W / 2 + (1 - k) * 300, 1260, alpha=k, echelle=1.9)
    k2 = lisse((t - 0.7) / 0.25)
    d = ImageDraw.Draw(img)
    texte_c(img, 1500, "FORMATION MONTAGE VIDÉO", 46, VERT, "ExtraBold", k2)
    return img.convert("RGB")


# ---------- outro 4 s ----------
def qr_image(taille):
    import qrcode
    q = qrcode.QRCode(border=2, box_size=10, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(URL_INSCRIPTION)
    q.make(fit=True)
    return q.make_image(fill_color="black", back_color="white").convert("RGBA").resize((taille, taille), Image.NEAREST)


QR = None


def outro_frame(n, total):
    global QR
    if QR is None:
        QR = qr_image(400)
    t = n / FPS
    img = FOND.convert("RGBA")
    d = ImageDraw.Draw(img)
    # logo compact en haut (0–0,6 s)
    dx, dy = carte(d, 300, 260, 2.0, t / 0.6, t - 0.4)
    onde(img, dx, dy, (t - 0.4) / 0.5)
    coller(img, WORD, 700, 260, alpha=lisse((t - 0.3) / 0.4), echelle=1.05)
    d = ImageDraw.Draw(img)
    # accroche CTA
    k = lisse((t - 0.5) / 0.4)
    texte_c(img, 520 + (1 - k) * 40, "Tu pratiques", 76, BLANC, "ExtraBold", k)
    texte_c(img, 610 + (1 - k) * 40, "dès le premier cours.", 76, VERT, "ExtraBold", k)
    # bouton qui pulse
    kb = ease((t - 0.9) / 0.4)
    if kb > 0:
        p = 1 + 0.045 * math.sin(2 * math.pi * 1.6 * max(0, t - 1.3)) if t > 1.3 else max(kb, 0.1)
        bw, bh = 640 * p, 140 * p
        cx, cy = W / 2, 820
        d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=bh / 2, fill=ORANGE)
        f = police(int(70 * p), "ExtraBold")
        tw = d.textlength("Inscris-toi", font=f)
        d.text((cx - tw / 2, cy - 48 * p), "Inscris-toi", font=f, fill=BLANC)
    # QR code
    kq = ease((t - 1.3) / 0.4)
    if kq > 0:
        s = 440 * kq
        d.rounded_rectangle([W / 2 - s / 2 - 20, 1180 - s / 2 - 20, W / 2 + s / 2 + 20, 1180 + s / 2 + 20], radius=30, fill=BLANC)
        coller(img, QR, W / 2, 1180, echelle=kq * 1.1)
        d = ImageDraw.Draw(img)
    k3 = lisse((t - 1.7) / 0.4)
    texte_c(img, 1440, "Scanne pour t'inscrire", 44, BLANC, "SemiBold", k3)
    k4 = lisse((t - 2.0) / 0.4)
    texte_c(img, 1530, TEL, 54, BLANC, "ExtraBold", k4)
    texte_c(img, 1605, "Mermoz ancienne piste, Dakar  ·  En ligne ou présentiel", 32, (210, 220, 240), "Medium", k4)
    # mention outil CapCut (pas de partenariat)
    k5 = lisse((t - 2.3) / 0.4)
    if k5 > 0:
        f = police(36, "SemiBold")
        txt = "Formation sur"
        tw = d.textlength(txt, font=f)
        ic = 56
        x0 = (W - (tw + 16 + ic + 12 + d.textlength("CapCut", font=f))) / 2
        texte(img, x0, 1730, txt, f, (220, 225, 240), k5)
        coller(img, CAPCUT, x0 + tw + 16 + ic / 2, 1752, alpha=k5, echelle=ic / CAPCUT.width)
        d = ImageDraw.Draw(img)
        texte(img, x0 + tw + 16 + ic + 12, 1730, "CapCut", f, (220, 225, 240), k5)
    return img.convert("RGB")


def rendre(nom, fn, duree):
    out = ICI / "motion"
    out.mkdir(exist_ok=True)
    total = int(round(duree * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out / f"{nom}.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    dernier = None
    for n in range(total):
        dernier = fn(n, total)
        p.stdin.write(dernier.tobytes())
    p.stdin.close()
    p.wait()
    dernier.save(out / f"{nom}_fin.png")
    print(f"✔ motion/{nom}.mp4 ({total} images) + motion/{nom}_fin.png")


if __name__ == "__main__":
    quoi = sys.argv[1:] or ["intro", "outro"]
    if "intro" in quoi:
        rendre("intro", intro_frame, 1.5)
    if "outro" in quoi:
        rendre("outro", outro_frame, 4.0)
