"""Reúne as trilhas, os personagens e as opções de dificuldade."""

from .visual_config import CYAN, GREEN, PURPLE


DIFFICULTIES = ("Facil", "Medio", "Dificil")
LANGUAGES = ["Python", "Java", "C#", "API", "SQL"]

LANG_STYLE = {
    "Python": ((53, 114, 165), "Py", "Simples e popular", "py"),
    "Java": ((231, 111, 40), "Jv", "Orientada a objetos", "java"),
    "C#": ((124, 82, 196), "C#", "Ecossistema .NET", "cs"),
    "API": ((30, 170, 140), "{ }", "Sistemas conversando", "http"),
    "SQL": ((52, 152, 219), "DB", "Consulta de dados", "sql"),
}

PLAYER_OPTIONS = [
    ("ANALISTA", "ANALISTA DE TI", CYAN),
    ("JIU-JITSU-M", "JIU-JITSU MASC.", (122, 92, 210)),
    ("JIU-JITSU-F", "JIU-JITSU FEM.", (220, 102, 168)),
    ("nun", "RELIGIOSA", (102, 188, 126)),
    ("MAROMBEIRO", "MAROMBEIRO", (232, 132, 62)),
    ("MAROMBEIRA", "MAROMBEIRA", (218, 94, 130)),
    ("police", "POLICIAL", (64, 164, 220)),
]

PLAYER_LABELS = {key: label for key, label, _ in PLAYER_OPTIONS}

DIFF_INFO = {
    "Facil": {"label": "FÁCIL", "desc": "Conceitos introdutórios\ne estruturas básicas", "stars": 1, "color": GREEN},
    "Medio": {"label": "MÉDIO", "desc": "Aplicação dos fundamentos\ne leitura de código", "stars": 2, "color": CYAN},
    "Dificil": {"label": "DIFÍCIL", "desc": "Raciocínio lógico e\ncombinação de conceitos", "stars": 3, "color": PURPLE},
}

MAP_LABEL = {"Facil": "BAIRRO", "Medio": "CENTRO URBANO", "Dificil": "CIDADE NOTURNA"}

RUNNER_PLAYER_X = 175
RUNNER_PLAYER_SCALE = 1.05
RUNNER_PLAYER_FOOT_X = RUNNER_PLAYER_X + 42 * RUNNER_PLAYER_SCALE
RUNNER_SEGMENT_MS = {"Facil": 6500, "Medio": 7500, "Dificil": 8500}

OBSTACLE_SPAWN_FRAMES = {"Facil": (105, 145), "Medio": (78, 112), "Dificil": (56, 86)}

OBSTACLES_BY_LEVEL = {
    "Facil": ["BURACO", "CONE", "CACHORRO", "LIXEIRA"],
    "Medio": ["BURACO", "MURO", "CARRO", "CACHORRO", "CONE", "LIXEIRA", "BARREIRA"],
    "Dificil": ["BURACO", "MURO", "CARRO", "CACHORRO", "CONE", "BARREIRA", "CARRO", "MURO"],
}
