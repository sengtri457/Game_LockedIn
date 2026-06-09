class GameState:
    def __init__(self):
        self.scene = "title"
        self.current_room = 0
        self.rooms_cleared = []
        self.q_index = 0
        self.wrong_count = 0
        self.score = 0
        self.feedback = ""
        self.feedback_timer = 0
        self.quiz_max_time = 20 * 60
        self.quiz_timer = 0
        self.saved = False
        self.bg_index = 0
        self.particles = []
        self.active_questions = []
        self.correct_answer_text = ""
        self.difficulty = "normal"
        self.has_key = False
        self.room_timer = 0
        self.room_max_time = 60 * 60
        self.hint_disabled = []

    def reset(self):
        self.__init__()
