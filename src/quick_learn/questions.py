import random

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
    stack, prompt, options, correct = question

    list_amount_of_questions = list(range(len(options)))

    order = list_amount_of_questions.copy()
    random.shuffle(order)

    if order == list_amount_of_questions:
        order = order[1:] + order[:1]

    shuffled_options = [options[index] for index in order]

    # Correct answer inside shuffled list
    shuffled_correct = order.index(correct)

    return stack, prompt, shuffled_options, shuffled_correct


def build_match_questions(language, previous_order):
    pool = [question for question in QUESTIONS if question[0] == language]
    selected = random.sample(pool, 10) if len(pool) >= 10 else list(pool)
    order = [question[1] for question in selected]

    if order == previous_order and len(selected) > 1:
        selected = selected[1:] + selected[:1]
        order = [question[1] for question in selected]

    questions = [randomized_question(question) for question in selected]
    return questions, order
