# Histórico de alterações

## 2026-11-26 — versão final para apresentação acadêmica

- Biblioteca ampliada para 60 módulos autorais: 12 em cada uma das cinco trilhas.
- Nova tela de briefing resume objetivo, dificuldade, personagem e controles antes da partida.
- Pausa real preserva todos os temporizadores da pergunta, corrida, ação e biblioteca.
- Efeitos sonoros procedurais adicionados sem dependência de arquivos externos; tecla M alterna o áudio.
- Opção de movimento reduzido (F2) e modo de tela cheia (F11).
- Respostas corrigidas ficam verdes; erro escolhido fica vermelho e a alternativa correta é informada por texto.
- Tela final apresenta pontuação, acertos, precisão, obstáculos desviados e colisões.
- Resultado permite jogar novamente, trocar o personagem ou retornar ao menu.
- Inicializador revisado para localizar Python 3.12, 3.13 ou versão padrão compatível.
- Criados roteiro de demonstração e documento de fontes para apoiar a apresentação na faculdade.
- Validação automatizada executada com 50 perguntas, 60 módulos, nove sprites e fluxo de pontuação 70/70.

## 2026-11-25 — golpes exclusivos por personagem

- Apenas o Policial alterna entre faixa, halter e notebook nos desafios especiais.
- Lutador e Lutadora de Jiu-Jitsu usam somente a faixa.
- Marombeiro e Marombeira usam somente o halter.
- Analista de TI usa somente o notebook.
- Religiosa usa uma animação própria de luz e consciência.
- Cada personagem recebeu falas engraçadas diferentes para golpes acertados e contra-ataques recebidos.

## 2026-11-25 — personagens personalizados e jogabilidade

- Nova tela de seleção permite jogar com Analista de TI, lutador ou lutadora de Jiu-Jitsu, Religiosa, Marombeiro, Marombeira ou Policial.
- O personagem escolhido aparece na corrida, nos saltos, nas perguntas, na barra de perseguição e nas animações de acerto e erro.
- Lutador: cabelo curto, barba bem feita, sem aparelho e tatuagem no braço esquerdo.
- Lutadora: morena-clara, cabelo liso e aparelho.
- Marombeiro atualizado com pele morena-escura, rosto quadrado e cabelo cacheado médio.
- Marombeira adicionada com pele morena-escura, cabelo cacheado, roupa esportiva e halter.
- Analista de TI atualizado com corte máquina 3, laterais raspadas em degradê/disfarce, óculos retangulares sem armação, polo preta, bigode fino, barba separada no queixo e aliança.
- Religiosa jovem atualizada com cabelo longo, claro e ondulado, aparelho, roupas comportadas, Bíblia, crucifixo e aliança.
- Cena final agora mostra policial parado e sorrindo e ladrão atrás das grades.
- Falas especiais alteradas para “OSSSSSSS!”, “Seu frango!” e “Abre o chamado!”.
- Falas e feedback permanecem mais tempo na tela.
- Trechos de corrida ampliados por dificuldade, com obstáculos alcançando o jogador e salto por Espaço/Seta para cima.
- Animação procedural de corrida ganhou maior passada, oscilação, inclinação e impacto.

## 2026-11-25 — personagens, perguntas e animações especiais

- Restauradas as imagens ilustradas originais do policial e do ladrão.
- Criadas 10 perguntas exclusivas para cada linguagem, sem repetição na partida.
- Sequência das perguntas e posição das alternativas embaralhadas a cada nova partida, com correção automática do gabarito.
- Reativadas as cenas especiais dos checkpoints 3, 6 e 9.
- Acerto do Jiu-Jitsu executa o ataque com a faixa; erro executa o contra-ataque do ladrão.
- Acerto do Marombeiro arremessa o halter; erro devolve o halter com a provocação.
- Acerto do Analista usa o notebook; erro executa a reação e a fala previstas.
- Mantidos o painel translúcido, o feedback integrado e o avanço automático das perguntas.

## 2026-11-25

- Corrigida a pontuação máxima para 70 e a meta de captura para 50.
- Perguntas especiais nos checkpoints 3, 6 e 9 agora concedem um bônus e nenhum ponto.
- A biblioteca durante a partida agora consome exatamente um bônus por 20 segundos.
- Removido o desconto de pontos para consultas.
- HUD, tela de pergunta, animação de recompensa e resultado final atualizados para mostrar bônus.
- Mantida uma única função (`option_rect`) como fonte das áreas desenhadas e clicáveis das três respostas.
- Sintaxe validada com `py_compile`; teste visual não executado neste ambiente.
