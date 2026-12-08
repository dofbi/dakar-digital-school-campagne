#!/usr/bin/env python3
"""Voix off DDS via l'API ElevenLabs + calage sur le montage.

Clé : variable ELEVENLABS_API_KEY ou fichier ~/.config/elevenlabs.env (ELEVENLABS_API_KEY=...).
Jamais dans le dépôt.

Usage :
  python3 voix_tts.py liste                 # voix disponibles (id, nom, labels)
  python3 voix_tts.py generer <voice_id>    # voix/V*.mp3, une réplique par fichier
  python3 voix_tts.py mixer                 # montage/DDS_montage_24s_voix.mp4 + montage/DDS_voix_seule.mp3

Licence : compte gratuit = non commercial avec attribution. Pour diffuser la pub, générer sur un compte Starter.
"""
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
API = "https://api.elevenlabs.io/v1"
DUREE_TOTALE = 24.0
MODELE = "eleven_v3"  # choix 07/12 : Jessica + v3 (essai E)
# traitement « voix radio » : la voix brute sonne « téléphone » (peu de graves, médium dominant)
EQ = ("highpass=f=70,equalizer=f=130:t=q:w=1:g=5,equalizer=f=950:t=q:w=1.2:g=-3,"
      "equalizer=f=3500:t=q:w=1.5:g=2,highshelf=f=9000:g=4,"
      "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2")

# id, début (s), place disponible (s), texte
REPLIQUES = [
    ("V1", 0.0, 2.0, "Ta boutique est chic… mais ta vidéo ?"),
    ("V2", 2.0, 3.0, "Même boutique, même téléphone. Montée sur CapCut."),
    ("V3", 5.0, 1.5, "Dakar Digital School."),
    ("V4", 6.5, 3.5, "Ici, tu apprends à monter, même si tu débutes."),
    ("V5a", 10.0, 1.0, "Coupe."),
    ("V5b", 11.0, 1.0, "Colle."),
    ("V5c", 12.0, 1.0, "Cartonne !"),
    ("V6", 13.0, 4.0, "Une conférence à livrer ce soir ? Pas de panique."),
    ("V7", 16.6, 3.4, "Du tournage à l'étalonnage : soixante-dix pour cent de pratique."),
    ("V8", 20.0, 4.0, "Inscris-toi maintenant ! En ligne ou à Mermoz. Scanne le QR code."),
]


def cle():
    k = os.environ.get("ELEVENLABS_API_KEY")
    f = Path.home() / ".config/elevenlabs.env"
    if not k and f.exists():
        for l in f.read_text().splitlines():
            if l.strip().startswith("ELEVENLABS_API_KEY="):
                k = l.split("=", 1)[1].strip().strip('"').strip("'")
    if not k:
        sys.exit("✘ clé absente : mettre ELEVENLABS_API_KEY=... dans ~/.config/elevenlabs.env")
    return k


def requete(chemin, corps=None):
    req = urllib.request.Request(API + chemin, data=json.dumps(corps).encode() if corps else None,
                                 headers={"xi-api-key": cle(), "Content-Type": "application/json",
                                          "Accept": "audio/mpeg" if corps else "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"✘ HTTP {e.code} : {e.read().decode(errors='replace')[:400]}")


def liste():
    for v in json.loads(requete("/voices"))["voices"]:
        lab = ", ".join(f"{k}={x}" for k, x in (v.get("labels") or {}).items())
        print(f"{v['voice_id']}  {v['name']:<22} {v.get('category', '')}  {lab}")


def duree(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


def generer(voice_id):
    out = ICI / "voix"
    out.mkdir(exist_ok=True)
    for vid, _, place, txt in REPLIQUES:
        audio = requete(f"/text-to-speech/{voice_id}?output_format=mp3_44100_128", {
            "text": txt, "model_id": MODELE, "language_code": "fr",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True}})
        (out / f"{vid}.mp3").write_bytes(audio)
        d = duree(out / f"{vid}.mp3")
        print(f"{'✔' if d <= place * 1.15 else '⚠'} {vid} {d:.2f} s / {place} s  « {txt} »")


TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse")


def duree_utile(f):
    """Durée de la réplique sans ses silences de début et de fin."""
    o = subprocess.run(["ffmpeg", "-i", str(f), "-af", TRIM, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                       capture_output=True).stdout
    return len(o) / 32000


def calage():
    """Début réel de chaque réplique : son temps prévu, sinon juste après la précédente (écart 0,12 s).
    Accélération ≤ 1,15 si la réplique dépasse sa place."""
    plan, fin = [], -1.0
    for vid, debut, place, _ in REPLIQUES:
        d = duree_utile(ICI / f"voix/{vid}.mp3")
        tempo = min(1.15, d / place) if d > place else 1.0
        t0 = max(debut, fin + 0.12)
        fin = t0 + d / tempo
        plan.append((vid, t0, tempo, fin))
        print(f"  {vid} {t0:5.2f} → {fin:5.2f} s (×{tempo:.2f})")
    if fin > DUREE_TOTALE:
        print(f"⚠ la dernière réplique finit à {fin:.2f} s")
    return plan


def mixer():
    src = ICI / "montage/DDS_montage_24s.mp4"
    entrees, filtres, labels = ["-i", str(src)], [], []
    for i, (vid, debut, tempo, _) in enumerate(calage(), start=1):
        entrees += ["-i", str(ICI / f"voix/{vid}.mp3")]
        filtres.append(f"[{i}:a]{TRIM},atempo={tempo:.3f},"
                       f"aresample=48000,aformat=channel_layouts=stereo,adelay={int(debut * 1000)}:all=1[v{i}]")
        labels.append(f"[v{i}]")
    filtres.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,{EQ},apad=whole_dur={DUREE_TOTALE},"
                   f"loudnorm=I=-16:TP=-1.5:LRA=11[voix]")
    filtres.append("[voix]asplit=2[voixA][voixB]")
    filtres.append("[0:a]volume=0.5[amb]")
    filtres.append("[amb][voixA]amix=inputs=2:normalize=0:duration=first[mix]")
    fc = ";".join(filtres)
    out = ICI / "montage"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + entrees + [
        "-filter_complex", fc,
        "-map", "0:v", "-map", "[mix]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(DUREE_TOTALE),
        str(out / "DDS_montage_24s_voix.mp4"),
        "-map", "[voixB]", "-c:a", "libmp3lame", "-b:a", "192k", "-t", str(DUREE_TOTALE),
        str(out / "DDS_voix_seule.mp3")], check=True)
    print("✔ montage/DDS_montage_24s_voix.mp4 + montage/DDS_voix_seule.mp3")


if __name__ == "__main__":
    cmd = sys.argv[1:] or ["liste"]
    if cmd[0] == "liste":
        liste()
    elif cmd[0] == "generer" and len(cmd) > 1:
        generer(cmd[1])
    elif cmd[0] == "mixer":
        mixer()
    else:
        sys.exit(__doc__)
