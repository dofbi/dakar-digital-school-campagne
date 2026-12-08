# Dakar Digital School · Campagne « Formation montage CapCut »

Éléments graphiques, vidéo et animation de la campagne publicitaire de **Dakar Digital School** (Mermoz, Dakar) pour sa formation au montage vidéo sur CapCut. Formats verticaux 9:16 (1080×1920), pour TikTok, Instagram et les statuts WhatsApp.

> CapCut est cité comme outil de la formation. Dakar Digital School n'est pas partenaire de CapCut.

## Livrable principal
- `montage/DDS_montage_v2_Jessica.mp4` : spot de 24 s, avec voix off.
- `montage/DDS_montage_24s.mp4` : même spot, sans voix.
- `montage/DDS_voix_v2_Jessica.mp3` : voix off seule.

## Contenu
| Dossier | Ce qu'il contient |
|---|---|
| `affiches/` | 6 affiches et 3 stories avec appel à l'action (QR, « pratique dès le 1er cours », appel). PNG 9:16 |
| `storyboard/` | Planche et images 9:16 de chaque plan du spot (P1 à P8) |
| `fonds/` | Images de fond générées (classe, boutique, mariage, forum…) |
| `clips/` | Clips vidéo du spot (P1, P2, P4–P7), générés avec Google Flow (360p) |
| `motion/` | Intro de 1,5 s (carte d'Afrique, onde sur Dakar) et outro de 4 s (logo, bouton « Inscris-toi », QR), avec leurs images finales |
| `incrustations/` | Incrustations animées par plan. `P#.mov` = ProRes 4444 avec transparence (calque CapCut). `P#_magenta.mp4` = fond #FF00FF pour l'incrustation par chroma key. `animatique.mp4` = animatique de 24 s |
| `voix/` | Répliques de la voix off (`V1`–`V8`) et essais de voix (`essais/`) |
| `logo/` | Logo Dakar Digital School et icône CapCut (Wikimedia Commons, CC0) |
| `photos/` | Photos de référence fournies par l'école (salle, kakémono) |
| `fonts/` | DM Sans (SIL Open Font License) |

## Charte
- Vert `#94C11F`, noir, orange `#EA5B0C` (site : `#F86011`).
- Police DM Sans.
- Contact : 33 860 92 92 · 76 963 80 09 · dakardigitalschool.com/inscription

## Scripts (Python 3, Pillow, numpy, ffmpeg)
Les images et vidéos se régénèrent avec ces scripts.

| Script | Rôle |
|---|---|
| `composer.py` | Affiches et stories |
| `storyboard.py` | Images du storyboard |
| `motion.py` | Intro et outro animées |
| `incrustations.py` | Incrustations animées et animatique |
| `montage.py` | Montage final du spot |
| `voix_tts.py` | Voix off ElevenLabs et mixage. La clé est lue dans `ELEVENLABS_API_KEY` ou `~/.config/elevenlabs.env`, elle n'est pas dans le dépôt |

- Le texte de la voix off est dans `voix.md`.
- L'état du projet et les choix sont dans `brief.md`.

## Mentions
- Images et clips générés par IA (Google Flow, Nano Banana), puis composés et montés par script.
- **Voix off** : ElevenLabs, voix « Jessica », générée avec un compte gratuit. Avant toute diffusion commerciale, il faut la régénérer avec une offre payante.
- Logo, photos et marque « Dakar Digital School » : propriété de Dakar Digital School.
