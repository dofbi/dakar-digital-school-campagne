#!/usr/bin/env python3
"""Affiches 9:16 Dakar Digital School (formation montage CapCut).

Texte, logo et coordonnées composés hors IA (chiffres exacts). Fonds : images Flow
(fonds/) ou photos réelles de la classe (photos/).
Usage : python3 composer.py [nom ...]   (sans argument : toutes les affiches dont le fond existe)
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ICI = Path(__file__).resolve().parent
W, H = 1080, 1920
VERT = (0x94, 0xC1, 0x1F)      # vert du logo
ORANGE = (0xEA, 0x5B, 0x0C)    # pixel « Dakar » du logo
NOIR, BLANC = (0, 0, 0), (255, 255, 255)
TAG = "FORMATION MONTAGE CAPCUT · MERMOZ"
TEL = "33 860 92 92  ·  76 963 80 09"
ADRESSE = "Mermoz ancienne piste, Dakar"
SITE = "dakardigitalschool.com"


def police(taille, poids="Bold"):
    f = ImageFont.truetype(str(ICI / "fonts/DMSans.ttf"), taille)
    f.set_variation_by_name(poids)
    return f


def remplir(img, w, h):
    return ImageOps.fit(img.convert("RGB"), (w, h), Image.LANCZOS, centering=(0.5, 0.5))


def degrade(img, haut, bas, a0, a1):
    """Assombrit progressivement la bande [haut, bas] (alpha a0 → a1)."""
    calque = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)
    for y in range(haut, bas):
        a = int(a0 + (a1 - a0) * (y - haut) / max(1, bas - haut))
        d.line([(0, y), (img.width, y)], fill=(0, 0, 0, a))
    return Image.alpha_composite(img.convert("RGBA"), calque)


def lignes(d, texte, f, largeur):
    mots, out, cur = texte.split(), [], ""
    for m in mots:
        essai = (cur + " " + m).strip()
        if d.textlength(essai, font=f) <= largeur:
            cur = essai
        else:
            out.append(cur)
            cur = m
    out.append(cur)
    return out


def titre(d, x, y, texte, taille, couleur=BLANC, largeur=W - 120, poids="ExtraBold", interligne=1.05, ombre=True):
    f = police(taille, poids)
    for l in lignes(d, texte, f, largeur):
        if ombre:
            d.text((x + 3, y + 4), l, font=f, fill=(0, 0, 0, 170))
        d.text((x, y), l, font=f, fill=couleur)
        y += int(taille * interligne)
    return y


def pastille(d, x, y, texte, taille=34, fond=VERT, encre=NOIR, pad=(26, 14)):
    f = police(taille, "Bold")
    w = d.textlength(texte, font=f)
    d.rounded_rectangle([x, y, x + w + 2 * pad[0], y + taille + 2 * pad[1]], radius=(taille + 2 * pad[1]) // 2, fill=fond)
    d.text((x + pad[0], y + pad[1] - 4), texte, font=f, fill=encre)
    return y + taille + 2 * pad[1]


def pied(img):
    """Bandeau blanc : logo, bouton « Inscris-toi », téléphone, adresse."""
    h = 300
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - h, W, H], fill=BLANC)
    d.rectangle([0, H - h, W, H - h + 10], fill=VERT)
    logo = Image.open(ICI / "logo/logo-DDS.png").convert("RGBA")
    lw = 360
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    img.paste(logo, (50, H - h + 35), logo)
    # bouton
    f = police(46, "ExtraBold")
    txt = "Inscris-toi"
    bw = int(d.textlength(txt, font=f)) + 80
    bx, by = W - bw - 50, H - h + 70
    d.rounded_rectangle([bx, by, bx + bw, by + 100], radius=50, fill=ORANGE)
    d.text((bx + 40, by + 20), txt, font=f, fill=BLANC)
    d.text((50, H - 105), TEL, font=police(40, "Bold"), fill=NOIR)
    d.text((50, H - 55), f"{ADRESSE}  ·  {SITE}", font=police(28, "Medium"), fill=(70, 70, 70))
    return img


def affiche_statut(fond="fonds/DDS_boutique_chic.jpg", haut="Ta boutique est chic.", bas="Ta vidéo aussi.", sous_avant="Ta vidéo, beaucoup moins."):
    """Affiche 1 : avant / après sur la même image (boutique chic ; ancienne version : bazin)."""
    src = Image.open(ICI / fond)
    moitie = (H - 300) // 2  # 810
    apres = remplir(src, W, moitie + 140)
    # AVANT : même image, ratée (penchée, floue, terne, sombre, bruit)
    avant = src.convert("RGB").rotate(7, resample=Image.BICUBIC, expand=False)
    avant = remplir(avant.crop((60, 60, avant.width - 60, avant.height - 60)), W, moitie)
    avant = avant.filter(ImageFilter.GaussianBlur(7))
    avant = ImageEnhance.Color(avant).enhance(0.35)
    avant = ImageEnhance.Brightness(avant).enhance(0.55)
    avant = ImageEnhance.Contrast(avant).enhance(0.7)
    bruit = Image.effect_noise((W, moitie), 40).convert("RGB")
    avant = Image.blend(avant, bruit, 0.12)

    img = Image.new("RGBA", (W, H), NOIR)
    img.paste(avant, (0, 0))
    img.paste(apres.crop((0, 140, W, 140 + moitie)), (0, moitie))
    img = degrade(img, 0, 420, 200, 0)
    img = degrade(img, moitie, moitie + 200, 150, 0)
    img = degrade(img, H - 300 - 330, H - 300, 0, 210)
    d = ImageDraw.Draw(img)
    pastille(d, 60, 60, TAG)
    y = titre(d, 60, 170, haut, 92)
    if sous_avant:
        titre(d, 60, y + 10, sous_avant, 60, couleur=(225, 225, 225), poids="Bold")
    pastille(d, 60, moitie - 110, "AVANT", 36, fond=(60, 60, 60), encre=BLANC)
    d.rectangle([0, moitie - 6, W, moitie + 6], fill=VERT)
    pastille(d, 60, moitie + 50, "APRÈS LA FORMATION", 36, fond=VERT)
    titre(d, 60, H - 300 - 150, bas, 92, couleur=BLANC)
    return pied(img.convert("RGB"))


def affiche_mariage():
    """Affiche 3 : « Tout le mariage, zéro montage »."""
    img = remplir(Image.open(ICI / "fonds/DDS_mariage_pov.jpg"), W, H).convert("RGBA")
    img = degrade(img, 0, 900, 225, 0)
    d = ImageDraw.Draw(img)
    pastille(d, 60, 60, TAG)
    y = titre(d, 60, 180, "POV : t'as filmé tout le mariage.", 104)
    titre(d, 60, y + 30, "Le montage, ça s'apprend.", 64, couleur=VERT, poids="Bold")
    return pied(img.convert("RGB"))


def affiche_classe(fond, ligne1, ligne2, sous=None):
    img = remplir(Image.open(ICI / fond), W, H).convert("RGBA")
    img = degrade(img, 0, 820, 235, 0)
    d = ImageDraw.Draw(img)
    pastille(d, 60, 60, TAG)
    y = titre(d, 60, 180, ligne1, 96)
    y = titre(d, 60, y + 20, ligne2, 66, couleur=VERT, poids="Bold")
    if sous:
        titre(d, 60, y + 20, sous, 38, poids="SemiBold")
    return pied(img.convert("RGB"))


def affiche_studio():
    """Affiche 2 : la vraie salle habillée en studio de montage."""
    return affiche_classe("fonds/DDS_classe_studio.jpg", "Ton téléphone, c'est déjà un studio.",
                          "Le montage, ça s'apprend ici.")


def affiche_tailleur():
    """Affiche 4 : exercice du jour (à confirmer par le client)."""
    return affiche_classe("fonds/DDS_classe_tailleur.jpg", "Exercice du jour : filmer le tailleur.",
                          "Puis le monter.", "70 % pratique · Débutants acceptés")


def affiche_metier():
    """Affiche 5 : reconversion, sans promesse de revenu."""
    return affiche_classe("fonds/DDS_classe_metier.jpg", "Monteur, c'est un métier.",
                          "Ça s'apprend.", "Cinéma & VFX · En ligne ou en présentiel")


def affiche_evenement(fond, ligne1, ligne2):
    img = remplir(Image.open(ICI / fond), W, H).convert("RGBA")
    img = degrade(img, 0, 900, 235, 0)
    d = ImageDraw.Draw(img)
    pastille(d, 60, 60, TAG)
    y = titre(d, 60, 180, ligne1, 96)
    titre(d, 60, y + 25, ligne2, 64, couleur=VERT, poids="Bold")
    return pied(img.convert("RGB"))


def affiche_conference():
    """Affiche 3 : gala / conférence d'entreprise (remplace le mariage)."""
    return affiche_evenement("fonds/DDS_conference_entreprise.jpg", "POV : t'as filmé toute la conférence.",
                             "Montage attendu ce soir.")


