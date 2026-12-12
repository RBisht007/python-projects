import ast
import datetime
import json
import operator
import os
import re
import secrets
import shutil
import socket
import string
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
import xml.etree.ElementTree as ET
import psutil
import pyautogui
import pyjokes
import pyperclip
import qrcode
import requests
from PIL import ImageGrab
from pypdf import PdfReader

DATA_FILE = "leon_data.json"

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


class LeonSkills:
    def __init__(self, engine):
        self.engine = engine
        self.data = self._load_data()

    # ==================== Persistent JSON Storage ====================

    def _load_data(self) -> dict:
        default_data = {"notes": [], "todos": [], "memory": {}}
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    default_data.update(loaded)
            except Exception:
                pass
        return default_data

    def _save_data(self) -> None:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    # ==================== Time, Date, Jokes & Quotes ====================

    def tell_time(self) -> None:
        now = datetime.datetime.now().strftime("%I:%M %p")
        self.engine.speak(f"The time is {now}.")

    def tell_date(self) -> None:
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        self.engine.speak(f"Today is {today}.")

    def tell_joke(self) -> None:
        joke = pyjokes.get_joke(language="en", category="neutral")
        self.engine.speak(joke)

    def tell_quote(self) -> None:
        try:
            res = requests.get("https://zenquotes.io/api/random", timeout=6)
            data = res.json()[0]
            self.engine.speak(f"{data['q']} — by {data['a']}")
        except Exception:
            self.engine.speak("Success is the sum of small efforts repeated day in and day out.")

    # ==================== Direct YouTube Auto-Play & Web Search ====================

    def play_youtube_video(self, query: str = "") -> None:
        """Seedha YouTube par top matching video/song auto-play karta hai."""
        if not query:
            query = self.engine.ask("Which song or video should I play on YouTube?")
        if not query:
            self.engine.speak("Playback cancelled.")
            return

        self.engine.speak(f"Playing {query} on YouTube.")
        try:
            search_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
            req = urllib.request.Request(search_url, headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=6).read().decode("utf-8", errors="ignore")
            video_ids = re.findall(r"watch\?v=([a-zA-Z0-9_-]{11})", html)
            if video_ids:
                webbrowser.open(f"https://www.youtube.com/watch?v={video_ids[0]}")
                return
        except Exception:
            pass

        webbrowser.open(f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}")

    def search_platform(self, platform: str, query: str = "") -> None:
        if not query:
            query = self.engine.ask(f"What should I search on {platform.title()}?")
        if not query:
            self.engine.speak("Search cancelled.")
            return

        encoded = urllib.parse.quote(query)
        urls = {
            "google": f"https://www.google.com/search?q={encoded}",
            "youtube": f"https://www.youtube.com/results?search_query={encoded}",
            "amazon": f"https://www.amazon.in/s?k={encoded}",
            "flipkart": f"https://www.flipkart.com/search?q={encoded}",
            "maps": f"https://www.google.com/maps/search/{encoded}",
            "github": f"https://github.com/search?q={encoded}",
            "wikipedia": f"https://en.wikipedia.org/wiki/Special:Search?search={encoded}",
        }
        url = urls.get(platform.lower(), f"https://www.google.com/search?q={encoded}")
        self.engine.speak(f"Searching {platform.title()} for {query}.")
        webbrowser.open(url)

    def open_website(self, site: str = "") -> None:
        if not site:
            site = self.engine.ask("Which website should I open?")
        if not site:
            return
        site = site.lower().replace(" dot ", ".").replace(" ", "")
        if not site.startswith(("http://", "https://")):
            site = "https://" + site
        self.engine.speak(f"Opening {site}.")
        webbrowser.open(site)

    def send_whatsapp(self) -> None:
        number = self.engine.ask("Please say or type the 10-digit WhatsApp number.")
        digits = "".join(re.findall(r"\d", number))
        if len(digits) == 10:
            digits = "91" + digits
        if len(digits) < 10:
            self.engine.speak("Invalid phone number.")
            return

        msg = self.engine.ask("What message should I send?")
        if not msg:
            self.engine.speak("Message cancelled.")
            return

        url = f"https://web.whatsapp.com/send?phone={digits}&text={urllib.parse.quote(msg)}"
        self.engine.speak("Opening WhatsApp Web with your message ready.")
        webbrowser.open(url)

    # ==================== Desktop, Volume, Media & Window Control ====================

    def media_and_volume(self, action: str) -> None:
        if action == "vol_up":
            for _ in range(5):
                pyautogui.press("volumeup")
            self.engine.speak("Volume increased.")
        elif action == "vol_down":
            for _ in range(5):
                pyautogui.press("volumedown")
            self.engine.speak("Volume decreased.")
        elif action == "vol_mute":
            pyautogui.press("volumemute")
            print("\n[Leon]: System audio mute toggled.")
        elif action == "play_pause":
            pyautogui.press("playpause")
            self.engine.speak("Toggled play and pause.")
        elif action == "next_track":
            pyautogui.press("nexttrack")
            self.engine.speak("Skipped to next track.")
        elif action == "prev_track":
            pyautogui.press("prevtrack")
            self.engine.speak("Returned to previous track.")

    def window_control(self, action: str) -> None:
        if action == "minimize_all":
            pyautogui.hotkey("win", "d")
            self.engine.speak("Minimized all windows.")
        elif action == "switch_window":
            pyautogui.hotkey("alt", "tab")
            self.engine.speak("Switched window.")
        elif action == "close_window":
            pyautogui.hotkey("alt", "f4")
            self.engine.speak("Closed active window.")
        elif action == "new_tab":
            pyautogui.hotkey("ctrl", "t")
            self.engine.speak("Opened a new browser tab.")
        elif action == "close_tab":
            pyautogui.hotkey("ctrl", "w")
            self.engine.speak("Closed current tab.")

    def voice_type(self, text: str = "") -> None:
        if not text:
            text = self.engine.ask("What should I type on your screen?")
        if not text:
            return
        self.engine.speak("Typing now.")
        time.sleep(0.5)
        pyautogui.write(text, interval=0.03)

    def read_clipboard(self) -> None:
        content = pyperclip.paste().strip()
        if not content:
            self.engine.speak("Your clipboard is currently empty.")
            return
        preview = content[:300]
        print(f"\n--- Clipboard Content ---\n{content}\n-------------------------")
        self.engine.speak(f"Your clipboard says: {preview}")

    def copy_to_clipboard(self, text: str) -> None:
        pyperclip.copy(text)
        self.engine.speak("Copied to your clipboard.")

    # ==================== PC File Search, PDF Reader & Organizer ====================

    def find_file(self, filename: str = "") -> None:
        if not filename:
            filename = self.engine.ask("Which file name should I search on your PC?")
        if not filename:
            return

        self.engine.speak(f"Searching your folders for {filename}.")
        user_home = os.path.expanduser("~")
        search_dirs = [
            os.path.join(user_home, "Desktop"),
            os.path.join(user_home, "Downloads"),
            os.path.join(user_home, "Documents"),
        ]

        matches = []
        for base in search_dirs:
            if not os.path.isdir(base):
                continue
            for root, _, files in os.walk(base):
                for f in files:
                    if filename.lower() in f.lower():
                        matches.append(os.path.join(root, f))
                        if len(matches) >= 5:
                            break
                if len(matches) >= 5:
                    break

        if not matches:
            self.engine.speak(f"No files matching {filename} were found in Desktop, Downloads, or Documents.")
            return

        print("\n--- Found Files ---")
        for idx, path in enumerate(matches, start=1):
            print(f"  {idx}. {path}")

        choice = self.engine.ask(f"I found {len(matches)} file(s). Say the number to open it, or say cancel.")
        digits = re.findall(r"\d+", choice)
        if digits and 1 <= int(digits[0]) <= len(matches):
            target = matches[int(digits[0]) - 1]
            self.engine.speak(f"Opening {os.path.basename(target)}.")
            if sys.platform.startswith("win"):
                os.startfile(target)

    def read_document(self) -> None:
        self.engine.speak("Please paste or type the full path of the PDF or text file in the terminal.")
        path = input("File path (.pdf or .txt): ").strip().strip('"')
        if not path or not os.path.isfile(path):
            self.engine.speak("File not found.")
            return

        try:
            extracted = ""
            if path.lower().endswith(".pdf"):
                reader = PdfReader(path)
                for page in reader.pages[:3]:
                    extracted += (page.extract_text() or "") + " "
            else:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    extracted = f.read(1000)

            clean_text = " ".join(extracted.split()).strip()
            if not clean_text:
                self.engine.speak("Could not extract readable text from that document.")
                return

            print(f"\n--- Document Preview ---\n{clean_text[:600]}\n------------------------")
            self.engine.speak(clean_text[:350])
        except Exception as e:
            self.engine.speak(f"Error reading document: {e}")

    def organize_folder(self) -> None:
        self.engine.speak("Please type or paste the folder path you want me to organize.")
        folder = input("Folder path to organize: ").strip().strip('"')
        if not folder or not os.path.isdir(folder):
            self.engine.speak("Invalid folder path.")
            return

        categories = {
            "Images": (".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"),
            "Documents": (".pdf", ".docx", ".doc", ".txt", ".xlsx", ".csv", ".pptx"),
            "Videos": (".mp4", ".mkv", ".avi", ".mov"),
            "Audio": (".mp3", ".wav", ".aac", ".flac", ".m4a"),
            "Archives": (".zip", ".rar", ".7z", ".tar", ".gz"),
            "Programs": (".py", ".js", ".html", ".css", ".exe", ".msi"),
        }

        moved = 0
        for item in os.listdir(folder):
            item_path = os.path.join(folder, item)
            if not os.path.isfile(item_path):
                continue
            ext = os.path.splitext(item)[1].lower()
            for cat, exts in categories.items():
                if ext in exts:
                    target_dir = os.path.join(folder, cat)
                    os.makedirs(target_dir, exist_ok=True)
                    shutil.move(item_path, os.path.join(target_dir, item))
                    moved += 1
                    break

        self.engine.speak(f"Done! Organized {moved} files into categorized folders.")

    def play_local_song(self) -> None:
        self.engine.speak("Please type or paste your music folder path in the terminal.")
        folder = input("Music folder path: ").strip().strip('"')
        if not folder or not os.path.isdir(folder):
            self.engine.speak("Music folder not found.")
            return

        audio_exts = (".mp3", ".wav", ".aac", ".flac", ".m4a", ".ogg")
        songs = [f for f in os.listdir(folder) if f.lower().endswith(audio_exts)]
        if not songs:
            self.engine.speak("No audio files found in that folder.")
            return

        print("\n--- Available Tracks ---")
        for idx, song in enumerate(songs, start=1):
            print(f"  {idx}. {song}")

        choice = self.engine.ask(f"I found {len(songs)} songs. Which number should I play?")
        digits = re.findall(r"\d+", choice)
        if not digits or not (1 <= int(digits[0]) <= len(songs)):
            self.engine.speak("Invalid track number.")
            return

        selected = songs[int(digits[0]) - 1]
        song_path = os.path.join(folder, selected)
        self.engine.speak(f"Playing {selected}.")
        if sys.platform.startswith("win"):
            os.startfile(song_path)

    # ==================== QR Code, Reminders, Math & Password ====================

    def create_qr_code(self, data: str = "") -> None:
        if not data:
            data = self.engine.ask("What link or text should I turn into a QR code?")
        if not data:
            return

        os.makedirs("qr_codes", exist_ok=True)
        filename = datetime.datetime.now().strftime("qr_%Y%m%d_%H%M%S.png")
        filepath = os.path.join("qr_codes", filename)
        img = qrcode.make(data)
        img.save(filepath)
        self.engine.speak(f"QR code saved at {filepath}. Opening it now.")
        if sys.platform.startswith("win"):
            os.startfile(filepath)

    def set_background_reminder(self, spoken: str) -> None:
        """Background mein timer lagata hai taaki aap baaki commands continue kar sakein."""
        match = re.search(r"in\s+(\d+)\s*(second|seconds|minute|minutes|hour|hours)\s*(?:to\s+)?(.*)", spoken, re.I)
        if not match:
            self.engine.speak("Say it like: remind me in 5 minutes to drink water.")
            return

        amount = int(match.group(1))
        unit = match.group(2).lower()
        task = match.group(3).strip() or "your scheduled task"

        seconds = amount
        if "minute" in unit:
            seconds = amount * 60
        elif "hour" in unit:
            seconds = amount * 3600

        def _alert():
            self.engine.speak(f"Reminder alert! It is time to {task}.")

        timer = threading.Timer(seconds, _alert)
        timer.daemon = True
        timer.start()
        self.engine.speak(f"Reminder set! I will remind you in {amount} {unit} to {task}.")

    def countdown_timer(self, sec_str: str = "") -> None:
        if not sec_str:
            sec_str = self.engine.ask("For how many seconds should I set the timer?")
        digits = re.findall(r"\d+", sec_str)
        if not digits:
            self.engine.speak("No valid duration heard.")
            return

        seconds = int(digits[0]) * (60 if "minute" in sec_str.lower() else 1)
        self.engine.speak(f"Starting a {seconds}-second countdown.")
        try:
            while seconds > 0:
                mins, secs = divmod(seconds, 60)
                print(f"\rTime Remaining: {mins:02d}:{secs:02d}", end="", flush=True)
                time.sleep(1)
                seconds -= 1
            print("\rTime Remaining: 00:00")
            self.engine.speak("Time is up!")
        except KeyboardInterrupt:
            print()
            self.engine.speak("Timer stopped.")

    def _eval_ast(self, node):
        if isinstance(node, ast.Expression):
            return self._eval_ast(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPERATORS:
            return SAFE_OPERATORS[type(node.op)](self._eval_ast(node.left), self._eval_ast(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPERATORS:
            return SAFE_OPERATORS[type(node.op)](self._eval_ast(node.operand))
        raise ValueError("Unsupported expression")

    def calculate(self, expr: str = "") -> None:
        if not expr:
            expr = self.engine.ask("What would you like me to calculate?")
        normalized = expr.lower()
        normalized = normalized.replace("plus", "+").replace("minus", "-")
        normalized = normalized.replace("multiplied by", "*").replace("into", "*").replace("times", "*").replace("x", "*")
        normalized = normalized.replace("divided by", "/").replace("by", "/")
        normalized = re.sub(r"[^0-9+\-*/().% ]", "", normalized).strip()

        try:
            result = self._eval_ast(ast.parse(normalized, mode="eval"))
            if isinstance(result, float):
                result = int(result) if result.is_integer() else round(result, 4)
            self.engine.speak(f"The answer is {result}.")
        except Exception:
            self.engine.speak("Could not solve that math expression.")

    def generate_password(self, length_str: str = "") -> None:
        digits = re.findall(r"\d+", length_str)
        length = int(digits[0]) if digits and 6 <= int(digits[0]) <= 64 else 14
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*_-+="
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        pyperclip.copy(password)
        print(f"\nGenerated Password (Copied to Clipboard): {password}")
        self.engine.speak(f"Generated a {length}-character password and copied it to your clipboard.")

    # ==================== Live APIs (Weather, News, Currency, Dictionary, Wiki) ====================

    def search_wikipedia(self, topic: str = "") -> None:
        if not topic:
            topic = self.engine.ask("Which topic should I look up on Wikipedia?")
        if not topic:
            return

        try:
            encoded = urllib.parse.quote(topic.strip().title().replace(" ", "_"))
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}"
            res = requests.get(url, headers={"User-Agent": "LeonAssistant/5.0"}, timeout=6)
            if res.status_code == 404:
                self.engine.speak(f"No Wikipedia page found for {topic}.")
                return
            extract = res.json().get("extract", "")
            sentences = extract.split(". ")
            summary = ". ".join(sentences[:2]).strip()
            if not summary.endswith("."):
                summary += "."
            self.engine.speak(summary)
        except Exception:
            self.engine.speak("Wikipedia is unreachable right now.")

    def get_news(self, topic: str = "") -> None:
        if topic:
            url = f"https://news.google.com/rss/search?q={urllib.parse.quote(topic)}&hl=en-IN&gl=IN&ceid=IN:en"
            label = topic
        else:
            url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
            label = "India"

        try:
            res = requests.get(url, timeout=7)
            root = ET.fromstring(res.content)
            items = root.findall(".//item")[:5]
            if not items:
                self.engine.speak(f"No headlines found for {label}.")
                return

            print(f"\n--- Top 5 News Headlines ({label}) ---")
            spoken = []
            for idx, item in enumerate(items, start=1):
                title = item.find("title").text if item.find("title") is not None else ""
                print(f"  {idx}. {title}")
                if idx <= 3:
                    spoken.append(f"Headline {idx}: {title.split(' - ')[0]}.")
            self.engine.speak(" ".join(spoken))
        except Exception:
            self.engine.speak("Unable to fetch news right now.")

    def get_weather(self, city: str = "") -> None:
        if not city:
            city = self.engine.ask("Which city's weather should I check?")
        if not city:
            return

        try:
            res = requests.get(f"https://wttr.in/{urllib.parse.quote(city)}?format=j1", timeout=6)
            current = res.json()["current_condition"][0]
            self.engine.speak(
                f"In {city.title()}, it is {current['weatherDesc'][0]['value']}, "
                f"{current['temp_C']} degrees Celsius, feels like {current['FeelsLikeC']} degrees, "
                f"with {current['humidity']} percent humidity."
            )
        except Exception:
            self.engine.speak(f"Could not fetch weather for {city}.")

    def define_word(self, word: str = "") -> None:
        if not word:
            word = self.engine.ask("Which word should I define?")
        if not word:
            return

        try:
            res = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{urllib.parse.quote(word.lower())}", timeout=6)
            if res.status_code != 200:
                self.engine.speak(f"No definition found for {word}.")
                return
            meaning = res.json()[0]["meanings"][0]
            self.engine.speak(f"{word.capitalize()}, as a {meaning['partOfSpeech']}, means: {meaning['definitions'][0]['definition']}")
        except Exception:
            self.engine.speak("Dictionary service unavailable.")

    def convert_currency(self, query: str = "") -> None:
        if not query:
            query = self.engine.ask("Say the currency conversion, like 100 USD to INR.")
        cleaned = query.upper().replace("DOLLARS", "USD").replace("DOLLAR", "USD").replace("RUPEES", "INR").replace("RUPEE", "INR")
        match = re.search(r"(\d+(?:\.\d+)?)\s*([A-Z]{3})\s*(?:TO|IN)?\s*([A-Z]{3})", cleaned)
        if not match:
            self.engine.speak("Say it like: convert 100 USD to INR.")
            return

        amount, src, dst = float(match.group(1)), match.group(2), match.group(3)
        try:
            data = requests.get(f"https://open.er-api.com/v6/latest/{src}", timeout=6).json()
            rate = data["rates"][dst]
            self.engine.speak(f"{amount} {src} equals {round(amount * rate, 2)} {dst}.")
        except Exception:
            self.engine.speak("Currency conversion failed.")

    # ==================== Memory, Notes & Tasks ====================

    def remember_fact(self, text: str = "") -> None:
        if not text:
            text = self.engine.ask("What should I remember? Say: my key is value.")
        if " is " not in text.lower():
            self.engine.speak("Use format: remember my wifi password is 1234.")
            return
        idx = text.lower().index(" is ")
        key = re.sub(r"^(that\s+)?(my\s+)?", "", text[:idx].strip().lower()).strip()
        val = text[idx + 4:].strip()
        self.data["memory"][key] = val
        self._save_data()
        self.engine.speak(f"Saved! I will remember that your {key} is {val}.")

    def recall_fact(self, key: str = "") -> None:
        memory = self.data["memory"]
        if not memory:
            self.engine.speak("My memory bank is empty.")
            return
        clean_key = re.sub(r"^(what is\s+|what's\s+)?(my\s+)?", "", key.lower()).strip(" ?")
        if not clean_key or clean_key == "all":
            print("\n--- Leon Memory Bank ---")
            spoken = []
            for k, v in memory.items():
                print(f"  • {k}: {v}")
                spoken.append(f"Your {k} is {v}.")
            self.engine.speak(" ".join(spoken))
            return
        val = memory.get(clean_key)
        self.engine.speak(f"Your {clean_key} is {val}." if val else f"Nothing saved under {clean_key}.")

    def add_note(self, content: str = "") -> None:
        if not content:
            content = self.engine.ask("What should I write in the note?")
        if not content:
            return
        self.data["notes"].append({"time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "text": content})
        self._save_data()
        self.engine.speak("Note saved.")

    def read_notes(self) -> None:
        notes = self.data["notes"]
        if not notes:
            self.engine.speak("You have no saved notes.")
            return
        print("\n--- Saved Notes ---")
        spoken = [f"You have {len(notes)} notes."]
        for i, n in enumerate(notes, start=1):
            print(f"  {i}. [{n['time']}] {n['text']}")
            spoken.append(f"Note {i}: {n['text']}.")
        self.engine.speak(" ".join(spoken))

    def add_todo(self, task: str = "") -> None:
        if not task:
            task = self.engine.ask("What task should I add?")
        if not task:
            return
        self.data["todos"].append({"task": task, "done": False})
        self._save_data()
        self.engine.speak(f"Added task: {task}.")

    def read_todos(self) -> None:
        todos = self.data["todos"]
        if not todos:
            self.engine.speak("Your to-do list is empty.")
            return
        print("\n--- To-Do List ---")
        spoken = []
        for i, item in enumerate(todos, start=1):
            mark = "✓" if item["done"] else " "
            print(f"  {i}. [{mark}] {item['task']}")
            spoken.append(f"Task {i}: {item['task']}.")
        self.engine.speak(" ".join(spoken))

    # ==================== System Status, Apps, Screenshot & Power ====================

    def system_status(self) -> None:
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        battery = psutil.sensors_battery()
        bat_str = f" Battery is {int(battery.percent)} percent." if battery else ""
        self.engine.speak(f"CPU is at {cpu} percent, RAM is {ram.percent} percent, Disk is {disk.percent} percent.{bat_str}")

    def network_info(self) -> None:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        try:
            res = requests.get("https://ipinfo.io/json", timeout=5).json()
            self.engine.speak(f"Local IP is {local_ip}. Public IP is {res.get('ip')} in {res.get('city')}.")
        except Exception:
            self.engine.speak(f"Hostname is {hostname} and Local IP is {local_ip}.")

    def take_screenshot(self) -> None:
        os.makedirs("screenshots", exist_ok=True)
        filepath = os.path.join("screenshots", datetime.datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png"))
        ImageGrab.grab().save(filepath)
        self.engine.speak("Screenshot captured and saved.")

    def open_app(self, app_name: str = "") -> None:
        if not app_name:
            app_name = self.engine.ask("Which app should I open?")
        key = app_name.lower()
        apps = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "calc": "calc.exe",
            "cmd": "cmd.exe",
            "command prompt": "cmd.exe",
            "terminal": "wt.exe",
            "explorer": "explorer.exe",
            "file explorer": "explorer.exe",
            "paint": "mspaint.exe",
            "chrome": "chrome.exe",
            "vs code": "code",
            "vscode": "code",
            "task manager": "taskmgr.exe",
            "settings": "start ms-settings:",
        }
        if sys.platform.startswith("win"):
            for name, cmd in apps.items():
                if name in key:
                    subprocess.Popen(cmd, shell=True)
                    self.engine.speak(f"Opening {name}.")
                    return
        self.engine.speak(f"Could not find {app_name}.")

    def power_control(self, action: str) -> None:
        reply = self.engine.ask(f"Confirm {action} PC? Say yes or no.").lower()
        if "yes" not in reply:
            self.engine.speak(f"{action.capitalize()} cancelled.")
            return
        if sys.platform.startswith("win"):
            if action == "lock":
                subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
            elif action == "restart":
                subprocess.run("shutdown /r /t 5", shell=True)
            elif action == "shutdown":
                subprocess.run("shutdown /s /t 5", shell=True)