"""Verifie que chaque phrase obtient la bonne reponse.

Les phrases ne figurent pas dans les donnees d'entrainement.
Usage : .venv-rasa/bin/python tests/test_dialogues.py
"""

import asyncio
import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("RASA_TELEMETRY_ENABLED", "false")
os.environ.setdefault("SQLALCHEMY_SILENCE_UBER_WARNING", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
warnings.filterwarnings("ignore")

import structlog
from rasa.core.agent import Agent

structlog.configure(wrapper_class=structlog.make_filtering_bound_logger(logging.ERROR))

MODELE = Path(__file__).parent.parent / "rasa" / "models" / "sam.tar.gz"

CAS = [
    ("bonjour sam", "Bonjour"),
    ("quel est mon solde", "solde actuel"),
    ("je veux faire un virement de 100 euros", "transfert de fonds"),
    ("envoie de l'argent à Paul", "transfert de fonds"),
    ("envoie un message à Paul", "message a été rédigé"),
    ("appelle Pierre", "je lance l'appel"),
    ("j'ai perdu ma carte", "carte a été bloquée"),
    ("je voudrais des renseignements bancaires", "votre solde ou bloquer"),
    ("parle-moi du mali", "Le Mali"),
    ("tu penses quoi du barça", "meilleur club"),
    ("dis-moi qui est issa", "jumeau"),
    ("ouvre google s'il te plaît", "Google"),
    ("lance youtube", "YouTube"),
    ("raconte moi la météo de demain", "pas bien compris"),
    ("quelle est la recette du gâteau au chocolat", "pas bien compris"),
    ("au revoir et merci", "Au revoir"),
]


async def main():
    agent = Agent.load(str(MODELE))
    echecs = 0
    # Une seule conversation : les reponses doivent rester justes au fil des tours.
    for phrase, attendu in CAS:
        messages = await agent.handle_text(phrase, sender_id="test")
        reponse = " ".join(m.get("text", "") for m in messages)
        ok = attendu in reponse
        echecs += not ok
        print(f"{'OK   ' if ok else 'ECHEC'} {phrase!r} -> {reponse!r}")
    print(f"\n{len(CAS) - echecs}/{len(CAS)} reussis")
    return echecs


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
