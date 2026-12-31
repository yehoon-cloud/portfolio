

class Question:
    def __init__(self, question_id, category, question, reverse_score = False, response_type = "scale"):
        self.question_id = question_id
        self.category = category
        self.question = question
        self.reverse_score = reverse_score
        self.response_type = response_type

    def calculate_score(self, response):
        if self.response_type == "yes_no":
            if response is True:
                score = 5
            else:
                score = 1

            if self.reverse_score:
                return 6 - score
            
            return score

        if self.response_type == "scale":
            if self.reverse_score:
                return 6 - response
            return response

        raise ValueError("Unsupported response type")

class CheckInQuestions:

    QUESTION_DATA = [
        (1,
         "Physical Well-Being",
         "How would you rate your physical health today?",
         False,
         "scale"),
        
        (2, 
         "Physical Well-Being",
         "Have you experienced any pain or physical discomfort recently?",
         False,
         "scale"),

        (3,
        "Physical Well-Being",
        "How many hours of sleep did you get last night?",
        False,
         "scale"),

        (4, 
         "Physical Well-Being",
         "How would you rate your quality of sleep?",
         False,
         "scale"),

        (5, 
         "Physical Well-Being",
         "How physically active have you been today?",
         False,
         "scale"),

        (6, 
        "Physical Well-Being",
        "How rested did you feel when you woke up today?",
        False,
        "scale"),

        (7, 
        "Physical Well-Being",
        "How much physical energy did you have today?",
        False,
        "scale"),

        (8, 
        "Physical Well-Being",
        "Did physical discomfort make it harder to do your usual activities today",
        False,
        "yes_no"),

        (9, 
        "Physical Well-Being",
        "How comfortable did your body feel during your usual activities today",
        False,
        "scale"),

        (10, 
        "Physical Well-Being",
        "How satisfied are you with your physical activity this week?",
        False,
        "scale"),

        (11, 
         "Emotional Well-Being",
         "How would you rate your mood today?",
         False,
         "scale"),

        (12,
         "Emotional Well-Being",
         "How stressed have you felt recently?",
         True,
         "scale"),

        (13, 
         "Emotional Well-Being",
         "How often have you felt anxious or overwhelmed?",
         False,
         "scale"),

        (14, 
         "Emotional Well-Being",
         "How well have you been able to focus today?",
         False,
         "scale"),

        (15,
         "Emotional Well-Being",
         "How supported or connected do you feel right now?",
         False,
         "scale"),

        (16,
        "Emotional Well-Being",
        "How hopeful have you felt about the next few days?",
        False,
        "scale"),

        (17,
        "Emotional Well-Being",
        "How often did you feel calm today?",
        False,
        "scale"),

        (18,
        "Emotional Well-Being",
        "How manageable did your emotions feel today?",
        False,
        "scale"),

        (19,
        "Emotional Well-Being",
        "How often did you feel discouraged today?",
        True,
        "scale"),

        (20,
        "Emotional Well-Being",
        "Did your mood make it harder to do something important today?",
        True,
        "yes_no"),

        (21,
        "Healthy Habits",
        "How well would you rate your energy level?",
        False,
         "scale"),

        (22,
         "Healthy Habits",
         "How much water have you had today?",
         False,
         "scale"),

        (23,
         "Healthy Habits",
         "How balanced would you describe your meals today?",
         False,
         "scale"),

        (24, 
         "Healthy Habits",
         "How much time have you spent relaxing or taking breaks?",
         False,
         "scale"),

        (25, 
         "Healthy Habits",
         "How confident are you in maintaining healthy habits this week?",
         False,
         "scale"),

        (26,
         "Healthy Habits",
         "How many balanced meals have you had today?",
         False,
         "scale"),

        (27, 
         "Healthy Habits",
         "How often have you eaten fruits or vegetables today?",
         False,
         "scale"),

        (28, 
         "Healthy Habits",
         "How satisfied are you with your eating habits?",
         False,
         "scale"),

        (29,
         "Healthy Habits",
         "Did you skip any meals today?",
         False,
         "yes_no"),

         (30,
        "Healthy Habits",
        "Did you make time for movement and exercise today?",
        False,
        "yes_no"),
 
        (31,
        "Social Support & Safety",
        "How connected do you feel  to your friends, family, or your community?",
        False,
         "scale"),

        (32,
         "Social Support & Safety",
         "Have you spent meaningful time with someone recently?",
         False,
         "yes_no"),

        (33,
         "Social Support & Safety",
         "Do you feel comfortable asking for support when needed?",
         False,
         "yes_no"),

        (34, 
         "Social Support & Safety",
         "How lonely have you felt recently?",
         True,
         "scale"),

        (35,
         "Social Support & Safety",
         "Do you currently feel safe in your home and surroundings?",
         False,
         "yes_no"),

        (36,
         "Social Support & Safety",
         "Have you experienced anything recently that made you feel unsafe?",
         True,
         "yes_no"),

        (37,
         "Social Support & Safety",
         "Do you have someone you can contact during an emergency?",
         False,
         "yes_no"),

        (38,
        "Social Support & Safety",
        "Did you feel listened to by someone you spoke to today?",
        False,
        "yes_no"),

        (39,
        "Social Support & Safety",
        "How satisfied are you with the support available to you?",
        False,
        "scale"),

        (40,
        "Social Support & Safety",
        "Did you feel isolated from others today?",
        True,
        "yes_no"),

        (41,
         "Life Balance & Self-Care",
         "How manageable did your responsibilities feel today?",
         False,
         "scale"),

        (42,
         "Life Balance & Self-Care",
         "How well did you make time for yourself?",
         False,
         "scale"),

        (43,
         "Life Balance & Self-Care",
         "How confident are you in completing important tasks?",
         False,
         "scale"),

        (44,
         "Life Balance & Self-Care",
         "How often have you felt overwhelmed by school, work, or personal responsibilities?",
         False,
         "scale"),

        (45, 
         "Life Balance & Self-Care",
         "How much time did you spend doing something enjoyable today?",
         False,
         "scale"),

        (46,
         "Life Balance & Self-Care",
         "How well did you make time for yourself today?",
         False,
         "scale"),

        (47, 
         "Life Balance & Self-Care",
         "How satisfied are you with your school-life / work-life balance?",
         False,
         "scale"),

        (48, 
        "Life Balance & Self-Care",
        "Were you able to take a break when you needed one today?",
        False,
        "yes_no"),

        (49, 
        "Life Balance & Self-Care",
        "Did you do something today that helped you relax?",
        False,
        "scale"),

        (50, 
        "Life Balance & Self-Care",
        "How confident are you that you can manage your responsibilities tomomorrow?",
        False,
        "scale"),

    ]

    @classmethod
    def load_questions(cls):
        return [
            Question(question_id, category, question, reverse_score, response_type)
            for question_id, category, question, reverse_score, response_type
            in cls.QUESTION_DATA
        ]
  

    
