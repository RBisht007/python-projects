import re
from ai_brain import LeonBrain
from jarvis_engine import LeonEngine
from skills import LeonSkills


def show_voice_guide() -> None:
    print("\n==================== LEON PRO v6.0 QUICK GUIDE ====================")
    print("  • Ask Anything (English/Hinglish): 'Explain OOPs principles',")
    print("    'Batao Python kya hai', 'Write a leave email'")
    print("  • Media & YouTube: 'Play Kesariya on YouTube', 'Pause music', 'Volume up'")
    print("  • PC & Windows: 'Open Chrome / VS Code / Notepad', 'Take a screenshot',")
    print("    'System status', 'Minimize all windows', 'Switch window'")
    print("  • Files, QR & Reminders: 'Find file resume', 'Read PDF', 'Create QR code',")
    print("    'Remind me in 5 minutes to drink water'")
    print("  • Daily Info: 'Weather in Dehradun', 'Latest news', 'Time', 'Date',")
    print("    'Calculate 25 into 18', 'Convert 100 USD to INR'")
    print("  • Memory & Notes: 'Remember my pin is 1234', 'Take a note', 'Add a task'")
    print("  • Modes: 'Text mode', 'Voice mode', 'Change voice', 'Goodbye'")
    print("===================================================================\n")


