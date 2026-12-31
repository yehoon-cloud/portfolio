

import unittest
from unittest.mock import patch

from questionnaire import Questionnaire, convert_answer, run_questionnaire

class TestQuestionnaire(unittest.TestCase):

    def setUp(self):
        self.questionnaire = Questionnaire()

    def test_gets_ten_daily_questions(self):
        questions = self.questionnaire.get_daily_questions(10)

        self.assertEqual(len(questions), 10)
    def test_daily_questions_are_unique(self):
        questions = self.questionnaire.get_daily_questions(10)
        question_ids = [question.question_id for question in questions]

        self.assertEqual(len(question_ids), len(set(question_ids)))

    def test_daily_questions_include_each_category(self):
        questions = self.questionnaire.get_daily_questions(10)
        categories = {question.category for question in questions}

        all_categories = {
            question.category
            for question in self.questionnaire.questions
        }

        self.assertTrue(all_categories.issubset(categories))
        
    def test_convert_scale_answer(self):
        self.assertEqual(convert_answer("4", "scale"), 4)

    def test_convert_invalid_scale_answer(self):
        self.assertIsNone(convert_answer("hello", "scale"))

    def test_convert_yes_answer(self):
        self.assertTrue(convert_answer("yes", "yes_no"))

    def test_convert_no_answer(self):
        self.assertFalse(convert_answer("no", "yes_no"))

    def test_convert_invalid_yes_no_answer(self):
        self.assertIsNone(convert_answer("maybe", "yes_no"))

    def test_add_valid_response(self):
        question = self.questionnaire.questions[0]

        response = self.questionnaire.add_response(question, 4)

        self.assertIsNotNone(response)
        self.assertEqual(len(self.questionnaire.responses), 1)

    def test_reject_invalid_response(self):
        question = self.questionnaire.questions[0]

        response = self.questionnaire.add_response(question, 6)

        self.assertIsNone(response)
        self.assertEqual(len(self.questionnaire.responses), 0)

    def test_total_score(self):
        first_q = self.questionnaire.questions[0]
        second_q = self.questionnaire.questions[1]

        self.questionnaire.add_response(first_q, 4)
        self.questionnaire.add_response(second_q, 3)

        self.assertEqual(
            self.questionnaire.calculate_total_score(),
            7
        )

    def test_overall_average_averages_category_averages(self):
        physical = next(
            q for q in self.questionnaire.questions
            if q.category == "Physical Well-Being"
        )
        
        emotional = next(
            q for q in self.questionnaire.questions
            if q.category == "Emotional Well-Being"
        )

        self.questionnaire.add_response(physical, 4)
        self.questionnaire.add_response(emotional, 2)

        self.assertEqual(
            self.questionnaire.calculate_overall_avg(), 3.0
        )

    def test_overall_avg_using_reverse_score(self):
        reverse_question = next(
            q for q in self.questionnaire.questions
            if q.reverse_score
        )
        normal_question = next(
            q for q in self.questionnaire.questions
            if q.category != reverse_question.category
            and q.response_type == "scale"
        )

        self.questionnaire.add_response(reverse_question, 4)
        self.questionnaire.add_response(normal_question, 4)

        self.assertEqual(
            self.questionnaire.calculate_overall_avg(), 3.0
        )

    def test_overall_average_is_none_without_responses(self):
        self.assertIsNone(
            self.questionnaire.calculate_overall_avg()
        )

    @patch("questionnaire.Database")
    @patch("questionnaire.Questionnaire.get_daily_questions")
    @patch("builtins.input", side_effect=["4"] * 10)
    def test_full_questionnaire(
        self,
        mock_input,
        mock_get_daily_questions,
        mock_database
    ):
        daily_questions = [
            question
            for question in self.questionnaire.questions
            if question.response_type == "scale"
        ][:10]

        mock_get_daily_questions.return_value = daily_questions

        database = mock_database.return_value
        database.create_check_in.return_value = 1

        run_questionnaire()

        database.create_check_in.assert_called_once()
        self.assertEqual(mock_input.call_count, 10)
        self.assertEqual(database.save_response.call_count, 10)
        database.save_total_score.assert_called_once()
        self.assertTrue(database.save_category_score.called)

if __name__ == "__main__":
    unittest.main()