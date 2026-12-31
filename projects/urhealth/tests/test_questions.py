

import unittest

from questions import CheckInQuestions, Question
from response import CheckInResponse

class TestLoadQuestions(unittest.TestCase):
    def setUp(self):
        self.questions = CheckInQuestions.load_questions()

    def test_loads_all_questions(self):
        self.assertEqual(len(self.questions), 50)

    def test_returns_question_objects(self):
        for question in self.questions:
            self.assertIsInstance(question, Question)

    def test_question_ids_are_unique(self):
        ids = [question.question_id for question in self.questions]

        self.assertEqual(len(ids),len(set(ids)))

    def test_question_ids_are_sequential(self):
        ids = [question.question_id for question in self.questions]

        self.assertEqual(ids, list(range(1, 51)))

    def test_have_required_attribute(self):
        for question in self.questions:
            self.assertIsNotNone(question.category)
            self.assertIsNotNone(question.question)
            self.assertIsInstance(question.reverse_score, bool)

class TestCheckInResponse(unittest.TestCase):

    def test_valid_scale_response(self):
        question = Question(
            1,
            "Physical Health",
            "How do you feel today?",
            False,
            "scale"
        )

        response = CheckInResponse(question, 4)

        self.assertTrue(response.is_valid_response())

    def test_invalid_scale_response(self):
        question = Question(
            1,
            "Physical Health",
            "How do you feel today?",
            False,
            "scale"
        )

        response = CheckInResponse(question, 6)

        self.assertFalse(response.is_valid_response())

    def test_valid_yes_no_response(self):
        question = Question(
            2,
            "Physical Health",
            "Have you experienced pain?",
            False,
            "yes_no"
        )

        response = CheckInResponse(question, True)

        self.assertTrue(response.is_valid_response())

    def test_invalid_yes_no_response(self):
        question = Question(
            2,
            "Physical Health",
            "Have you experienced pain?",
            False,
            "yes_no"
        )

        response = CheckInResponse(question, 4)

        self.assertFalse(response.is_valid_response())

if __name__ == "__main__":
    unittest.main()
