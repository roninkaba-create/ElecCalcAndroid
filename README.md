# ElecCalc Android

Prototype mobile de dimensionnement electrique en Python, Kivy et KivyMD. Le moteur de calcul est separe de l'interface et des donnees.

## Demarrage sur PC

Python 3.11 ou plus recent est requis.

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
python main.py
```

Le premier ecran charge l'etude de cas « Usine mecanique ». Vous pouvez modifier les caracteristiques du projet, ajouter des recepteurs, sauvegarder ou recharger un fichier JSON. Les autres ecrans calculent l'eclairage, les puissances TGBT, les sections de cable et le bilan de puissance. La synthese peut etre exportee en PDF ou Excel.

## Organisation

- `core/` : fonctions de calcul et modeles Python, sans dependance a Kivy.
- `data/` : fichiers JSON d'abaques, catalogue et stockage local.
- `ui/` : ecrans KivyMD, navigation et composants visuels.
- `exports/` : generation des rapports PDF et Excel.
- `tests/` : tests unitaires des formules et du stockage JSON.

## Compilation Android avec GitHub Actions

Le workflow [`android.yml`](./.github/workflows/android.yml) compile l'APK sur un runner Ubuntu et le publie comme artefact GitHub Actions. Aucun environnement Linux/WSL local n'est necessaire.

1. Placer ce dossier dans un depot GitHub et pousser une branche.
2. Le workflow s'execute lors d'un push/PR, ou manuellement depuis l'onglet **Actions** avec **Build Android APK** > **Run workflow**.
3. Ouvrir l'execution terminee et telecharger l'artefact `eleccalc-debug-apk`.

Le workflow utilise Python 3.12 et python-for-android `master`, puis execute les tests avant la compilation. L'APK genere est un build debug. La compilation Android elle-meme doit etre confirmee lors du premier lancement du workflow, car les dependances Python Android sont construites sur le runner.

Pour compiler localement, Buildozer doit etre execute sous Linux, macOS ou WSL2. Voir la [documentation Buildozer](https://buildozer.readthedocs.io/en/latest/installation/).

## Limites techniques et normes

Ce depot constitue un prototype logiciel, pas un outil certifie de conception ou de validation d'installation. Les donnees de courant admissible, facteurs et valeurs de transformateur actuellement fournies sont des valeurs de depistage indicatives; elles ne constituent pas une reproduction verifiee des tableaux officiels UTE C 15-105, NF C 15-100 ou IEC 60364. Les resultats de section, Icc, Lmax, compensation et conformite doivent etre controles par un professionnel qualifie a partir des normes en vigueur, des caracteristiques reelles de pose et des donnees constructeur. La selectivite, la filiation et les protections des personnes ne sont pas validees par le prototype.

Avant toute utilisation de chantier, remplacer les donnees de depistage dans `data/` par les tables normatives autorisees et faire valider les formules ainsi que les cas limites. Ne pas utiliser les resultats indicatifs comme prescription d'installation.
