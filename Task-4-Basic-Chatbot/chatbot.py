"""Basic Chatbot — CodeAlpha Task 4.

A text-based chatbot built with plain Python (no heavy NLP downloads):
messages are tokenised, stop-words are removed, and each intent is
scored by keyword overlap with synonym support. The bot remembers the
user's name during a session and answers honestly when it does not
understand, suggesting topics it can handle.

Run:
    python chatbot.py          # interactive chat
    python chatbot.py --demo   # scripted demo conversation
"""

from __future__ import annotations

import argparse
import random
import re
import sys
from datetime import datetime

STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "i", "you", "me", "my", "to",
    "of", "and", "or", "please", "can", "could", "do", "does", "what",
    "how", "it", "this", "that", "for", "in", "on", "with",
}

SYNONYMS = {
    "hi": "hello", "hey": "hello", "salam": "hello", "assalamualaikum": "hello",
    "bye": "goodbye", "goodnight": "goodbye",
    "thanks": "thank", "thx": "thank",
    "time": "time", "clock": "time",
    "date": "date", "today": "date", "day": "date",
    "joke": "joke", "funny": "joke",
    "python": "python", "code": "python", "programming": "python",
    "ai": "ai", "chatbot": "ai", "agent": "ai", "automation": "ai",
    "price": "price", "cost": "price", "charge": "price",
    "help": "help", "options": "help", "menu": "help",
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z']+", text.lower())
    tokens: list[str] = []
    for word in words:
        word = word.strip("'")
        if not word or word in STOP_WORDS:
            continue
        tokens.append(SYNONYMS.get(word, word))
    return tokens


class Intent:
    def __init__(self, name: str, keywords: set[str], responses: list[str]) -> None:
        self.name = name
        self.keywords = keywords
        self.responses = responses

    def score(self, tokens: list[str]) -> float:
        if not tokens:
            return 0.0
        hits = sum(1 for token in tokens if token in self.keywords)
        return hits / len(tokens)


class Chatbot:
    """Rule-based chatbot with intent scoring and short-term memory."""

    def __init__(self, name: str = "Nova", rng: random.Random | None = None) -> None:
        self.name = name
        self.rng = rng or random.Random()
        self.user_name: str | None = None
        self.intents: list[Intent] = [
            Intent("greeting", {"hello"}, [
                "Hello! How can I help you today?",
                "Hi there! Ask me about time, jokes, Python, or AI automation.",
            ]),
            Intent("goodbye", {"goodbye"}, [
                "Goodbye! Have a great day.",
                "See you soon. Thanks for chatting!",
            ]),
            Intent("thanks", {"thank"}, [
                "You're welcome!",
                "Anytime. Anything else?",
            ]),
            Intent("identity", {"who", "yourself"}, [
                "I'm Nova, a basic Python chatbot built for the CodeAlpha internship.",
            ]),
            Intent("time", {"time"}, []),   # answered dynamically
            Intent("date", {"date"}, []),   # answered dynamically
            Intent("joke", {"joke"}, [
                "Why do programmers prefer dark mode? Because light attracts bugs.",
                "Why did the developer go broke? He used up all his cache.",
                "There are only 10 types of people: those who understand binary and those who don't.",
            ]),
            Intent("python", {"python"}, [
                "Python is great for automation, AI and data work. I was written in pure Python — try asking me how I work.",
                "Tip: use functions and classes to keep Python code clean and testable, like this chatbot does.",
            ]),
            Intent("price", {"price"}, [
                "Pricing depends on scope: a simple automation costs less than a full AI agent system. Message Hamid with what you want to automate for an exact quote.",
            ]),
            Intent("ai_services", {"ai"}, [
                "AI automation can capture leads, answer customers and sync your tools automatically. Hamid builds n8n workflows, AI agents and chatbots for businesses.",
                "A chatbot like me can be trained on your FAQs and connected to your website or WhatsApp so customers get instant replies.",
            ]),
            Intent("help", {"help"}, [
                "I can chat about: greetings, the time and date, jokes, Python tips, AI automation, and pricing. Try: 'tell me a joke' or 'what is AI automation?'",
            ]),
        ]

    def _remember_name(self, text: str) -> str | None:
        match = re.search(r"\b(?:my name is|i am|i'm)\s+([A-Za-z]{2,20})\b", text, re.I)
        if match and match.group(1).lower() not in STOP_WORDS:
            self.user_name = match.group(1).capitalize()
            return self.user_name
        return None

    def respond(self, text: str) -> str:
        text = text.strip()
        if not text:
            return "Please type a message."

        remembered = self._remember_name(text)
        lowered = text.lower()
        if "your name" in lowered:
            return "I'm Nova, a basic Python chatbot built for the CodeAlpha internship."
        if "how are you" in lowered:
            return "I'm doing great, thanks for asking! How can I help you today?"
        tokens = tokenize(text)
        best: Intent | None = None
        best_score = 0.0
        for intent in self.intents:
            score = intent.score(tokens)
            if score > best_score:
                best, best_score = intent, score

        if best is None or best_score == 0.0:
            if remembered:
                return f"Nice to meet you, {remembered}! Ask me for help to see what I can do."
            return (
                "I don't understand that yet. Try asking about the time, "
                "a joke, Python, or AI automation — or type 'help'."
            )

        if best.name == "time":
            return f"The time is {datetime.now().strftime('%I:%M %p')}."
        if best.name == "date":
            return f"Today is {datetime.now().strftime('%A, %d %B %Y')}."
        if remembered and best.name in ("greeting", "identity"):
            return f"Nice to meet you, {remembered}! How can I help you today?"
        if best.name == "greeting" and self.user_name:
            return f"Hello again, {self.user_name}! How can I help?"
        return self.rng.choice(best.responses)


def demo() -> None:
    bot = Chatbot(rng=random.Random(7))
    script = [
        "Assalamualaikum",
        "My name is Hamid",
        "How are you?",
        "What is the time?",
        "Tell me a joke",
        "What is AI automation?",
        "How much does a chatbot cost?",
        "asdf qwerty",
        "Thanks, bye",
    ]
    for line in script:
        print(f"You:  {line}")
        print(f"Nova: {bot.respond(line)}\n")


def interactive() -> None:
    bot = Chatbot()
    print("Nova — Basic Chatbot (CodeAlpha Task 4). Type 'bye' to exit.")
    while True:
        try:
            line = input("You:  ")
        except (EOFError, KeyboardInterrupt):
            print("\nNova: Goodbye!")
            return
        reply = bot.respond(line)
        print(f"Nova: {reply}")
        if "goodbye" in tokenize(line):
            return


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Basic Chatbot")
    parser.add_argument("--demo", action="store_true", help="run a scripted demo")
    args = parser.parse_args(argv)
    if args.demo:
        demo()
    else:
        interactive()
    return 0


if __name__ == "__main__":
    sys.exit(main())
