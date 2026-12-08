#!/usr/bin/env python3
"""Storyboard de la vidéo DDS (8 plans, ~24 s) + 3 stories d'appel à l'action.

Réutilise composer.py (polices, pastilles, pied) et motion.py (fond bleu, logo, CapCut).
CapCut = mention d'outil (« Montée sur CapCut », « Formation sur CapCut »), jamais « partenaire ».
Sorties : storyboard/DDS_V_P#.png, storyboard/planche.png, affiches/DDS_CTA#_*.png
Usage : PYTHONPATH=<dossier qrcode> python3 storyboard.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

import composer as C
import motion as M

ICI = Path(__file__).resolve().parent
W, H = C.W, C.H

PLANS = [
    # id, temps, fond, textes (ligne1, ligne2 verte), capcut, note de réalisation
    ("P1", "0–2 s", "fonds/DDS_SB_boutique_rate.jpg", "Ta boutique est chic.", "Ta vidéo, beaucoup moins.", False,
     "ACCROCHE. Vidéo ratée : penchée, sombre, doigt sur l'objectif."),
    ("P2", "2–5 s", "fonds/DDS_boutique_chic.jpg", "Même boutique.", "Montée sur CapCut.", True,
     "Cut sec. Travelling lent sur le boubou, sous-titres, couleur."),
    ("P3", "5–6,5 s", "motion/intro_fin.png", None, None, False,
     "INTRO MOTION (Claude) : la carte se construit, Dakar s'allume."),
    ("P4", "6,5–10 s", "fonds/DDS_classe_studio_cours_v3.jpg", "Ici, tu apprends à monter.", None, False,
     "Vraie salle DDS retouchée, participants de dos."),
    ("P5", "10–13 s", "fonds/DDS_SB_mains_timeline.jpg", "Coupe. Colle.", "Cartonne.", True,
     "Gros plan timeline, un mot par coupe, au beat."),
    ("P6", "13–17 s", "fonds/DDS_conference_entreprise.jpg", "Conférence filmée.", "Montage attendu ce soir.", False,
     "RELANCE. Captation d'entreprise, vidéaste de dos."),
    ("P7", "17–20 s", "fonds/DDS_classe_metier_cours_v2.jpg", "Du tournage", "à l'étalonnage.", False,
     "Caméra + étalonnage en classe, participants de dos."),
    ("P8", "20–24 s", "motion/outro_fin.png", None, None, False,
     "OUTRO MOTION CTA : Inscris-toi, QR code, téléphones."),
]


def capcut_pastille(img, x, y, txt="CapCut", taille=40):
    """Mention d'outil : icône CapCut + nom, sur pastille blanche."""
    d = ImageDraw.Draw(img)
    f = C.police(taille, "Bold")
    ic = int(taille * 1.4)
    w = d.textlength(txt, font=f)
    d.rounded_rectangle([x, y, x + ic + w + 60, y + ic + 20], radius=(ic + 20) // 2, fill=(255, 255, 255))
    M.coller(img, M.CAPCUT, x + 20 + ic / 2, y + 10 + ic / 2, echelle=ic / M.CAPCUT.width)
    ImageDraw.Draw(img).text((x + ic + 36, y + 10 + (ic - taille) / 2 - 4), txt, font=f, fill=(0, 0, 0))


def plan(pid, fond, l1, l2, capcut):
    src = Image.open(ICI / fond)
    if l1 is None:  # images motion déjà composées
        return src.convert("RGB").resize((W, H))
    img = C.remplir(src, W, H).convert("RGBA")
    img = C.degrade(img, 0, 760, 225, 0)
    d = ImageDraw.Draw(img)
    C.pastille(d, 60, 60, "FORMATION MONTAGE · MERMOZ", 30)
    y = C.titre(d, 60, 170, l1, 96)
    if l2:
        y = C.titre(d, 60, y + 10, l2, 80 if len(l2) < 22 else 68, couleur=C.VERT, poids="ExtraBold")
    if capcut:
        capcut_pastille(img, 60, y + 30)
    # logo DDS discret en bas
    logo = Image.open(ICI / "logo/logo-DDS.png").convert("RGBA")
    blanc = Image.new("RGBA", (logo.width + 40, logo.height + 30), (255, 255, 255, 235))
    blanc.alpha_composite(logo, (20, 15))
    blanc = blanc.resize((300, int(blanc.height * 300 / blanc.width)), Image.LANCZOS)
    img.alpha_composite(blanc, (W - 340, H - blanc.height - 60))
    return img.convert("RGB")


def planche(vignettes):
    tw, th = 300, 533
    marge, entete, legende = 30, 120, 190
    cols = 4
    Wp = cols * tw + (cols + 1) * marge
    Hp = entete + 2 * (th + legende) + 3 * marge
    p = Image.new("RGB", (Wp, Hp), (245, 246, 248))
    d = ImageDraw.Draw(p)
    d.text((marge, 30), "DDS · Formation montage sur CapCut · storyboard 24 s (9:16)",
           font=C.police(36, "ExtraBold"), fill=(0, 0, 0))
    d.text((marge, 78), "Accroche 0–2 s : « Ta boutique est chic. Ta vidéo, beaucoup moins. » → cut sec sur la même boutique montée.",
           font=C.police(24, "Medium"), fill=(60, 60, 60))
    for k, ((pid, temps, _, l1, l2, _, note), im) in enumerate(zip(PLANS, vignettes)):
        x = marge + (k % cols) * (tw + marge)
        y = entete + marge + (k // cols) * (th + legende + marge)
        p.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.rounded_rectangle([x, y + th + 10, x + 150, y + th + 50], radius=20, fill=C.VERT)
        d.text((x + 14, y + th + 14), f"{pid} · {temps}", font=C.police(22, "Bold"), fill=(0, 0, 0))
        lignes = []
        for mot in note.split():
            if lignes and d.textlength(lignes[-1] + " " + mot, font=C.police(20, "Medium")) < tw:
                lignes[-1] += " " + mot
            else:
                lignes.append(mot)
        for i, l in enumerate(lignes[:5]):
            d.text((x, y + th + 60 + 24 * i), l, font=C.police(20, "Medium"), fill=(40, 40, 40))
    return p


def cta_qr():
    return Image.open(ICI / "motion/outro_fin.png").convert("RGB")


def cta_pratique():
    img = C.affiche_classe("fonds/DDS_classe_tailleur_cours.jpg", "Tu pratiques dès le premier cours.",
                           "Inscris-toi maintenant.", "70 % pratique · Débutants acceptés · En ligne ou présentiel")
    return img


def cta_appel():
    img = M.FOND.convert("RGBA")
    d = ImageDraw.Draw(img)
    # zone haute laissée libre pour le sticker « lien » Instagram / TikTok
    # haut (150–330 px) laissé vide : place du sticker « lien » Instagram / TikTok
    M.coller(img, Image.open(ICI / "logo/logo-DDS.png").convert("RGBA").crop((0, 0, 150, 227)), W / 2, 520, echelle=1.3)
    M.texte_c(img, 720, "Formation montage vidéo", 64, C.BLANC, "ExtraBold")
    M.texte_c(img, 800, "Appelle maintenant", 64, C.VERT, "ExtraBold")
    d = ImageDraw.Draw(img)
    for i, num in enumerate(["76 963 80 09", "33 860 92 92"]):
        y = 960 + i * 190
        d.rounded_rectangle([140, y, W - 140, y + 150], radius=75, fill=C.BLANC)
        f = C.police(84, "ExtraBold")
        tw = d.textlength(num, font=f)
        d.text(((W - tw) / 2, y + 22), num, font=f, fill=(10, 30, 90))
    M.texte_c(img, 1370, "Mermoz ancienne piste, Dakar", 44, C.BLANC, "Bold")
    M.texte_c(img, 1435, "En ligne ou en présentiel · dakardigitalschool.com", 32, (210, 220, 240), "Medium")
    f = C.police(36, "SemiBold")
    tw = ImageDraw.Draw(img).textlength("Formation sur", font=f)
    x0 = (W - (tw + 260)) / 2
    M.texte(img, x0, 1580, "Formation sur", f, (220, 225, 240))
    capcut_pastille(img, int(x0 + tw + 20), 1562, taille=36)
    return img.convert("RGB")


if __name__ == "__main__":
    out = ICI / "storyboard"
    out.mkdir(exist_ok=True)
    vignettes = []
    for pid, temps, fond, l1, l2, capcut, note in PLANS:
        im = plan(pid, fond, l1, l2, capcut)
        im.save(out / f"DDS_V_{pid}.png")
        vignettes.append(im)
    planche(vignettes).save(out / "planche.png")
    print("✔ storyboard/DDS_V_P1..P8.png + storyboard/planche.png")
    for nom, fn in [("CTA1_qr", cta_qr), ("CTA2_pratique", cta_pratique), ("CTA3_appel", cta_appel)]:
        fn().save(ICI / f"affiches/DDS_{nom}.png")
        print(f"✔ affiches/DDS_{nom}.png")
