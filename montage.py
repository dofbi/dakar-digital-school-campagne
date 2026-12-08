#!/usr/bin/env python3
"""Montage final DDS (24 s, 9:16) : clips Flow (clips/P#.mp4) + incrustations + intro/outro motion.

Sortie : montage/DDS_montage_24s.mp4 (1080×1920, 30 i/s, ambiance des clips, sans musique ;
la musique est ajoutée par l'utilisateur dans CapCut).
Usage : PYTHONPATH=<dossier qrcode> python3 montage.py
"""
import subprocess
from pathlib import Path

from PIL import Image

import composer as C
import incrustations as I
import motion as M

ICI = Path(__file__).resolve().parent
W, H, FPS = I.W, I.H, I.FPS
# plan -> début dans le clip (s) ; P1 dégradé pour l'effet « vidéo ratée »
DEBUT = {"P1": 0.4, "P2": 0.3, "P4": 0.3, "P5": 0.3, "P6": 0.4, "P7": 0.3}
RATE = "scale=1300:2310,rotate=0.07:c=black,crop=1080:1920,eq=saturation=0.45:brightness=-0.09:contrast=0.85,gblur=sigma=2"


def frames(pid, duree):
    vf = f"fps={FPS},scale={W}:{H}:flags=lanczos"
    if pid == "P1":
        vf += "," + RATE
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(DEBUT[pid]), "-t", str(duree), "-i", str(ICI / f"clips/{pid}.mp4"),
           "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    taille = W * H * 3
    dernier = None
    for _ in range(int(round(duree * FPS))):
        buf = p.stdout.read(taille)
        if len(buf) == taille:
            dernier = Image.frombytes("RGB", (W, H), buf)
        yield dernier  # si le clip est un peu court : on fige la dernière image
    p.stdout.close()
    p.wait()


def video(sortie):
    p = I.ffmpeg(sortie, False)
    for pid, duree, fn, fond in I.PLANS:
        total = int(round(duree * FPS))
        if fond in ("intro", "outro"):
            f = M.intro_frame if fond == "intro" else M.outro_frame
            for n in range(total):
                p.stdin.write(f(n, total).convert("RGB").tobytes())
            continue
        for n, im in enumerate(frames(pid, duree)):
            img = C.degrade(im.convert("RGBA"), 0, 700, 170, 0)
            img.alpha_composite(fn(n / FPS))
            p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close()
    p.wait()


def audio(video_muette, sortie):
    """Ambiance des clips, silence sur intro/outro, mixée bas pour laisser la place à la musique."""
    entrees, filtres, labels = [], [], []
    k = 0
    for pid, duree, fn, fond in I.PLANS:
        if fn is None:
            filtres.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={duree}[a{len(labels)}]")
        else:
            entrees += ["-i", str(ICI / f"clips/{pid}.mp4")]
            k += 1
            filtres.append(f"[{k}:a]atrim=start={DEBUT[pid]}:duration={duree},asetpts=PTS-STARTPTS,"
                           f"aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={duree},volume=0.6[a{len(labels)}]")
        labels.append(f"[a{len(labels)}]")
    fc = ";".join(filtres) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=0:a=1[a]"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video_muette)] + entrees + [
        "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
        "-shortest", str(sortie)]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    out = ICI / "montage"
    out.mkdir(exist_ok=True)
    muette = out / "_muette.mp4"
    video(muette)
    audio(muette, out / "DDS_montage_24s.mp4")
    muette.unlink()
    print("✔ montage/DDS_montage_24s.mp4")
