import os
import re
import urllib.parse
import webbrowser
import requests


class LeonBrain:
    """Fast conversational AI + Smart Wikipedia Search + Instant Answer + Auto Google Fallback."""

    def __init__(self, assistant_name: str = "Leon"):
        self.name = assistant_name
        self.system_prompt = (
            f"You are {assistant_name}, a fast, smart personal voice assistant. "
            "Answer clearly in 2 to 3 short sentences without markdown symbols like asterisks or hashtags."
        )
        self.history = [{"role": "system", "content": self.system_prompt}]
        self.gemini_key = os.getenv("GEMINI_API_KEY", "").strip()

    def reset_memory(self) -> None:
        self.history = [{"role": "system", "content": self.system_prompt}]

    def _clean_text(self, text: str) -> str:
        cleaned = text.replace("**", "").replace("*", "").replace("#", "").replace("`", "")
        return " ".join(cleaned.split()).strip()

    def _extract_core_topic(self, query: str) -> str:
        """Hinglish aur English filler words hatakar asli search topic nikalta hai."""
        q = query.lower().strip(" ?.,!")
        # Common phonetic fixes from Google STT
        q = q.replace("ups ", "oops ").replace("principal", "principles")

        fillers = [
            r"\bbatao\b", r"\bmujhe\b", r"\bke baare mein\b", r"\bke bare mein\b",
            r"\bkya hota hai\b", r"\bkya hai\b", r"\bsamjhao\b", r"\bplease\b",
            r"\btell me about\b", r"\btell me\b", r"\bexplain\b", r"\bwhat are\b",
            r"\bwhat is\b", r"\bwho is\b", r"\bdefine\b", r"\bke\b", r"\bki\b", r"\bka\b"
        ]
        for pattern in fillers:
            q = re.sub(pattern, " ", q)
        return " ".join(q.split()).strip()

    def _wiki_smart_search(self, topic: str) -> str:
        """Wikipedia Search API se closest matching topic dhundh kar summary lata hai."""
        if not topic:
            return ""
        try:
            headers = {"User-Agent": "LeonAssistant/6.0 (Python)"}
            search_url = (
                "https://en.wikipedia.org/w/api.php?action=query&list=search"
                f"&srsearch={urllib.parse.quote(topic)}&utf8=&format=json&srlimit=1"
            )
            s_res = requests.get(search_url, headers=headers, timeout=4).json()
            results = s_res.get("query", {}).get("search", [])
            if not results:
                return ""

            best_title = results[0]["title"]
            summary_url = (
                "https://en.wikipedia.org/w/api.php?action=query&prop=extracts"
                f"&exintro=1&explaintext=1&titles={urllib.parse.quote(best_title)}&format=json"
            )
            p_res = requests.get(summary_url, headers=headers, timeout=4).json()
            pages = p_res.get("query", {}).get("pages", {})
            for page_data in pages.values():
                extract = page_data.get("extract", "")
                if extract:
                    sentences = extract.split(". ")
                    short = ". ".join(sentences[:2]).strip()
                    return short if short.endswith(".") else short + "."
        except Exception:
            pass
        return ""

    def _ddg_instant_answer(self, topic: str) -> str:
        """DuckDuckGo Instant Answer API se quick fact lata hai."""
        if not topic:
            return ""
        try:
            url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(topic)}&format=json&no_html=1&skip_disambig=1"
            res = requests.get(url, timeout=4).json()
            abstract = res.get("AbstractText", "").strip()
            if abstract:
                sentences = abstract.split(". ")
                short = ". ".join(sentences[:2]).strip()
                return short if short.endswith(".") else short + "."
        except Exception:
            pass
        return ""

    def ask(self, user_message: str) -> str:
        self.history.append({"role": "user", "content": user_message})
        if len(self.history) > 9:
            self.history = [self.history[0]] + self.history[-8:]

        # 1. Optional Gemini API (if key is set)
        if self.gemini_key:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.gemini_key}"
                payload = {"contents": [{"parts": [{"text": f"{self.system_prompt}\nUser: {user_message}"}]}]}
                res = requests.post(url, json=payload, timeout=5)
                if res.status_code == 200:
                    reply = self._clean_text(res.json()["candidates"][0]["content"]["parts"][0]["text"])
                    self.history.append({"role": "assistant", "content": reply})
                    return reply
            except Exception:
                pass

        # 2. Fast Free AI Endpoint (Strict 4s timeout so it never hangs)
        try:
            res = requests.post(
                "https://text.pollinations.ai/",
                json={"messages": self.history, "model": "openai"},
                headers={"Content-Type": "application/json"},
                timeout=4,
            )
            if res.status_code == 200 and res.text.strip() and "<html" not in res.text.lower():
                reply = self._clean_text(res.text)
                self.history.append({"role": "assistant", "content": reply})
                return reply
        except Exception:
            pass

        # 3. Guaranteed Fast Knowledge Fallback (Wikipedia Smart Search + DuckDuckGo)
        core_topic = self._extract_core_topic(user_message)
        wiki_ans = self._wiki_smart_search(core_topic)
        if wiki_ans:
            self.history.append({"role": "assistant", "content": wiki_ans})
            return wiki_ans

        ddg_ans = self._ddg_instant_answer(core_topic)
        if ddg_ans:
            self.history.append({"role": "assistant", "content": ddg_ans})
            return ddg_ans

        # 4. Zero-Refusal Google Search Fallback (Kabhi mana nahi karega)
        search_q = core_topic or user_message
        webbrowser.open(f"https://www.google.com/search?q={urllib.parse.quote(search_q)}")
        return f"I have opened Google search results for {search_q} on your screen."