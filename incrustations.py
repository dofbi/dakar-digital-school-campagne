#!/usr/bin/env python3
"""Incrustations animées (textes, timeline, export) à poser sur les clips DDS dans CapCut.

Pour chaque plan : incrustations/<P>.mov (ProRes 4444, transparent) et incrustations/<P>_magenta.mp4
(fond magenta #FF00FF pour l'outil « Incrustation / Chroma key » de CapCut ; le vert est évité car
c'est la couleur du logo). Plus incrustations/animatique.mp4 : storyboard animé 24 s (images fixes
+ incrustations + intro/outro de motion.py), pour juger le rendu avant de dépenser des crédits.

Usage : PYTHONPATH=<dossier qrcode> python3 incrustations.py [animatique] [plans]
CapCut = mention d'outil seulement.
"""
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import composer as C
import motion as M

ICI = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
VERT, ORANGE, BLANC, NOIR = M.VERT, M.ORANGE, M.BLANC, (0, 0, 0)
MAGENTA = (255, 0, 255)


# ---------- briques ----------
def vide():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def tag(img, t):
    """Pastille « FORMATION MONTAGE · MERMOZ » qui glisse depuis la gauche."""
    k = M.ease(t / 0.35)
    if k <= 0:
        return
    calque = vide()
    C.pastille(ImageDraw.Draw(calque), int(-500 + 560 * k), 70, "FORMATION MONTAGE · MERMOZ", 32)
    img.alpha_composite(calque)


def ligne(img, x, y, txt, taille, t, couleur=BLANC, poids="ExtraBold", ombre=True):
    """Ligne qui monte en fondu (t : temps depuis son départ)."""
    k = M.lisse(t / 0.3)
    if k <= 0:
        return
    f = C.police(taille, poids)
    dy = (1 - k) * 50
    if ombre:
        M.texte(img, x + 3, y + dy + 4, txt, f, (0, 0, 0), 0.65 * k)
    M.texte(img, x, y + dy, txt, f, couleur, k)


def surligne(img, x, y, txt, taille, t):
    """Texte noir sur bande verte qui s'étire de gauche à droite (effet marqueur)."""
    if t <= 0:
        return
    f = C.police(taille, "ExtraBold")
    d = ImageDraw.Draw(img)
    tw = d.textlength(txt, font=f)
    k = M.lisse(t / 0.35)
    calque = vide()
    dc = ImageDraw.Draw(calque)
    dc.rectangle([x - 16, y - 6, x - 16 + (tw + 32) * k, y + taille * 1.12], fill=VERT + (255,))
    img.alpha_composite(calque)
    if k > 0.6:
        M.texte(img, x, y - 4, txt, f, NOIR, (k - 0.6) / 0.4)


def capcut(img, x, y, t, taille=40):
    k = M.ease(t / 0.3)
    if k <= 0:
        return
    calque = vide()
    s = max(0.2, k)
    sz = int(taille * s)
    f = C.police(max(8, sz), "Bold")
    d = ImageDraw.Draw(calque)
    ic = int(sz * 1.4)
    tw = d.textlength("CapCut", font=f)
    d.rounded_rectangle([x, y, x + ic + tw + 60 * s, y + ic + 20 * s], radius=(ic + 20 * s) / 2, fill=BLANC + (255,))
    M.coller(calque, M.CAPCUT, x + 20 * s + ic / 2, y + 10 * s + ic / 2, echelle=ic / M.CAPCUT.width)
    ImageDraw.Draw(calque).text((x + ic + 36 * s, y + 10 * s + (ic - sz) / 2 - 4 * s), "CapCut", font=f, fill=NOIR)
    img.alpha_composite(calque)


def timeline(img, t, duree, y=1600):
    """Mini timeline de montage : pistes colorées + tête de lecture qui avance."""
    k = M.lisse(t / 0.3)
    if k <= 0:
        return
    calque = vide()
    d = ImageDraw.Draw(calque)
    a = int(220 * k)
    x0, x1 = 60, W - 60
    d.rounded_rectangle([x0, y, x1, y + 170], radius=24, fill=(15, 18, 28, int(200 * k)))
    rnd = random.Random(7)
    for p, (cy, cols) in enumerate([(y + 30, [(86, 156, 214), (120, 90, 200), (86, 156, 214)]),
                                    (y + 80, [VERT, (60, 170, 120)]),
                                    (y + 125, [ORANGE])]):
        x = x0 + 30
        while x < x1 - 60:
            w = rnd.randint(90, 260)
            col = cols[rnd.randrange(len(cols))]
            d.rounded_rectangle([x, cy, min(x + w, x1 - 30), cy + (34 if p < 2 else 22)], radius=8, fill=col + (a,))
            x += w + 8
    tete = x0 + 30 + (x1 - x0 - 60) * min(1, t / duree)
    d.line([tete, y - 14, tete, y + 184], fill=(255, 255, 255, 255), width=5)
    d.polygon([(tete - 14, y - 26), (tete + 14, y - 26), (tete, y - 8)], fill=(255, 255, 255, 255))
    img.alpha_composite(calque)


