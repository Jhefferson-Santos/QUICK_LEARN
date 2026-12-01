import unittest
from itertools import combinations
from unittest.mock import patch

from quick_learn.game_config import DIFFICULTIES, LANGUAGES
from quick_learn.questions import QUESTION_BANKS, build_match_questions


class MatchQuestionsTests(unittest.TestCase):
    def test_each_track_has_distinct_pools_for_each_difficulty(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                banks = [
                    {prompt for prompt, _ in QUESTION_BANKS[difficulty][language]}
                    for difficulty in DIFFICULTIES
                ]
                self.assertTrue(all(len(bank) >= 10 for bank in banks))
                for first, second in combinations(banks, 2):
                    self.assertTrue(first.isdisjoint(second))

    def test_match_uses_selected_pool_and_grades_shuffled_options(self):
        for difficulty in DIFFICULTIES:
            for language in LANGUAGES:
                with self.subTest(difficulty=difficulty, language=language):
                    pool = dict(QUESTION_BANKS[difficulty][language])
                    questions, order = build_match_questions(language, difficulty, [])
                    self.assertEqual(len(questions), 10)
                    self.assertEqual(len(set(order)), 10)
                    self.assertEqual(order, [prompt for _, prompt, _, _ in questions])
                    for stack, prompt, options, correct in questions:
                        self.assertEqual(stack, language)
                        self.assertEqual(len(set(options)), 3)
                        self.assertCountEqual(options, pool[prompt])
                        self.assertEqual(options[correct], pool[prompt][0])

    def test_rematch_changes_an_identical_draw(self):
        language, difficulty = "API", "Dificil"
        with patch(
            "quick_learn.questions.random.sample",
            side_effect=lambda pool, count: list(pool)[:count],
        ):
            _, previous_order = build_match_questions(language, difficulty, [])
            questions, order = build_match_questions(language, difficulty, previous_order)

        self.assertCountEqual(order, previous_order)
        self.assertNotEqual(order, previous_order)
        self.assertEqual(order, [prompt for _, prompt, _, _ in questions])
