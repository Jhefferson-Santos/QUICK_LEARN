"""Define os checkpoints especiais, os golpes e as falas dos personagens."""

SPECIALS = {
    3: ("JIU-JITSU", "Lutador de Jiu-Jitsu", "faixa",
        "O policial improvisou um golpe de faixa!"),
    6: ("MAROMBEIRO", "Marombeiro", "halter",
        "O policial transformou o halter em prova do crime!"),
    9: ("ANALISTA", "Analista de TI", "notebook",
        "O policial fechou o chamado usando o notebook!"),
}

PLAYER_SPECIALS = {
    "JIU-JITSU-M": ("JIU-JITSU", "Lutador de Jiu-Jitsu", "faixa", "O lutador encaixou a faixa com técnica!"),
    "JIU-JITSU-F": ("JIU-JITSU", "Lutadora de Jiu-Jitsu", "faixa", "A lutadora aplicou pressão com a faixa!"),
    "MAROMBEIRO": ("MAROMBEIRO", "Marombeiro", "halter", "O marombeiro lançou o halter com força total!"),
    "MAROMBEIRA": ("MAROMBEIRA", "Marombeira", "halter", "A marombeira mostrou que o treino estava pago!"),
    "ANALISTA": ("ANALISTA", "Analista de TI", "notebook", "O analista ativou o firewall físico!"),
    "nun": ("RELIGIOSA", "Religiosa", "luz", "A religiosa lançou um choque de consciência!"),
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


def special_for_checkpoint(checkpoint_number, player):
    """Retorna o golpe especial correto para o personagem selecionado."""
    checkpoint = SPECIALS.get(checkpoint_number)
    if checkpoint is None:
        return None
    if player == "police":
        return checkpoint
    return PLAYER_SPECIALS.get(player, checkpoint)


def special_dialogue(player, special):
    if player == "police":
        return SPECIAL_SHOUT[special[0]]
    return PLAYER_SHOUTS.get(player, ("Toma essa!", "Essa doeu!"))


def special_action_text(player, correct, special):
    if player == "police":
        return special[3] if correct else POLICE_HURT_TEXT[special[0]]
    messages = PLAYER_ACTION_TEXT.get(player, (special[3], "O contra-ataque acertou!"))
    return messages[0 if correct else 1]
