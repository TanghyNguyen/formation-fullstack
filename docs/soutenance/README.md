# Soutenance CDA

Ce dossier prépare l'oral : le diaporama (25 diapositives, notes du présentateur) se régénère ici. Les fiches de préparation ne sont pas encore rédigées.

## Générer le diaporama

Le venv est Python 3.14, dans `docs/soutenance/outils/.venv` :

```bash
python3.14 -m venv docs/soutenance/outils/.venv
docs/soutenance/outils/.venv/bin/pip install -r docs/soutenance/outils/requirements.txt
docs/soutenance/outils/.venv/bin/python docs/soutenance/outils/build_deck.py
```

La commande écrit le `.pptx`, puis LibreOffice (profil `/tmp/lo-soutenance`, délai 180 s) le convertit en `.odp` et en PDF. Chaque page du PDF est rendue en PNG pour le contrôle visuel.

Le nom sur la diapositive de titre vient de `docs/dossier-pro/candidat.local.json` (`prenom`, `nom_usage`) s'il existe. Ce fichier n'est pas commité. Sans lui, la diapositive affiche « Candidat ».

## Fichiers de sortie

Dans `docs/soutenance/dist/` (ignoré par Git) :

- `soutenance-cda.pptx`
- `soutenance-cda.odp`
- `soutenance-cda.pdf`

Les PNG de contrôle sont dans `docs/soutenance/dist/slides/`.

## Répétition

L'exposé dure 35 minutes, sans la démonstration. La démonstration dure 10 minutes. Les prochaines étapes (baseline Neon, variables Upstash, recettes manuelles, maquettes, déploiement après une CI verte) ne sont pas faites : ne pas les présenter comme du travail terminé.
