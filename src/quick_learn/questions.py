"""Sorteia as perguntas e embaralha as alternativas de cada partida."""

import random

from .question_bank import dificil, facil, medio


QUESTION_BANKS = {
    "Facil": facil.QUESTIONS,
    "Medio": medio.QUESTIONS,
    "Dificil": dificil.QUESTIONS,
}


def randomized_question(question):
    """Cria uma cópia com alternativas embaralhadas e gabarito ajustado."""
    stack, prompt, options, correct = question
    order = random.sample(range(len(options)), len(options))
    return stack, prompt, [options[index] for index in order], order.index(correct)


def build_match_questions(language, difficulty, previous_order):
    """Sorteia dez perguntas da trilha e da dificuldade escolhidas."""
    pool = QUESTION_BANKS[difficulty][language]
    selected = random.sample(pool, 10)
    order = [prompt for prompt, _ in selected]

    if order == previous_order:
        selected = selected[1:] + selected[:1]
        order = order[1:] + order[:1]

    questions = [
        randomized_question((language, prompt, options, 0))
        for prompt, options in selected
    ]
    return questions, order
