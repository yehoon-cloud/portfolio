

from questions import CheckInQuestions
from response import CheckInResponse
from database import Database
import random

def test():
    questions = CheckInQuestions.load_questions()

    print("Number of questions: ", len(questions))

    for question in questions:
        print(question.question)

class Questionnaire:
    def __init__(self):
        self.questions = CheckInQuestions.load_questions()
        self.responses = []

    def get_questions_by_category(self, category):
        return [
            question
            for question in self.questions
            if question.category == category
        ]

    def add_response(self, question, answer):
        response = CheckInResponse(question, answer)

        if response.is_valid_response():
            self.responses.append(response)
            return response

        return None
    

    def calculate_total_score(self):
        return sum(
            responses.get_score()
            for responses in self.responses
        )

    def calculate_scores_by_category(self):
        category_scores = {}

        for response in self.responses:
            category = response.question.category
            score = response.get_score()

            if category not in category_scores:
                category_scores[category] = 0

            category_scores[category] += score

        return category_scores

    
    def get_daily_questions(self, number_of_questions=10):
        questions_by_category = {}

        for question in self.questions:
            category = question.category
            questions_by_category.setdefault(category, []).append(question)

        daily_questions = []

        for category_questions in questions_by_category.values():
            selected_question = random.choice(category_questions)
            daily_questions.append(selected_question)
            category_questions.remove(selected_question)

        while len(daily_questions) < number_of_questions:
            available_categories = [
                category
                for category, category_questions in questions_by_category.items()
                if category_questions
            ]

            selected_category = random.choice(available_categories)
            selected_question = random.choice(
                questions_by_category[selected_category]
            )

            daily_questions.append(selected_question)
            questions_by_category[selected_category].remove(selected_question)

        random.shuffle(daily_questions)

        return daily_questions

        

    def calculate_category_avg(self):
        category_scores = {}
        category_counts = {}

        for response in self.responses:
            category = response.question.category
            score = response.get_score()

            category_scores[category] = category_scores.get(category, 0) + score
            category_counts[category] = category_counts.get(category, 0) + 1

        return {
            category: category_scores[category] / category_counts[category]
            for category in category_scores
        }

    def calculate_overall_avg(self):
        category_avgs = self.calculate_category_avg()

        if not category_avgs: 
            return None

        return sum(category_avgs.values()) / len(category_avgs)

    

def convert_answer(answer, response_type):
    answer = answer.strip().lower()

    if response_type == "scale":
        if answer.isdigit():
            return int(answer)
        return None

    if response_type == "yes_no":
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False

    return None

def run_questionnaire():
    questionnaire = Questionnaire()
    database = Database()

    check_in_id = database.create_check_in()
    daily_questions = questionnaire.get_daily_questions(10)

    for question in daily_questions:
        print()
        print(question.question)

        if question.response_type == "scale":
            print("Enter a number from 1 to 5.")
        else:
            print("Enter yes or no")

        while True:
            answer_text = input("Answer: ")

            answer = convert_answer(
                answer_text,
                question.response_type
            )

            response = questionnaire.add_response(question, answer)

            if response is not None:
                break

            print("Invalid Answer. Please try again.")

        database.save_response(check_in_id, response)

    total_score = questionnaire.calculate_total_score()
    category_scores = questionnaire.calculate_category_avg()

    database.save_total_score(check_in_id, total_score)

    for category, score in category_scores.items():
        database.save_category_score(
            check_in_id,
            category,
            score
        )

    print()
    print("Questionnaire complete!")
    print("Total score:", total_score)
    print()
    print("Category scores: ")
    for category, score in category_scores.items():
        print(f"{category}: {score:.2f}")

if __name__ == "__main__":
    run_questionnaire()