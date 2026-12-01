# Quick Learn — Operação Captura

- **Grupo** Quick Learn
- **Disciplina** Usabilidade, desenvolvimento web, mobile e jogos
- **Professor** Elzo Brito dos Santos Filho
- **Trabalho** A3 — Desenvolvimento de um Jogo

Quick Learn é um jogo educativo para quem está começando em TI, especialmente em transição de carreira.
Na Operação Captura, o personagem escolhido persegue um ladrão pela cidade e precisa desviar de obstáculos e responder a perguntas para capturá-lo.
O modo **Aprender** oferece lições curtas com explicações, exemplos e referências. O modo **Testar conhecimento** alterna perguntas e corrida.
O jogo tem cinco trilhas (Python, Java, C#, API e SQL), 12 lições por trilha, três dificuldades e sete personagens jogáveis.

## Para o professor

O jogo está nos 2 executáveis (Win e Linux + Mac) na pasta `dist`. Na apresentação o pessoal comentou comigo que tivemos alguns problemas com a minha voz e com o jogo travando também. Rodando na máquina da para validar que o jogo roda normalmente, os sons e música estão incluídos e as questões separadas por nível de dificuldade.

Bom ficamos a disposição no caso de dúvidas.

## Como instalar e rodar

1. Clone o repositório com Git ou baixe e extraia o código-fonte. Se já tiver uma cópia, use `git pull` na pasta do projeto.
2. Abra o lançador do seu sistema.
   - **Windows** · Dê um duplo clique em [INICIAR_JOGO.bat](INICIAR_JOGO.bat) ou execute `.\INICIAR_JOGO.bat` no terminal. A instalação automática do uv usa o PowerShell.
   - **Linux ou macOS** · Execute `./INICIAR_JOGO.sh` na pasta do projeto. Para baixar o uv quando necessário, o script usa `curl` ou `wget`.

Na primeira execução, tenha acesso à internet para baixar as dependências. O lançador reaproveita o uv quando já está instalado. Caso contrário, instala o uv para o usuário atual. Em seguida, o uv obtém o Python 3.13 se necessário, cria o ambiente `.venv`, instala as versões registradas no `uv.lock` e abre o jogo. O ambiente é reaproveitado nas próximas execuções.

Se você já usa o uv, pode rodar diretamente a partir da pasta do repositório.

```sh
uv run --locked quick-learn
```

### Executáveis

Abra `QuickLearn.exe` no Windows ou execute `./QuickLearn` no Linux. Se necessário, dê permissão de execução com `chmod +x QuickLearn`. Cada arquivo inclui o jogo, o Python, o Pygame, os sprites e a trilha sonora.

Os executáveis gerados para esta entrega são x86-64. O binário Linux requer glibc 2.38 ou posterior.

Para gerar os executáveis a partir do código, use o comando abaixo em cada sistema de destino. O PyInstaller grava o arquivo em `dist/`.

```sh
uv run --locked --with pyinstaller==6.22.3 python -m PyInstaller quick-learn.spec
```

## Controles

| Tecla ou entrada                          | Ação                                                                          |
| ----------------------------------------- | ----------------------------------------------------------------------------- |
| `1` ou `2` no menu inicial                | Abrir **Testar conhecimento** ou **Aprender**, respectivamente                |
| `1` a `5` na seleção de trilha            | Escolher Python, Java, C#, API ou SQL                                         |
| `1` a `3` na seleção de dificuldade       | Escolher Fácil, Médio ou Difícil                                              |
| `1` a `7` na seleção de personagem        | Escolher o personagem e abrir o briefing                                      |
| `Enter` no briefing                       | Iniciar a missão                                                              |
| `1`, `2`, `3` ou clique na alternativa    | Responder à pergunta                                                          |
| `Espaço` ou `↑` na corrida                | Pular obstáculos                                                              |
| `L` durante a corrida ou pergunta         | Abrir a biblioteca por 20 segundos, ao custo de um bônus                      |
| `←` e `→` nas lições                      | Navegar entre as lições                                                       |
| `1` a `5` na biblioteca durante a partida | Trocar a trilha de consulta                                                   |
| `W` em uma lição                          | Abrir a referência da lição no navegador                                      |
| `P` durante a partida                     | Pausar ou retomar                                                             |
| `Enter`, `Espaço` ou `Esc` na pausa       | Retomar a partida                                                             |
| `M`                                       | Ligar ou desligar a música e os efeitos sonoros                               |
| `F2`                                      | Alternar o modo de movimento reduzido                                         |
| `F11`                                     | Alternar entre janela e tela cheia                                            |
| `Esc`                                     | Voltar uma tela, fechar a biblioteca ou sair do jogo a partir da tela inicial |
| `R` na tela de resultado                  | Jogar novamente                                                               |
| `C` na tela de resultado                  | Trocar de personagem                                                          |
| `Enter` na tela de resultado              | Voltar ao menu                                                                |
| Clique nos botões e itens das telas       | Selecionar opções, abrir lições e confirmar ações                             |

## Regras da partida

- A partida tem **10 checkpoints** e começa com **3 vidas**. Errar uma resposta ou tocar um obstáculo custa uma vida. O desvio conta quando o obstáculo passa inteiro sem contato, inclusive durante a descida do salto.
- Cada acerto nas **sete perguntas normais** vale **10 pontos**. A pontuação máxima é **70**.
- As perguntas especiais dos checkpoints **3, 6 e 9** dão **1 bônus** por acerto e **0 pontos**. Cada consulta à biblioteca consome um bônus e mantém a pontuação.
- Para **capturar o ladrão**, conclua a partida com **50 pontos ou mais** e pelo menos **1 vida**. Se as vidas acabarem ou se a pontuação final ficar abaixo de 50, o ladrão escapa.
- A dificuldade define o banco de perguntas, a velocidade inicial, o intervalo e os tipos de obstáculos. Cada trilha tem 12 perguntas por nível e cada partida sorteia 10 do nível escolhido.
- O nível **Fácil** revisa fundamentos. O **Médio** traz interpretação de trechos curtos e situações práticas. O **Difícil** combina conceitos e pede análise de código ou diagnóstico de cenários.
- O resultado mostra a pontuação, os acertos, a precisão, os desvios e as colisões.

## Equipe e contribuições

| Integrante                    | RA        | Contribuição                          |
| ----------------------------- | --------- | ------------------------------------- |
| Kessia de Fatima Araujo Brito | 823119109 | Definição de fluxo do usuário         |
| Gustavo Moreira Amadeu        | 824142285 | Definição de fluxo do usuário         |
| Jhefferson Vergara Santos     | 823148248 | Desenvolvimento                       |
| Marcelo Amaral de Souza       | 824144947 | Idealização inicial e Desenvolvimento |
| Julia Noveline Britto         | 82415295  | Identidade visual e Desenvolvimento   |
| Samara Kevia Batista Gomes    | 824154681 | Identidade visual                     |

## Tecnologia e estrutura

O jogo usa **Python 3.13** e **Pygame 2.6.1** para janela, eventos, desenho e áudio. O pacote fica em [src/quick_learn](src/quick_learn). As dependências são declaradas no [pyproject.toml](pyproject.toml) e fixadas no [uv.lock](uv.lock).

| Arquivos                                                               | Responsabilidade                                                  |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------- |
| `operacao_captura.py`, `controls.py`, `display.py`                     | Laço principal, estados, teclado, mouse e janela                  |
| `match_stats.py`, `runner_collision.py`, `challenges.py`               | Pontuação, vidas, colisões e desafios especiais                   |
| `menu_view.py`, `match_view.py`, `lesson_view.py`                      | Telas do menu, partida, resultado e lições                        |
| `questions.py`, `question_bank/`, `study_content.py`, `game_config.py` | Sorteio, bancos por dificuldade, material didático e configuração |
| `scene.py`, `characters.py`, `effects.py`, `audio.py`                  | Cenários, animações e efeitos visuais e sonoros                   |

## Créditos

- **Conteúdo didático, identidade visual e elementos do jogo** · Equipe Quick Learn, com o apoio de IA descrito abaixo. As referências usadas nas lições e no projeto estão em [Fontes e referências](FONTES_E_REFERENCIAS.md).
- **Cenários, obstáculos e efeitos visuais** · Desenhados pelo código do jogo. [scene.py](src/quick_learn/scene.py), [effects.py](src/quick_learn/effects.py)
- **Música e efeitos sonoros** · A trilha de perseguição foi sintetizada com o Codex para o Quick Learn. Ela toca em volume baixo e em loop, com um baixo pulsante e percussão leve. O jogo sintetiza os efeitos sonoros para as ações e os desfechos. [trilha_ambiente.ogg](src/quick_learn/assets/trilha_ambiente.ogg), [audio.py](src/quick_learn/audio.py)
- **Tipografia** · A interface e os exemplos usam fontes do sistema selecionadas pelo Pygame em [widgets.py](src/quick_learn/widgets.py). O Pygame fornece a fonte padrão quando as opções do sistema estão indisponíveis.
- **Ilustrações** · A equipe definiu a direção visual e criou os sprites para o jogo usando o ChatGPT. As seis primeiras ilustrações da tabela foram inspiradas nos integrantes. O policial e o ladrão são personagens fictícios criados com a mesma ferramenta.

| Ilustração            | Arquivo                                                                                                                                                                                       |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Analista de TI        | [analista_ti_final_alianca.png](src/quick_learn/assets/analista_ti_final_alianca.png)                                                                                                         |
| Lutadora de Jiu-Jitsu | [jiu_jitsu_feminina.png](src/quick_learn/assets/jiu_jitsu_feminina.png)                                                                                                                       |
| Lutador de Jiu-Jitsu  | [jiu_jitsu_masculino_final.png](src/quick_learn/assets/jiu_jitsu_masculino_final.png)                                                                                                         |
| Marombeira            | [marombeira.png](src/quick_learn/assets/marombeira.png)                                                                                                                                       |
| Marombeiro            | [marombeiro_novo.png](src/quick_learn/assets/marombeiro_novo.png)                                                                                                                             |
| Religiosa             | [religiosa_jovem.png](src/quick_learn/assets/religiosa_jovem.png)                                                                                                                             |
| Policial              | [policial.png](src/quick_learn/assets/policial.png), [policial_corrida.png](src/quick_learn/assets/policial_corrida.png), [policial_vitoria.png](src/quick_learn/assets/policial_vitoria.png) |
| Ladrão                | [ladrao.png](src/quick_learn/assets/ladrao.png)                                                                                                                                               |

## Declaração de uso de IA

| Ferramenta                   | Uso                                                                                                                               | Arquivos                                                                                                                                                                                   |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| ChatGPT (geração de imagens) | Criar as ilustrações dos personagens a partir da direção visual do grupo                                                          | Os PNGs listados em **Créditos**, na pasta `src/quick_learn/assets`                                                                                                                        |
| ImageGen                     | Revisar a arte do policial e recuperar o contorno dos pés na pose de corrida                                                      | `src/quick_learn/assets/policial_corrida.png`                                                                                                                                              |
| Codex                        | Orientar e apoiar a modularização do jogo, separando o laço principal, as regras, a entrada, a interface e o conteúdo             | Módulos Python de `src/quick_learn`, incluindo `operacao_captura.py`, `controls.py`, `display.py`, `match_stats.py`, `menu_view.py`, `match_view.py` e `lesson_view.py`                    |
| Codex                        | Automatizar a preparação do ambiente e a execução do jogo                                                                         | `INICIAR_JOGO.bat` e `INICIAR_JOGO.sh`                                                                                                                                                     |
| Codex                        | Ampliar as perguntas das cinco trilhas e integrar o sorteio por dificuldade                                                       | `src/quick_learn/question_bank/`, `src/quick_learn/questions.py` e `src/quick_learn/operacao_captura.py`                                                                                   |
| Codex                        | Compor e sintetizar a trilha instrumental e integrar sua reprodução ao controle de som                                            | `src/quick_learn/assets/trilha_ambiente.ogg` e `src/quick_learn/audio.py`                                                                                                                  |
| Codex                        | Ajudar a corrigir a transparência dos personagens, ajustar a posição do policial no menu e detectar colisões durante todo o salto | `src/quick_learn/assets/policial.png`, `src/quick_learn/assets/ladrao.png`, `menu_view.py`, `sprites.py`, `runner_collision.py`, `operacao_captura.py`, `game_config.py` e `match_view.py` |
| Codex                        | Apoiar a organização da documentação e a elaboração dos slides                                                                    | `README.md` e `apresentação/quick-learn.html`                                                                                                                                              |

## Capturas de tela

### Menu inicial

![Menu inicial com as opções Testar conhecimento e Aprender e as cinco trilhas disponíveis.](docs/capturas/menu.png)

### Corrida

![Policial pulando durante a perseguição, com pontuação, vidas e fase exibidas no HUD.](docs/capturas/corrida.png)

### Vitória

![Tela de vitória com 60 de 70 pontos, métricas da partida e botões para jogar novamente, trocar o personagem e voltar ao menu.](docs/capturas/vitoria.png)
