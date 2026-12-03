import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chatbot import Chatbot, tokenize


class TokenizeTests(unittest.TestCase):
    def test_stop_words_removed_and_synonyms_mapped(self) -> None:
        self.assertEqual(tokenize("Hi, what is the time?"), ["hello", "time"])

    def test_urdu_greeting_maps_to_hello(self) -> None:
        self.assertEqual(tokenize("Assalamualaikum"), ["hello"])


class ChatbotTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bot = Chatbot(rng=random.Random(1))

    def test_greeting(self) -> None:
        self.assertIn("Hello", self.bot.respond("hello"))

    def test_remembers_name(self) -> None:
        reply = self.bot.respond("My name is Hamid")
        self.assertIn("Hamid", reply)
        self.assertIn("Hamid", self.bot.respond("hello"))

    def test_time_and_date_are_dynamic(self) -> None:
        self.assertIn("time is", self.bot.respond("what time is it").lower())
        self.assertIn("today is", self.bot.respond("what is the date").lower())

    def test_joke_intent(self) -> None:
        reply = self.bot.respond("tell me a funny joke")
        self.assertTrue(reply)

    def test_ai_services_intent(self) -> None:
        reply = self.bot.respond("what is AI automation?")
        self.assertIn("automation", reply.lower())

    def test_unknown_input_is_honest(self) -> None:
        reply = self.bot.respond("zxqw blorp")
        self.assertIn("don't understand", reply)

    def test_empty_input(self) -> None:
        self.assertIn("type a message", self.bot.respond("   "))

    def test_how_are_you(self) -> None:
        reply = self.bot.respond("How are you?")
        self.assertIn("doing great", reply)

    def test_your_name(self) -> None:
        reply = self.bot.respond("What is your name?")
        self.assertIn("Nova", reply)

    def test_help_intent(self) -> None:
        reply = self.bot.respond("help")
        self.assertIn("joke", reply.lower())

    def test_goodbye(self) -> None:
        self.assertIn("Goodbye", self.bot.respond("bye"))


if __name__ == "__main__":
    unittest.main()
