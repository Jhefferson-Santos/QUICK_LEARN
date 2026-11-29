"""
OPERACAO CAPTURA 2.0  |  QUICK LEARN
Runner 2D educativo em Pygame.

Instalar:
    py -3.13 -m pip install pygame==2.6.1

Executar:
    py -3.13 operacao_captura.py

Controles:
    ESPACO / SETA PARA CIMA: pular
    1, 2, 3 ou clique: responder
    1 a 7 ou clique: escolher personagem
    L: abrir biblioteca de estudos (custa 1 bônus, dura 20 segundos)
    ENTER: continuar
    ESC: voltar / fechar
"""

import math
import os
import random
import re
import sys
import webbrowser
from array import array
import pygame
from .study_content import STUDY

pygame.init()

W, H = 1280, 720
FPS = 60
MAX_SCORE = 70
CAPTURE_GOAL = 50
STUDY_SECONDS = 20
RUNNER_SEGMENT_MS = {"Facil": 6500, "Medio": 7500, "Dificil": 8500}
OBSTACLE_SPAWN_FRAMES = {"Facil": (105, 145), "Medio": (78, 112), "Dificil": (56, 86)}
# DISPLAY e a janela real; SCREEN e o quadro onde tudo e desenhado.
# Isso permite aplicar tremor de tela, fade e efeitos finais sem mexer nas cenas.
DISPLAY = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)
SCREEN = pygame.Surface((W, H)).convert()
pygame.display.set_caption("Operação Captura | Quick Learn")
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
CLOCK = pygame.time.Clock()

# ---------------------------------------------------------------- Paleta
INK = (19, 27, 43)
NAVY = (27, 42, 66)
PANEL = (239, 244, 250)
WHITE = (250, 252, 255)
MUTED = (166, 181, 201)
CYAN = (57, 196, 220)
LIME = (156, 220, 91)
GOLD = (255, 196, 74)
RED = (230, 85, 85)
GREEN = (67, 183, 124)
PURPLE = (151, 115, 220)
PINK = (255, 105, 180)
OUTLINE = (30, 24, 34)

FONT_NAMES = "segoeui,segoeuivariable,seguiemj,opensans,arial,helvetica"


def make_font(size, bold=False):
    return pygame.font.SysFont(FONT_NAMES, size, bold=bold)


def fit_font(value, max_width, start_size=52, min_size=24, bold=True):
    """Retorna uma fonte que mantém o texto dentro da largura informada."""
    for size in range(start_size, min_size - 1, -2):
        candidate = make_font(size, bold)
        if candidate.size(str(value))[0] <= max_width:
            return candidate
    return make_font(min_size, bold)


FONT = make_font(22)
SMALL = make_font(17)
TINY = make_font(14)
BOLD = make_font(25, True)
MID_BOLD = make_font(32, True)
BTN_FONT = make_font(22, True)
TITLE = make_font(52, True)
HUGE = make_font(66, True)
GIANT = make_font(92, True)
CODE_FONT = pygame.font.SysFont("consolas,cascadiamono,dejavusansmono,couriernew", 18)


class SoundBank:
    """Efeitos sonoros sintetizados, sem depender de arquivos externos."""

    def __init__(self):
        self.enabled = True
        self.available = False
        self.sounds = {}
        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.sounds = {
                "jump": self._make([(520, .06, .22), (720, .08, .18)]),
                "correct": self._make([(660, .07, .22), (880, .10, .24)]),
                "bonus": self._make([(660, .06, .20), (880, .06, .22), (1100, .12, .25)]),
                "wrong": self._make([(240, .10, .22), (150, .18, .24)]),
                "hit": self._make([(115, .16, .30)]),
                "start": self._make([(440, .06, .18), (660, .08, .20), (880, .12, .22)]),
                "win": self._make([(523, .10, .22), (659, .10, .22), (784, .10, .24), (1047, .22, .28)]),
                "lose": self._make([(330, .12, .20), (247, .14, .22), (165, .24, .24)]),
            }
            self.available = True
        except pygame.error:
            self.enabled = False

    @staticmethod
    def _make(pattern):
        rate = 22050
        samples = array("h")
        for frequency, duration, volume in pattern:
            count = max(1, int(rate * duration))
            attack = max(1, int(rate * .008))
            release = max(1, int(rate * .035))
            for i in range(count):
                envelope = min(1.0, i / attack, (count - i) / release)
                value = math.sin(math.tau * frequency * i / rate)
                samples.append(int(32767 * volume * envelope * value))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if self.available and self.enabled and name in self.sounds:
            self.sounds[name].play()

    def toggle(self):
        self.enabled = not self.enabled if self.available else False
        if self.available and not self.enabled:
            pygame.mixer.stop()
        return self.enabled


SFX = SoundBank()


# ---------------------------------------------------------------- Sprites
def load_sprite(filename):
    path = os.path.join(ASSET_DIR, filename)
    try:
        return pygame.image.load(path).convert_alpha()
    except (pygame.error, FileNotFoundError):
        return None


SPRITES = {
    "police": load_sprite("policial.png"),
    "police_victory": load_sprite("policial_vitoria.png"),
    "thief": load_sprite("ladrao.png"),
    "JIU-JITSU-F": load_sprite("jiu_jitsu_feminina.png"),
    "JIU-JITSU-M": load_sprite("jiu_jitsu_masculino_final.png"),
    "MAROMBEIRO": load_sprite("marombeiro_novo.png"),
    "MAROMBEIRA": load_sprite("marombeira.png"),
    "ANALISTA": load_sprite("analista_ti_final_alianca.png"),
    "nun": load_sprite("religiosa_jovem.png"),
}


# Ciclos de corrida em 6 poses, armazenados em uma unica spritesheet (opcional).
def load_run_cycles():
    path = os.path.join(ASSET_DIR, "corrida_spritesheet.png")
    try:
        sheet = pygame.image.load(path).convert_alpha()
        cell_w, cell_h = sheet.get_width() // 6, sheet.get_height() // 2
        cycles = {"police": [], "thief": []}
        for key, row in (("police", 0), ("thief", 1)):
            for col in range(6):
                rect = pygame.Rect(col * cell_w, row * cell_h, cell_w, cell_h)
                cycles[key].append(sheet.subsurface(rect).copy())
        return cycles
    except (pygame.error, FileNotFoundError, ZeroDivisionError):
        return {"police": [], "thief": []}


RUN_CYCLES = load_run_cycles()

LANGUAGES = ["Python", "Java", "C#", "API", "SQL"]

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

# Material autoral resumido, organizado em trilhas inspiradas na estrutura didatica
# de tutoriais como W3Schools. Os links externos abrem o material complementar.
STUDY_LEGACY = {
    "Python": [
        ("Variaveis", "Variaveis guardam valores que podem ser usados e alterados no programa.",
         'nome = "Ana"\nidade = 20\nprint(nome, idade)',
         "Use nomes claros. Python cria a variavel quando voce atribui um valor.",
         "https://www.w3schools.com/python/python_variables.asp"),
        ("Tipos de dados", "Os tipos definem a natureza do valor: inteiro, decimal, texto ou logico.",
         'idade = 20       # int\npreco = 19.90    # float\nnome = "Leo"     # str\nativo = True     # bool',
         "int: inteiro | float: decimal | str: texto | bool: verdadeiro/falso.",
         "https://www.w3schools.com/python/python_datatypes.asp"),
        ("Condicionais", "if, elif e else permitem executar caminhos diferentes conforme uma condicao.",
         'pontos = 80\nif pontos >= 75:\n    print("Capturado")\nelse:\n    print("Escapou")',
         "A indentacao define o bloco que pertence a cada condicao.",
         "https://www.w3schools.com/python/python_conditions.asp"),
        ("Repeticoes", "for percorre sequencias. while repete enquanto uma condicao for verdadeira.",
         'for numero in range(3):\n    print(numero)\n\ncontador = 0\nwhile contador < 3:\n    contador += 1',
         "Cuidado com loops while sem uma condicao que possa terminar.",
         "https://www.w3schools.com/python/python_while_loops.asp"),
        ("Funcoes", "Funcoes agrupam instrucoes reutilizaveis e podem receber parametros.",
         'def somar(a, b):\n    return a + b\n\nresultado = somar(2, 3)\nprint(resultado)',
         "def declara a funcao. return devolve um resultado para quem chamou.",
         "https://www.w3schools.com/python/python_functions.asp"),
    ],
    "Java": [
        ("Variaveis", "Em Java, a variavel e declarada com um tipo antes do nome.",
         'int idade = 20;\ndouble preco = 19.90;\nString nome = "Ana";\nboolean ativo = true;',
         "Java e uma linguagem estaticamente tipada: o tipo faz parte da declaracao.",
         "https://www.w3schools.com/java/java_variables.asp"),
        ("Condicionais", "if e else executam blocos diferentes de acordo com uma expressao booleana.",
         'int pontos = 80;\nif (pontos >= 75) {\n    System.out.println("Capturado");\n} else {\n    System.out.println("Escapou");\n}',
         "Em Java, blocos de codigo normalmente ficam entre chaves.",
         "https://www.w3schools.com/java/java_conditions.asp"),
        ("Loops", "for e while repetem instrucoes sem precisar copiar o mesmo codigo.",
         'for (int i = 0; i < 3; i++) {\n    System.out.println(i);\n}\n\nint n = 0;\nwhile (n < 3) n++;',
         "No for classico, observe inicializacao, condicao e atualizacao.",
         "https://www.w3schools.com/java/java_while_loop.asp"),
        ("Metodos", "Metodos organizam comportamentos e podem receber parametros e retornar valores.",
         'static int somar(int a, int b) {\n    return a + b;\n}\n\nint total = somar(2, 3);',
         "O tipo antes do nome indica o tipo de retorno. void significa sem retorno.",
         "https://www.w3schools.com/java/java_methods.asp"),
    ],
    "C#": [
        ("Variaveis", "Variaveis armazenam dados. C# exige que o tipo seja conhecido.",
         'int idade = 20;\ndouble preco = 19.90;\nstring nome = "Ana";\nbool ativo = true;',
         "int, double, string e bool sao tipos comuns em programas C#.",
         "https://www.w3schools.com/cs/cs_variables.php"),
        ("Condicionais", "if, else if e else permitem escolher qual bloco sera executado.",
         'int pontos = 80;\nif (pontos >= 75)\n{\n    Console.WriteLine("Capturado");\n}\nelse\n{\n    Console.WriteLine("Escapou");\n}',
         "Use == para comparar igualdade. Um unico = atribui um valor.",
         "https://www.w3schools.com/cs/cs_conditions.php"),
        ("Repeticoes", "for e while repetem comandos de acordo com uma condicao.",
         'for (int i = 0; i < 3; i++)\n{\n    Console.WriteLine(i);\n}',
         "O contador normalmente comeca em zero e aumenta a cada iteracao.",
         "https://www.w3schools.com/cs/cs_for_loop.php"),
        ("Metodos", "Metodos agrupam uma tarefa e podem retornar um resultado.",
         'static int Somar(int a, int b)\n{\n    return a + b;\n}\n\nint total = Somar(2, 3);',
         "Em C#, nomes de metodos costumam usar PascalCase.",
         "https://www.w3schools.com/cs/cs_methods.php"),
    ],
    "API": [
        ("O que e uma API?", "API e uma interface que permite que sistemas conversem e compartilhem funcionalidades ou dados.",
         "Aplicativo -> requisicao HTTP -> API -> servidor\nServidor -> resposta JSON -> aplicativo",
         "Uma API define regras de comunicacao. Uma Web API e acessada pela web.",
         "https://www.w3schools.com/whatis/whatis_api.asp"),
        ("Metodos HTTP", "Metodos HTTP indicam a acao desejada sobre um recurso.",
         "GET     consultar dados\nPOST    criar/enviar dados\nPUT     atualizar um recurso\nDELETE  remover um recurso",
         "GET costuma consultar. POST costuma criar. PUT atualiza. DELETE remove.",
         "https://www.w3schools.com/tags/ref_httpmethods.asp"),
        ("JSON", "JSON e um formato textual leve para trocar dados entre sistemas.",
         '{\n  "nome": "Ana",\n  "idade": 20,\n  "ativo": true\n}',
         "JSON usa pares chave/valor. Textos ficam entre aspas duplas.",
         "https://www.w3schools.com/js/js_json_intro.asp"),
        ("Status HTTP", "O codigo de status informa o resultado de uma requisicao.",
         "200 OK       sucesso\n201 Created  criado\n400 Bad Request\n401 Unauthorized\n404 Not Found\n500 Server Error",
         "O status ajuda a identificar se a requisicao funcionou ou qual erro ocorreu.",
         "https://www.w3schools.com/tags/ref_httpmessages.asp"),
    ],
    "SQL": [
        ("SELECT", "SELECT consulta colunas de uma tabela em um banco de dados.",
         "SELECT nome, idade\nFROM usuarios;",
         "SELECT * consulta todas as colunas. Prefira listar colunas quando possivel.",
         "https://www.w3schools.com/sql/sql_select.asp"),
        ("WHERE", "WHERE filtra registros de acordo com uma condicao.",
         "SELECT nome\nFROM usuarios\nWHERE idade >= 18;",
         "WHERE reduz os resultados para as linhas que atendem ao criterio.",
         "https://www.w3schools.com/sql/sql_where.asp"),
        ("INSERT", "INSERT INTO adiciona novos registros a uma tabela.",
         "INSERT INTO usuarios (nome, idade)\nVALUES ('Ana', 20);",
         "Informe as colunas e os valores correspondentes na mesma ordem.",
         "https://www.w3schools.com/sql/sql_insert.asp"),
        ("JOIN", "JOIN combina registros relacionados entre duas ou mais tabelas.",
         "SELECT pedidos.id, clientes.nome\nFROM pedidos\nINNER JOIN clientes\nON pedidos.cliente_id = clientes.id;",
         "INNER JOIN retorna registros que possuem correspondencia nos dois lados.",
         "https://www.w3schools.com/sql/sql_join.asp"),
    ],
}

QUESTIONS = [
    # Python
    ("Python", "Qual comando exibe uma mensagem no terminal?", ["print()", "input()", "return"], 0),
    ("Python", "Qual estrutura executa um bloco quando a condicao e verdadeira?", ["for", "if", "import"], 1),
    ("Python", "O que o operador % retorna?", ["A divisao inteira", "O resto da divisao", "A potencia"], 1),
    ("Python", "Qual funcao recebe um texto digitado pelo usuario?", ["input()", "len()", "type()"], 0),
    ("Python", "Qual tipo representa uma sequencia de texto?", ["bool", "str", "float"], 1),
    ("Python", "Como uma lista e delimitada em Python?", ["Com colchetes", "Com chaves", "Com parenteses apenas"], 0),
    ("Python", "Qual palavra inicia a definicao de uma funcao?", ["class", "def", "func"], 1),
    ("Python", "Qual operador compara se dois valores sao iguais?", ["=", "==", "=>"], 1),
    ("Python", "Qual estrutura percorre os itens de uma sequencia?", ["for", "try", "pass"], 0),
    ("Python", "Qual valor logico representa verdadeiro?", ["true", "TRUE", "True"], 2),
    # Java
    ("Java", "Qual tipo e usado para armazenar verdadeiro ou falso?", ["String", "int", "boolean"], 2),
    ("Java", "Qual palavra indica que um metodo nao retorna valor?", ["void", "static", "return"], 0),
    ("Java", "Qual comando exibe uma linha no console?", ["System.out.println()", "Console.WriteLine()", "print()"], 0),
    ("Java", "Qual tipo armazena numeros inteiros?", ["double", "int", "String"], 1),
    ("Java", "Qual simbolo encerra a maioria das instrucoes?", ["Dois-pontos", "Ponto e virgula", "Virgula"], 1),
    ("Java", "Qual palavra cria um novo objeto?", ["new", "create", "object"], 0),
    ("Java", "Qual estrutura escolhe entre dois caminhos?", ["if/else", "import", "package"], 0),
    ("Java", "Qual metodo inicia a execucao de um programa Java?", ["start()", "main()", "run()"], 1),
    ("Java", "Qual operador compara igualdade entre valores primitivos?", ["=", "==", "!"], 1),
    ("Java", "Qual palavra permite herdar de outra classe?", ["extends", "inherits", "superclass"], 0),
    # C#
    ("C#", "Qual comando escreve texto no console em C#?", ["print()", "Console.WriteLine()", "echo"], 1),
    ("C#", "Qual operador compara se dois valores sao iguais?", ["=", "==", "!="], 1),
    ("C#", "Qual tipo armazena texto em C#?", ["string", "char[] apenas", "text"], 0),
    ("C#", "Qual tipo armazena verdadeiro ou falso?", ["boolean", "bool", "bit"], 1),
    ("C#", "Qual palavra cria uma nova instancia?", ["new", "make", "instance"], 0),
    ("C#", "Qual estrutura repete enquanto uma condicao for verdadeira?", ["while", "using", "namespace"], 0),
    ("C#", "Qual palavra indica um metodo sem retorno?", ["null", "empty", "void"], 2),
    ("C#", "Qual metodo le uma linha do console?", ["Console.ReadLine()", "input()", "Scanner.nextLine()"], 0),
    ("C#", "Como um bloco de codigo e normalmente delimitado?", ["Por chaves", "Por colchetes", "Por aspas"], 0),
    ("C#", "Qual colecao generica guarda uma lista de itens?", ["List<T>", "ArrayList<T,T>", "Collection()"], 0),
    # API
    ("API", "Qual metodo HTTP e normalmente usado para consultar dados?", ["GET", "POST", "DELETE"], 0),
    ("API", "Qual formato e muito usado para trocar dados em APIs?", ["PNG", "JSON", "MP3"], 1),
    ("API", "Qual metodo HTTP e normalmente usado para criar um recurso?", ["POST", "GET", "HEAD"], 0),
    ("API", "Qual metodo HTTP costuma remover um recurso?", ["PATCH", "DELETE", "OPTIONS"], 1),
    ("API", "Qual codigo HTTP indica sucesso em uma requisicao comum?", ["200", "404", "500"], 0),
    ("API", "Qual codigo HTTP indica que um recurso nao foi encontrado?", ["201", "301", "404"], 2),
    ("API", "O que uma URL identifica em uma API?", ["Um recurso ou endpoint", "A memoria do servidor", "O teclado do usuario"], 0),
    ("API", "Em JSON, como os textos sao normalmente escritos?", ["Entre aspas duplas", "Entre sinais de maior", "Sem delimitadores"], 0),
    ("API", "Qual protocolo e a base mais comum de APIs web REST?", ["HTTP", "Bluetooth", "SMTP apenas"], 0),
    ("API", "O que o corpo da resposta pode transportar?", ["Dados do recurso", "Somente o status", "A senha do servidor"], 0),
    # SQL
    ("SQL", "Qual comando consulta dados de uma tabela?", ["UPDATE", "SELECT", "DROP"], 1),
    ("SQL", "Qual clausula filtra registros em uma consulta?", ["ORDER BY", "WHERE", "VALUES"], 1),
    ("SQL", "Qual comando adiciona uma nova linha em uma tabela?", ["INSERT INTO", "SELECT", "ALTER"], 0),
    ("SQL", "Qual clausula ordena o resultado de uma consulta?", ["ORDER BY", "GROUP", "SORT TABLE"], 0),
    ("SQL", "Qual comando altera dados existentes?", ["UPDATE", "CREATE", "SELECT"], 0),
    ("SQL", "Qual comando remove linhas de uma tabela?", ["DELETE", "ERASE TABLE", "REMOVE"], 0),
    ("SQL", "Qual palavra seleciona todas as colunas?", ["ALL", "*", "%"], 1),
    ("SQL", "O que identifica unicamente cada registro?", ["Chave primaria", "ORDER BY", "Uma view"], 0),
    ("SQL", "Qual clausula combina linhas de tabelas relacionadas?", ["JOIN", "MERGE TEXT", "CONNECT"], 0),
    ("SQL", "Qual comando cria uma nova tabela?", ["CREATE TABLE", "NEW TABLE", "INSERT TABLE"], 0),
]


def randomized_question(question):
    """Cria uma cópia com alternativas embaralhadas e gabarito ajustado."""
    language, prompt, options, correct = question
    order = list(range(len(options)))
    random.shuffle(order)
    if order == list(range(len(options))):
        order = order[1:] + order[:1]
    shuffled_options = [options[index] for index in order]
    shuffled_correct = order.index(correct)
    return language, prompt, shuffled_options, shuffled_correct

SPECIALS = {
    3: ("JIU-JITSU", "Lutador de Jiu-Jitsu", "faixa",
        "O policial improvisou um golpe de faixa!"),
    6: ("MAROMBEIRO", "Marombeiro", "halter",
        "O policial transformou o halter em prova do crime!"),
    9: ("ANALISTA", "Analista de TI", "notebook",
        "O policial fechou o chamado usando o notebook!"),
}