def handle_command(spoken: str, engine: LeonEngine, skills: LeonSkills, brain: LeonBrain) -> bool:
    lower = spoken.lower().strip()

    # Exit commands
    if any(w in lower for w in ("exit", "quit", "goodbye", "bye leon", "stop listening", "band karo")):
        engine.speak("Goodbye! Have a great day.")
        return False

    elif "help" in lower or "what can you do" in lower or "capabilities" in lower:
        show_voice_guide()
        engine.speak("I have shown my quick guide on screen. Ask me anything!")

    # Input & Voice Modes
    elif "text mode" in lower or "typing mode" in lower:
        engine.set_input_mode(True)
    elif "voice mode" in lower or "listening mode" in lower:
        engine.set_input_mode(False)
    elif "change voice" in lower or "switch voice" in lower:
        engine.switch_voice()
    elif "speed" in lower:
        engine.set_speed(lower)
    elif "reset chat" in lower or "clear chat" in lower:
        brain.reset_memory()
        engine.speak("Chat memory cleared.")

    # Direct YouTube Auto-Play (English + Hinglish)
    elif (lower.startswith("play ") or "chalao" in lower or "bajao" in lower) and not any(
        w in lower for w in ("pause", "resume", "music")
    ):
        if "local" in lower:
            skills.play_local_song()
        else:
            query = re.sub(r"^play\s+", "", lower)
            query = re.sub(r"\s+(on youtube|song|video|chalao|bajao)$", "", query).strip()
            skills.play_youtube_video(query)

    # Media & Volume
    elif "volume up" in lower or "increase volume" in lower or "awaaz badhao" in lower:
        skills.media_and_volume("vol_up")
    elif "volume down" in lower or "decrease volume" in lower or "awaaz kam" in lower:
        skills.media_and_volume("vol_down")
    elif "mute volume" in lower or "mute system" in lower:
        skills.media_and_volume("vol_mute")
    elif any(k in lower for k in ("pause music", "pause video", "resume music", "play pause")):
        skills.media_and_volume("play_pause")
    elif "next song" in lower or "next track" in lower:
        skills.media_and_volume("next_track")
    elif "previous song" in lower or "previous track" in lower:
        skills.media_and_volume("prev_track")

    # Window, Tab, Typing & Clipboard
    elif "minimize all" in lower or "show desktop" in lower:
        skills.window_control("minimize_all")
    elif "switch window" in lower:
        skills.window_control("switch_window")
    elif "close window" in lower:
        skills.window_control("close_window")
    elif "new tab" in lower:
        skills.window_control("new_tab")
    elif "close tab" in lower:
        skills.window_control("close_tab")
    elif lower.startswith("type "):
        skills.voice_type(spoken[5:].strip())
    elif "read clipboard" in lower:
        skills.read_clipboard()

    # Files, PDF, Organizer, QR & WhatsApp
    elif "find file" in lower or "search file" in lower:
        fname = re.sub(r"^(find|search)\s+file\s+", "", lower).strip()
        skills.find_file(fname)
    elif "read pdf" in lower or "read document" in lower:
        skills.read_document()
    elif "organize folder" in lower:
        skills.organize_folder()
    elif "qr code" in lower:
        data = re.sub(r"^(create|make|generate)\s+(a\s+)?qr\s*code\s*(for\s+)?", "", lower).strip()
        skills.create_qr_code(data)
    elif "whatsapp" in lower:
        skills.send_whatsapp()

    # Reminders & Timers
    elif lower.startswith("remind me"):
        skills.set_background_reminder(spoken)
    elif "timer" in lower:
        skills.countdown_timer(lower)

    # Multi-Platform Web Search
    elif "amazon" in lower:
        q = re.sub(r"^(search\s+)?(on\s+)?amazon\s*(for\s+)?", "", lower).strip()
        skills.search_platform("amazon", q)
    elif "flipkart" in lower:
        q = re.sub(r"^(search\s+)?(on\s+)?flipkart\s*(for\s+)?", "", lower).strip()
        skills.search_platform("flipkart", q)
    elif "google maps" in lower or "maps for" in lower:
        q = re.sub(r"^(open\s+|search\s+)?(google\s+)?maps\s*(for\s+)?", "", lower).strip()
        skills.search_platform("maps", q)
    elif "github" in lower:
        q = re.sub(r"^(search\s+)?(on\s+)?github\s*(for\s+)?", "", lower).strip()
        skills.search_platform("github", q)
    elif "youtube" in lower:
        q = re.sub(r"^(search\s+|open\s+)?youtube\s*(for\s+|kholo)?", "", lower).strip()
        skills.search_platform("youtube", q)
    elif lower.startswith("google ") or lower.startswith("search "):
        q = re.sub(r"^(search\s+(on\s+)?google\s+(for\s+)?|google\s+|search\s+)", "", lower).strip()
        skills.search_platform("google", q)
    elif "open website" in lower:
        skills.open_website()

    # Time, Date, Weather, News, Currency & Math
    elif any(w in lower for w in ("what time", "current time", "kitne baje", "samay")) or lower == "time":
        skills.tell_time()
    elif any(w in lower for w in ("today's date", "what date", "tareekh")) or lower == "date":
        skills.tell_date()
    elif "weather" in lower or "mausam" in lower:
        match = re.search(r"(?:weather|mausam)\s+(?:in|of|at|for|ka)?\s*(.+)", lower)
        skills.get_weather(match.group(1).strip() if match else "")
    elif "news" in lower or "khabar" in lower:
        match = re.search(r"(?:news|khabar)\s+(?:about|on|for)?\s*(.+)", lower)
        skills.get_news(match.group(1).strip() if match else "")
    elif "convert " in lower or "currency" in lower:
        skills.convert_currency(lower)
    elif lower.startswith("calculate ") or lower.startswith("solve "):
        skills.calculate(re.sub(r"^(calculate|solve)\s+", "", lower).strip())
    elif "password" in lower:
        skills.generate_password(lower)
    elif "joke" in lower:
        skills.tell_joke()
    elif "quote" in lower:
        skills.tell_quote()

    # Memory, Notes & Tasks
    elif lower.startswith("remember ") or "yaad rakhna" in lower:
        clean = re.sub(r"^(remember|yaad rakhna)\s+", "", spoken, flags=re.I).strip()
        skills.remember_fact(clean)
    elif "what is my " in lower or "what's my " in lower or "my memory" in lower:
        skills.recall_fact(lower)
    elif ("read" in lower and "note" in lower) or "my notes" in lower:
        skills.read_notes()
    elif "take a note" in lower or "add a note" in lower or lower.startswith("note "):
        content = re.sub(r"^(take a\s+|add a\s+)?note\s*(that\s+)?", "", lower).strip()
        skills.add_note(content)
    elif ("read" in lower and ("task" in lower or "todo" in lower)) or "my tasks" in lower:
        skills.read_todos()
    elif "add a task" in lower or "add task" in lower or lower.startswith("todo "):
        task = re.sub(r"^(add a\s+|add\s+)?(task|todo)\s*(to\s+)?", "", lower).strip()
        skills.add_todo(task)

    # System, Screenshot, Apps & Power
    elif "screenshot" in lower:
        skills.take_screenshot()
    elif any(w in lower for w in ("system status", "battery", "cpu usage", "ram usage")):
        skills.system_status()
    elif "ip address" in lower or "my ip" in lower:
        skills.network_info()
    elif lower.startswith("open ") or lower.endswith(" kholo"):
        app = re.sub(r"^open\s+|\s+kholo$", "", lower).strip()
        skills.open_app(app)
    elif "lock pc" in lower or "lock screen" in lower:
        skills.power_control("lock")
    elif "restart pc" in lower:
        skills.power_control("restart")
    elif "shutdown pc" in lower:
        skills.power_control("shutdown")

    # Direct Spontaneous AI + Knowledge Answer (Never Refuses!)
    else:
        ai_reply = brain.ask(spoken)
        engine.speak(ai_reply)

    return True


def main() -> None:
    print("====================================================================")
    print("             LEON PRO v6.0 — SPONTANEOUS VOICE ASSISTANT            ")
    print("====================================================================")
    engine = LeonEngine(name="Leon")
    skills = LeonSkills(engine)
    brain = LeonBrain(assistant_name="Leon")

    engine.speak("Say 'Hey Leon' to start.")

    while True:
        wake = engine.listen(silent_retry=True).lower()
        if not wake:
            continue
        if any(w in wake for w in ("exit", "quit", "stop", "band karo")):
            engine.speak("Goodbye!")
            return
        if any(w in wake for w in ("leon", "hello", "hey")):
            break

    show_voice_guide()
    engine.greet()

    running = True
    while running:
        try:
            spoken_cmd = engine.listen(silent_retry=True)
            if not spoken_cmd:
                continue
            running = handle_command(spoken_cmd, engine, skills, brain)
        except KeyboardInterrupt:
            engine.speak("Goodbye!")
            break


if __name__ == "__main__":
    main()