def rec(img, t):
    """Point REC qui clignote (vidéo amateur)."""
    if int(t * 2.5) % 2:
        return
    calque = vide()
    d = ImageDraw.Draw(calque)
    d.ellipse([W - 230, 82, W - 196, 116], fill=(230, 30, 30, 255))
    d.text((W - 182, 74), "REC", font=C.police(42, "Bold"), fill=(255, 255, 255, 255))
    img.alpha_composite(calque)


def logo_bug(img, t):
    k = M.lisse(t / 0.4)
    if k <= 0:
        return
    logo = Image.open(ICI / "logo/logo-DDS.png").convert("RGBA")
    fond = Image.new("RGBA", (logo.width + 40, logo.height + 30), (255, 255, 255, 235))
    fond.alpha_composite(logo, (20, 15))
    fond = fond.resize((260, int(fond.height * 260 / fond.width)), Image.LANCZOS)
    a = fond.getchannel("A").point(lambda v: int(v * k))
    fond.putalpha(a)
    img.alpha_composite(fond, (W - 300, H - fond.height - 50))


def slam(img, mot, t, couleur=BLANC):
    """Mot qui claque au centre (échelle 1,6 → 1) + flash."""
    if t < 0:
        return
    k = M.ease(t / 0.18)
    s = 1.6 - 0.6 * min(k, 1.2)
    f = C.police(int(170 * s), "ExtraBold")
    tw = ImageDraw.Draw(img).textlength(mot, font=f)
    M.texte(img, (W - tw) / 2 + 5, 840 - 85 * s + 7, mot, f, (0, 0, 0), 0.6)
    M.texte(img, (W - tw) / 2, 840 - 85 * s, mot, f, couleur, 1)
    if t < 0.08:  # flash de coupe
        calque = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - t / 0.08))))
        img.alpha_composite(calque)


def export(img, t, debut, duree):
    """Barre « Export » qui se remplit, puis « Livré ✓ »."""
    tt = t - debut
    if tt <= 0:
        return
    k = M.lisse(tt / 0.25)
    calque = vide()
    d = ImageDraw.Draw(calque)
    y = 1560
    d.rounded_rectangle([90, y, W - 90, y + 150], radius=30, fill=(15, 18, 28, int(215 * k)))
    p = min(1, tt / duree)
    fini = p >= 1
    lab = "Livré au client ✓" if fini else f"Export… {int(p * 100)} %"
    d.text((130, y + 22), lab, font=C.police(44, "Bold"), fill=(VERT if fini else BLANC) + (int(255 * k),))
    d.rounded_rectangle([130, y + 92, W - 130, y + 118], radius=13, fill=(255, 255, 255, int(60 * k)))
    d.rounded_rectangle([130, y + 92, 130 + (W - 260) * p, y + 118], radius=13, fill=VERT + (int(255 * k),))
    img.alpha_composite(calque)


# ---------- plans ----------
def p1(t):
    img = vide()
    tag(img, t)
    rec(img, t)
    ligne(img, 60, 200, "Ta boutique est chic.", 92, t - 0.1)
    ligne(img, 60, 310, "Ta vidéo, beaucoup moins.", 70, t - 0.7, (235, 235, 235), "Bold")
    return img


def p2(t):
    img = vide()
    tag(img, t)
    ligne(img, 60, 200, "Même boutique.", 96, t)
    surligne(img, 76, 322, "Montée sur CapCut.", 76, t - 0.45)
    capcut(img, 60, 440, t - 0.9)
    timeline(img, t, 3.0)
    return img


def p4(t):
    img = vide()
    tag(img, t)
    ligne(img, 60, 200, "Ici, tu apprends", 96, t)
    surligne(img, 76, 322, "à monter.", 90, t - 0.45)
    logo_bug(img, t - 0.6)
    return img