# Somente o policial mistura os tres estilos acima. Os demais herois usam
# exclusivamente o golpe que combina com o personagem escolhido.
PLAYER_SPECIALS = {
    "JIU-JITSU-M": ("JIU-JITSU", "Lutador de Jiu-Jitsu", "faixa", "O lutador encaixou a faixa com técnica!"),
    "JIU-JITSU-F": ("JIU-JITSU", "Lutadora de Jiu-Jitsu", "faixa", "A lutadora aplicou pressão com a faixa!"),
    "MAROMBEIRO": ("MAROMBEIRO", "Marombeiro", "halter", "O marombeiro lançou o halter com força total!"),
    "MAROMBEIRA": ("MAROMBEIRA", "Marombeira", "halter", "A marombeira mostrou que o treino estava pago!"),
    "ANALISTA": ("ANALISTA", "Analista de TI", "notebook", "O analista ativou o firewall físico!"),
    "nun": ("RELIGIOSA", "Religiosa", "luz", "A religiosa lançou um choque de consciência!"),
}

MAPS = {
    "Facil": {"sky": (139, 205, 239), "far": (111, 164, 157), "ground": (75, 151, 93), "road": (62, 67, 78), "name": "BAIRRO"},
    "Medio": {"sky": (105, 143, 180), "far": (73, 99, 126), "ground": (68, 111, 83), "road": (49, 55, 68), "name": "CENTRO URBANO"},
    "Dificil": {"sky": (17, 25, 55), "far": (34, 44, 78), "ground": (39, 80, 67), "road": (30, 34, 48), "name": "CIDADE NOTURNA"},
}


# ---------------------------------------------------------------- Textos de interface
DIFF_INFO = {
    "Facil": {"label": "FÁCIL", "desc": "Conceitos introdutórios\ne estruturas básicas", "stars": 1, "color": GREEN},
    "Medio": {"label": "MÉDIO", "desc": "Aplicação dos fundamentos\ne leitura de código", "stars": 2, "color": CYAN},
    "Dificil": {"label": "DIFÍCIL", "desc": "Raciocínio lógico e\ncombinação de conceitos", "stars": 3, "color": PURPLE},
}
MAP_LABEL = {"Facil": "BAIRRO", "Medio": "CENTRO URBANO", "Dificil": "CIDADE NOTURNA"}
LANG_STYLE = {
    "Python": ((53, 114, 165), "Py", "Simples e popular", "py"),
    "Java": ((231, 111, 40), "Jv", "Orientada a objetos", "java"),
    "C#": ((124, 82, 196), "C#", "Ecossistema .NET", "cs"),
    "API": ((30, 170, 140), "{ }", "Sistemas conversando", "http"),
    "SQL": ((52, 152, 219), "DB", "Consulta de dados", "sql"),
}
SPECIAL_SHOUT = {
    "JIU-JITSU": ("OSSSSSSS!", "Minha escala não cobria isso!"),
    "MAROMBEIRO": ("Seu frango!", "Essa ocorrência veio pesada!"),
    "ANALISTA": ("Abre o chamado!", "Meu sistema caiu!"),
}
PLAYER_SHOUTS = {
    "JIU-JITSU-M": ("OSSSSSSS! Faixa nele!", "Rapaz... essa raspagem doeu!"),
    "JIU-JITSU-F": ("OSSSSSSS! Agora é pressão!", "Calma! Pegou na minha faixa!"),
    "MAROMBEIRO": ("Seu frango! Aguenta esse halter!", "Era dia de descanso!"),
    "MAROMBEIRA": ("Treino pago! Segura esse halter!", "Ai! Hoje era treino leve!"),
    "ANALISTA": ("Abre o chamado! Prioridade máxima!", "Deu tela azul em mim!"),
    "nun": ("Choque de consciência!", "Misericórdia! Essa doeu na alma!"),
}
PLAYER_ACTION_TEXT = {
    "JIU-JITSU-M": ("O lutador finalizou com a faixa: técnica em produção!", "O ladrão contra-atacou e o lutador conheceu o asfalto de perto!"),
    "JIU-JITSU-F": ("A lutadora dominou com a faixa: pressão sem perder a pose!", "O ladrão surpreendeu; ela já pediu revanche no tatame!"),
    "MAROMBEIRO": ("O halter voou e o treino virou operação policial!", "O peso voltou; até o marombeiro pediu intervalo!"),
    "MAROMBEIRA": ("A marombeira lançou o halter e provou que o treino estava pago!", "O halter voltou; hoje o treino ficou pesado de verdade!"),
    "ANALISTA": ("O notebook virou firewall físico: chamado resolvido!", "O contra-ataque causou tela azul no analista!"),
    "nun": ("O choque de consciência acertou em cheio!", "O contra-ataque veio forte: misericórdia, que pancada!"),
}
POLICE_HURT_TEXT = {
    "JIU-JITSU": "O ladrão devolveu a faixa e enrolou a ocorrência!",
    "MAROMBEIRO": "O halter voltou; essa ocorrência estava pesada demais!",
    "ANALISTA": "O ladrão respondeu o chamado e derrubou o sistema do policial!",
}
OBSTACLES_BY_LEVEL = {
    "Facil": ["BURACO", "CONE", "CACHORRO", "LIXEIRA"],
    "Medio": ["BURACO", "MURO", "CARRO", "CACHORRO", "CONE", "LIXEIRA", "BARREIRA"],
    "Dificil": ["BURACO", "MURO", "CARRO", "CACHORRO", "CONE", "BARREIRA", "CARRO", "MURO"],
}

# ---------------------------------------------------------------- Cache e primitivas
_CACHE = {}


def cached(key, build):
    value = _CACHE.get(key)
    if value is None:
        value = build()
        _CACHE[key] = value
    return value


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lighten(color, t):
    return mix(color[:3], (255, 255, 255), t)


