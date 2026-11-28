import random


def preparar_perguntas(lista_perguntas):
    """Embaralha as perguntas a cada partida sem alterar a lista original."""
    copia = list(lista_perguntas)
    random.shuffle(copia)
    return copia


def verificar_resposta(pergunta, indice_escolhido):
    """Retorna True se a alternativa escolhida for a correta."""
    return indice_escolhido == pergunta["correta"]


def calcular_pontos_nivel(pontos_atual, acertou, pontos_por_acerto):
    """Soma os pontos do nivel se o jogador acertou."""
    if not acertou:
        return pontos_atual
    return pontos_atual + pontos_por_acerto