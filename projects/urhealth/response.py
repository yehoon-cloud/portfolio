

class CheckInResponse:

    def __init__(self, question, answer):
        self.question = question
        self.answer = answer

    def is_valid_response(self):
        if self.question.response_type == "scale":
            return isinstance(self.answer, int) and 1 <= self.answer <= 5

        if self.question.response_type == "yes_no":
            return isinstance(self.answer, bool)

        return False

    def get_score(self):
        return self.question.calculate_score(self.answer)

    def change_answer(self, new_answer):
        self.answer = new_answer

    def display_response(self):
        return f"{self.question.question} Answer: {self.answer}"