def darken(color, t):
    return mix(color[:3], (0, 0, 0), t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def gradient(width, height, top, bottom):
    def build():
        surf = pygame.Surface((width, height)).convert()
        for y in range(height):
            pygame.draw.line(surf, mix(top, bottom, y / max(1, height - 1)), (0, y), (width, y))
        return surf
    return cached(("grad", width, height, top, bottom), build)


def glow_surface(radius, color, strength=1.0):
    def build():
        size = radius * 2
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        steps = max(8, radius // 3)
        for i in range(steps):
            r = int(radius * (1 - i / steps))
            a = int(255 * strength * (i / steps) ** 2 / 5)
            pygame.draw.circle(surf, (*color[:3], min(255, a + 2)), (radius, radius), r)
        return surf
    return cached(("glow", radius, tuple(color[:3]), strength), build)


def draw_glow(surface, pos, radius, color, strength=1.0):
    surf = glow_surface(int(radius), color, strength)
    surface.blit(surf, (int(pos[0] - radius), int(pos[1] - radius)))


def text(surface, value, font, color, pos, center=False, shadow=False, midright=False):
    img = font.render(str(value), True, color)
    rect = img.get_rect()
    if center:
        rect.center = pos
    elif midright:
        rect.midright = pos
    else:
        rect.topleft = pos
    if shadow:
        sh = font.render(str(value), True, (6, 10, 20))
        sh.set_alpha(150)
        surface.blit(sh, rect.move(0, 2))
    surface.blit(img, rect)
    return rect


def title_text(surface, value, font, color, pos, outline=(8, 14, 28), thick=3):
    """Texto grande com contorno grosso, estilo logotipo de jogo."""
    base = font.render(str(value), True, outline)
    rect = base.get_rect(center=pos)
    for dx in range(-thick, thick + 1):
        for dy in range(-thick, thick + 1):
            if dx * dx + dy * dy <= thick * thick + 1:
                surface.blit(base, rect.move(dx, dy + 3))
    top = font.render(str(value), True, color)
    surface.blit(top, rect)
    return rect


def rounded(surface, rect, color, radius=14, border=None, width=2):
    if len(color) == 4 and color[3] < 255:
        panel(surface, rect, color, radius, border, width, shadow=False)
        return
    pygame.draw.rect(surface, color[:3], rect, border_radius=radius)
    if border:
        pygame.draw.rect(surface, border, rect, width, border_radius=radius)


def panel(surface, rect, fill=(13, 25, 43, 215), radius=18, border=None, width=2, shadow=True, sheen=True):
    """Painel translucido de verdade (alpha), com sombra suave e brilho superior."""
    rect = pygame.Rect(rect)
    key = ("panel", rect.w, rect.h, tuple(fill), radius, border, width, shadow, sheen)

    def build():
        pad = 16 if shadow else 0
        surf = pygame.Surface((rect.w + pad * 2, rect.h + pad * 2), pygame.SRCALPHA)
        if shadow:
            for i in range(7):
                grow = 7 - i
                a = 11
                pygame.draw.rect(surf, (0, 0, 0, a), (pad - grow, pad - grow + 6, rect.w + grow * 2, rect.h + grow * 2),
                                 border_radius=radius + grow)
        body = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(body, fill, (0, 0, rect.w, rect.h), border_radius=radius)
        if sheen:
            top = pygame.Surface((rect.w, max(2, rect.h // 2)), pygame.SRCALPHA)
            for y in range(top.get_height()):
                a = int(26 * (1 - y / top.get_height()))
                pygame.draw.line(top, (255, 255, 255, a), (0, y), (rect.w, y))
            mask = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, rect.w, rect.h), border_radius=radius)
            tmp = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            tmp.blit(top, (0, 0))
            tmp.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            body.blit(tmp, (0, 0))
        if border:
            pygame.draw.rect(body, border, (0, 0, rect.w, rect.h), width, border_radius=radius)
        surf.blit(body, (pad, pad))
        return surf

    surf = cached(key, build)
    pad = 16 if shadow else 0
    surface.blit(surf, (rect.x - pad, rect.y - pad))


def wrap_lines(value, font, max_width):
    words = value.split()
    lines, current = [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        if font.size(candidate)[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def mouse_pos():
    try:
        return pygame.mouse.get_pos()
    except pygame.error:
        return (-1, -1)


def is_hover(rect):
    return pygame.Rect(rect).collidepoint(mouse_pos())


# ---------------------------------------------------------------- Icones vetoriais
def heart_points(cx, cy, size):
    pts = []
    for i in range(36):
        t = i / 36 * math.tau
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 34, cy + y * size / 34 - size * 0.04))
    return pts


def draw_heart(surface, cx, cy, size, full=True, pulse=0.0):
    size = size * (1 + pulse)
    pts = heart_points(cx, cy, size)
    if full:
        pygame.draw.polygon(surface, (255, 84, 102), pts)
        pygame.draw.polygon(surface, (140, 24, 48), pts, 2)
        pygame.draw.circle(surface, (255, 190, 200), (int(cx - size * 0.2), int(cy - size * 0.18)), max(2, int(size * 0.09)))
    else:
        pygame.draw.polygon(surface, (38, 50, 72), pts)
        pygame.draw.polygon(surface, (84, 100, 126), pts, 2)


def draw_coin(surface, cx, cy, r):
    pygame.draw.circle(surface, (176, 112, 20), (cx, cy + 1), r)
    pygame.draw.circle(surface, GOLD, (cx, cy), r)
    pygame.draw.circle(surface, (255, 226, 130), (cx, cy), max(2, r - 4), 2)
    pygame.draw.line(surface, (190, 125, 25), (cx, cy - r // 2), (cx, cy + r // 2), 2)


def draw_star(surface, cx, cy, r, color, outline=None):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    pygame.draw.polygon(surface, color, pts)
    if outline:
        pygame.draw.polygon(surface, outline, pts, 2)


def draw_icon(surface, kind, center, size, color):
    cx, cy = center
    s = size
    if kind == "quiz":
        pygame.draw.circle(surface, color, center, s // 2, 5)
        fnt = cached(("qfont", s), lambda: make_font(int(s * .8), True))
        text(surface, "?", fnt, color, (cx, cy + 1), True)
    elif kind == "book":
        left = [(cx - s * .5, cy - s * .3), (cx, cy - s * .18), (cx, cy + s * .38), (cx - s * .5, cy + s * .26)]
        right = [(cx + s * .5, cy - s * .3), (cx, cy - s * .18), (cx, cy + s * .38), (cx + s * .5, cy + s * .26)]
        pygame.draw.polygon(surface, color, left)
        pygame.draw.polygon(surface, lighten(color, .25), right)
        pygame.draw.polygon(surface, (14, 24, 40), left, 3)
        pygame.draw.polygon(surface, (14, 24, 40), right, 3)
        for i in range(3):
            yy = cy - s * .06 + i * s * .1
            pygame.draw.line(surface, (14, 24, 40), (cx - s * .38, yy - s * .02), (cx - s * .1, yy + s * .03), 2)
            pygame.draw.line(surface, (14, 24, 40), (cx + s * .1, yy + s * .03), (cx + s * .38, yy - s * .02), 2)
    elif kind == "back":
        pygame.draw.line(surface, color, (cx + s * .3, cy), (cx - s * .3, cy), 4)
        pygame.draw.line(surface, color, (cx - s * .3, cy), (cx - s * .05, cy - s * .25), 4)
        pygame.draw.line(surface, color, (cx - s * .3, cy), (cx - s * .05, cy + s * .25), 4)
    elif kind == "bulb":
        pygame.draw.circle(surface, color, (cx, int(cy - s * .1)), int(s * .3))
        pygame.draw.rect(surface, darken(color, .35), (cx - s * .14, cy + s * .2, s * .28, s * .16), border_radius=3)
    elif kind == "link":
        pygame.draw.rect(surface, color, (cx - s * .4, cy - s * .2, s * .5, s * .4), 3, border_radius=8)
        pygame.draw.rect(surface, color, (cx - s * .1, cy - s * .2, s * .5, s * .4), 3, border_radius=8)
    elif kind == "clock":
        pygame.draw.circle(surface, color, center, s // 2, 3)
        pygame.draw.line(surface, color, center, (cx, cy - s * .3), 3)
        pygame.draw.line(surface, color, center, (cx + s * .2, cy + s * .08), 3)


def draw_lang_badge(surface, lang, center, size, selected=False):
    color, short, _, _ = LANG_STYLE[lang]
    rect = pygame.Rect(0, 0, size, size)
    rect.center = center
    pygame.draw.rect(surface, darken(color, .45), rect.move(0, 4), border_radius=size // 4)
    pygame.draw.rect(surface, color, rect, border_radius=size // 4)
    shine = pygame.Rect(rect.x + 4, rect.y + 4, rect.w - 8, rect.h // 2 - 4)
    sh = pygame.Surface(shine.size, pygame.SRCALPHA)
    pygame.draw.rect(sh, (255, 255, 255, 46), (0, 0, shine.w, shine.h), border_radius=size // 5)
    surface.blit(sh, shine)
    pygame.draw.rect(surface, lighten(color, .45), rect, 2, border_radius=size // 4)
    fnt = cached(("badgefont", size), lambda: make_font(max(14, int(size * .42)), True))
    text(surface, short, fnt, WHITE, rect.center, True, shadow=True)


def keycap(surface, label, center, font=None, min_w=34, color=(232, 238, 246)):
    font = font or TINY
    img = font.render(label, True, (28, 38, 56))
    w = max(min_w, img.get_width() + 18)
    rect = pygame.Rect(0, 0, w, 28)
    rect.center = center
    pygame.draw.rect(surface, (90, 104, 128), rect.move(0, 3), border_radius=7)
    pygame.draw.rect(surface, color, rect, border_radius=7)
    pygame.draw.rect(surface, (255, 255, 255), rect.inflate(-6, -6), 1, border_radius=5)
    surface.blit(img, img.get_rect(center=rect.center))
    return rect


def pill(surface, rect, label, color, font=None, text_color=WHITE):
    font = font or TINY
    rect = pygame.Rect(rect)
    pygame.draw.rect(surface, color, rect, border_radius=rect.h // 2)
    pygame.draw.rect(surface, lighten(color, .35), rect, 1, border_radius=rect.h // 2)
    text(surface, label, font, text_color, rect.center, True)


def speech_bubble(surface, center, message, tail_to, font=None, max_w=300, color=(250, 252, 255), ink=INK, pop=1.0):
    font = font or SMALL
    lines = wrap_lines(message, font, max_w)
    lw = max(font.size(l)[0] for l in lines)
    lh = font.get_linesize()
    w, h = lw + 36, lh * len(lines) + 24
    w, h = int(w * pop), int(h * pop)
    if w < 10:
        return
    rect = pygame.Rect(0, 0, w, h)
    rect.center = center
    tx, ty = tail_to
    base_x = max(rect.left + 22, min(rect.right - 22, tx))
    tail = [(base_x - 12, rect.bottom - 2), (base_x + 12, rect.bottom - 2), (tx, ty)]
    pygame.draw.polygon(surface, (10, 16, 28), [(p[0], p[1] + 3) for p in tail])
    pygame.draw.rect(surface, (10, 16, 28), rect.move(0, 4), border_radius=16)
    pygame.draw.rect(surface, color, rect, border_radius=16)
    pygame.draw.polygon(surface, color, tail)
    pygame.draw.rect(surface, ink, rect, 3, border_radius=16)
    pygame.draw.line(surface, ink, tail[0], tail[2], 3)
    pygame.draw.line(surface, ink, tail[1], tail[2], 3)
    pygame.draw.line(surface, color, (tail[0][0] + 3, tail[0][1]), (tail[1][0] - 3, tail[1][1]), 5)
    if pop >= 0.95:
        for i, line in enumerate(lines):
            text(surface, line, font, ink, (rect.centerx, rect.y + 12 + lh // 2 + i * lh), True)


# ---------------------------------------------------------------- Botoes
def button(surface, rect, label, accent=CYAN, selected=False, font=None, sub=None, hover=None, badge=None, number=None):
    """Botao grande com hover, destaque e faixa de cor."""
    rect = pygame.Rect(rect)
    hov = is_hover(rect) if hover is None else hover
    lift = -3 if hov else 0
    r = rect.move(0, lift)
    base = (31, 58, 84, 238)
    if selected:
        base = (*mix((31, 58, 84), accent, .45), 245)
    elif hov:
        base = (*mix((31, 58, 84), accent, .22), 245)
    panel(surface, r, base, 14, accent if (selected or hov) else mix(accent, (60, 80, 105), .55), 3 if (selected or hov) else 2, shadow=True)
    pygame.draw.rect(surface, accent, (r.x + 10, r.y + 10, 6, r.h - 20), border_radius=3)
    font = font or BOLD
    cx = r.centerx + (14 if badge or number else 6)
    if badge:
        draw_lang_badge(surface, badge, (r.x + 52, r.centery), min(r.h - 22, 48))
    if number is not None:
        pygame.draw.circle(surface, accent, (r.x + 42, r.centery), 17)
        text(surface, str(number), SMALL, INK, (r.x + 42, r.centery), True)
    if sub:
        text(surface, label, font, WHITE, (cx, r.centery - 12), True, shadow=True)
        text(surface, sub, TINY, MUTED, (cx, r.centery + 16), True)
    else:
        text(surface, label, font, WHITE, (cx, r.centery), True, shadow=True)
    return r


def back_button(surface, pos=(28, 26)):
    rect = pygame.Rect(pos[0], pos[1], 196, 46)
    hov = is_hover(rect)
    panel(surface, rect, (24, 38, 58, 235) if not hov else (44, 72, 100, 245), 23, MUTED if hov else (88, 108, 134), 2)
    draw_icon(surface, "back", (rect.x + 30, rect.centery), 26, WHITE)
    text(surface, "VOLTAR", SMALL, WHITE, (rect.x + 56, rect.centery - 11))
    keycap(surface, "ESC", (rect.right - 34, rect.centery), TINY, 40)
    return rect


# ---------------------------------------------------------------- Efeitos (particulas, tremor, textos flutuantes)
class Effects:
    def __init__(self):
        self.particles = []
        self.floaters = []
        self.rings = []
        self.shake = 0.0
        self.flash = 0.0
        self.flash_color = (255, 255, 255)

    def burst(self, x, y, color, count=14, speed=6.0, gravity=0.25, size=5, life=34):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed * .3, speed)
            self.particles.append([x, y, math.cos(ang) * spd, math.sin(ang) * spd - 1.5, life, life, color, random.uniform(size * .5, size), gravity, "dot"])

    def stars(self, x, y, count=8, color=GOLD):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(2.5, 6.5)
            self.particles.append([x, y, math.cos(ang) * spd, math.sin(ang) * spd - 2, 44, 44, color, random.uniform(6, 11), 0.18, "star"])

    def dust(self, x, y, count=2, color=(205, 198, 185)):
        for _ in range(count):
            self.particles.append([x + random.uniform(-6, 6), y + random.uniform(-3, 2), random.uniform(-2.8, -0.6), random.uniform(-1.2, -0.1),
                                   random.randint(16, 26), 26, color, random.uniform(3, 7), -0.01, "puff"])

    def confetti(self, count=3):
        palette = [GOLD, CYAN, LIME, PINK, (255, 255, 255), PURPLE]
        for _ in range(count):
            self.particles.append([random.uniform(0, W), -12, random.uniform(-1.2, 1.2), random.uniform(1.5, 3.5), 200, 200,
                                   random.choice(palette), random.uniform(5, 9), 0.02, "paper"])

    def pop_text(self, value, x, y, color=GOLD, font=None, life=55):
        self.floaters.append([value, x, y, life, life, color, font or MID_BOLD])

    def ring(self, x, y, color=WHITE, max_r=90, life=22):
        self.rings.append([x, y, 0, max_r, life, life, color])

    def kick(self, amount=10.0):
        self.shake = max(self.shake, amount)

    def flash_screen(self, color=(255, 255, 255), amount=0.6):
        self.flash = amount
        self.flash_color = color

    def update(self):
        alive = []
        for p in self.particles:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += p[8]
            p[4] -= 1
            if p[9] == "paper":
                p[2] += math.sin(p[4] * .2) * .08
            if p[4] > 0 and p[1] < H + 30:
                alive.append(p)
        self.particles = alive
        for f in self.floaters:
            f[2] -= 1.1
            f[3] -= 1
        self.floaters = [f for f in self.floaters if f[3] > 0]
        for r in self.rings:
            r[4] -= 1
        self.rings = [r for r in self.rings if r[4] > 0]
        self.shake *= 0.86
        if self.shake < 0.3:
            self.shake = 0.0
        self.flash = max(0.0, self.flash - 0.04)

    def draw(self, surface):
        for x, y, t, max_r, life, total, color in self.rings:
            k = 1 - life / total
            pygame.draw.circle(surface, color, (int(x), int(y)), int(max_r * ease_out(k)), max(1, int(5 * (1 - k))))
        for p in self.particles:
            x, y, _, _, life, total, color, size, _, kind = p
            k = life / total
            if kind == "puff":
                s = int(size * (2 - k))
                puff = pygame.Surface((s * 2, s * 2), pygame.SRCALPHA)
                pygame.draw.circle(puff, (*color, int(120 * k)), (s, s), s)
                surface.blit(puff, (x - s, y - s))
            elif kind == "star":
                draw_star(surface, x, y, size * (0.6 + 0.4 * k), color)
            elif kind == "paper":
                w = max(2, int(abs(math.sin(life * .15)) * size))
                pygame.draw.rect(surface, color, (x, y, w, size))
            else:
                pygame.draw.circle(surface, color, (int(x), int(y)), max(1, int(size * k)))
        for value, x, y, life, total, color, font in self.floaters:
            k = life / total
            img = font.render(value, True, color)
            out = font.render(value, True, (8, 14, 26))
            scale = 1 + 0.35 * max(0, (k - 0.8) * 5)
            if scale != 1:
                img = pygame.transform.smoothscale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                out = pygame.transform.smoothscale(out, img.get_size())
            img.set_alpha(int(255 * min(1, k * 2.2)))
            out.set_alpha(int(255 * min(1, k * 2.2)))
            rect = img.get_rect(center=(x, y))
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (0, 3)):
                surface.blit(out, rect.move(dx, dy))
            surface.blit(img, rect)

    def offset(self):
        if self.shake <= 0:
            return (0, 0)
        return (int(random.uniform(-self.shake, self.shake)), int(random.uniform(-self.shake, self.shake)))


FX = Effects()


# ---------------------------------------------------------------- Realce de sintaxe
KEYWORDS = {
    "Python": {"def", "return", "if", "elif", "else", "for", "while", "in", "import", "from", "try", "except", "finally", "True", "False", "None",
               "and", "or", "not", "class", "break", "continue", "pass", "with", "as", "raise"},
    "Java": {"int", "double", "String", "boolean", "static", "void", "if", "else", "for", "while", "return", "class", "public", "private", "new",
             "true", "false", "try", "catch", "finally", "System", "char", "long"},
    "C#": {"int", "double", "string", "bool", "static", "void", "if", "else", "for", "while", "return", "class", "public", "private", "new",
           "true", "false", "try", "catch", "finally", "Console", "var", "foreach", "in"},
    "SQL": {"SELECT", "FROM", "WHERE", "INSERT", "INTO", "VALUES", "UPDATE", "DELETE", "JOIN", "INNER", "ON", "AND", "OR", "ORDER", "BY",
            "GROUP", "SET", "CREATE", "TABLE", "AS", "NOT", "NULL", "LEFT", "RIGHT"},
    "API": {"GET", "POST", "PUT", "DELETE", "OK", "Created", "Not", "Found", "Bad", "Request", "Unauthorized", "Server", "Error", "true", "false"},
}
TOKEN_RE = re.compile(r"""(?P<comment>\#.*|//.*|--.*)|(?P<string>"[^"]*"|'[^']*')|(?P<number>\b\d+(?:\.\d+)?\b)|(?P<word>[A-Za-z_]\w*)|(?P<other>.)""")
SYN = {"keyword": (255, 133, 160), "string": (166, 226, 140), "number": (255, 200, 120), "comment": (110, 133, 160),
       "func": (122, 200, 255), "plain": (222, 232, 244), "punct": (150, 168, 192)}


def draw_code_line(surface, line, lang, pos, font=None):
    font = font or CODE_FONT
    x, y = pos
    kws = KEYWORDS.get(lang, set())
    upper_kw = {k.upper() for k in kws} if lang == "SQL" else None
    for m in TOKEN_RE.finditer(line):
        kind, tok = m.lastgroup, m.group()
        color = SYN["plain"]
        if kind == "comment":
            color = SYN["comment"]
        elif kind == "string":
            color = SYN["string"]
        elif kind == "number":
            color = SYN["number"]
        elif kind == "word":
            if (tok.upper() in upper_kw) if upper_kw else (tok in kws):
                color = SYN["keyword"]
            elif line[m.end():m.end() + 1] == "(":
                color = SYN["func"]
        elif kind == "other" and tok in "{}[]();:,=<>+-*/%.":
            color = SYN["punct"]
        img = font.render(tok, True, color)
        surface.blit(img, (x, y))
        x += img.get_width()


def draw_code_window(surface, rect, code, lang, filename, max_lines=8):
    rect = pygame.Rect(rect)
    panel(surface, rect, (9, 16, 29, 250), 12, (58, 80, 108), 1, shadow=True, sheen=False)
    pygame.draw.rect(surface, (20, 31, 50), (rect.x + 1, rect.y + 1, rect.w - 2, 28), border_top_left_radius=11, border_top_right_radius=11)
    for i, col in enumerate(((255, 96, 92), (255, 189, 68), (0, 202, 78))):
        pygame.draw.circle(surface, col, (rect.x + 20 + i * 20, rect.y + 15), 6)
    text(surface, filename, TINY, MUTED, (rect.centerx, rect.y + 15), True)
    lh = CODE_FONT.get_linesize() + 1
    for i, line in enumerate(code.splitlines()[:max_lines]):
        text(surface, f"{i + 1}", TINY, (70, 92, 120), (rect.x + 14, rect.y + 41 + i * lh + 2))
        draw_code_line(surface, line, lang, (rect.x + 44, rect.y + 38 + i * lh))


# ---------------------------------------------------------------- Cenarios em camadas (parallax)
SIDEWALK_Y = 410
CURB_Y = 452
ROAD_Y = 462
GROUND_Y = 585   # linha onde os personagens correm

SCENE_LOOK = {
    "Facil": {"sky": ((104, 188, 246), (224, 244, 252)), "night": False},
    "Medio": {"sky": ((92, 134, 182), (206, 220, 232)), "night": False},
    "Dificil": {"sky": ((8, 10, 32), (74, 44, 104)), "night": True},
}


def wrap_draw(fn, x, width):
    """Desenha um elemento que pode cruzar a emenda do tile (para loop perfeito)."""
    fn(x)
    if x + width > W:
        fn(x - W)


def blit_tile(surface, tile, offset, y):
    tw = tile.get_width()
    x = -(int(offset) % tw)
    while x < W:
        surface.blit(tile, (x, y))
        x += tw


def _rng(diff, salt):
    return random.Random(hash((diff, salt)) & 0xFFFF)


def _window_grid(surf, x, y, w, h, on, off, rng, lit_chance=.45, ww=9, wh=13, gx=22, gy=28):
    for wy in range(int(y + 14), int(y + h - 14), gy):
        for wx in range(int(x + 10), int(x + w - 10 - ww), gx):
            col = on if rng.random() < lit_chance else off
            pygame.draw.rect(surf, col, (wx, wy, ww, wh), border_radius=2)


def build_sky(diff):
    top, bottom = SCENE_LOOK[diff]["sky"]
    surf = gradient(W, 470, top, bottom).copy()
    if diff == "Facil":
        draw_glow(surf, (1010, 120), 190, (255, 240, 170), .9)
        pygame.draw.circle(surf, (255, 246, 190), (1010, 120), 52)
        pygame.draw.circle(surf, (255, 252, 225), (1010, 120), 40)
    elif diff == "Medio":
        draw_glow(surf, (880, 170), 220, (255, 232, 190), .6)
        pygame.draw.circle(surf, (255, 240, 214), (880, 170), 46)
    else:
        draw_glow(surf, (900, 176), 230, (150, 160, 255), .75)
        pygame.draw.circle(surf, (236, 240, 255), (900, 176), 48)
        for cx, cy, r in ((884, 162, 9), (916, 186, 7), (902, 198, 5), (920, 158, 4)):
            pygame.draw.circle(surf, (205, 210, 238), (cx, cy), r)
    return surf


def build_clouds(diff):
    surf = pygame.Surface((W, 220), pygame.SRCALPHA)
    rng = _rng(diff, "cloud")
    if diff == "Dificil":
        base, shade = (66, 54, 110, 150), (50, 40, 90, 150)
    elif diff == "Medio":
        base, shade = (246, 248, 252, 215), (214, 224, 238, 215)
    else:
        base, shade = (255, 255, 255, 245), (222, 238, 250, 245)

    def cloud(x, y, s):
        def one(ox):
            for dx, dy, r in ((0, 0, 24), (28, -12, 31), (60, -2, 25), (86, 6, 20), (-22, 8, 18)):
                pygame.draw.circle(surf, shade, (int(ox + dx * s), int(y + dy * s + 5 * s)), int(r * s))
            for dx, dy, r in ((0, 0, 24), (28, -12, 31), (60, -2, 25), (86, 6, 20), (-22, 8, 18)):
                pygame.draw.circle(surf, base, (int(ox + dx * s), int(y + dy * s)), int(r * s))
            pygame.draw.rect(surf, base, (int(ox - 22 * s), int(y), int(130 * s), int(24 * s)), border_radius=int(12 * s))
        wrap_draw(one, x, 160 * s)

    for i in range(5):
        cloud(60 + i * 270 + rng.randint(-40, 40), 40 + rng.randint(0, 100), rng.uniform(.7, 1.15))
    return surf


def build_far(diff):
    """Plano distante: colinas (bairro) ou arranha-ceus (centro / noite)."""
    surf = pygame.Surface((W, 230), pygame.SRCALPHA)
    rng = _rng(diff, "far")
    base_y = 230
    if diff == "Facil":
        for layer, (col, amp, phase, yoff) in enumerate(((  (154, 204, 196), 42, 0.0, 90), ((124, 186, 160), 34, 1.7, 55))):
            pts = [(0, base_y)]
            for x in range(0, W + 1, 8):
                y = base_y - yoff - amp * (0.5 + 0.5 * math.sin(x / W * math.tau * 2 + phase)) - 14 * math.sin(x / W * math.tau * 5 + phase)
                pts.append((x, y))
            pts.append((W, base_y))
            pygame.draw.polygon(surf, col, pts)
        for i in range(26):
            tx = rng.randint(0, W)
            ty = base_y - rng.randint(18, 70)
            pygame.draw.circle(surf, (96, 164, 128), (tx, ty), rng.randint(6, 11))
    else:
        night = diff == "Dificil"
        body = (46, 40, 92) if night else (126, 156, 186)
        light = (255, 214, 120) if night else (222, 232, 238)
        dim = (62, 56, 112) if night else (140, 168, 196)
        x = -20
        while x < W:
            bw = rng.randint(54, 112)
            bh = rng.randint(110, 215)

            def one(ox, bw=bw, bh=bh):
                pygame.draw.rect(surf, body, (ox, base_y - bh, bw, bh))
                pygame.draw.rect(surf, darken(body, .12), (ox + bw * .72, base_y - bh, bw * .28, bh))
                _window_grid(surf, ox, base_y - bh, bw, bh, light, dim, rng, .32 if not night else .5, 6, 9, 16, 22)
            wrap_draw(one, x, bw)
            if rng.random() < .35:
                ax = x + bw // 2
                pygame.draw.line(surf, body, (ax, base_y - bh), (ax, base_y - bh - 28), 3)
                if night:
                    pygame.draw.circle(surf, (255, 80, 80), (ax, base_y - bh - 28), 3)
            x += bw + rng.randint(-6, 8)
    return surf


def _house(surf, x, base, rng, palette):
    w, h = rng.randint(120, 160), rng.randint(70, 95)
    body = rng.choice(palette)
    roof = rng.choice([(168, 78, 64), (92, 98, 140), (118, 88, 70), (80, 120, 110)])

    def one(ox):
        pygame.draw.rect(surf, OUTLINE, (ox - 2, base - h - 2, w + 4, h + 2), border_radius=3)
        pygame.draw.rect(surf, body, (ox, base - h, w, h))
        pygame.draw.rect(surf, darken(body, .1), (ox + w * .78, base - h, w * .22, h))
        pts = [(ox - 12, base - h), (ox + w / 2, base - h - 52), (ox + w + 12, base - h)]
        pygame.draw.polygon(surf, roof, pts)
        pygame.draw.polygon(surf, OUTLINE, pts, 3)
        pygame.draw.rect(surf, darken(roof, .25), (ox + w * .72, base - h - 46, 16, 30))
        for wx in (ox + 14, ox + w - 44):
            pygame.draw.rect(surf, (250, 250, 246), (wx - 3, base - h + 16, 36, 34), border_radius=3)
            pygame.draw.rect(surf, (150, 205, 232), (wx, base - h + 19, 30, 28), border_radius=2)
            pygame.draw.line(surf, (250, 250, 246), (wx + 15, base - h + 19), (wx + 15, base - h + 47), 2)
        pygame.draw.rect(surf, (116, 74, 54), (ox + w / 2 - 14, base - 46, 28, 46), border_top_left_radius=12, border_top_right_radius=12)
        pygame.draw.circle(surf, GOLD, (int(ox + w / 2 + 8), int(base - 22)), 2)
    wrap_draw(one, x, w + 20)
    return w


def _tree(surf, x, base, s=1.0, colors=((74, 158, 96), (92, 184, 110))):
    def one(ox):
        pygame.draw.rect(surf, (104, 72, 52), (ox - 5 * s, base - 46 * s, 10 * s, 46 * s))
        for dx, dy, r, c in ((0, -76, 30, colors[0]), (-20, -58, 22, colors[0]), (20, -58, 22, colors[0]), (-6, -84, 22, colors[1]), (10, -70, 17, colors[1])):
            pygame.draw.circle(surf, OUTLINE, (int(ox + dx * s), int(base + dy * s)), int(r * s + 2))
        for dx, dy, r, c in ((0, -76, 30, colors[0]), (-20, -58, 22, colors[0]), (20, -58, 22, colors[0]), (-6, -84, 22, colors[1]), (10, -70, 17, colors[1])):
            pygame.draw.circle(surf, c, (int(ox + dx * s), int(base + dy * s)), int(r * s))
    wrap_draw(one, x - 40 * s, 80 * s)


def build_mid(diff):
    surf = pygame.Surface((W, 260), pygame.SRCALPHA)
    rng = _rng(diff, "mid")
    base = 260
    if diff == "Facil":
        pastel = [(246, 214, 160), (190, 224, 200), (240, 190, 190), (200, 210, 244), (252, 238, 180), (178, 222, 232)]
        x = 10
        while x < W - 150:
            w = _house(surf, x, base, rng, pastel)
            x += w + rng.randint(26, 70)
            if rng.random() < .8:
                _tree(surf, x - 14, base, rng.uniform(.7, 1.0))
                x += 36
        # cerca baixa
        for fx in range(0, W, 14):
            pygame.draw.rect(surf, (244, 242, 236), (fx, base - 20, 8, 20))
        pygame.draw.rect(surf, (244, 242, 236), (0, base - 15, W, 4))
    else:
        night = diff == "Dificil"
        palettes = [(86, 98, 124), (112, 124, 148), (140, 118, 104), (98, 120, 132), (150, 142, 128)] if not night else \
                   [(28, 30, 62), (36, 30, 70), (26, 38, 70), (42, 34, 66)]
        on = (255, 222, 140) if not night else (255, 205, 96)
        off = (170, 190, 208) if not night else (44, 50, 92)
        neon = [(255, 82, 170), (60, 226, 255), (170, 110, 255), (120, 255, 170)]
        awn = [(224, 84, 74), (80, 160, 200), (236, 176, 60), (90, 180, 120)]
        x = 0
        while x < W:
            bw = rng.randint(96, 170)
            bh = rng.randint(120, 245)
            col = rng.choice(palettes)

            def one(ox, bw=bw, bh=bh, col=col):
                pygame.draw.rect(surf, OUTLINE, (ox - 2, base - bh - 2, bw + 4, bh + 2))
                pygame.draw.rect(surf, col, (ox, base - bh, bw, bh))
                pygame.draw.rect(surf, darken(col, .2), (ox + bw * .8, base - bh, bw * .2, bh))
                pygame.draw.rect(surf, lighten(col, .15), (ox - 3, base - bh - 6, bw + 6, 8))
                _window_grid(surf, ox, base - bh, bw, bh - 44, on, off, rng, .5 if night else .4, 12, 17, 28, 34)
                # fachada de loja
                pygame.draw.rect(surf, (22, 26, 40) if night else (60, 70, 88), (ox + 6, base - 38, bw - 12, 38))
                pygame.draw.rect(surf, on if night else (186, 214, 230), (ox + 12, base - 32, bw - 24, 26), border_radius=3)
                pygame.draw.rect(surf, (rng.choice(neon) if night else rng.choice(awn)), (ox + 2, base - 46, bw - 4, 12), border_radius=3)
            wrap_draw(one, x, bw)
            if night and rng.random() < .6:
                nx = x + rng.randint(8, max(9, bw - 50))
                ny = base - bh + rng.randint(20, max(21, bh - 100))
                ncol = rng.choice(neon)

                def sign(ox, nx=nx, ny=ny, ncol=ncol):
                    draw_glow(surf, (ox - x + nx + 20, ny + 10), 50, ncol, .9)
                    pygame.draw.rect(surf, ncol, (ox - x + nx, ny, 40, 18), 3, border_radius=5)
                wrap_draw(lambda ox, s=sign: s(ox), x, bw)
            x += bw + rng.randint(2, 10)
    return surf


def build_sidewalk(diff):
    surf = pygame.Surface((W, CURB_Y - SIDEWALK_Y), pygame.SRCALPHA)
    night = diff == "Dificil"
    top = (170, 168, 164) if not night else (62, 62, 86)
    bot = (146, 144, 142) if not night else (46, 46, 68)
    surf.blit(gradient(W, surf.get_height(), top, bot), (0, 0))
    if diff == "Facil":
        pygame.draw.rect(surf, (96, 170, 96), (0, 0, W, 7))
        for gx in range(0, W, 9):
            pygame.draw.line(surf, (126, 196, 110), (gx, 7), (gx + 2, 2), 2)
    for jx in range(0, W, 80):
        pygame.draw.line(surf, darken(bot, .2), (jx, 8), (jx - 10, surf.get_height()), 2)
    pygame.draw.line(surf, lighten(top, .25), (0, 8 if diff == "Facil" else 1), (W, 8 if diff == "Facil" else 1), 2)
    return surf


def build_curb(diff):
    surf = pygame.Surface((W, ROAD_Y - CURB_Y), pygame.SRCALPHA)
    night = diff == "Dificil"
    pygame.draw.rect(surf, (206, 204, 200) if not night else (88, 88, 116), (0, 0, W, 6))
    pygame.draw.rect(surf, (120, 120, 126) if not night else (48, 48, 70), (0, 6, W, 4))
    return surf


def build_props(diff):
    """Elementos na calcada (arvores, postes, semaforos). Tile com 150 de altura + poca de luz."""
    height = 230
    surf = pygame.Surface((W, height), pygame.SRCALPHA)
    rng = _rng(diff, "props")
    base = 150   # coincide com y=440 na tela quando o tile esta em y=290
    if diff == "Facil":
        for tx in (150, 580, 980):
            _tree(surf, tx, base, 1.05)
        for bx in (330, 780, 1170):
            pygame.draw.ellipse(surf, OUTLINE, (bx - 26, base - 26, 52, 32))
            pygame.draw.ellipse(surf, (84, 170, 92), (bx - 24, base - 24, 48, 28))
            pygame.draw.circle(surf, (250, 130, 160), (bx - 9, base - 15), 4)
            pygame.draw.circle(surf, (252, 220, 90), (bx + 8, base - 12), 4)
        for hx in (420, 1060):  # caixa de correio / hidrante
            pygame.draw.rect(surf, OUTLINE, (hx - 9, base - 34, 18, 36), border_radius=4)
            pygame.draw.rect(surf, (210, 70, 64), (hx - 7, base - 32, 14, 32), border_radius=3)
    else:
        night = diff == "Dificil"
        for lx in (60, 380, 700, 1020):
            pygame.draw.rect(surf, OUTLINE, (lx - 5, base - 128, 10, 130))
            pygame.draw.rect(surf, (96, 104, 122) if not night else (60, 62, 96), (lx - 3, base - 126, 6, 126))
            pygame.draw.rect(surf, (96, 104, 122) if not night else (60, 62, 96), (lx - 3, base - 128, 42, 6), border_radius=3)
            pygame.draw.rect(surf, OUTLINE, (lx + 26, base - 126, 20, 9), border_radius=4)
            if night:
                draw_glow(surf, (lx + 36, base - 118), 120, (255, 214, 140), .95)
                pygame.draw.rect(surf, (255, 240, 190), (lx + 28, base - 125, 16, 6), border_radius=3)
                # poca de luz no asfalto
                pool = pygame.Surface((260, 60), pygame.SRCALPHA)
                for i in range(10):
                    r = 1 - i / 10
                    pygame.draw.ellipse(pool, (255, 214, 140, 7 + i * 3), (130 - 130 * r, 30 - 30 * r, 260 * r, 60 * r))
                surf.blit(pool, (lx + 36 - 130, base + 52))
            else:
                pygame.draw.rect(surf, (255, 246, 206), (lx + 28, base - 125, 16, 5), border_radius=2)
        for tx in (230, 870):  # semaforo / ponto de onibus
            pygame.draw.rect(surf, OUTLINE, (tx - 4, base - 96, 8, 98))
            pygame.draw.rect(surf, (70, 76, 90), (tx - 2, base - 94, 4, 94))
            pygame.draw.rect(surf, OUTLINE, (tx - 12, base - 124, 24, 50), border_radius=6)
            pygame.draw.rect(surf, (38, 42, 54), (tx - 10, base - 122, 20, 46), border_radius=5)
            for i, col in enumerate(((236, 70, 66), (250, 200, 60), (70, 210, 120))):
                lit = (i == (2 if tx == 230 else 0))
                c = col if lit else darken(col, .72)
                pygame.draw.circle(surf, c, (tx, base - 112 + i * 15), 5)
                if lit and night:
                    draw_glow(surf, (tx, base - 112 + i * 15), 34, col, .9)
        for bx in (520, 1180):  # lixeira / banca
            pygame.draw.rect(surf, OUTLINE, (bx - 14, base - 34, 28, 36), border_radius=4)
            pygame.draw.rect(surf, (74, 140, 120) if not night else (40, 80, 90), (bx - 12, base - 32, 24, 32), border_radius=3)
    return surf


def build_road(diff):
    h = H - ROAD_Y
    surf = pygame.Surface((W, h)).convert()
    night = diff == "Dificil"
    top, bot = {"Facil": ((92, 98, 110), (58, 64, 76)), "Medio": ((78, 84, 98), (46, 52, 66)),
                "Dificil": ((44, 44, 72), (22, 24, 40))}[diff]
    surf.blit(gradient(W, h, top, bot), (0, 0))
    rng = _rng(diff, "road")
    for _ in range(260):
        px, py = rng.randint(0, W), rng.randint(6, h - 4)
        c = mix(top, bot, py / h)
        c = lighten(c, .08) if rng.random() < .5 else darken(c, .18)
        surf.set_at((px, py), c)
        surf.set_at((min(W - 1, px + 1), py), c)
    # faixa de pedestre/linha da via
    pygame.draw.rect(surf, (236, 226, 170) if not night else (206, 190, 130), (0, 5, W, 4))
    for dx in range(0, W, 160):
        pygame.draw.rect(surf, (240, 230, 190) if not night else (210, 200, 160), (dx + 20, 174, 90, 9), border_radius=3)
        pygame.draw.rect(surf, darken(top, .2), (dx + 20, 183, 90, 3))
    for rx in (240, 940):
        pygame.draw.ellipse(surf, darken(top, .3), (rx, 100, 46, 14))
    if night:
        for rx, col in ((200, (255, 90, 170)), (560, (70, 230, 255)), (860, (170, 120, 255)), (1100, (255, 210, 120))):
            streak = pygame.Surface((22, 160), pygame.SRCALPHA)
            for yy in range(160):
                pygame.draw.line(streak, (*col, int(38 * (1 - yy / 160))), (0, yy), (22, yy))
            surf.blit(streak, (rx, 0))
    return surf


def build_vignette(night):
    def build():
        surf = pygame.Surface((W, H), pygame.SRCALPHA)
        steps = 26
        for i in range(steps):
            a = int((34 if not night else 70) * (1 - i / steps) ** 2)
            inset = i * 7
            pygame.draw.rect(surf, (0, 0, 0, a), (inset, inset, W - inset * 2, H - inset * 2), 9, border_radius=60)
        return surf
    return cached(("vignette", night), build)


def get_scene(diff):
    def build():
        return {
            "sky": build_sky(diff), "clouds": build_clouds(diff), "far": build_far(diff), "mid": build_mid(diff),
            "sidewalk": build_sidewalk(diff), "curb": build_curb(diff), "props": build_props(diff), "road": build_road(diff),
        }
    return cached(("scene", diff), build)


def draw_background_car(surface, x, y, color, s, night):
    draw_car(surface, x, y, color, s, 0, night, ambient=True)


def draw_bg(surface, difficulty, scroll, tick, speed_lines=False):
    sc = get_scene(difficulty)
    night = SCENE_LOOK[difficulty]["night"]
    surface.blit(sc["sky"], (0, 0))
    if night:
        for i in range(70):
            sx = (i * 173) % W
            sy = (i * 61) % 300
            tw = 0.5 + 0.5 * math.sin(tick * 0.04 + i * 1.7)
            col = mix((70, 76, 130), (240, 244, 255), tw)
            pygame.draw.circle(surface, col, (sx, sy), 1 + (i % 3 == 0))
    blit_tile(surface, sc["clouds"], scroll * 0.05 + tick * 0.12, 30)
    blit_tile(surface, sc["far"], scroll * 0.16, 180)
    blit_tile(surface, sc["mid"], scroll * 0.40, 150)
    # estrada primeiro (props projetam luz sobre ela)
    blit_tile(surface, sc["road"], scroll, ROAD_Y)
    # transito ao fundo (somente centro e cidade noturna)
    if difficulty in ("Medio", "Dificil"):
        colors = [(214, 84, 76), (70, 130, 200), (236, 190, 70), (110, 190, 130), (180, 180, 190)]
        for i in range(4):
            cx = (i * 420 + 100 - scroll * 1.5 - tick * 0.4) % (W + 360) - 200
            draw_background_car(surface, cx, ROAD_Y + 34 + (i % 2) * 10, colors[(i * 2) % len(colors)], .5, night)
    blit_tile(surface, sc["sidewalk"], scroll * 0.85, SIDEWALK_Y)
    blit_tile(surface, sc["curb"], 0, CURB_Y)
    blit_tile(surface, sc["props"], scroll * 0.85, 290)
    if speed_lines:
        for i in range(14):
            ly = 470 + (i * 53) % 230
            lx = (-(tick * (14 + i % 5 * 4)) + i * 211) % (W + 200) - 100
            length = 60 + (i % 4) * 30
            pygame.draw.line(surface, (132, 140, 156) if not night else (70, 76, 128), (lx, ly), (lx + length, ly), 2)
    # gradiente escurecendo a base (area do HUD inferior)
    shade = cached(("bottom_shade",), lambda: _bottom_shade())
    surface.blit(shade, (0, H - 70))
    surface.blit(build_vignette(night), (0, 0))


def _bottom_shade():
    surf = pygame.Surface((W, 70), pygame.SRCALPHA)
    for y in range(70):
        pygame.draw.line(surf, (6, 10, 22, int(170 * (y / 70) ** 1.4)), (0, y), (W, y))
    return surf


# ---------------------------------------------------------------- Obstaculos
def soft_shadow(surface, cx, y, w, h=14, alpha=95):
    def build():
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(5):
            r = 1 - i * .14
            pygame.draw.ellipse(surf, (0, 0, 0, int(alpha / 5 + i * 3)), ((w - w * r) / 2, (h - h * r) / 2, w * r, h * r))
        return surf
    surface.blit(cached(("shadow", w, h, alpha), build), (cx - w // 2, y - h // 2))


def draw_car(surface, x, y, color, s=1.0, tick=0, night=False, ambient=False):
    """Carro virado para a esquerda (vem em direcao ao policial)."""
    bob = math.sin(tick * .3) * 1.2 * s if not ambient else 0
    x, y = int(x), int(y + bob)
    soft_shadow(surface, int(x + 60 * s), int(y + 2), int(140 * s), int(16 * s))
    dark = darken(color, .35)
    light = lighten(color, .3)
    cabin = [(x + 34 * s, y - 46 * s), (x + 50 * s, y - 74 * s), (x + 92 * s, y - 74 * s), (x + 108 * s, y - 46 * s)]
    pygame.draw.polygon(surface, OUTLINE, [(px, py) for px, py in cabin], 0)
    pygame.draw.polygon(surface, color, [(px, py + 1) for px, py in cabin])
    pygame.draw.polygon(surface, OUTLINE, cabin, max(2, int(3 * s)))
    win = (150, 208, 232) if not night else (96, 140, 190)
    pygame.draw.polygon(surface, win, [(x + 42 * s, y - 49 * s), (x + 54 * s, y - 70 * s), (x + 68 * s, y - 70 * s), (x + 68 * s, y - 49 * s)])
    pygame.draw.polygon(surface, win, [(x + 73 * s, y - 49 * s), (x + 73 * s, y - 70 * s), (x + 90 * s, y - 70 * s), (x + 102 * s, y - 49 * s)])
    pygame.draw.line(surface, (255, 255, 255), (x + 46 * s, y - 52 * s), (x + 56 * s, y - 67 * s), max(1, int(2 * s)))
    body = pygame.Rect(x, int(y - 50 * s), int(124 * s), int(38 * s))
    pygame.draw.rect(surface, OUTLINE, body.inflate(4, 4), border_radius=int(14 * s))
    pygame.draw.rect(surface, color, body, border_radius=int(13 * s))
    pygame.draw.rect(surface, light, (body.x + 10 * s, body.y + 3 * s, body.w - 22 * s, max(2, 5 * s)), border_radius=3)
    pygame.draw.rect(surface, dark, (body.x + 6 * s, body.bottom - 9 * s, body.w - 12 * s, 7 * s), border_radius=3)
    pygame.draw.line(surface, dark, (x + 70 * s, y - 46 * s), (x + 70 * s, y - 20 * s), max(1, int(2 * s)))
    # faróis (esquerda) e lanterna (direita)
    pygame.draw.rect(surface, (255, 238, 160), (x + 1 * s, y - 40 * s, 10 * s, 9 * s), border_radius=3)
    pygame.draw.rect(surface, (230, 60, 56), (x + 114 * s, y - 40 * s, 8 * s, 9 * s), border_radius=3)
    if night and not ambient:
        beam = pygame.Surface((int(120 * s), int(60 * s)), pygame.SRCALPHA)
        pygame.draw.polygon(beam, (255, 240, 170, 60), [(int(120 * s), int(26 * s)), (0, 0), (0, int(60 * s))])
        surface.blit(beam, (x - 112 * s, y - 62 * s))
    for wx in (x + 28 * s, x + 96 * s):
        pygame.draw.circle(surface, OUTLINE, (int(wx), int(y - 7 * s)), int(15 * s))
        pygame.draw.circle(surface, (46, 48, 58), (int(wx), int(y - 7 * s)), int(12 * s))
        pygame.draw.circle(surface, (186, 192, 204), (int(wx), int(y - 7 * s)), int(6 * s))
        a = tick * (.4 if not ambient else .2)
        pygame.draw.line(surface, (110, 116, 130), (wx, y - 7 * s), (wx + math.cos(a) * 5 * s, y - 7 * s + math.sin(a) * 5 * s), 2)


def draw_obstacle(surface, kind, x, ground_y, frame=0, scale=1.0):
    s = scale
    x, y = int(x), int(ground_y)
    if kind == "BURACO":
        pygame.draw.ellipse(surface, (34, 36, 46), (x - 4 * s, y - 24 * s, 98 * s, 32 * s))
        pygame.draw.ellipse(surface, (16, 18, 26), (x + 4 * s, y - 20 * s, 82 * s, 24 * s))
        pygame.draw.ellipse(surface, (8, 10, 16), (x + 12 * s, y - 16 * s, 66 * s, 16 * s))
        pygame.draw.arc(surface, (150, 156, 168), (x + 2 * s, y - 22 * s, 86 * s, 26 * s), 0.25, 2.9, 3)
        for ang in (0.3, 1.2, 2.1, 2.9, 3.8, 5.0):
            cx, cy = x + 45 * s, y - 8 * s
            pygame.draw.line(surface, (26, 28, 36), (cx + math.cos(ang) * 40 * s, cy + math.sin(ang) * 11 * s),
                             (cx + math.cos(ang) * 56 * s, cy + math.sin(ang) * 15 * s), 2)
        for px, py in ((x - 2, y - 2), (x + 96 * s, y - 6), (x + 20 * s, y + 5)):
            pygame.draw.circle(surface, (96, 98, 108), (int(px), int(py)), 3)
    elif kind == "MURO":
        soft_shadow(surface, x + 38, y + 2, 94)
        rect = pygame.Rect(x, int(y - 80 * s), int(76 * s), int(80 * s))
        pygame.draw.rect(surface, OUTLINE, rect.inflate(6, 6), border_radius=6)
        pygame.draw.rect(surface, (186, 98, 82), rect, border_radius=4)
        pygame.draw.rect(surface, (160, 80, 68), (rect.right - 14 * s, rect.y, 14 * s, rect.h))
        for row in range(5):
            yy = rect.y + 16 * s * (row + 1)
            pygame.draw.line(surface, (232, 200, 178), (rect.x, yy), (rect.right, yy), 3)
            off = 0 if row % 2 else 19 * s
            for bx in range(int(rect.x + off + 19 * s), int(rect.right), int(38 * s)):
                pygame.draw.line(surface, (232, 200, 178), (bx, yy - 16 * s), (bx, yy), 3)
        pygame.draw.rect(surface, OUTLINE, (rect.x - 6, rect.y - 8, rect.w + 12, 12), border_radius=4)
        pygame.draw.rect(surface, (214, 210, 204), (rect.x - 4, rect.y - 6, rect.w + 8, 9), border_radius=3)
        pygame.draw.rect(surface, WHITE, (rect.x + 10, rect.y + 24, 24, 8), border_radius=3)
    elif kind == "CARRO":
        draw_car(surface, x, y, (214, 76, 68), s, frame)
    elif kind == "CACHORRO":
        phase = frame * .5
        soft_shadow(surface, x + 46, y + 2, 82, 12)
        dark, fur, belly = (102, 62, 38), (166, 112, 66), (226, 190, 150)
        pygame.draw.line(surface, OUTLINE, (x + 80 * s, y - 38 * s), (x + 94 * s, y - 56 * s + math.sin(frame * .7) * 7), int(10 * s))
        pygame.draw.line(surface, fur, (x + 80 * s, y - 38 * s), (x + 94 * s, y - 56 * s + math.sin(frame * .7) * 7), int(6 * s))
        for lx, off in ((24, 0), (36, math.pi), (62, math.pi), (74, 0)):
            sw = math.sin(phase + off) * 11 * s
            pygame.draw.line(surface, OUTLINE, (x + lx * s, y - 22 * s), (x + lx * s + sw, y - 3 * s), int(11 * s))
            pygame.draw.line(surface, dark if lx in (36, 62) else fur, (x + lx * s, y - 22 * s), (x + lx * s + sw, y - 3 * s), int(7 * s))
            pygame.draw.circle(surface, (240, 232, 220), (int(x + lx * s + sw), int(y - 3 * s)), int(5 * s))
        body = pygame.Rect(int(x + 16 * s), int(y - 52 * s), int(68 * s), int(34 * s))
        pygame.draw.ellipse(surface, OUTLINE, body.inflate(5, 5))
        pygame.draw.ellipse(surface, fur, body)
        pygame.draw.ellipse(surface, belly, (body.x + 12 * s, body.y + 18 * s, 44 * s, 14 * s))
        hx, hy = x + 16 * s, y - 48 * s
        pygame.draw.circle(surface, OUTLINE, (int(hx), int(hy)), int(17 * s + 2))
        pygame.draw.circle(surface, fur, (int(hx), int(hy)), int(17 * s))
        pygame.draw.polygon(surface, OUTLINE, [(hx + 2 * s, hy - 12 * s), (hx + 12 * s, hy - 34 * s), (hx + 24 * s, hy - 10 * s)])
        pygame.draw.polygon(surface, dark, [(hx + 5 * s, hy - 12 * s), (hx + 12 * s, hy - 29 * s), (hx + 21 * s, hy - 11 * s)])
        pygame.draw.ellipse(surface, OUTLINE, (hx - 24 * s, hy - 4 * s, 28 * s, 18 * s))
        pygame.draw.ellipse(surface, belly, (hx - 22 * s, hy - 2 * s, 24 * s, 14 * s))
        pygame.draw.circle(surface, (20, 20, 26), (int(hx - 21 * s), int(hy + 2 * s)), int(4 * s))
        pygame.draw.circle(surface, WHITE, (int(hx + 6 * s), int(hy - 7 * s)), int(5 * s))
        pygame.draw.circle(surface, (20, 20, 26), (int(hx + 4 * s), int(hy - 7 * s)), int(3 * s))
        pygame.draw.line(surface, (20, 20, 26), (int(hx - 2 * s), int(hy - 14 * s)), (int(hx + 9 * s), int(hy - 11 * s)), 3)
        pygame.draw.ellipse(surface, (240, 110, 130), (hx - 12 * s, hy + 8 * s, 8 * s, 10 * s + math.sin(frame * .7) * 2))
        pygame.draw.rect(surface, (220, 60, 66), (hx + 6 * s, hy + 10 * s, 12 * s, 6 * s), border_radius=3)
    elif kind == "CONE":
        soft_shadow(surface, x + 28, y + 2, 66, 12)
        pygame.draw.rect(surface, OUTLINE, (x - 4, y - 8 * s, 64 * s, 11 * s), border_radius=4)
        pygame.draw.rect(surface, (50, 52, 62), (x - 2, y - 6 * s, 60 * s, 8 * s), border_radius=3)
        cone = [(x + 28 * s, y - 70 * s), (x + 6 * s, y - 6 * s), (x + 50 * s, y - 6 * s)]
        pygame.draw.polygon(surface, OUTLINE, [(x + 28 * s, y - 75 * s), (x + 1 * s, y - 4 * s), (x + 55 * s, y - 4 * s)])
        pygame.draw.polygon(surface, (250, 124, 40), cone)
        pygame.draw.polygon(surface, (255, 164, 80), [(x + 28 * s, y - 70 * s), (x + 17 * s, y - 28 * s), (x + 28 * s, y - 28 * s)])
        pygame.draw.polygon(surface, WHITE, [(x + 22 * s, y - 52 * s), (x + 34 * s, y - 52 * s), (x + 38 * s, y - 38 * s), (x + 18 * s, y - 38 * s)])
        pygame.draw.polygon(surface, WHITE, [(x + 15 * s, y - 28 * s), (x + 41 * s, y - 28 * s), (x + 44 * s, y - 17 * s), (x + 12 * s, y - 17 * s)])
    elif kind == "LIXEIRA":
        soft_shadow(surface, x + 29, y + 2, 70, 12)
        body = [(x + 4 * s, y - 56 * s), (x + 54 * s, y - 56 * s), (x + 48 * s, y), (x + 10 * s, y)]
        pygame.draw.polygon(surface, OUTLINE, [(px + (-3 if px < x + 30 else 3), py) for px, py in body])
        pygame.draw.polygon(surface, (72, 150, 124), body)
        pygame.draw.polygon(surface, (50, 118, 98), [(x + 40 * s, y - 56 * s), (x + 54 * s, y - 56 * s), (x + 48 * s, y), (x + 36 * s, y)])
        for gx in (18, 29, 40):
            pygame.draw.line(surface, (40, 104, 86), (x + gx * s, y - 50 * s), (x + (gx - 2) * s, y - 6 * s), 3)
        pygame.draw.rect(surface, OUTLINE, (x - 2, y - 68 * s, 62 * s, 14 * s), border_radius=6)
        pygame.draw.rect(surface, (96, 184, 154), (x, y - 66 * s, 58 * s, 10 * s), border_radius=5)
        pygame.draw.rect(surface, OUTLINE, (x + 22 * s, y - 76 * s, 14 * s, 9 * s), border_radius=3)
        pygame.draw.circle(surface, WHITE, (int(x + 28 * s), int(y - 30 * s)), int(9 * s), 3)
    elif kind == "BARREIRA":
        soft_shadow(surface, x + 40, y + 2, 96, 12)
        for lx in (x + 8 * s, x + 66 * s):
            pygame.draw.rect(surface, OUTLINE, (lx - 3, y - 50 * s, 14 * s, 52 * s), border_radius=3)
            pygame.draw.rect(surface, (230, 230, 236), (lx, y - 48 * s, 8 * s, 48 * s))
        for i, yy in enumerate((y - 62 * s, y - 40 * s)):
            bar = pygame.Rect(x, int(yy), int(84 * s), int(17 * s))
            pygame.draw.rect(surface, OUTLINE, bar.inflate(4, 4), border_radius=4)
            pygame.draw.rect(surface, WHITE, bar, border_radius=3)
            for sx in range(bar.x + 4, bar.right - 8, 22):
                pygame.draw.polygon(surface, (230, 70, 62), [(sx, bar.bottom), (sx + 10, bar.y), (sx + 20, bar.y), (sx + 10, bar.bottom)])
        on = (frame // 14) % 2 == 0
        pygame.draw.circle(surface, OUTLINE, (int(x + 42 * s), int(y - 72 * s)), int(9 * s))
        pygame.draw.circle(surface, (255, 190, 60) if on else (120, 86, 40), (int(x + 42 * s), int(y - 72 * s)), int(6 * s))
        if on:
            draw_glow(surface, (x + 42 * s, y - 72 * s), 38, (255, 190, 60), 1.0)
    else:
        pygame.draw.rect(surface, (125, 125, 135), (x, y - 60 * s, 58 * s, 60 * s), border_radius=6)


# ---------------------------------------------------------------- Personagens
_SCALED_SPRITES = {}


def get_sprite_image(key, target_h):
    sprite = SPRITES.get(key)
    if sprite is None:
        return None
    k = (key, target_h)
    img = _SCALED_SPRITES.get(k)
    if img is None:
        ratio = sprite.get_width() / max(1, sprite.get_height())
        img = pygame.transform.smoothscale(sprite, (max(1, int(target_h * ratio)), max(1, target_h)))
        _SCALED_SPRITES[k] = img
    return img


def _draw_person_vector(surface, x, ground_y, kind, frame, jump, scale, special):
    """Fallback vetorial caso os PNGs nao sejam encontrados."""
    s = scale
    y = ground_y - jump
    bob = math.sin(frame * 0.32) * 3 if jump == 0 else 0
    y += bob
    s = scale
    if kind == "police":
        skin = (224, 174, 137)
        shirt = (38, 91, 168)
        pants = (28, 43, 75)
        if special == "JIU-JITSU":
            shirt, pants = (238, 239, 242), (224, 226, 230)
        elif special == "MAROMBEIRO":
            shirt, pants = (48, 135, 91), (35, 49, 65)
        elif special == "ANALISTA":
            shirt, pants = (44, 80, 112), (35, 45, 60)
        # sombra
        pygame.draw.ellipse(surface, (18, 22, 30), (x-2*s, ground_y-5*s, 64*s, 12*s))
        # pernas alternadas
        swing = math.sin(frame * 0.42) * 13 if jump == 0 else 3
        pygame.draw.line(surface, pants, (x+24*s, y+58*s), (x+19*s+swing, y+83*s), int(9*s))
        pygame.draw.line(surface, pants, (x+40*s, y+58*s), (x+43*s-swing, y+83*s), int(9*s))
        pygame.draw.line(surface, (28, 29, 36), (x+19*s+swing, y+83*s), (x+31*s+swing, y+84*s), int(7*s))
        pygame.draw.line(surface, (28, 29, 36), (x+43*s-swing, y+83*s), (x+53*s-swing, y+84*s), int(7*s))
        # tronco e bracos
        pygame.draw.rect(surface, shirt, (x+15*s, y+28*s, 38*s, 38*s), border_radius=int(9*s))
        arm_swing = math.sin(frame * 0.42) * 10 if jump == 0 else -8
        pygame.draw.line(surface, shirt, (x+17*s, y+36*s), (x+7*s+arm_swing, y+54*s), int(9*s))
        pygame.draw.line(surface, shirt, (x+50*s, y+36*s), (x+59*s-arm_swing, y+51*s), int(9*s))
        pygame.draw.circle(surface, skin, (int(x+7*s+arm_swing), int(y+55*s)), int(6*s))
        pygame.draw.circle(surface, skin, (int(x+59*s-arm_swing), int(y+52*s)), int(6*s))
        # cabeca
        pygame.draw.circle(surface, skin, (int(x+34*s), int(y+17*s)), int(14*s))
        pygame.draw.arc(surface, (70, 43, 29), (x+21*s, y+3*s, 26*s, 20*s), math.pi, 2*math.pi, max(2, int(5*s)))
        if special == "JIU-JITSU":
            pygame.draw.line(surface, (25, 25, 28), (x+34*s, y+29*s), (x+34*s, y+63*s), int(4*s))
            pygame.draw.polygon(surface, (28, 28, 32), [(x+28*s,y+31*s),(x+34*s,y+43*s),(x+40*s,y+31*s)])
            pygame.draw.rect(surface, (190, 40, 45), (x+25*s, y+59*s, 20*s, 4*s))
        elif special == "MAROMBEIRO":
            pygame.draw.line(surface, (225, 225, 230), (x+9*s, y+45*s), (x+65*s, y+45*s), int(5*s))
            pygame.draw.rect(surface, (80, 85, 95), (x+3*s, y+37*s, 9*s, 17*s))
            pygame.draw.rect(surface, (80, 85, 95), (x+62*s, y+37*s, 9*s, 17*s))
        elif special == "ANALISTA":
            pygame.draw.rect(surface, (30, 35, 45), (x+46*s, y+45*s, 27*s, 20*s), border_radius=3)
            pygame.draw.rect(surface, (95, 190, 220), (x+49*s, y+48*s, 21*s, 13*s))
        else:
            pygame.draw.rect(surface, (22, 39, 78), (x+19*s, y+2*s, 30*s, 7*s), border_radius=3)
            pygame.draw.rect(surface, (22, 39, 78), (x+25*s, y-3*s, 19*s, 8*s), border_radius=3)
            pygame.draw.circle(surface, GOLD, (int(x+34*s), int(y+46*s)), int(4*s))
    else:
        skin = (195, 145, 112)
        pygame.draw.ellipse(surface, (18, 22, 30), (x-2*s, ground_y-5*s, 64*s, 12*s))
        swing = math.sin(frame * .42) * 13
        pygame.draw.line(surface, (35, 35, 42), (x+24*s, y+58*s), (x+18*s+swing, y+83*s), int(9*s))
        pygame.draw.line(surface, (35, 35, 42), (x+40*s, y+58*s), (x+45*s-swing, y+83*s), int(9*s))
        pygame.draw.rect(surface, (48, 48, 55), (x+15*s, y+28*s, 38*s, 38*s), border_radius=int(8*s))
        pygame.draw.circle(surface, skin, (int(x+34*s), int(y+17*s)), int(14*s))
        pygame.draw.rect(surface, (28, 28, 32), (x+18*s, y+3*s, 32*s, 8*s), border_radius=3)
        pygame.draw.rect(surface, (28, 28, 32), (x+23*s, y-3*s, 22*s, 8*s), border_radius=3)
        pygame.draw.line(surface, (25, 25, 28), (x+26*s, y+21*s), (x+42*s, y+21*s), max(2, int(3*s)))


def draw_person(surface, x, ground_y, kind="police", frame=0, jump=0, scale=1.0, special=False,
                angle=0.0, dx=0, dy=0, flash=0.0, squash=1.0, vy=0.0, running=True, alpha=255, anchor_shadow=True):
    """Desenha personagens ilustrados com animacao procedural de corrida.

    A corrida combina: salto vertical a cada passada, inclinacao do tronco,
    compressao/alongamento (squash & stretch) e sombra que reage a altura.
    """
    sprite_key = "police" if kind == "police" else "thief"
    if kind == "police_victory":
        sprite_key = "police_victory"
    elif kind == "nun":
        sprite_key = "nun"
    elif kind == "police" and special in SPRITES:
        sprite_key = special
    if SPRITES.get(sprite_key) is None:
        _draw_person_vector(surface, x + dx, ground_y + dy, kind, frame, jump, scale, special)
        return

    target_h = max(1, int(142 * scale))
    base = get_sprite_image(sprite_key, target_h)
    cycle = RUN_CYCLES.get(sprite_key, []) if sprite_key in ("police", "thief") else []
    if cycle:
        pose = cycle[3] if jump > 0 else cycle[(int(frame) // 6) % len(cycle)]
        ratio = pose.get_width() / max(1, pose.get_height())
        base = pygame.transform.smoothscale(pose, (int(target_h * ratio), target_h))

    sx = sy = 1.0
    tilt = 0.0
    bob = 0.0
    stride_shift = 0.0
    if jump > 0 or vy != 0:
        # no ar: estica ao subir, inclina para frente ao descer
        stretch = max(-1.0, min(1.0, vy / 18.0))
        sy = 1 + 0.07 * stretch
        sx = 1 - 0.05 * stretch
        tilt = -7 + (-9 * stretch)
    elif running:
        phase = frame * 0.30
        bob = abs(math.sin(phase)) * 11 * scale
        stride_shift = math.sin(phase) * 4 * scale
        tilt = -4.5 + math.sin(phase) * 3.4
        sy = 1 + 0.05 * math.cos(phase * 2)
        sx = 1 - 0.035 * math.cos(phase * 2)
    sy *= squash
    sx *= (2 - squash)

    img = base
    if abs(sx - 1) > .004 or abs(sy - 1) > .004:
        img = pygame.transform.smoothscale(base, (max(1, int(base.get_width() * sx)), max(1, int(base.get_height() * sy))))
    total_angle = tilt + angle
    if abs(total_angle) > .2:
        img = pygame.transform.rotozoom(img, total_angle, 1.0)
    if flash > 0:
        img = img.copy()
        add = int(150 * min(1.0, flash))
        img.fill((add, add // 4, add // 4, 0), special_flags=pygame.BLEND_RGB_ADD)
    if alpha < 255:
        img = img.copy()
        img.set_alpha(alpha)

    foot_x = x + 42 * scale + dx + stride_shift
    foot_y = ground_y - jump + dy
    if anchor_shadow:
        height_k = max(0.4, 1 - jump / 260)
        sw = max(30, int(base.get_width() * 0.7 * height_k))
        soft_shadow(surface, int(foot_x), int(ground_y + dy - 3), sw, 16, int(110 * height_k))
    rect = img.get_rect(midbottom=(int(foot_x), int(foot_y - bob)))
    surface.blit(img, rect)


def draw_name_tag(surface, center_x, y, label, color):
    w = TINY.size(label)[0] + 26
    pill(surface, (center_x - w // 2, y, w, 22), label, darken(color, .35), TINY)


# ---------------------------------------------------------------- Itens dos personagens especiais
def draw_item(surface, kind, pos, t, angle=0.0, start=None):
    x, y = pos
    if kind == "faixa":
        # faixa: fita ondulante ligada ao ponto de origem
        sx, sy = start or (x - 120, y)
        pts = []
        for i in range(21):
            k = i / 20
            px = sx + (x - sx) * k
            py = sy + (y - sy) * k + math.sin(k * 9 + t * 14) * 14 * math.sin(k * math.pi)
            pts.append((px, py))
        pygame.draw.lines(surface, OUTLINE, False, pts, 13)
        pygame.draw.lines(surface, (24, 24, 30), False, pts, 9)
        pygame.draw.lines(surface, (214, 48, 56), False, pts[-6:], 9)
        pygame.draw.circle(surface, (214, 48, 56), (int(x), int(y)), 8)
    else:
        if kind == "halter":
            surf = pygame.Surface((120, 70), pygame.SRCALPHA)
            pygame.draw.rect(surf, OUTLINE, (22, 28, 76, 14), border_radius=6)
            pygame.draw.rect(surf, (200, 206, 216), (24, 30, 72, 10), border_radius=5)
            for px, w in ((6, 18), (22, 14), (86, 14), (96, 18)):
                hh = 52 if w == 18 else 40
                pygame.draw.rect(surf, OUTLINE, (px - 2, 35 - hh // 2 - 2, w + 4, hh + 4), border_radius=5)
                pygame.draw.rect(surf, (88, 98, 118), (px, 35 - hh // 2, w, hh), border_radius=4)
                pygame.draw.rect(surf, (150, 164, 188), (px + 2, 35 - hh // 2 + 3, 4, hh - 6), border_radius=2)
        elif kind == "luz":
            surf = pygame.Surface((100, 100), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 222, 104, 55), (50, 50), 44)
            pygame.draw.circle(surf, (255, 241, 174, 170), (50, 50), 28)
            for a in range(0, 360, 45):
                rad = math.radians(a)
                pygame.draw.line(surf, (255, 226, 112, 210),
                                 (50 + math.cos(rad) * 31, 50 + math.sin(rad) * 31),
                                 (50 + math.cos(rad) * 47, 50 + math.sin(rad) * 47), 4)
            pygame.draw.line(surf, (124, 76, 25), (50, 29), (50, 71), 8)
            pygame.draw.line(surf, (124, 76, 25), (36, 43), (64, 43), 8)
            pygame.draw.line(surf, GOLD, (50, 30), (50, 70), 4)
            pygame.draw.line(surf, GOLD, (37, 43), (63, 43), 4)
        else:  # notebook
            surf = pygame.Surface((110, 90), pygame.SRCALPHA)
            pygame.draw.rect(surf, OUTLINE, (14, 4, 82, 56), border_radius=7)
            pygame.draw.rect(surf, (52, 62, 80), (17, 7, 76, 50), border_radius=5)
            pygame.draw.rect(surf, (86, 196, 228), (22, 12, 66, 40), border_radius=3)
            pygame.draw.line(surf, (255, 255, 255), (30, 22), (52, 22), 3)
            pygame.draw.line(surf, (30, 90, 120), (30, 32), (70, 32), 3)
            pygame.draw.line(surf, (30, 90, 120), (30, 40), (60, 40), 3)
            pygame.draw.rect(surf, OUTLINE, (4, 60, 102, 14), border_radius=5)
            pygame.draw.rect(surf, (186, 194, 206), (6, 62, 98, 10), border_radius=4)
        img = pygame.transform.rotozoom(surf, angle, 1.0)
        surface.blit(img, img.get_rect(center=(int(x), int(y))))


def avatar(key, size):
    """Retrato circular (rosto) recortado do sprite, usado no HUD."""
    def build():
        sprite = SPRITES.get(key)
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(surf, (24, 36, 56), (size // 2, size // 2), size // 2)
        if sprite is not None:
            sw, sh = sprite.get_size()
            side = int(sw * 0.62)
            crop = pygame.Surface((side, side), pygame.SRCALPHA)
            crop.blit(sprite, (0, 0), pygame.Rect(int(sw * 0.28), 0, side, side))
            crop = pygame.transform.smoothscale(crop, (size - 6, size - 6))
            masked = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(masked, (255, 255, 255, 255), (size // 2, size // 2), size // 2 - 2)
            tmp = pygame.Surface((size, size), pygame.SRCALPHA)
            tmp.blit(crop, (3, 3))
            tmp.blit(masked, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            surf.blit(tmp, (0, 0))
        pygame.draw.circle(surf, WHITE, (size // 2, size // 2), size // 2 - 1, 2)
        return surf
    return cached(("avatar", key, size), build)


def dim(surface, alpha):
    overlay = cached(("dim", alpha), lambda: _make_dim(alpha))
    surface.blit(overlay, (0, 0))


def _make_dim(alpha):
    surf = pygame.Surface((W, H), pygame.SRCALPHA)
    surf.fill((6, 10, 22, alpha))
    return surf


def level_thumb(diff, size=(276, 150)):
    def build():
        full = pygame.Surface((W, H)).convert()
        draw_bg(full, diff, 0, 0)
        small = pygame.transform.smoothscale(full, size)
        mask = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, *size), border_radius=12)
        out = pygame.Surface(size, pygame.SRCALPHA)
        out.blit(small, (0, 0))
        out.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        return out
    return cached(("thumb", diff, size), build)


class OperationCapture:
    def __init__(self):
        self.state = "home"
        self.selected_language = "Python"
        self.difficulty = "Facil"
        self.pending_difficulty = "Facil"
        self.selected_player = "police"
        self.score = 0
        self.bonuses = 0
        self.lives = 3
        self.correct_answers = 0
        self.wrong_answers = 0
        self.obstacles_avoided = 0
        self.collisions = 0
        self.jumps = 0
        self.q_index = 0
        self.questions = []
        self.previous_question_order = []
        self.jiu_variant = "JIU-JITSU-M"
        self.current = None
        self.special_kind = None
        self.selected = None
        self.answered = False
        self.answer_correct = False
        self.feedback = ""
        self.feedback_until = 0
        self.action_until = 0
        self.action_start = 0
        self.action_duration = 1
        self.action_label = ""
        self.runner_scroll = 0.0
        self.speed = 6.0
        self.tick = 0
        self.jump_y = 0.0
        self.jump_v = 0.0
        self.obstacles = []
        self.spawn_timer = 0
        self.study_language = "Python"
        self.study_index = 0
        self.study_until = 0
        self.study_return_state = "question"
        self.study_cost_paid = False
        self.study_message = ""
        self.result_win = False
        self.result_reason = ""
        self.result_sound_played = False
        self.reduced_motion = False
        self.fullscreen = False
        self.pause_return_state = "runner"
        self.pause_started = 0
        self.pause_snapshot = None
        self.briefing_button = pygame.Rect(0, 0, 0, 0)
        self.pause_button = pygame.Rect(0, 0, 0, 0)
        self.fine_font = pygame.font.SysFont(FONT_NAMES, 15)
        # estado visual
        self.score_disp = 0.0
        self.heart_anim = {}
        self.land_squash = 1.0
        self.hit_flash = 0.0
        self.hit_obstacle = "CONE"
        self._impact_fired = False
        self.state_tick = 0
        self.last_state = None
        self.fade = 1.0
        self.study_tabs = []
        self.study_modules = []
        self.learn_modules_rects = []
        self.result_buttons = []
        self.back_rect = pygame.Rect(0, 0, 0, 0)

    # ------------------------------------------------------------ logica
    def start(self, difficulty, language=None):
        self.difficulty = difficulty
        self.pending_difficulty = difficulty
        self.selected_language = language or self.selected_language
        # Cada partida usa dez perguntas únicas da linguagem escolhida.
        # A sequência das perguntas e a posição das alternativas mudam.
        pool = [q for q in QUESTIONS if q[0] == self.selected_language]
        selected = random.sample(pool, 10) if len(pool) >= 10 else list(pool)
        order = [question[1] for question in selected]
        if order == self.previous_question_order and len(selected) > 1:
            selected = selected[1:] + selected[:1]
            order = [question[1] for question in selected]
        self.previous_question_order = order
        self.questions = [randomized_question(question) for question in selected]
        # As tres especiais sao posicionadas nos checkpoints 3, 6 e 9.
        self.score = 0
        self.bonuses = 0
        self.score_disp = 0.0
        self.lives = 3
        self.correct_answers = 0
        self.wrong_answers = 0
        self.obstacles_avoided = 0
        self.collisions = 0
        self.jumps = 0
        self.result_sound_played = False
        self.q_index = 0
        self.speed = {"Facil": 6.0, "Medio": 7.2, "Dificil": 8.5}[difficulty]
        self.runner_scroll = 0
        self.jump_y = 0
        self.jump_v = 0
        self.obstacles = []
        self.spawn_timer = 0
        self.tick = 0
        self.heart_anim = {}
        self.land_squash = 1.0
        if hasattr(self, "runner_checkpoint"):
            del self.runner_checkpoint
        FX.particles.clear()
        FX.floaters.clear()
        FX.rings.clear()
        self.prepare_question()
        self.state = "briefing"

    def current_special(self):
        """Retorna o golpe especial correto para o personagem selecionado."""
        checkpoint = SPECIALS.get(self.q_index + 1)
        if checkpoint is None:
            return None
        if self.selected_player == "police":
            return checkpoint
        return PLAYER_SPECIALS.get(self.selected_player, checkpoint)

    def special_dialogue(self, special):
        if self.selected_player == "police":
            return SPECIAL_SHOUT[special[0]]
        return PLAYER_SHOUTS.get(self.selected_player, ("Toma essa!", "Essa doeu!"))

    def special_action_text(self, correct, special):
        if self.selected_player == "police":
            return special[3] if correct else POLICE_HURT_TEXT[special[0]]
        messages = PLAYER_ACTION_TEXT.get(self.selected_player, (special[3], "O contra-ataque acertou!"))
        return messages[0 if correct else 1]

    def player_label(self):
        return PLAYER_LABELS.get(self.selected_player, "POLICIAL")

    def accuracy(self):
        answered = self.correct_answers + self.wrong_answers
        return round(self.correct_answers * 100 / answered) if answered else 0

    def toggle_pause(self):
        now = pygame.time.get_ticks()
        if self.state == "paused":
            paused_for = now - self.pause_started
            if self.feedback_until:
                self.feedback_until += paused_for
            if self.action_until:
                self.action_until += paused_for
                self.action_start += paused_for
            if hasattr(self, "runner_checkpoint"):
                self.runner_checkpoint += paused_for
            if self.study_until and self.pause_return_state == "study":
                self.study_until += paused_for
            self.state = self.pause_return_state
            return
        if self.state not in ("runner", "question", "action", "study"):
            return
        self.pause_return_state = self.state
        self.pause_started = now
        self.pause_snapshot = SCREEN.copy()
        self.state = "paused"

    def toggle_fullscreen(self):
        global DISPLAY
        self.fullscreen = not self.fullscreen
        flags = pygame.SCALED | (pygame.FULLSCREEN if self.fullscreen else pygame.RESIZABLE)
        try:
            DISPLAY = pygame.display.set_mode((W, H), flags)
        except pygame.error:
            self.fullscreen = False
            DISPLAY = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)

    def prepare_question(self):
        if self.q_index >= 10:
            self.state = "result"
            self.result_win = self.score >= CAPTURE_GOAL
            self.result_reason = "Você capturou o ladrão!" if self.result_win else "O ladrão conseguiu escapar."
            return
        self.state = "question"
        self.current = self.questions[self.q_index]
        self.selected = None
        self.answered = False
        self.answer_correct = False
        self.feedback = ""
        special = self.current_special()
        self.special_kind = special[0] if special else None

    def jump(self):
        if self.state == "runner" and self.jump_y == 0:
            self.jump_v = 18
            self.jumps += 1
            SFX.play("jump")
            FX.dust(175 + 40, GROUND_Y, 5)
            FX.ring(175 + 44, GROUND_Y - 4, (255, 255, 255), 46, 16)

    def begin_runner(self):
        """Inicia um trecho jogável longo o bastante para os obstáculos chegarem."""
        self.state = "runner"
        self.obstacles = [[random.choice(OBSTACLES_BY_LEVEL[self.difficulty]), W - 120]]
        self.spawn_timer = -30
        self.runner_scroll += 120
        self.runner_checkpoint = pygame.time.get_ticks() + RUNNER_SEGMENT_MS[self.difficulty]

    def answer(self, option):
        if self.state != "question" or self.answered:
            return
        self.selected = option
        self.answered = True
        correct = self.current[3]
        self.answer_correct = option == correct
        special = self.current_special()
        now = pygame.time.get_ticks()
        self._impact_fired = False
        if self.answer_correct:
            self.correct_answers += 1
            if special:
                self.bonuses += 1
                self.feedback = "CORRETO! +1 bônus de consulta. Nenhum ponto foi alterado."
                self.action_label = self.special_action_text(True, special)
                SFX.play("bonus")
            else:
                self.score += 10
                self.feedback = "CORRETO! +10 pontos. Obstáculo superado!"
                self.action_label = "Boa! Você passou pelo obstáculo."
                SFX.play("correct")
            self.action_duration = 4200 if special else 1200
        else:
            self.wrong_answers += 1
            self.lives -= 1
            self.heart_anim[max(0, self.lives)] = 34
            self.feedback = f"INCORRETO. Resposta correta: {self.current[2][correct]}."
            SFX.play("wrong")
            self.hit_obstacle = random.choice(["CONE", "LIXEIRA", "BARREIRA", "CACHORRO"])
            if special:
                self.action_label = self.special_action_text(False, special)
            else:
                self.action_label = "O obstáculo atingiu seu personagem! -1 vida."
            self.action_duration = 4600 if special else 1400
        # Mostra a seleção e o feedback dentro da pergunta antes de avançar.
        # Desafios especiais seguem depois para sua cena animada exclusiva.
        self.feedback_until = now + (2400 if special else 1900)

    def open_study(self):
        if self.state not in ("question", "runner"):
            return
        if self.bonuses < 1:
            self.study_message = "Conquiste um bônus acertando um desafio especial."
            FX.pop_text("Sem bônus!", 640, 330, RED, BOLD, 50)
            return
        self.bonuses -= 1
        self.study_cost_paid = True
        self.study_until = pygame.time.get_ticks() + STUDY_SECONDS * 1000
        self.study_return_state = self.state
        self.study_language = self.current[0] if self.current else "Python"
        self.study_index = 0
        self.state = "study"

    def on_hit(self):
        """Efeitos visuais quando um obstaculo atinge o policial no trecho de corrida."""
        self.collisions += 1
        SFX.play("hit")
        self.heart_anim[max(0, self.lives)] = 34
        self.hit_flash = 1.0
        FX.kick(13)
        FX.flash_screen((255, 70, 70), .45)
        FX.stars(215, GROUND_Y - 90, 9)
        FX.pop_text("-1 VIDA", 230, GROUND_Y - 170, RED, MID_BOLD)

    def end_by_lives(self):
        FX.particles = [p for p in FX.particles if p[9] != "paper"]
        self.state = "result"
        self.result_win = False
        self.result_reason = "Seu personagem ficou sem energia. O ladrão escapou."

    def update(self, dt):
        if self.state == "paused":
            return
        self.tick += 1
        self.state_tick += 1
        FX.update()
        self.score_disp += (self.score - self.score_disp) * 0.18
        if abs(self.score - self.score_disp) < .05:
            self.score_disp = float(self.score)
        for k in list(self.heart_anim):
            self.heart_anim[k] -= 1
            if self.heart_anim[k] <= 0:
                del self.heart_anim[k]
        self.hit_flash = max(0.0, self.hit_flash - 0.06)
        self.land_squash += (1.0 - self.land_squash) * 0.25
        if self.state == "question":
            self.runner_scroll += self.speed * 0.55
            if self.answered and pygame.time.get_ticks() >= self.feedback_until:
                special = self.current_special()
                if special:
                    now = pygame.time.get_ticks()
                    self.action_start = now
                    self.action_until = now + self.action_duration
                    self.state = "action"
                elif self.lives <= 0:
                    self.end_by_lives()
                else:
                    self.q_index += 1
                    if self.q_index >= 10:
                        self.state = "result"
                        self.result_win = self.score >= CAPTURE_GOAL
                        self.result_reason = "Você capturou o ladrão!" if self.result_win else "O ladrão conseguiu escapar."
                    else:
                        self.begin_runner()
        if self.state == "runner":
            self.runner_scroll += self.speed
            self.speed = min(self.speed + 0.0015, 13.0)
            was_air = self.jump_y > 0
            if self.jump_y > 0 or self.jump_v > 0:
                self.jump_y += self.jump_v
                self.jump_v -= 0.85
                if self.jump_y <= 0:
                    self.jump_y = 0
                    self.jump_v = 0
            if was_air and self.jump_y == 0:
                self.land_squash = 0.82
                FX.dust(215, GROUND_Y, 6)
            if self.jump_y == 0 and self.tick % 5 == 0:
                FX.dust(165, GROUND_Y - 2, 1)
            self.spawn_timer += 1
            spawn_min, spawn_max = OBSTACLE_SPAWN_FRAMES[self.difficulty]
            if self.spawn_timer > random.randint(spawn_min, spawn_max):
                self.spawn_timer = 0
                kind = random.choice(OBSTACLES_BY_LEVEL[self.difficulty])
                self.obstacles.append([kind, W + 40])
            for obstacle in self.obstacles:
                obstacle[1] -= self.speed
            self.obstacles = [o for o in self.obstacles if o[1] > -150]
            # Colisao arcade: pular evita os obstaculos baixos; muro exige passar pelo checkpoint.
            for obstacle in self.obstacles[:]:
                ox = obstacle[1]
                if 175 < ox < 235:
                    safe_jump = self.jump_y > 62
                    if obstacle[0] == "MURO":
                        safe_jump = self.jump_y > 105
                    if not safe_jump:
                        self.lives -= 1
                        self.on_hit()
                        self.obstacles.remove(obstacle)
                        if self.lives <= 0:
                            self.end_by_lives()
                        break
                    else:
                        self.obstacles_avoided += 1
                        self.obstacles.remove(obstacle)
            if hasattr(self, "runner_checkpoint") and pygame.time.get_ticks() >= self.runner_checkpoint:
                del self.runner_checkpoint
                self.prepare_question()
            if self.q_index >= 10:
                self.state = "result"
                self.result_win = self.score >= CAPTURE_GOAL
        elif self.state == "action":
            self.runner_scroll += self.speed * 0.15
            if pygame.time.get_ticks() >= self.action_until:
                if self.lives <= 0:
                    self.end_by_lives()
                else:
                    self.q_index += 1
                    if self.q_index >= 10:
                        self.state = "result"
                        self.result_win = self.score >= CAPTURE_GOAL
                        self.result_reason = "Você capturou o ladrão!" if self.result_win else "O ladrão conseguiu escapar."
                    else:
                        self.begin_runner()

    # ------------------------------------------------------------ HUD
    def draw_hud(self):
        diff = DIFF_INFO[self.difficulty]
        # mapa + dificuldade
        panel(SCREEN, (24, 14, 330, 60), (13, 24, 42, 215), 18, (68, 91, 120), 1)
        pygame.draw.rect(SCREEN, diff["color"], (36, 26, 6, 36), border_radius=3)
        text(SCREEN, MAP_LABEL[self.difficulty], BOLD, WHITE, (54, 20), shadow=True)
        pill(SCREEN, (54, 48, 78, 20), diff["label"], diff["color"], TINY, INK)
        draw_lang_badge(SCREEN, self.selected_language, (316, 44), 36)
        # pontuacao e meta
        panel(SCREEN, (370, 14, 540, 60), (13, 24, 42, 215), 18, (68, 91, 120), 1)
        draw_coin(SCREEN, 398, 44, 15)
        text(SCREEN, "PONTOS", TINY, MUTED, (422, 18))
        shown = int(round(self.score_disp))
        num = text(SCREEN, str(shown), MID_BOLD, GOLD, (420, 30), shadow=True)
        text(SCREEN, f"/{MAX_SCORE}", SMALL, MUTED, (num.right + 4, 44))
        bx, by, bw, bh = 560, 44, 320, 14
        pygame.draw.rect(SCREEN, (30, 44, 66), (bx, by, bw, bh), border_radius=7)
        fill = int(bw * min(1.0, self.score_disp / MAX_SCORE))
        reached = self.score_disp >= CAPTURE_GOAL
        if fill > 0:
            pygame.draw.rect(SCREEN, GOLD if reached else CYAN, (bx, by, fill, bh), border_radius=7)
            pygame.draw.rect(SCREEN, lighten(GOLD if reached else CYAN, .45), (bx + 4, by + 2, max(0, fill - 8), 3), border_radius=2)
        goal_x = bx + int(bw * CAPTURE_GOAL / MAX_SCORE)
        pygame.draw.line(SCREEN, WHITE, (goal_x, by - 6), (goal_x, by + bh + 6), 2)
        text(SCREEN, f"META {CAPTURE_GOAL}" + ("  ✔" if reached else ""), TINY, LIME if reached else WHITE, (goal_x, 27), True)
        pygame.draw.rect(SCREEN, (90, 110, 140), (bx, by, bw, bh), 1, border_radius=7)
        # vidas
        panel(SCREEN, (926, 14, 170, 60), (13, 24, 42, 215), 18, (68, 91, 120), 1)
        for i in range(3):
            anim = self.heart_anim.get(i, 0)
            pulse = (anim / 34) * 0.55 if anim else 0.0
            draw_heart(SCREEN, 966 + i * 46, 45, 34, i < self.lives, pulse if i >= self.lives else 0.0)
        # fase
        panel(SCREEN, (1110, 14, 146, 60), (13, 24, 42, 215), 18, (68, 91, 120), 1)
        text(SCREEN, "FASE", TINY, MUTED, (1183, 20), True)
        text(SCREEN, f"{min(self.q_index + 1, 10)}/10", BOLD, WHITE, (1183, 46), True, shadow=True)

    def draw_hint_chips(self):
        panel(SCREEN, (24, 86, 340, 40), (13, 24, 42, 200), 20, None, 0, shadow=False)
        keycap(SCREEN, "ESPAÇO", (78, 106), TINY, 62)
        text(SCREEN, "ou", TINY, MUTED, (126, 98))
        keycap(SCREEN, "↑", (160, 106), SMALL, 30)
        text(SCREEN, "PULAR OBSTÁCULOS", TINY, WHITE, (186, 98))
        panel(SCREEN, (1006, 86, 250, 40), (13, 24, 42, 200), 20, None, 0, shadow=False)
        keycap(SCREEN, "L", (1034, 106), TINY, 30)
        text(SCREEN, "BIBLIOTECA", TINY, WHITE, (1056, 98))
        pill(SCREEN, (1160, 94, 84, 24), f"BÔNUS {self.bonuses}", (146, 108, 24), TINY, WHITE)
        panel(SCREEN, (544, 86, 192, 30), (13, 24, 42, 190), 15, None, 0, shadow=False)
        keycap(SCREEN, "P", (568, 101), TINY, 24)
        text(SCREEN, "PAUSA", TINY, WHITE, (586, 93))
        keycap(SCREEN, "M", (654, 101), TINY, 24)
        text(SCREEN, "SOM", TINY, WHITE, (672, 93))

    def thief_x(self):
        return 1050 - min(self.score_disp, MAX_SCORE) * 1.65

    def draw_track(self):
        """Barra de perseguicao: o policial se aproxima do ladrao a cada fase."""
        x0, x1, y = 330, 950, 690
        panel(SCREEN, (x0 - 60, y - 22, x1 - x0 + 120, 44), (9, 16, 30, 205), 22, None, 0, shadow=False)
        pygame.draw.rect(SCREEN, (34, 50, 72), (x0, y - 5, x1 - x0, 10), border_radius=5)
        frac = min(1.0, self.q_index / 10)
        pygame.draw.rect(SCREEN, CYAN, (x0, y - 5, int((x1 - x0) * frac), 10), border_radius=5)
        for i in range(1, 11):
            cx = x0 + int((x1 - x0) * i / 10)
            special = i in SPECIALS
            if special:
                draw_star(SCREEN, cx, y, 9, GOLD if i <= self.q_index else (120, 104, 60), OUTLINE)
            else:
                pygame.draw.circle(SCREEN, WHITE if i <= self.q_index else (70, 90, 118), (cx, y), 4)
        SCREEN.blit(avatar(self.selected_player, 34), (x0 - 52 + int((x1 - x0) * frac), y - 17))
        SCREEN.blit(avatar("thief", 34), (x1 + 18, y - 17))

    # ------------------------------------------------------------ cenas de corrida
    def draw_runner(self, characters=True, ui=True, track=True):
        running = self.state == "runner" and not self.reduced_motion
        draw_bg(SCREEN, self.difficulty, self.runner_scroll, self.tick, speed_lines=running)
        if ui:
            self.draw_hud()
            if track:
                self.draw_hint_chips()
                self.draw_track()
        if not characters:
            return
        for kind, x in self.obstacles:
            draw_obstacle(SCREEN, kind, x, GROUND_Y, self.tick)
        in_air = self.jump_y > 0
        draw_person(SCREEN, 175, GROUND_Y, "police", self.tick, self.jump_y, 1.05,
                    self.selected_player, vy=self.jump_v if in_air else 0.0,
                    squash=self.land_squash, flash=self.hit_flash, running=running)
        tx = self.thief_x()
        draw_person(SCREEN, tx, GROUND_Y, "thief", self.tick + 9, 0, .95, running=running)
        if ui:
            draw_name_tag(SCREEN, 175 + int(42 * 1.05), GROUND_Y + 22, self.player_label(), CYAN)
            draw_name_tag(SCREEN, int(tx + 42 * .95), GROUND_Y + 22, "LADRÃO", RED)

    def option_rect(self, i):
        return pygame.Rect(292, 312 + i * 54, 696, 46)

    def draw_question(self):
        self.draw_runner()
        dim(SCREEN, 28)
        lang, question, options, correct = self.current
        special = self.current_special()
        accent = GOLD if special else CYAN
        card = pygame.Rect(250, 132, 780, 440)
        panel(SCREEN, card, (12, 22, 40, 184), 24, accent, 3)
        draw_lang_badge(SCREEN, lang, (292 + 16, 168), 34)
        text(SCREEN, lang.upper(), BOLD, WHITE, (336, 152), shadow=True)
        # progresso das 10 perguntas
        for i in range(10):
            cx = 786 + i * 24
            n = i + 1
            if n in SPECIALS:
                draw_star(SCREEN, cx, 168, 10, GOLD if n <= self.q_index else (100, 88, 52), OUTLINE if n == self.q_index + 1 else None)
            else:
                col = CYAN if n <= self.q_index else (46, 66, 92)
                pygame.draw.circle(SCREEN, col, (cx, 168), 6)
            if n == self.q_index + 1:
                pygame.draw.circle(SCREEN, WHITE, (cx, 168), 11, 2)
        if special:
            pill(SCREEN, (292, 192, 330, 24), f"ESPECIAL +1 BÔNUS  ·  {special[0]}", (122, 78, 160), TINY)
            text(SCREEN, f"PERGUNTA {self.q_index + 1} DE 10", TINY, MUTED, (650, 197))
        else:
            text(SCREEN, f"PERGUNTA {self.q_index + 1} DE 10   ·   DESAFIO DE PROGRAMAÇÃO", TINY, MUTED, (292, 197))
        wrap_w = 560 if special else 690
        for i, line in enumerate(wrap_lines(question, BOLD, wrap_w)[:2]):
            text(SCREEN, line, BOLD, WHITE, (292, 226 + i * 34), shadow=True)
        if special:
            draw_glow(SCREEN, (930, 262), 90, GOLD, .9)
            draw_person(SCREEN, 892, 322, "police", self.tick, 0, .8, self.selected_player)
        for i, option in enumerate(options):
            rect = self.option_rect(i)
            hov = rect.collidepoint(mouse_pos())
            if self.answered and i == correct:
                fill, border = (39, 133, 104, 205), GREEN
            elif self.answered and self.selected == i:
                fill, border = (142, 48, 62, 215), RED
            elif hov:
                fill, border = (48, 104, 134, 205), accent
            else:
                fill, border = (30, 62, 86, 178), (82, 118, 143)
            r = rect.move(6 if hov else 0, 0)
            panel(SCREEN, r, fill, 12, border, 2, shadow=False, sheen=False)
            pygame.draw.circle(SCREEN, accent if hov or self.selected == i else (92, 128, 156), (r.x + 28, r.centery), 15)
            text(SCREEN, str(i + 1), SMALL, INK, (r.x + 28, r.centery), True)
            text(SCREEN, option, FONT, WHITE, (r.x + 56, r.centery - 13))
        keycap(SCREEN, "1", (300, 492), TINY, 26)
        keycap(SCREEN, "2", (330, 492), TINY, 26)
        keycap(SCREEN, "3", (360, 492), TINY, 26)
        text(SCREEN, "ou clique na resposta", TINY, MUTED, (382, 484))
        keycap(SCREEN, "L", (790, 492), TINY, 26)
        text(SCREEN, f"consultar estudo (bônus: {self.bonuses})", TINY, MUTED, (812, 484))
        if self.answered:
            feedback_color = GREEN if self.answer_correct else RED
            panel(SCREEN, (292, 526, 696, 34), (8, 18, 32, 175), 12, feedback_color, 2, shadow=False, sheen=False)
            feedback_font = fit_font(self.feedback, 650, 17, 13, True)
            text(SCREEN, self.feedback, feedback_font, feedback_color, (640, 543), True, shadow=True)
        if self.study_message:
            text(SCREEN, self.study_message, SMALL, GOLD, (640, 590), True, shadow=True)

    # ------------------------------------------------------------ cena de acao (resposta)
    def _impact(self, special, hit_pos, hurt_pos):
        if self._impact_fired:
            return
        self._impact_fired = True
        if self.answer_correct:
            FX.stars(hit_pos[0], hit_pos[1], 12)
            FX.ring(hit_pos[0], hit_pos[1], GOLD, 110, 24)
            FX.kick(9 if special else 4)
            FX.flash_screen((255, 240, 190), .35)
            FX.pop_text("+1 BÔNUS" if special else "+10", hit_pos[0], hit_pos[1] - 80, GOLD, HUGE, 70)
        else:
            FX.stars(hurt_pos[0], hurt_pos[1], 10, RED)
            FX.ring(hurt_pos[0], hurt_pos[1], RED, 100, 24)
            FX.kick(15)
            FX.flash_screen((255, 70, 70), .4)
            FX.pop_text("-1 VIDA", hurt_pos[0], hurt_pos[1] - 190, RED, TITLE, 70)

    def draw_action(self):
        self.draw_runner(characters=False, track=False)
        dim(SCREEN, 125)
        special = self.current_special()
        now = pygame.time.get_ticks()
        t = max(0.0, min(1.0, (now - self.action_start) / max(1, self.action_duration)))
        good = self.answer_correct
        ground = 540
        scale = 1.55
        px0, tx0 = 250, 770
        pfoot, tfoot = px0 + 42 * scale, tx0 + 42 * scale
        p_hand = (pfoot + 60, ground - 125)
        t_hand = (tfoot - 55, ground - 125)
        p_dx = t_dx = 0.0
        p_ang = t_ang = 0.0
        p_jump = t_jump = 0.0
        p_flash = t_flash = 0.0
        item_pos = None
        item_angle = 0.0
        item_start = None
        # rotina de tempos
        if special:
            kind = special[2]
            if good:
                wind = ease_in_out(t / 0.2) if t < .2 else 1.0
                p_ang = 7 * wind if t < .22 else 0
                fly = (t - .2) / .3
                if .2 <= t < .5:
                    k = ease_in_out(fly)
                    item_pos = (p_hand[0] + (t_hand[0] - p_hand[0]) * k, p_hand[1] - math.sin(math.pi * k) * 70)
                    item_angle = -t * 900
                    item_start = p_hand
                    p_dx = 30 * k
                if t >= .5:
                    self._impact(special, (t_hand[0], t_hand[1]), (pfoot, ground))
                    k = ease_out((t - .5) / .3)
                    t_dx = 80 * k
                    t_ang = -18 * k
                    t_flash = max(0.0, 1 - (t - .5) * 5)
                    p_dx = 30 * (1 - k)
                    p_jump = abs(math.sin((t - .5) * 12)) * 22 * (1 - t)
            else:
                if .2 <= t < .5:
                    k = ease_in_out((t - .2) / .3)
                    item_pos = (t_hand[0] + (p_hand[0] - t_hand[0]) * k, t_hand[1] - math.sin(math.pi * k) * 60)
                    item_angle = t * 900
                    item_start = t_hand
                    t_dx = -40 * k
                if t >= .5:
                    self._impact(special, (t_hand[0], t_hand[1]), (pfoot + 20, ground - 100))
                    k = ease_out((t - .5) / .25)
                    p_dx = -60 * k
                    p_ang = 16 * k
                    p_flash = max(0.0, 1 - (t - .5) * 4)
                    t_dx = -40 * (1 - k)
                    t_jump = abs(math.sin((t - .5) * 14)) * 16
                    item_pos = (p_hand[0] - 40 * k, p_hand[1] + 50 * k)
                    item_angle = 40
                    item_start = None
        else:
            if good:
                k = ease_out(t / .6)
                p_dx = 70 * k
                p_jump = math.sin(math.pi * min(1.0, t / .6)) * 60
                if t > .35:
                    self._impact(None, (pfoot + p_dx, ground - 110), (pfoot, ground))
            else:
                ox = 1100 - (1100 - (pfoot + 30)) * ease_in_out(t / .38)
                if t < .42:
                    draw_obstacle(SCREEN, self.hit_obstacle, ox, ground, self.tick, 1.25)
                else:
                    self._impact(None, (pfoot, ground), (pfoot + 10, ground - 100))
                    k = ease_out((t - .42) / .25)
                    p_dx = -55 * k
                    p_ang = 14 * k
                    p_flash = max(0.0, 1 - (t - .42) * 4)

        # ---- personagens
        draw_person(SCREEN, px0, ground, "police", self.tick, p_jump, scale, self.selected_player,
                    angle=p_ang, dx=p_dx, flash=p_flash, running=False)
        draw_person(SCREEN, tx0, ground, "thief", self.tick, t_jump, scale, angle=t_ang, dx=t_dx, flash=t_flash, running=False)
        if not good and t > .5:
            # estrelas tontas girando
            for i in range(3):
                a = self.tick * .15 + i * math.tau / 3
                draw_star(SCREEN, pfoot + p_dx + math.cos(a) * 36, ground - 235 + math.sin(a) * 9, 8, GOLD, OUTLINE)
        if item_pos and special:
            draw_item(SCREEN, special[2], item_pos, t, item_angle, item_start)
        elif special and not good and t >= .5:
            draw_item(SCREEN, special[2], item_pos or (p_hand[0] - 40, p_hand[1] + 50), t, 40)
        # ---- falas
        if special:
            shout = self.special_dialogue(special)
            if good and .10 < t < .92:
                speech_bubble(SCREEN, (pfoot, ground - 285), shout[0], (pfoot + 10, ground - 215), FONT, 300, pop=ease_out((t - .10) * 8))
            if not good and t > .42:
                speech_bubble(SCREEN, (pfoot, ground - 295), shout[1], (pfoot + 8, ground - 220),
                              FONT, 390, pop=ease_out((t - .42) * 7))
        # ---- banner
        title = "ACERTOU!" if good else "RESPOSTA INCORRETA!"
        colour = LIME if good else RED
        slide = (1 - ease_out(t * 7)) * -50
        if good:
            ray = pygame.Surface((700, 700), pygame.SRCALPHA)
            for i in range(14):
                a0 = self.tick * .01 + i * math.tau / 14
                pygame.draw.polygon(ray, (255, 226, 130, 34), [(350, 350), (350 + math.cos(a0) * 340, 350 + math.sin(a0) * 340),
                                                              (350 + math.cos(a0 + .12) * 340, 350 + math.sin(a0 + .12) * 340)])
            SCREEN.blit(ray, (290, -160))
        title_text(SCREEN, title, TITLE if not good else HUGE, colour, (640, 190 + slide), thick=4)
        # ---- legenda
        panel(SCREEN, (170, 590, 940, 96), (12, 22, 40, 240), 20, GOLD if good else RED, 3)
        if special:
            pill(SCREEN, (200, 576, 340, 28), f"{special[1].upper()}  ·  RECOMPENSA: 1 BÔNUS", (122, 78, 160), TINY)
        for i, line in enumerate(wrap_lines(self.action_label, FONT, 880)[:2]):
            text(SCREEN, line, FONT, WHITE, (640, 614 + i * 28), True, shadow=True)
        text(SCREEN, "A perseguição continua…", SMALL, MUTED, (640, 668), True)

    # ------------------------------------------------------------ biblioteca
    def draw_lesson_view(self, rect, language, index, hint="learn"):
        """Visao de licoes compartilhada pela tela APRENDER e pela biblioteca da partida."""
        rect = pygame.Rect(rect)
        lessons = STUDY[language]
        index = max(0, min(index, len(lessons) - 1))
        topic, description, sample, note, url = lessons[index]
        accent = LANG_STYLE[language][0]
        # lista de modulos
        n = len(lessons)
        step = min(62, (rect.h - 4) // max(1, n))
        module_rects = []
        for i, lesson in enumerate(lessons):
            r = pygame.Rect(rect.x, rect.y + i * step, 250, step - 6)
            module_font = TINY if n > 8 or len(lesson[0]) > 20 else SMALL
            button(SCREEN, r, lesson[0], lighten(accent, .25), self_selected(index, i), module_font, number=i + 1)
            module_rects.append((r, i))
        # conteudo
        cx = rect.x + 270
        cw = rect.w - 270
        content = pygame.Rect(cx, rect.y, cw, rect.h)
        panel(SCREEN, content, (24, 38, 58, 238), 18, (72, 101, 132), 1)
        pygame.draw.rect(SCREEN, accent, (cx, rect.y + 16, 6, 40), border_radius=3)
        text(SCREEN, f"{language}  ›  {topic}", MID_BOLD, WHITE, (cx + 24, rect.y + 14), shadow=True)
        y = rect.y + 66
        for line in wrap_lines(description, FONT, cw - 56)[:3]:
            text(SCREEN, line, FONT, (214, 226, 240), (cx + 24, y))
            y += 30
        lines = sample.splitlines()[:8]
        lh = CODE_FONT.get_linesize() + 1
        code_h = 44 + len(lines) * lh
        code_rect = pygame.Rect(cx + 24, y + 8, cw - 48, code_h)
        draw_code_window(SCREEN, code_rect, sample, language, f"exemplo.{LANG_STYLE[language][3]}", 8)
        y = code_rect.bottom + 16
        draw_icon(SCREEN, "bulb", (cx + 38, y + 14), 26, GOLD)
        for line in wrap_lines(note, SMALL, cw - 100)[:3]:
            text(SCREEN, line, SMALL, (255, 224, 150), (cx + 62, y))
            y += 24
        # rodape
        fy = rect.bottom - 40
        text(SCREEN, f"MÓDULO {index + 1} DE {n}", TINY, MUTED, (cx + 24, fy + 4))
        for i in range(n):
            pygame.draw.circle(SCREEN, CYAN if i == index else (60, 80, 106), (cx + 24 + 150 + i * 16, fy + 12), 5)
        if hint == "study":
            keycap(SCREEN, "←", (cx + cw - 470, fy + 12), SMALL, 30)
            keycap(SCREEN, "→", (cx + cw - 434, fy + 12), SMALL, 30)
            text(SCREEN, "lição", TINY, MUTED, (cx + cw - 412, fy + 4))
        keycap(SCREEN, "W", (cx + cw - 230, fy + 12), TINY, 30)
        text(SCREEN, "abrir referência online", TINY, MUTED, (cx + cw - 208, fy + 4))
        return module_rects

    def draw_study(self):
        draw_bg(SCREEN, self.difficulty, self.runner_scroll, self.tick)
        dim(SCREEN, 150)
        self.draw_hud()
        remaining = max(0, (self.study_until - pygame.time.get_ticks()) / 1000)
        panel(SCREEN, (60, 90, 1160, 606), (12, 22, 40, 246), 24, CYAN, 3)
        draw_icon(SCREEN, "book", (104, 126), 44, CYAN)
        text(SCREEN, "BIBLIOTECA DE ESTUDOS", MID_BOLD, WHITE, (140, 106), shadow=True)
        urgent = remaining < 5
        tcol = RED if urgent and int(remaining * 4) % 2 == 0 else GOLD
        draw_icon(SCREEN, "clock", (962, 126), 26, tcol)
        text(SCREEN, f"{remaining:04.1f}s", MID_BOLD, tcol, (984, 106), shadow=True)
        pygame.draw.rect(SCREEN, (30, 44, 66), (90, 150, 1100, 8), border_radius=4)
        pygame.draw.rect(SCREEN, RED if urgent else GOLD, (90, 150, int(1100 * remaining / 20), 8), border_radius=4)
        self.study_tabs = []
        for i, lang in enumerate(LANGUAGES):
            rect = pygame.Rect(90 + i * 222, 168, 206, 46)
            button(SCREEN, rect, lang, LANG_STYLE[lang][0], self.study_language == lang, SMALL, badge=lang)
            self.study_tabs.append((rect, lang))
        self.study_index = max(0, min(self.study_index, len(STUDY[self.study_language]) - 1))
        self.study_modules = self.draw_lesson_view((90, 232, 1100, 442), self.study_language, self.study_index, "study")
        if remaining <= 0:
            self.state = self.study_return_state
            self.study_message = "Tempo encerrado! Boa sorte na pergunta."

    # ------------------------------------------------------------ resultado
    def draw_result(self):
        win = self.result_win
        st = self.state_tick
        if not self.result_sound_played:
            SFX.play("win" if win else "lose")
            self.result_sound_played = True
        draw_bg(SCREEN, self.difficulty, self.tick * 0.6, self.tick)
        dim(SCREEN, 150 if win else 185)
        ground = 505
        if win:
            if self.tick % 3 == 0 and not self.reduced_motion:
                FX.confetti(2)
            draw_glow(SCREEN, (640, 330), 330, GOLD, .8)
            slide = (1 - ease_out(st / 18)) * -60
            title_text(SCREEN, "LADRÃO CAPTURADO!", HUGE, LIME, (640, 80 + slide), thick=4)
            # Cena final: policial parado e sorrindo, religiosa jovem e ladrão na cela.
            draw_person(SCREEN, 200, ground, "police_victory", self.tick, 0, 1.45, running=False)
            draw_person(SCREEN, 480, ground, "nun", self.tick, 0, 1.45, running=False)
            cell = pygame.Rect(760, 238, 252, 298)
            panel(SCREEN, cell, (7, 13, 24, 220), 8, (118, 132, 152), 4, shadow=True, sheen=False)
            pygame.draw.rect(SCREEN, (20, 29, 42), cell.inflate(-12, -12), border_radius=3)
            draw_person(SCREEN, 810, ground, "thief", self.tick, 0, 1.3, running=False, angle=-4)
            bar_color = (172, 184, 200)
            for bx in range(cell.left + 12, cell.right - 5, 34):
                pygame.draw.line(SCREEN, (60, 70, 84), (bx + 3, cell.top + 7), (bx + 3, cell.bottom - 7), 8)
                pygame.draw.line(SCREEN, bar_color, (bx, cell.top + 7), (bx, cell.bottom - 7), 5)
            pygame.draw.line(SCREEN, bar_color, (cell.left + 7, cell.top + 75), (cell.right - 7, cell.top + 75), 7)
            pygame.draw.line(SCREEN, bar_color, (cell.left + 7, cell.bottom - 58), (cell.right - 7, cell.bottom - 58), 7)
            pygame.draw.rect(SCREEN, GOLD, (cell.centerx - 13, cell.centery - 9, 26, 24), border_radius=5)
            pygame.draw.circle(SCREEN, INK, (cell.centerx, cell.centery), 4)
            pop = ease_out((st - 20) / 14)
            speech_bubble(SCREEN, (604, 188), "Você precisa de Deus pra sair dessa vida.", (558, 292), FONT, 430, pop=pop)
            draw_name_tag(SCREEN, 200 + int(42 * 1.45), ground + 20, "POLICIAL", CYAN)
            draw_name_tag(SCREEN, 480 + int(42 * 1.45), ground + 20, "RELIGIOSA", PURPLE)
            draw_name_tag(SCREEN, cell.centerx, ground + 20, "LADRÃO PRESO", RED)
        else:
            title_text(SCREEN, "O LADRÃO ESCAPOU!", HUGE, RED, (640, 80), thick=4)
            text(SCREEN, self.result_reason, FONT, MUTED, (640, 128), True, shadow=True)
            escape_x = 700 + min(st, 200) * 0.6
            draw_person(SCREEN, escape_x, ground, "thief", self.tick, 0, 1.5)
            draw_person(SCREEN, 300, ground, "police", self.tick, 0, 1.5,
                        self.selected_player, running=False, angle=10)
            speech_bubble(SCREEN, (escape_x + 70, 250), "Até mais!", (escape_x + 70, 330),
                          FONT, 300, pop=ease_out((st - 16) / 12))
            for i in range(3):
                a = self.tick * .12 + i * math.tau / 3
                draw_star(SCREEN, 300 + 62 + math.cos(a) * 34, ground - 225 + math.sin(a) * 8, 8, MUTED, OUTLINE)
        # painel de pontuação e desempenho
        panel(SCREEN, (278, 542, 724, 88), (12, 22, 40, 232), 20, GOLD if win else MUTED, 2)
        shown = int(self.score * min(1.0, st / 40))
        text(SCREEN, "PONTUAÇÃO", TINY, MUTED, (304, 558))
        text(SCREEN, f"{shown}/{MAX_SCORE}", MID_BOLD, GOLD, (304, 576), shadow=True)
        text(SCREEN, f"ACERTOS  {self.correct_answers}/10", SMALL, WHITE, (466, 554))
        text(SCREEN, f"PRECISÃO  {self.accuracy():.0f}%", SMALL, CYAN, (466, 582))
        text(SCREEN, f"DESVIOS  {self.obstacles_avoided}", SMALL, WHITE, (650, 554))
        text(SCREEN, f"COLISÕES  {self.collisions}", SMALL, MUTED, (650, 582))
        stars = 0 if not win else (1 if self.score < 60 else 2 if self.score < MAX_SCORE else 3)
        for i in range(3):
            filled = i < stars and st > 40 + i * 12
            draw_star(SCREEN, 864 + i * 42, 584, 17, GOLD if filled else (46, 62, 86), OUTLINE if filled else (86, 104, 130))
        # botoes
        self.result_buttons = []
        specs = (("JOGAR DE NOVO", "R", "restart", LIME),
                 ("PERSONAGEM", "C", "character", PURPLE),
                 ("MENU", "ENTER", "home", CYAN))
        for i, (label, key, action, color) in enumerate(specs):
            r = pygame.Rect(164 + i * 324, 642, 304, 48)
            hov = r.collidepoint(mouse_pos())
            panel(SCREEN, r.move(0, -3 if hov else 0), (*mix((24, 40, 62), color, .35 if hov else .15), 240), 27, color, 3, shadow=True)
            label_font = SMALL if label == "JOGAR DE NOVO" else BTN_FONT
            text(SCREEN, label, label_font, WHITE, (r.centerx - 28, r.centery - 3 if hov else r.centery), True, shadow=True)
            keycap(SCREEN, key, (r.right - 48, r.centery - (3 if hov else 0)), TINY, 30 if key != "ENTER" else 54)
            self.result_buttons.append((r, action))

    # ------------------------------------------------------------ menus
    def menu_backdrop(self):
        draw_bg(SCREEN, "Dificil", self.tick * 1.6, self.tick)
        dim(SCREEN, 70)

    def draw_chasers(self):
        draw_person(SCREEN, 24, GROUND_Y + 6, "police", self.tick, 0, 1.25)
        draw_person(SCREEN, 1060, GROUND_Y + 6, "thief", self.tick + 7, 0, 1.25)

    def draw_home(self):
        self.menu_backdrop()
        self.draw_chasers()
        panel(SCREEN, (190, 34, 900, 214), (10, 20, 38, 222), 30, CYAN, 3)
        draw_glow(SCREEN, (640, 110), 200, CYAN, .5)
        title_text(SCREEN, "QUICK LEARN", GIANT, WHITE, (640, 108), thick=4)
        text(SCREEN, "Bem-vindo ao QUICK LEARN! Selecione a opção desejada.", BOLD, CYAN, (640, 190), True, shadow=True)
        text(SCREEN, "Aprenda programação e teste o que sabe em uma perseguição policial.", SMALL, MUTED, (640, 224), True)
        cards = []
        specs = [
            (pygame.Rect(250, 290, 370, 190), "TESTAR CONHECIMENTO", "Escolha linguagem e nível\ne responda no jogo", "quiz", CYAN, "test_language", "1"),
            (pygame.Rect(660, 290, 370, 190), "APRENDER", "Estude por módulos\ncom exemplos e exercícios", "book", GREEN, "learn_language", "2"),
        ]
        for rect, title, subtitle, icon, color, state, key in specs:
            hov = rect.collidepoint(mouse_pos())
            r = rect.move(0, -6 if hov else 0)
            if hov:
                draw_glow(SCREEN, r.center, 240, color, .5)
            panel(SCREEN, r, (*mix((18, 38, 58), color, .3 if hov else .12), 244), 26, color, 4 if hov else 3)
            pygame.draw.circle(SCREEN, mix((10, 20, 36), color, .35), (r.x + 76, r.y + 94), 42)
            pygame.draw.circle(SCREEN, color, (r.x + 76, r.y + 94), 42, 3)
            draw_icon(SCREEN, icon, (r.x + 76, r.y + 94), 52, color)
            text(SCREEN, title, BOLD, WHITE, (r.centerx, r.y + 30), True, shadow=True)
            for i, line in enumerate(subtitle.split("\n")):
                text(SCREEN, line, SMALL, MUTED, (r.x + 138, r.y + 72 + i * 24))
            pill(SCREEN, (r.x + 28, r.bottom - 52, r.w - 56, 34), "      JOGAR" if state == "test_language" else "      ESTUDAR", darken(color, .3) if not hov else color, SMALL,
                 WHITE if not hov else INK)
            keycap(SCREEN, key, (r.centerx - 50, r.bottom - 35), TINY, 26)
            cards.append((rect, state))
        # linguagens disponiveis
        for i, lang in enumerate(LANGUAGES):
            x = 330 + i * 124
            draw_lang_badge(SCREEN, lang, (x + 17, 522), 32)
            text(SCREEN, lang, SMALL, WHITE, (x + 40, 512), shadow=True)
        return cards

    def draw_choice_screen(self, heading, subtitle, options, back_state):
        self.menu_backdrop()
        self.draw_chasers()
        panel(SCREEN, (250, 30, 780, 150), (10, 20, 38, 225), 26, CYAN, 2)
        heading_font = fit_font(heading, 710, 52, 26, True)
        title_text(SCREEN, heading, heading_font, WHITE, (640, 84), thick=3)
        text(SCREEN, subtitle, FONT, MUTED, (640, 142), True, shadow=True)
        buttons = []
        if options and options[0] in LANG_STYLE:
            for i, option in enumerate(options):
                rect = pygame.Rect(88 + i * 225, 240, 205, 250)
                hov = rect.collidepoint(mouse_pos())
                color = LANG_STYLE[option][0]
                r = rect.move(0, -8 if hov else 0)
                if hov:
                    draw_glow(SCREEN, r.center, 190, lighten(color, .2), .55)
                panel(SCREEN, r, (*mix((18, 36, 56), color, .35 if hov else .14), 244), 22, lighten(color, .3) if hov else color, 4 if hov else 3)
                draw_lang_badge(SCREEN, option, (r.centerx, r.y + 80), 92, hov)
                text(SCREEN, option.upper(), BOLD, WHITE, (r.centerx, r.y + 158), True, shadow=True)
                text(SCREEN, LANG_STYLE[option][2], TINY, MUTED, (r.centerx, r.y + 190), True)
                keycap(SCREEN, str(i + 1), (r.centerx, r.bottom - 24), TINY, 28)
                buttons.append((rect, option))
        else:
            for i, option in enumerate(options):
                info = DIFF_INFO[option]
                rect = pygame.Rect(145 + i * 330, 215, 300, 330)
                hov = rect.collidepoint(mouse_pos())
                r = rect.move(0, -8 if hov else 0)
                if hov:
                    draw_glow(SCREEN, r.center, 230, info["color"], .5)
                panel(SCREEN, r, (*mix((18, 36, 56), info["color"], .3 if hov else .1), 244), 24, info["color"], 4 if hov else 3)
                SCREEN.blit(level_thumb(option), (r.x + 12, r.y + 12))
                text(SCREEN, MAP_LABEL[option], TINY, WHITE, (r.x + 24, r.y + 20), shadow=True)
                text(SCREEN, info["label"], MID_BOLD, WHITE, (r.centerx, r.y + 198), True, shadow=True)
                for s in range(3):
                    draw_star(SCREEN, r.centerx - 30 + s * 30, r.y + 238, 11, GOLD if s < info["stars"] else (46, 62, 86), OUTLINE if s < info["stars"] else (86, 104, 130))
                for j, line in enumerate(info["desc"].split("\n")):
                    text(SCREEN, line, SMALL, MUTED, (r.centerx, r.y + 268 + j * 22), True)
                keycap(SCREEN, str(i + 1), (r.right - 34, r.y + 28), TINY, 28)
                buttons.append((rect, option))
        back = back_button(SCREEN)
        return buttons, back

    def draw_character_select(self):
        """Tela de escolha do heroi que participa de toda a partida."""
        self.menu_backdrop()
        panel(SCREEN, (175, 24, 930, 116), (10, 20, 38, 232), 26, CYAN, 3)
        heading_font = fit_font("ESCOLHA SEU PERSONAGEM", 850, 50, 28, True)
        title_text(SCREEN, "ESCOLHA SEU PERSONAGEM", heading_font, WHITE, (640, 66), thick=3)
        text(SCREEN, f"{self.selected_language}  ·  {DIFF_INFO[self.pending_difficulty]['label']}",
             FONT, MUTED, (640, 112), True, shadow=True)

        buttons = []
        card_w, card_h = 270, 216
        gap_x = 18
        for i, (sprite_key, label, color) in enumerate(PLAYER_OPTIONS):
            row = 0 if i < 4 else 1
            col = i if row == 0 else i - 4
            row_count = 4 if row == 0 else 3
            row_width = row_count * card_w + (row_count - 1) * gap_x
            start_x = (W - row_width) // 2
            rect = pygame.Rect(start_x + col * (card_w + gap_x), 164 + row * 238, card_w, card_h)
            hov = rect.collidepoint(mouse_pos())
            r = rect.move(0, -6 if hov else 0)
            if hov:
                draw_glow(SCREEN, r.center, 180, color, .48)
            panel(SCREEN, r, (*mix((16, 31, 50), color, .30 if hov else .13), 246),
                  22, lighten(color, .25) if hov else color, 4 if hov else 3)
            pygame.draw.circle(SCREEN, mix((16, 28, 44), color, .25), (r.centerx, r.y + 85), 72)
            draw_person(SCREEN, r.centerx - int(42 * .85), r.y + 153, "police",
                        self.tick + i * 3, 0, .85, sprite_key, running=hov)
            text(SCREEN, label, BOLD, WHITE, (r.centerx, r.y + 166), True, shadow=True)
            pill(SCREEN, (r.x + 44, r.bottom - 34, r.w - 88, 25), "SELECIONAR", darken(color, .35), TINY)
            keycap(SCREEN, str(i + 1), (r.right - 26, r.y + 25), TINY, 26)
            buttons.append((rect, sprite_key))

        back = back_button(SCREEN)
        return buttons, back

    def draw_briefing(self):
        """Resumo da missão e dos controles antes de iniciar a partida."""
        self.menu_backdrop()
        dim(SCREEN, 60)
        panel(SCREEN, (150, 24, 980, 660), (8, 17, 33, 238), 30, CYAN, 3)
        title_text(SCREEN, "OPERAÇÃO CAPTURA", TITLE, WHITE, (640, 68), thick=3)
        text(SCREEN, "MISSÃO PREPARADA", SMALL, CYAN, (640, 108), True, shadow=True)

        draw_person(SCREEN, 165, 550, "police", self.tick, 0, 1.45,
                    self.selected_player, running=not self.reduced_motion)
        draw_name_tag(SCREEN, 165 + int(42 * 1.45), 566, self.player_label(), CYAN)
        draw_person(SCREEN, 1000, 550, "thief", self.tick + 8, 0, 1.35,
                    running=not self.reduced_motion)
        draw_name_tag(SCREEN, 1000 + int(42 * 1.35), 566, "ALVO", RED)

        info = pygame.Rect(360, 132, 560, 408)
        panel(SCREEN, info, (18, 34, 55, 238), 22, (74, 103, 138), 2)
        draw_lang_badge(SCREEN, self.selected_language, (404, 176), 48)
        text(SCREEN, self.selected_language.upper(), MID_BOLD, WHITE, (444, 151), shadow=True)
        pill(SCREEN, (744, 153, 142, 28), DIFF_INFO[self.difficulty]["label"],
             DIFF_INFO[self.difficulty]["color"], SMALL, INK)

        text(SCREEN, "OBJETIVO", SMALL, GOLD, (392, 216), shadow=True)
        text(SCREEN, "Responda 10 perguntas e alcance 50 de 70 pontos.", SMALL, WHITE, (392, 244))
        text(SCREEN, "Perguntas 3, 6 e 9 concedem bônus de consulta.", SMALL, MUTED, (392, 270))

        text(SCREEN, "CONTROLES", SMALL, GOLD, (392, 310), shadow=True)
        controls = [
            ("ESPAÇO / ↑", "pular obstáculos"),
            ("1 / 2 / 3", "responder às alternativas"),
            ("L", "abrir biblioteca com 1 bônus"),
            ("P", "pausar ou continuar"),
            ("M", "ligar ou desligar o som"),
            ("F2", "reduzir animações"),
            ("F11", "alternar tela cheia"),
        ]
        for i, (key, label) in enumerate(controls):
            y = 342 + i * 26
            keycap(SCREEN, key, (448, y + 10), TINY, 104)
            text(SCREEN, label, TINY, WHITE, (514, y + 2))

        self.briefing_button = pygame.Rect(430, 592, 420, 58)
        hov = self.briefing_button.collidepoint(mouse_pos())
        panel(SCREEN, self.briefing_button.move(0, -3 if hov else 0),
              (25, 92, 116, 245), 29, CYAN, 3)
        text(SCREEN, "INICIAR MISSÃO", BTN_FONT, WHITE,
             (self.briefing_button.centerx - 24, self.briefing_button.centery - (3 if hov else 0)),
             True, shadow=True)
        keycap(SCREEN, "ENTER", (self.briefing_button.right - 62,
                                  self.briefing_button.centery - (3 if hov else 0)), TINY, 54)

    def draw_pause(self):
        if self.pause_snapshot is not None:
            SCREEN.blit(self.pause_snapshot, (0, 0))
        else:
            self.draw_runner()
        dim(SCREEN, 185)
        panel(SCREEN, (360, 180, 560, 360), (9, 18, 34, 246), 28, CYAN, 3)
        title_text(SCREEN, "JOGO PAUSADO", TITLE, WHITE, (640, 236), thick=3)
        text(SCREEN, "Seu progresso está preservado.", FONT, MUTED, (640, 288), True)
        text(SCREEN, f"Som: {'LIGADO' if SFX.enabled else 'DESLIGADO'}", SMALL,
             GREEN if SFX.enabled else RED, (640, 330), True)
        text(SCREEN, f"Movimento reduzido: {'SIM' if self.reduced_motion else 'NÃO'}", SMALL,
             CYAN, (640, 360), True)
        text(SCREEN, "P / ENTER / ESC para continuar", SMALL, WHITE, (640, 408), True)
        text(SCREEN, "M alterna o som  ·  F2 reduz efeitos  ·  F11 tela cheia",
             TINY, MUTED, (640, 438), True)
        self.pause_button = pygame.Rect(470, 468, 340, 52)
        panel(SCREEN, self.pause_button, (24, 88, 111, 245), 26, CYAN, 3)
        text(SCREEN, "CONTINUAR", BTN_FONT, WHITE, self.pause_button.center, True, shadow=True)

    def draw_learning(self):
        self.menu_backdrop()
        back = back_button(SCREEN)
        self.back_rect = back
        draw_lang_badge(SCREEN, self.study_language, (258, 45), 46)
        head = title_text(SCREEN, "APRENDER", MID_BOLD, WHITE, (390, 44), thick=2)
        text(SCREEN, f"›  {self.study_language}", MID_BOLD, CYAN, (head.right + 14, 26), shadow=True)
        panel(SCREEN, (28, 92, 1224, 610), (12, 22, 40, 240), 24, CYAN, 3)
        self.study_index = max(0, min(self.study_index, len(STUDY[self.study_language]) - 1))
        return self.draw_lesson_view((54, 112, 1172, 570), self.study_language, self.study_index, "learn")

    def draw_menu(self):
        buttons, _ = self.draw_choice_screen("OPERAÇÃO CAPTURA", "Escolha o mapa", ["Facil", "Medio", "Dificil"], "home")
        return buttons

    # ------------------------------------------------------------ navegacao
    def go_back(self):
        """Mesmo comportamento da tecla ESC. Retorna False quando deve sair do programa."""
        if self.state == "paused":
            self.toggle_pause()
        elif self.state == "briefing":
            self.state = "player_select"
        elif self.state == "study":
            self.state = self.study_return_state
        elif self.state == "learn_modules":
            self.state = "learn_language"
        elif self.state == "test_level":
            self.state = "test_language"
        elif self.state == "player_select":
            self.state = "test_level"
        elif self.state in ("test_language", "learn_language"):
            self.state = "home"
        elif self.state in ("question", "runner", "action", "result", "menu"):
            self.state = "home"
        else:
            return False
        return True

    def run(self):
        running = True
        buttons = []
        back = pygame.Rect(0, 0, 0, 0)
        module_buttons = []
        fx_states = ("runner", "question", "action", "result")
        while running:
            dt = CLOCK.tick(FPS) / 1000
            buttons = []
            try:
                if self.state == "home":
                    buttons = self.draw_home()
                elif self.state == "test_language":
                    buttons, back = self.draw_choice_screen("TESTAR CONHECIMENTO", "Primeiro, escolha a linguagem", LANGUAGES, "home")
                elif self.state == "test_level":
                    buttons, back = self.draw_choice_screen("ESCOLHA O NÍVEL", f"Linguagem selecionada: {self.selected_language}", ["Facil", "Medio", "Dificil"], "test_language")
                elif self.state == "player_select":
                    buttons, back = self.draw_character_select()
                elif self.state == "briefing":
                    self.draw_briefing()
                elif self.state == "learn_language":
                    buttons, back = self.draw_choice_screen("QUAL LINGUAGEM VOCÊ DESEJA APRENDER?", "Escolha uma linguagem para estudar", LANGUAGES, "home")
                elif self.state == "learn_modules":
                    module_buttons = self.draw_learning()
                elif self.state == "menu":
                    buttons = self.draw_menu()
                elif self.state == "runner":
                    self.draw_runner()
                elif self.state == "question":
                    self.draw_question()
                elif self.state == "action":
                    self.draw_action()
                elif self.state == "study":
                    self.draw_study()
                elif self.state == "result":
                    self.draw_result()
                elif self.state == "paused":
                    self.draw_pause()
                if self.state in fx_states and not self.reduced_motion:
                    FX.draw(SCREEN)
            except pygame.error as exc:  # nao derruba o jogo por falha de desenho isolada
                print("Aviso visual:", exc)

            self.update(dt)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if not self.go_back():
                            running = False
                    elif event.key == pygame.K_F11:
                        self.toggle_fullscreen()
                    elif event.key == pygame.K_m:
                        SFX.toggle()
                    elif event.key == pygame.K_F2:
                        self.reduced_motion = not self.reduced_motion
                        if self.reduced_motion:
                            FX.particles.clear()
                            FX.floaters.clear()
                            FX.rings.clear()
                            FX.flash = 0
                    elif event.key == pygame.K_p:
                        self.toggle_pause()
                    elif self.state == "paused" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.toggle_pause()
                    elif self.state == "briefing" and event.key == pygame.K_RETURN:
                        self.state = "question"
                        SFX.play("start")
                    elif event.key in (pygame.K_SPACE, pygame.K_UP):
                        self.jump()
                    elif event.key == pygame.K_l:
                        self.open_study()
                    elif self.state == "home" and event.key in (pygame.K_1, pygame.K_2):
                        self.state = "test_language" if event.key == pygame.K_1 else "learn_language"
                    elif self.state in ("test_language", "learn_language") and pygame.K_1 <= event.key <= pygame.K_5:
                        value = LANGUAGES[event.key - pygame.K_1]
                        if self.state == "test_language":
                            self.selected_language = value
                            self.state = "test_level"
                        else:
                            self.study_language = value
                            self.study_index = 0
                            self.state = "learn_modules"
                    elif self.state == "test_level" and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        self.pending_difficulty = ["Facil", "Medio", "Dificil"][event.key - pygame.K_1]
                        self.state = "player_select"
                    elif self.state == "player_select" and pygame.K_1 <= event.key <= pygame.K_7:
                        self.selected_player = PLAYER_OPTIONS[event.key - pygame.K_1][0]
                        self.start(self.pending_difficulty, self.selected_language)
                    elif self.state == "question" and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        self.answer(event.key - pygame.K_1)
                    elif self.state == "learn_modules" and event.key == pygame.K_w:
                        webbrowser.open(STUDY[self.study_language][self.study_index][4])
                    elif self.state == "learn_modules" and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                        self.study_index = max(0, min(len(STUDY[self.study_language]) - 1, self.study_index + (1 if event.key == pygame.K_RIGHT else -1)))
                    elif self.state == "study":
                        if event.key == pygame.K_RIGHT:
                            self.study_index += 1
                        elif event.key == pygame.K_LEFT:
                            self.study_index -= 1
                        elif event.key == pygame.K_w:
                            lesson = STUDY[self.study_language][self.study_index]
                            webbrowser.open(lesson[4])
                        elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                            self.study_language = LANGUAGES[event.key - pygame.K_1]
                            self.study_index = 0
                    elif self.state == "result" and event.key == pygame.K_RETURN:
                        self.state = "home"
                    elif self.state == "result" and event.key == pygame.K_r:
                        self.start(self.difficulty, self.selected_language)
                    elif self.state == "result" and event.key == pygame.K_c:
                        self.pending_difficulty = self.difficulty
                        self.state = "player_select"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state == "home":
                        for rect, target in buttons:
                            if rect.collidepoint(event.pos):
                                self.state = target
                    elif self.state in ("test_language", "test_level", "learn_language"):
                        if back.collidepoint(event.pos):
                            self.go_back()
                        else:
                            for rect, value in buttons:
                                if rect.collidepoint(event.pos):
                                    if self.state == "test_language":
                                        self.selected_language = value
                                        self.state = "test_level"
                                    elif self.state == "test_level":
                                        self.pending_difficulty = value
                                        self.state = "player_select"
                                    elif self.state == "learn_language":
                                        self.study_language = value
                                        self.study_index = 0
                                        self.state = "learn_modules"
                                    break
                    elif self.state == "player_select":
                        if back.collidepoint(event.pos):
                            self.go_back()
                        else:
                            for rect, sprite_key in buttons:
                                if rect.collidepoint(event.pos):
                                    self.selected_player = sprite_key
                                    self.start(self.pending_difficulty, self.selected_language)
                                    break
                    elif self.state == "briefing" and self.briefing_button.collidepoint(event.pos):
                        self.state = "question"
                        SFX.play("start")
                    elif self.state == "paused" and self.pause_button.collidepoint(event.pos):
                        self.toggle_pause()
                    elif self.state == "learn_modules":
                        if self.back_rect.collidepoint(event.pos):
                            self.go_back()
                        for rect, index in module_buttons:
                            if rect.collidepoint(event.pos):
                                self.study_index = index
                    elif self.state == "menu":
                        for rect, name in buttons:
                            if rect.collidepoint(event.pos):
                                self.start(name, self.selected_language)
                    elif self.state == "question":
                        for i in range(3):
                            if self.option_rect(i).collidepoint(event.pos):
                                self.answer(i)
                    elif self.state == "study":
                        for rect, lang in self.study_tabs:
                            if rect.collidepoint(event.pos):
                                self.study_language = lang
                                self.study_index = 0
                        for rect, index in self.study_modules:
                            if rect.collidepoint(event.pos):
                                self.study_index = index
                    elif self.state == "result":
                        for rect, action in self.result_buttons:
                            if rect.collidepoint(event.pos):
                                if action == "restart":
                                    self.start(self.difficulty, self.selected_language)
                                elif action == "character":
                                    self.pending_difficulty = self.difficulty
                                    self.state = "player_select"
                                else:
                                    self.state = "home"

            # transicao suave entre telas
            if self.state != self.last_state:
                self.last_state = self.state
                self.state_tick = 0
                self.fade = 1.0
            self.present()

        pygame.quit()
        sys.exit()

    def present(self):
        ox, oy = FX.offset() if self.state in ("runner", "question", "action", "result") and not self.reduced_motion else (0, 0)
        if ox or oy:
            DISPLAY.fill((8, 12, 22))
        DISPLAY.blit(SCREEN, (ox, oy))
        if FX.flash > 0 and not self.reduced_motion:
            overlay = pygame.Surface((W, H))
            overlay.fill(FX.flash_color)
            overlay.set_alpha(int(255 * FX.flash * 0.55))
            DISPLAY.blit(overlay, (0, 0))
        if self.fade > 0:
            overlay = pygame.Surface((W, H))
            overlay.set_alpha(int(255 * self.fade))
            DISPLAY.blit(overlay, (0, 0))
            self.fade = max(0.0, self.fade - 0.09)
        pygame.display.flip()


def self_selected(index, i):
    return index == i


if __name__ == "__main__":
    OperationCapture().run()
