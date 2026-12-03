# 💬 Task 4 — Basic Chatbot ("Nova")

> A rule-based chatbot that greets you, remembers your name, tells the time
> and jokes, explains AI automation — and honestly admits what it can't do.

[← Back to all tasks](../README.md) · [Task 1](../Task-1-Hangman-Game/) · [Task 2](../Task-2-Stock-Portfolio-Tracker/) · [Task 3](../Task-3-Task-Automation/)

## 🎯 Objective

Build a simple rule-based chatbot that responds to user inputs such as
"hello", "how are you" and "bye" with predefined replies, using `if-elif`
logic, functions, loops and console input/output.

## 🧠 Concepts used

| Concept | Where it appears |
|---------|------------------|
| `if-elif` logic | Intent matching and phrase checks ("how are you", "your name") |
| Functions | `tokenize()`, `respond()`, `demo()`, `interactive()` |
| Loops | The chat loop and the intent-scoring loop |
| Input / output | Console conversation with graceful exit on `bye` |
| Strings & regex | Tokenizing, synonym mapping, name detection |

## ⚙️ How it works

```mermaid
flowchart TD
    A[User types a message] --> B[Clean the text]
    B --> C{Name mentioned?<br/>'my name is ...'}
    C -- Yes --> D[Remember the name]
    C -- No --> E{Special phrase?<br/>'how are you' / 'your name'}
    D --> E
    E -- Yes --> F[Direct predefined reply]
    E -- No --> G[Tokenize: lowercase,<br/>drop stop-words, map synonyms]
    G --> H[Score every intent<br/>greeting, joke, time, help...]
    H --> I{Any intent matched?}
    I -- Yes --> J[Reply from that intent<br/>time/date answered live]
    I -- No --> K[Honest fallback:<br/>'I don't understand that yet']
    F --> L[Print reply, loop]
    J --> L
    K --> L
    L --> M{User said bye?}
    M -- No --> A
    M -- Yes --> N[Goodbye 👋]
```

Nova goes a step beyond plain keyword matching: it normalizes input
(synonyms like "hi" → "hello", even "Assalamualaikum" → "hello"), scores
intents instead of stopping at the first hit, remembers your name during the
conversation, and answers time/date questions dynamically. Unknown input
gets an honest fallback with suggestions — never a crash.

**Nova understands:** greetings · how-are-you · your-name · help · time ·
date · jokes · Python tips · AI automation · pricing · thanks · bye.

## 🖥️ Demo

Real output of `python chatbot.py --demo`:

```text
You:  Assalamualaikum
Nova: Hi there! Ask me about time, jokes, Python, or AI automation.

You:  My name is Hamid
Nova: Nice to meet you, Hamid! Ask me for help to see what I can do.

You:  How are you?
Nova: I'm doing great, thanks for asking! How can I help you today?

You:  What is the time?
Nova: The time is 08:50 PM.

You:  Tell me a joke
Nova: Why do programmers prefer dark mode? Because light attracts bugs.

You:  What is AI automation?
Nova: A chatbot like me can be trained on your FAQs and connected to your website or WhatsApp so customers get instant replies.

You:  How much does a chatbot cost?
Nova: Pricing depends on scope: a simple automation costs less than a full AI agent system. Message Hamid with what you want to automate for an exact quote.

You:  asdf qwerty
Nova: I don't understand that yet. Try asking about the time, a joke, Python, or AI automation — or type 'help'.

You:  Thanks, bye
Nova: Goodbye! Have a great day.
```

## ▶️ How to run

```bash
python chatbot.py          # chat with Nova interactively
python chatbot.py --demo   # scripted conversation, no input needed
```

## 🧪 How to test

```bash
python -m unittest discover -s tests -v
```

13 tests cover tokenizing (stop-words, synonyms, Urdu greeting), name
memory, how-are-you, name/help/time/date/joke/AI intents, the honest
fallback, empty input and goodbye.

## 🚀 Possible extensions

- Train intents from a JSON file so replies are editable without code changes
- Add a simple GUI (`tkinter`) or a web version
- Connect Nova to an LLM API for open-ended answers with rule-based guardrails
- Log conversations to a file for later analysis

---

[← Back to all tasks](../README.md)