def p5(t):
    img = vide()
    tag(img, t)
    for i, (mot, col) in enumerate([("Coupe.", BLANC), ("Colle.", BLANC), ("Cartonne.", VERT)]):
        if i * 1.0 <= t < (i + 1) * 1.0 or (i == 2 and t >= 2.0):
            slam(img, mot, t - i * 1.0, col)
    capcut(img, 60, 200, t - 0.2, 36)
    timeline(img, t, 3.0)
    return img


def p6(t):
    img = vide()
    tag(img, t)
    ligne(img, 60, 200, "Conférence filmée.", 96, t)
    surligne(img, 76, 322, "Montage attendu ce soir.", 66, t - 0.5)
    export(img, t, 1.0, 2.4)
    return img


def p7(t):
    img = vide()
    tag(img, t)
    ligne(img, 60, 200, "Du tournage", 96, t)
    surligne(img, 76, 322, "à l'étalonnage.", 90, t - 0.45)
    timeline(img, t, 3.0)
    logo_bug(img, t - 0.8)
    return img


PLANS = [  # id, durée, fonction, fond de l'animatique
    ("P1", 2.0, p1, "fonds/DDS_SB_boutique_rate.jpg"),
    ("P2", 3.0, p2, "fonds/DDS_boutique_chic.jpg"),
    ("P3", 1.5, None, "intro"),
    ("P4", 3.5, p4, "fonds/DDS_classe_studio_cours_v3.jpg"),
    ("P5", 3.0, p5, "fonds/DDS_SB_mains_timeline.jpg"),
    ("P6", 4.0, p6, "fonds/DDS_conference_entreprise.jpg"),
    ("P7", 3.0, p7, "fonds/DDS_classe_metier_cours_v2.jpg"),
    ("P8", 4.0, None, "outro"),
]


def ffmpeg(sortie, alpha):
    if alpha:
        enc = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
        fmt = "rgba"
    else:
        enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"]
        fmt = "rgb24"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-"] + enc + [str(sortie)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def rendre_plans():
    out = ICI / "incrustations"
    out.mkdir(exist_ok=True)
    for pid, duree, fn, _ in PLANS:
        if fn is None:
            continue
        a, m = ffmpeg(out / f"{pid}.mov", True), ffmpeg(out / f"{pid}_magenta.mp4", False)
        for n in range(int(round(duree * FPS))):
            ov = fn(n / FPS)
            a.stdin.write(ov.tobytes())
            fond = Image.new("RGBA", (W, H), MAGENTA + (255,))
            fond.alpha_composite(ov)
            m.stdin.write(fond.convert("RGB").tobytes())
        for p in (a, m):
            p.stdin.close()
            p.wait()
        print(f"✔ incrustations/{pid}.mov + {pid}_magenta.mp4 ({duree} s)")


def fond_anime(src, t, duree, secoue=False):
    """Image fixe avec lent zoom (Ken Burns) ; P1 : tremblement de caméra amateur."""
    z = 1.0 + 0.07 * t / duree
    w, h = int(W * z), int(H * z)
    im = src.resize((w, h), Image.BILINEAR)
    dx, dy = (w - W) // 2, (h - H) // 2
    if secoue:
        dx += int(14 * math.sin(t * 23)) + int(6 * math.sin(t * 51))
        dy += int(12 * math.cos(t * 19))
        dx, dy = max(0, min(w - W, dx)), max(0, min(h - H, dy))
    return im.crop((dx, dy, dx + W, dy + H)).convert("RGBA")


def animatique():
    out = ICI / "incrustations"
    out.mkdir(exist_ok=True)
    p = ffmpeg(out / "animatique.mp4", False)
    for pid, duree, fn, fond in PLANS:
        total = int(round(duree * FPS))
        if fond in ("intro", "outro"):
            f = M.intro_frame if fond == "intro" else M.outro_frame
            for n in range(total):
                p.stdin.write(f(n, total).tobytes())
            continue
        src = C.remplir(Image.open(ICI / fond), int(W * 1.08), int(H * 1.08))
        for n in range(total):
            t = n / FPS
            img = fond_anime(src, t, duree, secoue=(pid == "P1"))
            img = C.degrade(img, 0, 700, 170, 0)
            img.alpha_composite(fn(t))
            p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    print("✔ incrustations/animatique.mp4 (24 s, sans son)")


if __name__ == "__main__":
    quoi = sys.argv[1:] or ["plans", "animatique"]
    if "plans" in quoi:
        rendre_plans()
    if "animatique" in quoi:
        animatique()
