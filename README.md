# Médias de jeu — skill pour Claude Code

> Textures tuilables, bruitages, sprites, musiques et courtes vidéos d'un jeu, produits par du code reproductible (gratuit) ou par un service d'IA, avec un manifeste de chaque asset.

Produit et organise les médias d'un jeu vidéo — images, sprites, textures tuilables, normal maps, effets sonores, musiques d'ambiance, courtes vidéos et animations — par génération procédurale gratuite (Python, ffmpeg) ou via des services d'IA d'image/son/vidéo. À utiliser pour tout asset de jeu, sprite sheet, tileset, texture, bruitage, son, musique, trailer, cinématique courte ou intégration d'assets dans Godot, Unity, Phaser ou un jeu web.

Une skill est un dossier avec un fichier `SKILL.md` que Claude Code charge tout seul quand votre demande correspond à sa description (ou quand vous tapez `/medias-jeu`). Celle-ci fait partie des skills que j'utilise tous les jours ; elles sont présentées dans mon manuel gratuit **« Claude Code, l'atelier bien réglé »**, dans la [Bibliothèque de mon portfolio](https://gillesportefolio.vercel.app/bibliotheques).

## Installer

Le dossier de la skill doit s'appeler `medias-jeu` :

```powershell
# Windows (PowerShell)
git clone https://github.com/Gillesto66/skill-medias-jeu "$env:USERPROFILE\.claude\skills\medias-jeu"
```

```bash
# macOS / Linux
git clone https://github.com/Gillesto66/skill-medias-jeu ~/.claude/skills/medias-jeu
```

Dans une session déjà ouverte, tapez `/reload-skills` ; sinon redémarrez Claude Code. `/skills` doit maintenant lister `medias-jeu`.

Pour un seul projet, clonez-la plutôt dans `.claude/skills/medias-jeu` à la racine du projet (et versionnez-la avec lui).

## Dépendances

`pip install numpy pillow` ; `ffmpeg` pour les sons et vidéos.

## Exemple de demande

```
Génère 3 variantes de bruitage de saut et une texture de pierre tuilable 512 px avec sa normal map pour mon jeu Godot.
```

## Contenu

```
  SKILL.md
  scripts/sfx_gen.py
  scripts/texture_gen.py
  README.md
  LICENSE
```

## Licence

MIT, © 2026 Gilles MEDENOU. Signalez un problème ou proposez une amélioration dans les *issues* du dépôt.
