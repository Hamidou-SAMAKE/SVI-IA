"""SAM : client vocal du serveur vocal interactif.

Enchainement : micro -> reduction de bruit -> Whisper (voix vers texte)
-> Rasa (comprehension et reponse) -> gTTS (texte vers voix) -> haut-parleur.
"""

import os
import queue
import tempfile
import threading
import time
import webbrowser

import customtkinter as ctk
import noisereduce as nr
import numpy as np
import pygame
import requests
import sounddevice as sd
import whisper
from gtts import gTTS
from scipy.signal import resample


class Config:
    """Reglages, modifiables par variables d'environnement."""

    RASA_URL = os.getenv("SAM_RASA_URL", "http://localhost:5005/webhooks/rest/webhook")
    WHISPER_MODEL = os.getenv("SAM_WHISPER_MODEL", "base")
    DURATION = int(os.getenv("SAM_DUREE", "5"))  # secondes d'enregistrement
    MIC_RATE = 44100  # frequence native de la plupart des micros
    SAMPLE_RATE = 16000  # frequence attendue par Whisper

    # Contexte donne a Whisper pour mieux reconnaitre les noms propres
    # et le vocabulaire bancaire.
    MOTS_CLES = "Solde, virement, banque, Marième, Issa, Salomon, Mali, Barça, Hamidou."


class SAMBrain:
    """Traitement audio, transcription, dialogue et synthese vocale."""

    def __init__(self):
        print(f"Chargement de Whisper ({Config.WHISPER_MODEL})...")
        self.model = whisper.load_model(Config.WHISPER_MODEL)
        pygame.mixer.init()

    def record(self):
        """Enregistre le micro et renvoie le signal brut (mono, 44,1 kHz)."""
        recording = sd.rec(
            int(Config.DURATION * Config.MIC_RATE),
            samplerate=Config.MIC_RATE,
            channels=1,
        )
        sd.wait()
        return recording.flatten()

    def clean(self, audio):
        """Passe le signal a 16 kHz puis reduit le bruit de fond."""
        n = int(len(audio) * Config.SAMPLE_RATE / Config.MIC_RATE)
        audio = resample(audio, n)
        return nr.reduce_noise(y=audio, sr=Config.SAMPLE_RATE).astype(np.float32)

    def get_text(self, audio):
        """Transcrit le signal. Renvoie une chaine vide si rien n'est reconnu."""
        result = self.model.transcribe(
            audio, language="fr", fp16=False, initial_prompt=Config.MOTS_CLES
        )
        return result["text"].strip()

    def ask_rasa(self, text):
        """Envoie le texte a Rasa et renvoie la reponse de l'assistant."""
        try:
            response = requests.post(
                Config.RASA_URL, json={"sender": "user", "message": text}, timeout=15
            )
            response.raise_for_status()
        except requests.ConnectionError:
            return "Le serveur Rasa est éteint."
        except requests.RequestException as e:
            print(f"Erreur Rasa : {e}")
            return "Erreur : le serveur Rasa ne répond pas correctement."
        messages = [m["text"] for m in response.json() if "text" in m]
        return " ".join(messages) or "Pouvez-vous répéter ? Je n'ai pas bien compris."

    def say(self, text):
        """Lit le texte a voix haute (gTTS a besoin d'Internet)."""
        fd, filename = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        try:
            gTTS(text=text, lang="fr").save(filename)
            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            pygame.mixer.music.unload()
        finally:
            os.remove(filename)


class App(ctk.CTk):
    """Fenetre principale."""

    def __init__(self, brain):
        super().__init__()
        self.brain = brain
        self.title("SAM AI")
        self.geometry("500x600")

        ctk.CTkLabel(self, text="SAM ASSISTANT", font=("Arial", 24, "bold")).pack(pady=20)
        self.text_display = ctk.CTkTextbox(self, width=400, height=200)
        self.text_display.pack(pady=10)
        self.status = ctk.CTkLabel(self, text="Prêt", text_color="green", wraplength=400)
        self.status.pack(pady=10)
        self.btn = ctk.CTkButton(self, text="PARLER", command=self.start_process)
        self.btn.pack(pady=20)

        self.updates = queue.Queue()
        self.apply_updates()

    # Tkinter n'accepte les modifications que depuis son propre thread :
    # le thread de travail depose ses mises a jour dans une file, et la
    # fenetre la vide toutes les 50 ms.
    def apply_updates(self):
        while not self.updates.empty():
            self.updates.get()()
        self.after(50, self.apply_updates)

    def set_status(self, text, color):
        self.updates.put(lambda: self.status.configure(text=text, text_color=color))

    def display_message(self, sender, message):
        def write():
            self.text_display.insert("end", f"{sender} : {message}\n\n")
            self.text_display.see("end")

        self.updates.put(write)

    def start_process(self):
        self.btn.configure(state="disabled")  # evite deux enregistrements simultanes
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        try:
            self.process()
            self.set_status("Prêt", "green")
        except Exception as e:  # micro absent, pas d'Internet, etc.
            print(f"Erreur : {e!r}")
            self.set_status(f"Erreur : {e}", "red")
        finally:
            self.updates.put(lambda: self.btn.configure(state="normal"))

    def process(self):
        self.set_status("Écoute...", "red")
        audio = self.brain.record()

        self.set_status("Transcription...", "orange")
        user_text = self.brain.get_text(self.brain.clean(audio))
        if not user_text:
            self.display_message("SAM", "Je n'ai rien entendu.")
            return
        self.display_message("Vous", user_text)

        self.set_status("Analyse...", "purple")
        response = self.brain.ask_rasa(user_text)
        self.display_message("SAM", response)

        if "Google" in response:
            webbrowser.open("https://www.google.com")
        elif "YouTube" in response:
            webbrowser.open("https://www.youtube.com")

        self.set_status("SAM répond...", "blue")
        self.brain.say(response)


if __name__ == "__main__":
    App(SAMBrain()).mainloop()
