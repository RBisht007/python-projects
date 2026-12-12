# 04 - Jarvis Desktop Assistant v3.0 (Python)

A modular, high-capability command-line desktop assistant built in Python featuring offline text-to-speech (`pyttsx3`), live web intelligence, persistent JSON memory, system automation, and file organization.

## Key Capabilities
- **Live Intelligence:** Wikipedia summaries, Google News RSS headlines, real-time weather (`wttr.in`), English dictionary, live currency conversion, and IP/ISP lookup.
- **Persistent Memory & Productivity:** Teach Jarvis custom key-value facts (`remember` / `recall`), manage timestamped notes, and track to-do lists locally in `jarvis_data.json`.
- **Desktop Automation & Diagnostics:** Live CPU/RAM/Disk/Battery stats (`psutil`), instant desktop screenshots (`Pillow`), automatic folder file organizer, Windows app launcher, and safe PC power controls.
- **Utilities & Voice Control:** Safe AST math evaluator, cryptographic password generator, live countdown timer, local music player, and dynamic TTS voice/speed/mute controls.

## Setup & Usage
```bash
cd 04-Jarvis-Assistant
if (!(Test-Path venv)) { python -m venv venv }
venv\Scripts\activate
pip install -r requirements.txt
python main.py