import math
import pygame
from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    FPS,
    TITULO_JOGO,
    NIVEIS_DIFICULDADE,
    BRANCO,
    ROXO,
    ROXO_ESCURO,
    VERMELHO,
    VERDE,
    CINZA,
    DOURADO,
    CORES_RESPOSTAS,
    CAMINHO_RECORDE,
)
from src.dados import PERGUNTAS_QUIZ, carregar_recorde, salvar_recorde
from src.funcoes import preparar_perguntas, verificar_resposta, calcular_pontos_nivel


def executar_jogo():
    """Executa o loop principal do quiz."""
    pygame.init()

    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)
    relogio = pygame.time.Clock()

    fonte_titulo = pygame.font.Font(None, 72)
    fonte_grande = pygame.font.Font(None, 40)
    fonte_media = pygame.font.Font(None, 30)
    fonte_pequena = pygame.font.Font(None, 26)

    chaves_niveis = ["facil", "medio", "dificil"]
    nivel_atual = "medio"

    botoes_nivel = [
        pygame.Rect(105, 285, 210, 110),
        pygame.Rect(345, 285, 210, 110),
        pygame.Rect(585, 285, 210, 110),
    ]

    quadrados = [
        pygame.Rect(30, 320, 410, 120),
        pygame.Rect(460, 320, 410, 120),
        pygame.Rect(30, 455, 410, 120),
        pygame.Rect(460, 455, 410, 120),
    ]

    estado = "menu"
    perguntas_partida = []
    pergunta_atual = 0
    pontos = 0
    acertos = 0
    pontos_ganhos = 0
    tempo_inicio = 0
    resultado = ""
    recorde = carregar_recorde(CAMINHO_RECORDE)

    def dados_nivel():
        return NIVEIS_DIFICULDADE[nivel_atual]

    def tempo_limite():
        return dados_nivel()["tempo"]

    def pontos_acerto():
        return dados_nivel()["pontos"]

    def tempo_restante():
        passou = (pygame.time.get_ticks() - tempo_inicio) / 1000
        restante = tempo_limite() - passou
        return max(0.0, restante)

    def comecar_pergunta():
        nonlocal tempo_inicio
        tempo_inicio = pygame.time.get_ticks()

    def iniciar_partida():
        nonlocal estado, perguntas_partida, pergunta_atual, pontos, acertos
        perguntas_partida = preparar_perguntas(PERGUNTAS_QUIZ)
        pergunta_atual = 0
        pontos = 0
        acertos = 0
        estado = "jogando"
        comecar_pergunta()

    def registrar_resposta(opcao):
        nonlocal estado, pontos, acertos, resultado, pontos_ganhos, recorde
        pergunta = perguntas_partida[pergunta_atual]
        if verificar_resposta(pergunta, opcao):
            resultado = "acertou"
            acertos += 1
            pontos_ganhos = pontos_acerto()
            pontos = calcular_pontos_nivel(pontos, True, pontos_ganhos)
            if pontos > recorde:
                recorde = pontos
                salvar_recorde(CAMINHO_RECORDE, recorde)
        else:
            resultado = "errou"
            pontos_ganhos = 0
        estado = "resposta"

    def acabou_o_tempo():
        nonlocal estado, resultado, pontos_ganhos
        resultado = "tempo"
        pontos_ganhos = 0
        estado = "resposta"

    def proxima_pergunta():
        nonlocal estado, pergunta_atual
        pergunta_atual += 1
        if pergunta_atual >= len(perguntas_partida):
            estado = "fim"
        else:
            estado = "jogando"
            comecar_pergunta()

    def desenhar_texto(texto, fonte, cor, x, y):
        imagem = fonte.render(texto, True, cor)
        retangulo = imagem.get_rect(center=(x, y))
        tela.blit(imagem, retangulo)

    def quebrar_texto(texto, fonte, largura_maxima):
        palavras = texto.split(" ")
        linhas = []
        linha = ""
        for palavra in palavras:
            teste = linha + palavra + " "
            if fonte.size(teste)[0] > largura_maxima and linha != "":
                linhas.append(linha)
                linha = palavra + " "
            else:
                linha = teste
        linhas.append(linha)
        return linhas

    def desenhar_varias_linhas(texto, fonte, cor, x, y, largura_maxima):
        linhas = quebrar_texto(texto, fonte, largura_maxima)
        altura_linha = fonte.get_height() + 4
        y_inicial = y - (len(linhas) - 1) * altura_linha // 2
        for i, linha in enumerate(linhas):
            desenhar_texto(linha.strip(), fonte, cor, x, y_inicial + i * altura_linha)

    def desenhar_menu():
        tela.fill(ROXO)
        desenhar_texto("AI CHALLENGE", fonte_titulo, BRANCO, LARGURA_TELA // 2, 100)
        desenhar_texto(
            "Escolha o nivel: [1] Facil   [2] Medio   [3] Dificil",
            fonte_media,
            DOURADO,
            LARGURA_TELA // 2,
            180,
        )
        desenhar_texto(
            f"Recorde atual: {recorde} pts  |  {len(PERGUNTAS_QUIZ)} perguntas por partida",
            fonte_pequena,
            BRANCO,
            LARGURA_TELA // 2,
            225,
        )

        for i, chave in enumerate(chaves_niveis):
            info = NIVEIS_DIFICULDADE[chave]
            selecionado = chave == nivel_atual
            cor_caixa = VERDE if selecionado else ROXO_ESCURO
            borda = DOURADO if selecionado else BRANCO
            espessura = 4 if selecionado else 2

            pygame.draw.rect(tela, cor_caixa, botoes_nivel[i], border_radius=12)
            pygame.draw.rect(tela, borda, botoes_nivel[i], width=espessura, border_radius=12)

            cx = botoes_nivel[i].centerx
            ty = botoes_nivel[i].y
            desenhar_texto(f"[{i + 1}] {info['nome']}", fonte_media, BRANCO, cx, ty + 30)
            desenhar_texto(f"{info['tempo']}s por questao", fonte_pequena, BRANCO, cx, ty + 62)
            desenhar_texto(f"+{info['pontos']} pts", fonte_pequena, DOURADO, cx, ty + 90)

        desenhar_texto(
            "Quando começar o jogo clique na alternativa ou use 1, 2, 3 e 4 para responder",
            fonte_pequena,
            BRANCO,
            LARGURA_TELA // 2,
            435,
        )
        desenhar_texto("Aperte ENTER para comecar", fonte_grande, BRANCO, LARGURA_TELA // 2, 505)

    def desenhar_pergunta():
        tela.fill(ROXO)
        pergunta = perguntas_partida[pergunta_atual]

        desenhar_texto(
            f"Pergunta {pergunta_atual + 1}/{len(perguntas_partida)}",
            fonte_pequena,
            BRANCO,
            105,
            30,
        )
        desenhar_texto(f"Nivel: {dados_nivel()['nome']}", fonte_pequena, DOURADO, LARGURA_TELA // 2, 30)
        desenhar_texto(f"Pontos: {pontos}", fonte_pequena, BRANCO, LARGURA_TELA - 105, 30)

        desenhar_varias_linhas(
            pergunta["pergunta"],
            fonte_grande,
            BRANCO,
            LARGURA_TELA // 2,
            155,
            LARGURA_TELA - 80,
        )

        restante = tempo_restante()
        largura_barra = int((restante / tempo_limite()) * (LARGURA_TELA - 60))
        cor_barra = VERDE if restante > 5 else VERMELHO
        pygame.draw.rect(tela, CINZA, (30, 250, LARGURA_TELA - 60, 35), border_radius=8)
        if largura_barra > 0:
            pygame.draw.rect(tela, cor_barra, (30, 250, largura_barra, 35), border_radius=8)
        desenhar_texto(f"{math.ceil(restante)} s", fonte_media, BRANCO, LARGURA_TELA // 2, 268)

        for i, opcao in enumerate(pergunta["opcoes"]):
            pygame.draw.rect(tela, CORES_RESPOSTAS[i], quadrados[i], border_radius=10)
            desenhar_texto(str(i + 1), fonte_pequena, BRANCO, quadrados[i].x + 18, quadrados[i].y + 18)
            desenhar_varias_linhas(
                opcao,
                fonte_media,
                BRANCO,
                quadrados[i].centerx,
                quadrados[i].centery,
                quadrados[i].width - 60,
            )

    def desenhar_resposta():
        pergunta = perguntas_partida[pergunta_atual]
        if resultado == "acertou":
            tela.fill(VERDE)
            desenhar_texto("ACERTOU!", fonte_titulo, BRANCO, LARGURA_TELA // 2, 90)
            desenhar_texto(f"+{pontos_ganhos} pontos", fonte_grande, BRANCO, LARGURA_TELA // 2, 150)
        elif resultado == "errou":
            tela.fill(VERMELHO)
            desenhar_texto("ERROU!", fonte_titulo, BRANCO, LARGURA_TELA // 2, 90)
            desenhar_texto("+0 pontos", fonte_grande, BRANCO, LARGURA_TELA // 2, 150)
        else:
            tela.fill(CINZA)
            desenhar_texto("ACABOU O TEMPO!", fonte_titulo, BRANCO, LARGURA_TELA // 2, 90)
            desenhar_texto("+0 pontos", fonte_grande, BRANCO, LARGURA_TELA // 2, 150)

        certa = pergunta["correta"]
        desenhar_texto("Resposta certa:", fonte_pequena, BRANCO, LARGURA_TELA // 2, 215)
        desenhar_varias_linhas(
            pergunta["opcoes"][certa],
            fonte_grande,
            BRANCO,
            LARGURA_TELA // 2,
            255,
            LARGURA_TELA - 80,
        )
        desenhar_varias_linhas(
            pergunta["explicacao"],
            fonte_media,
            BRANCO,
            LARGURA_TELA // 2,
            340,
            LARGURA_TELA - 120,
        )
        desenhar_texto(f"Total: {pontos} pontos", fonte_grande, BRANCO, LARGURA_TELA // 2, 425)
        desenhar_texto("Aperte ENTER para continuar", fonte_pequena, BRANCO, LARGURA_TELA // 2, 540)

    def desenhar_fim():
        tela.fill(ROXO)
        total = len(perguntas_partida)
        desenhar_texto("FIM DE JOGO!", fonte_titulo, BRANCO, LARGURA_TELA // 2, 115)
        desenhar_texto(f"Nivel: {dados_nivel()['nome']}", fonte_media, DOURADO, LARGURA_TELA // 2, 180)
        desenhar_texto(f"Voce fez {pontos} pontos  (Recorde: {recorde})", fonte_grande, DOURADO, LARGURA_TELA // 2, 235)
        desenhar_texto(f"Acertou {acertos} de {total} perguntas", fonte_grande, BRANCO, LARGURA_TELA // 2, 295)

        if acertos == total:
            mensagem = "Perfeito! Voce sabe usar IA com responsabilidade!"
        elif acertos >= total / 2:
            mensagem = "Mandou bem! Mas ainda da pra melhorar."
        else:
            mensagem = "Hora de aprender mais sobre o uso responsavel de IA!"
        desenhar_texto(mensagem, fonte_media, BRANCO, LARGURA_TELA // 2, 370)

        desenhar_texto(
            "ENTER para voltar ao menu   |   ESC para sair",
            fonte_pequena,
            BRANCO,
            LARGURA_TELA // 2,
            490,
        )

    rodando = True
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    rodando = False
                elif estado == "menu":
                    if evento.key == pygame.K_1:
                        nivel_atual = "facil"
                    elif evento.key == pygame.K_2:
                        nivel_atual = "medio"
                    elif evento.key == pygame.K_3:
                        nivel_atual = "dificil"
                    elif evento.key == pygame.K_RETURN:
                        iniciar_partida()
                elif estado == "jogando":
                    if evento.key == pygame.K_1:
                        registrar_resposta(0)
                    elif evento.key == pygame.K_2:
                        registrar_resposta(1)
                    elif evento.key == pygame.K_3:
                        registrar_resposta(2)
                    elif evento.key == pygame.K_4:
                        registrar_resposta(3)
                elif estado == "resposta" and evento.key == pygame.K_RETURN:
                    proxima_pergunta()
                elif estado == "fim" and evento.key == pygame.K_RETURN:
                    estado = "menu"

            if evento.type == pygame.MOUSEBUTTONDOWN:
                if estado == "menu":
                    for i, botao in enumerate(botoes_nivel):
                        if botao.collidepoint(evento.pos):
                            nivel_atual = chaves_niveis[i]
                elif estado == "jogando":
                    for i, caixa in enumerate(quadrados):
                        if caixa.collidepoint(evento.pos):
                            registrar_resposta(i)

        if estado == "jogando" and tempo_restante() <= 0:
            acabou_o_tempo()

        if estado == "menu":
            desenhar_menu()
        elif estado == "jogando":
            desenhar_pergunta()
        elif estado == "resposta":
            desenhar_resposta()
        elif estado == "fim":
            desenhar_fim()

        pygame.display.flip()
        relogio.tick(FPS)

    pygame.quit()