from dataclasses import dataclass

MAX_SCORE = 70
CAPTURE_GOAL = 50


@dataclass
class MatchStats:
    score: int = 0
    bonuses: int = 0
    lives: int = 3
    correct_answers: int = 0
    wrong_answers: int = 0
    obstacles_avoided: int = 0
    collisions: int = 0
    jumps: int = 0

    def record_answer(self, *, correct: bool, special: bool) -> None:
        if not correct:
            self.wrong_answers += 1
            self.lives -= 1
            return

        self.correct_answers += 1
        if special:
            self.bonuses += 1
        else:
            self.score += 10

    def record_collision(self) -> None:
        self.collisions += 1
        self.lives -= 1

    def spend_bonus(self) -> bool:
        if self.bonuses < 1:
            return False
        self.bonuses -= 1
        return True

    def accuracy(self) -> int:
        answered = self.correct_answers + self.wrong_answers
        return round(self.correct_answers * 100 / answered) if answered else 0