def affiche_forum():
    """Affiche 6 : forum institutionnel (sans parti, sans drapeau, sans vraie personnalité)."""
    return affiche_evenement("fonds/DDS_forum_officiel.jpg", "On t'a confié la captation du forum.",
                             "Le montage, tu gères ?")


AFFICHES = {
    "01_boutique": (affiche_statut, "fonds/DDS_boutique_chic.jpg"),
    "02_studio": (affiche_studio, "fonds/DDS_classe_studio.jpg"),
    "03_conference": (affiche_conference, "fonds/DDS_conference_entreprise.jpg"),
    "04_tailleur": (affiche_tailleur, "fonds/DDS_classe_tailleur.jpg"),
    "05_metier": (affiche_metier, "fonds/DDS_classe_metier.jpg"),
    "06_forum": (affiche_forum, "fonds/DDS_forum_officiel.jpg"),
}

if __name__ == "__main__":
    noms = sys.argv[1:] or list(AFFICHES)
    (ICI / "affiches").mkdir(exist_ok=True)
    for n in noms:
        fn, fond = AFFICHES[n]
        if not (ICI / fond).exists():
            print(f"… {n} : fond absent ({fond})")
            continue
        out = ICI / f"affiches/DDS_{n}.png"
        fn().save(out)
        print(f"✔ {out.relative_to(ICI.parent.parent.parent)}")
