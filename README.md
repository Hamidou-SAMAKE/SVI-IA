# SAM, serveur vocal interactif en français

SAM est un assistant vocal de démonstration pour un service bancaire. L'utilisateur parle dans son micro, SAM transcrit la phrase, comprend la demande et répond à voix haute.

Projet académique de la classe INGC2 (Data Engineering et IA), ESMT Dakar, année 2025-2026.

![Interface de SAM](docs/interface.png)

> Les opérations bancaires sont simulées : le solde est fictif, aucun virement, appel, message ou blocage de carte n'est réellement effectué.

## Fonctionnement

```mermaid
flowchart LR
    A[Micro<br>5 secondes] --> B[Réduction de bruit<br>noisereduce]
    B --> C[Voix vers texte<br>Whisper]
    C -- HTTP --> D[Compréhension et réponse<br>Rasa]
    D -- HTTP --> E[Texte vers voix<br>gTTS]
    E --> F[Haut-parleur]
```

Le projet comporte deux programmes séparés, chacun avec son environnement Python :

| Programme | Rôle | Environnement |
|---|---|---|
| Serveur Rasa (`rasa/`) | Reconnaît l'intention et choisit la réponse | Linux ou WSL, Python 3.10 |
| Client vocal (`client/`) | Interface, micro, Whisper, synthèse vocale | Windows ou Linux, Python 3.10 à 3.12 |

## Installation

Les environnements virtuels ne sont pas dans le dépôt : les scripts les recréent.

```bash
git clone https://github.com/Hamidou-SAMAKE/SVI-IA.git
cd SVI-IA
```

### 1. Serveur Rasa (Linux ou WSL)

```bash
sudo apt install python3-venv
bash scripts/setup_rasa.sh
```

Le script crée `.venv-rasa`, installe Rasa et entraîne le modèle. Si Python 3.10 est absent, il le télécharge sans modifier le Python du système.

### 2. Client vocal

Windows, dans PowerShell, avec [Python 3.10](https://www.python.org/downloads/) installé :

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_client.ps1
```

Linux :

```bash
sudo apt install python3-venv python3-tk libportaudio2
bash scripts/setup_client.sh
```

L'installation télécharge PyTorch, qui pèse plusieurs gigaoctets sous Linux.

## Utilisation

1. Démarrer le serveur et laisser le terminal ouvert :

   ```bash
   bash scripts/run_rasa.sh
   ```

2. Lancer le client dans un autre terminal :

   ```powershell
   .\.venv-client\Scripts\python.exe client\sam_assistant.py
   ```

   Sous Linux : `.venv-client/bin/python client/sam_assistant.py`

3. Cliquer sur **PARLER** et parler pendant 5 secondes.

Le premier lancement télécharge le modèle Whisper. Internet reste ensuite nécessaire pour la synthèse vocale (gTTS).

Pour tester le serveur sans micro :

```bash
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "quel est mon solde"}'
```

### Réglages du client

| Variable d'environnement | Défaut | Effet |
|---|---|---|
| `SAM_RASA_URL` | `http://localhost:5005/webhooks/rest/webhook` | Adresse du serveur Rasa |
| `SAM_WHISPER_MODEL` | `base` | Modèle Whisper (`tiny`, `small`, `medium`...) |
| `SAM_DUREE` | `5` | Durée d'enregistrement en secondes |

## Ce que SAM comprend

| Intention | Exemple de phrase |
|---|---|
| `saluer` | « Bonjour » |
| `consulter_solde` | « Quel est mon solde ? » |
| `effectuer_virement` | « Je veux faire un virement de 100 euros » |
| `bloquer_carte` | « J'ai perdu ma carte » |
| `demander_renseignements_bancaires` | « Je voudrais des renseignements bancaires » |
| `envoyer_message` | « Envoie un message à Paul » |
| `passer_appel` | « Appelle Pierre » |
| `ouvrir_google`, `ouvrir_youtube` | « Ouvre YouTube » (ouvre le navigateur) |
| `demander_mali`, `demander_barca` | « Parle-moi du Mali » |
| `demander_issa`, `demander_salomon`, `demander_marieme` | « Qui est Issa ? » |
| `dire_au_revoir` | « Au revoir » |
| `hors_sujet` | Toute autre question : SAM répond qu'il n'a pas compris |

### Ajouter une intention

1. Ajouter des exemples de phrases dans `rasa/data/nlu.yml`.
2. Déclarer l'intention et sa réponse `utter_...` dans `rasa/domain.yml`.
3. Relier les deux dans `rasa/data/rules.yml`.
4. Réentraîner avec `bash scripts/train_rasa.sh`, puis redémarrer le serveur.

## Tests

```bash
.venv-rasa/bin/python tests/test_dialogues.py
```

Le test envoie 16 phrases absentes des données d'entraînement et vérifie les réponses. Résultat actuel : 16/16, contre 8/16 pour la version d'origine. Ce petit jeu de phrases contrôle le bon fonctionnement, il ne mesure pas la précision en conditions réelles. Détails dans [docs/ANALYSE.md](docs/ANALYSE.md).

## Structure

```text
client/        Client vocal (interface, audio, Whisper, gTTS)
rasa/          Données d'entraînement, domaine et configuration Rasa
scripts/       Installation, entraînement et démarrage
tests/         Test des réponses de l'assistant
docs/          Analyse technique et présentation du projet
```

## Limites

- Les réponses sont fixes : SAM reconnaît le destinataire d'un virement, mais ne l'utilise pas.
- Le jeu d'entraînement est petit (3 à 10 phrases par intention).
- L'enregistrement dure toujours 5 secondes, sans détection de fin de phrase.
- Le client s'utilise sur un ordinateur : SAM n'est pas relié au réseau téléphonique.
- Rasa 3.6 impose Python 3.10.

## Auteurs

Groupe 7, INGC2 2025-2026 :

- PIKBOUGOUM Faustin Félicien
- SAMAKE Hamidou
- SINARE Wendinso Salomon

Encadrant : M. DER

[Présentation du projet (PDF)](docs/presentation.pdf)
