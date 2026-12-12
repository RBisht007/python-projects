import datetime
import sys
import speech_recognition as sr

try:
    import win32com.client
except ImportError:
    win32com = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


class LeonEngine:
    def __init__(self, name: str = "Leon"):
        self.name = name
        self.muted = False
        self.text_mode = False
        self.voice_index = 0
        self.sapi = None
        self.tts = None
        self.voices = []

        if sys.platform.startswith("win") and win32com:
            try:
                self.sapi = win32com.client.Dispatch("SAPI.SpVoice")
                self.voices = list(self.sapi.GetVoices())
                self.sapi.Rate = 2  # Crisp & fast speaking speed
            except Exception:
                self.sapi = None

        if not self.sapi and pyttsx3:
            try:
                self.tts = pyttsx3.init()
                self.voices = self.tts.getProperty("voices") or []
                self.tts.setProperty("rate", 190)
            except Exception:
                self.tts = None

        # Fast & Adaptive Microphone Setup
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.5
        self.recognizer.non_speaking_duration = 0.35
        self.mic_available = True

        try:
            with sr.Microphone() as source:
                print("Calibrating mic (0.5s)...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
        except Exception as e:
            print(f"[Warning] Mic not found ({e}). Switching to Text Mode.")
            self.mic_available = False
            self.text_mode = True

    def speak(self, text: str) -> None:
        print(f"\n[{self.name}]: {text}")
        if self.muted:
            return

        if self.sapi:
            try:
                self.sapi.Speak(text)
                return
            except Exception:
                pass

        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
            except Exception:
                pass

    def listen(self, silent_retry: bool = False) -> str:
        if self.text_mode or not self.mic_available:
            return input("\nYou (type) > ").strip()

        try:
            with sr.Microphone() as source:
                print("\n🎤 Listening...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=8)

            command = self.recognizer.recognize_google(audio, language="en-IN")
            print(f"You: {command}")
            return command.strip()

        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            if not silent_retry:
                self.speak("I didn't catch that clearly, please repeat.")
            return ""
        except sr.RequestError:
            self.speak("Internet connection is required for voice recognition.")
            return ""
        except Exception:
            return input("\nYou (type) > ").strip()

    def ask(self, question: str) -> str:
        self.speak(question)
        reply = self.listen(silent_retry=False)
        if not reply and not self.text_mode and self.mic_available:
            reply = self.listen(silent_retry=True)
        return reply

    def greet(self) -> None:
        hour = datetime.datetime.now().hour
        period = "Good morning" if hour < 12 else ("Good afternoon" if hour < 17 else "Good evening")
        self.speak(f"{period}! {self.name} is ready. Tell me what you need!")

    def set_input_mode(self, use_text: bool) -> None:
        if not use_text and not self.mic_available:
            self.speak("No microphone detected, staying in text mode.")
            return
        self.text_mode = use_text
        self.speak("Switched to text mode." if use_text else "Switched back to voice mode.")

    def switch_voice(self) -> None:
        if len(self.voices) < 2:
            self.speak("Only one voice is installed on this PC.")
            return
        self.voice_index = (self.voice_index + 1) % len(self.voices)
        if self.sapi:
            self.sapi.Voice = self.voices[self.voice_index]
            self.speak("Voice changed.")
        elif self.tts:
            self.tts.setProperty("voice", self.voices[self.voice_index].id)
            self.speak("Voice changed.")

    def set_speed(self, mode: str = "") -> None:
        if not mode:
            mode = self.ask("Slow, normal, or fast?").lower()
        if "slow" in mode:
            if self.sapi:
                self.sapi.Rate = -1
            self.speak("Speed set to slow.")
        elif "fast" in mode:
            if self.sapi:
                self.sapi.Rate = 4
            self.speak("Speed set to fast.")
        else:
            if self.sapi:
                self.sapi.Rate = 2
            self.speak("Speed set to normal.")

    def set_mute(self, mute: bool) -> None:
        self.muted = mute
        if mute:
            print(f"\n[{self.name}]: Muted.")
        else:
            self.speak("Voice unmuted.")