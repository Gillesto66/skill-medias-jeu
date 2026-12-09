---
name: medias-jeu
description: Produit et organise les médias d'un jeu vidéo — images, sprites, textures tuilables, normal maps, effets sonores, musiques d'ambiance, courtes vidéos et animations — par génération procédurale gratuite (Python, ffmpeg) ou via des services d'IA d'image/son/vidéo. À utiliser pour tout asset de jeu, sprite sheet, tileset, texture, bruitage, son, musique, trailer, cinématique courte ou intégration d'assets dans Godot, Unity, Phaser ou un jeu web.
when_to_use: Déclencheurs typiques — asset, sprite, texture, tileset, image du jeu, icône, bruitage, effet sonore, son, musique, vidéo courte, trailer, animation, normal map, Godot, Unity, Phaser, pixel art
---

# Médias de jeu — pipeline reproductible

Claude ne « dessine » pas d'image ni ne « joue » de son lui-même : il **écrit et lance du code** qui les fabrique, ou **pilote un service** qui les génère. Toujours dire clairement laquelle des deux voies est utilisée et ce qu'elle coûte.

## 0. Guide de style et manifeste (avant le premier asset)
Créer/lire `assets/STYLE.md` : genre, vue (top-down, side, iso), résolution de base (ex. 16 px, 32 px, HD), palette (6-16 couleurs hex), ambiance sonore, références.
Créer/lire `assets/manifest.json` : une entrée par asset `{id, type, fichier, taille, format, source (procédural/IA/fait main), outil, seed, prompt, licence, statut}`. Chaque asset produit y est ajouté. Rien n'est « perdu » ni non traçable.

## 1. Choisir la voie par type d'asset (du gratuit au payant)
| Besoin | Voie gratuite par défaut | Voie IA (si l'utilisateur l'accepte) |
|---|---|---|
| Textures tuilables (sol, pierre, bois, eau, lave…) | `python ${CLAUDE_SKILL_DIR}/scripts/texture_gen.py --type pierre --size 512 --normal --out assets/textures/pierre.png` | Générateur d'images IA avec « seamless texture » dans le prompt, puis vérification du raccord |
| Bruitages (saut, pièce, laser, explosion, dégât, power-up, clic, pas) | `python ${CLAUDE_SKILL_DIR}/scripts/sfx_gen.py --preset saut --variants 3 --out-dir assets/sons/` | Service de sound design IA (souvent payant) |
| Sprites, personnages, icônes | Pixel art en code (Pillow, grille + palette du STYLE.md) ou SVG | Service d'images IA ; plugins spécialisés (SpriteCook, sprite-gen…) |
| Musique d'ambiance | Boucles synthétisées (numpy) ou MIDI + soundfont libre | Service de musique IA |
| Vidéo courte / trailer | ffmpeg (images + sons + texte), HyperFrames (HTML → MP4) | Services vidéo IA (Runway, etc.) |
Avant toute voie payante : annoncer le service, le coût estimé et demander confirmation. Ne jamais écrire une clé API dans le code : variable d'environnement ou fichier `.env` non versionné.

## 2. Normes techniques
- Images : PNG (pixel art, transparence) ou WebP ; tailles en puissances de 2 (64, 128, 256, 512, 1024) pour les textures 3D ; pixel art mis à l'échelle en « plus proche voisin » uniquement.
- Sprite sheets : cases de taille fixe, marge de 1-2 px, ordre des animations documenté (idle, marche, saut…), fichier JSON des cadres.
- Sons : WAV pour le travail, OGG pour le jeu (`ffmpeg -i x.wav -c:a libvorbis -q:a 5 x.ogg`) ; crête ≤ -1 dBFS ; fondus de début/fin sans clic ; 2-5 variantes pour les sons répétitifs (pas, coups).
- Musique : boucle sans couture (même niveau et même phase au début et à la fin), -16 LUFS environ.
- Vidéo : MP4 H.264 + AAC, 1080p ou 720p, 30 ou 60 i/s ; version courte verticale 9:16 pour les réseaux si utile.

## 3. Contrôle qualité (obligatoire)
- Textures : générer une planche 2×2 de la texture pour vérifier l'absence de couture, et l'examiner visuellement (Read sur l'image).
- Cohérence : planche contact de tous les sprites d'une même famille côte à côte ; vérifier palette et échelle.
- Sons : vérifier durée, crête et absence de silence/clic (analyse numpy) ; lister les fichiers produits.
- Intégration : importer dans le moteur (Godot `res://assets/...`, Unity `Assets/...`, Phaser `this.load.image`) et lancer une scène de test.

## 4. Licences et droits
Noter la licence de chaque asset dans le manifeste. Ne pas imiter un personnage, un logo ou une œuvre protégés existants. Pour les assets IA, vérifier les conditions d'utilisation commerciale du service choisi.

## 5. Livrable
Dossier `assets/` rangé par type, `manifest.json` à jour, `STYLE.md`, planches de contrôle, et les commandes exactes pour régénérer chaque asset (seed, prompt, paramètres).
