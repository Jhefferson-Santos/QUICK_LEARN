# QUICK LEARN - OPERACAO CAPTURA - EDICAO DE APRESENTACAO

## Como iniciar

Clone o repositório ou rode `git pull` se já tiver uma cópia. Depois, use o lançador do seu sistema.

- **Windows**. Dê um duplo clique em `INICIAR_JOGO.bat`.
- **Linux ou macOS**. Rode `./INICIAR_JOGO.sh` na pasta do repositório.

Na primeira execução, tenha acesso à internet para os downloads. O lançador reutiliza o uv se ele já estiver instalado. Caso contrário, baixa o instalador oficial e instala o uv na pasta do usuário. O uv obtém o Python 3.13 se necessário, prepara `.venv` com as versões do `uv.lock` e abre o jogo. As próximas execuções reaproveitam esse ambiente.

Se já usa o uv, você também pode abrir o jogo com `uv run --locked quick-learn`.

CONTROLES
ESPACO ou SETA PARA CIMA: pular
1, 2 ou 3: responder
1 a 7 na tela de personagens: escolher o personagem jogavel
L: biblioteca de estudos (custa 1 bonus, dura 20 segundos)
P: pausar ou continuar a partida
M: ligar ou desligar os efeitos sonoros
F2: ativar ou desativar movimento reduzido
F11: alternar entre janela e tela cheia
SETAS ESQUERDA/DIREITA: navegar pelas licoes
1 a 5 na biblioteca: trocar trilha
W: abrir a referencia online do modulo
ESC: voltar
R: jogar novamente na tela de resultado
C: trocar personagem na tela de resultado
ENTER: confirmar ou voltar ao menu na tela de resultado

O PACOTE CONTEM

- Jogo em Python/Pygame
- Sprites ilustrados: policial, ladrao, lutador e lutadora de Jiu-Jitsu,
  marombeiro, marombeira, analista de TI e religiosa
- Selecao de personagem antes de cada partida
- Golpes exclusivos: apenas o policial mistura faixa, halter e notebook;
  os demais personagens usam somente o proprio estilo
- Cinco trilhas de estudo com 12 modulos cada: Python, Java, C#, API e SQL
- Conteudo autoral com exemplos, notas didaticas e referencias online
- Tres dificuldades, obstaculos, perguntas especiais e pontuacao
- Tela de briefing, pausa real, efeitos sonoros e movimento reduzido
- Relatorio final com acertos, precisao, desvios e colisoes

REGRAS DE PONTUACAO

- 7 perguntas normais: 10 pontos por acerto (maximo 70).
- Perguntas especiais 3, 6 e 9: 1 bonus por acerto, sem pontos.
- Meta de captura: 50 pontos.
- Uma consulta consome 1 bonus e nunca desconta pontos.

IMPORTANTE
Os sprites ficam em `src/quick_learn/assets`.
O jogo usa sprites ilustrados com animacao procedural de corrida, salto,
impacto, celebracao e golpes exclusivos por personagem.

APRESENTACAO
Leia ROTEIRO_APRESENTACAO.md para uma demonstracao sugerida de 5 minutos.
As fontes de pesquisa estao em FONTES_E_REFERENCIAS.md.

## Equipe e contribuições

| Integrante | RA | Contribuição |
| --- | --- | --- |
| Kessia de Fatima Araujo Brito | 823119109 | Definição de fluxo do usuário |
| Gustavo Moreira Amadeu | 824142285 | Definição de fluxo do usuário |
| Jhefferson Vergara Santos | 823148248 | Desenvolvimento |
| Marcelo Amaral de Souza | 824144947 | Idealização inicial e Desenvolvimento |
| Julia Noveline Britto | 82415295 | Identidade visual e Desenvolvimento |
| Samara Kevia Batista Gomes | 824154681 | Identidade visual |
