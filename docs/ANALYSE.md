# Analyse technique

Ce document décrit l'état du projet d'origine (décembre 2025) et les corrections apportées dans ce dépôt.

## Choix techniques

| Étape | Outil | Remarque |
|---|---|---|
| Capture | `sounddevice` | Mono, 44,1 kHz, 5 secondes |
| Prétraitement | `scipy`, `noisereduce` | Passage à 16 kHz, puis réduction du bruit |
| Transcription | Whisper `base` | Une liste de mots clés aide à reconnaître les noms propres |
| Intention et entités | Rasa, `DIETClassifier` | Entraîné sur `rasa/data/nlu.yml` |
| Dialogue | Rasa, `RulePolicy` | Une règle par intention |
| Synthèse vocale | gTTS et `pygame` | Service en ligne de Google |

Le serveur et le client sont séparés parce que leurs dépendances sont incompatibles : Rasa 3.6 impose d'anciennes versions de Python, NumPy et TensorFlow.

## Problèmes trouvés et corrections

### Assistant Rasa

| Problème | Effet constaté | Correction |
|---|---|---|
| `ouvrir_google`, `ouvrir_youtube` et `demander_renseignements_bancaires` n'avaient aucun exemple | « lance youtube » recevait « Bonjour ! » | Exemples ajoutés |
| `envoyer_message` et `passer_appel` étaient décrits par des histoires sans l'entité `recipient` | « appelle Pierre » était bien reconnu, mais SAM répondait qu'il n'avait pas compris | Histoires remplacées par des règles |
| `dire_au_revoir` était absent du domaine | Avertissements à l'entraînement | Intention déclarée |
| Aucun seuil de confiance | Une question sur la recette d'un gâteau déclenchait « Votre carte a été bloquée » | `FallbackClassifier` et intention `hors_sujet` |
| Modèles fournis antérieurs aux dernières données | Ils ne connaissent pas `dire_au_revoir` | Modèle réentraîné par script |

`ResponseSelector` et `MemoizationPolicy` ne servaient plus à rien et ont été retirés. La graine aléatoire est fixée pour rendre l'entraînement reproductible.

### Client vocal

| Problème | Correction |
|---|---|
| Un silence envoyait « ... » à Rasa, qui répondait « Bonjour ! » | SAM indique qu'il n'a rien entendu |
| Plusieurs clics lançaient plusieurs enregistrements | Bouton désactivé pendant le traitement |
| L'interface était modifiée depuis un autre thread | Mises à jour transmises par une file d'attente |
| Une erreur de micro ou de réseau bloquait l'interface | Erreur affichée, bouton réactivé |
| Toute erreur Rasa affichait « serveur éteint » et la requête n'avait pas de délai maximal | Erreurs distinguées, délai de 15 secondes |
| Seul le premier message de Rasa était lu | Tous les messages sont lus |
| Whisper lisait un fichier, ce qui exigeait FFmpeg | Signal transmis directement en mémoire |

## Fichiers non repris

- `venv_linux/` : environnement virtuel vide et lié à l'ancienne machine.
- `models/` et `.rasa/` : fichiers générés, recréés par `scripts/train_rasa.sh`.
- `input.wav`, `input_clean.wav` : enregistrements de voix.
- `test.wav` : extrait d'un morceau de musique du commerce.
- `transformers_final.py` : fichier vide.

## Pistes d'amélioration

1. Utiliser l'entité `recipient` et le montant dans les réponses, avec une confirmation avant un virement.
2. Ajouter des actions Rasa reliées à une base de données de test.
3. Arrêter l'enregistrement à la fin de la phrase (détection d'activité vocale).
4. Remplacer gTTS par une synthèse vocale locale pour fonctionner sans Internet.
5. Enrichir les données d'entraînement avec de vraies transcriptions Whisper.
