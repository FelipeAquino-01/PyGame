import pygame

from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    FPS,
    TITULO_JOGO,
    VIDAS_INICIAIS,
    PONTOS_BASE,
    BONUS_POR_SEGUNDO,
    MODOS_JOGO,
    BRANCO,
    PRETO,
    AZUL_FUNDO,
    AZUL_BOTAO,
    VERDE,
    VERMELHO,
    AMARELO,
    CAMINHO_RECORDE,
)
from src.dados import (
    PERGUNTAS_QUIZ,
    carregar_recorde,
    salvar_recorde,
)
from src.funcoes import (
    sortear_perguntas,
    verificar_resposta,
    calcular_pontos_quiz,
    tomar_dano,
    jogador_perdeu,
)



def desenhar_texto_quebrado(tela, texto, fonte, cor, x, y, largura_maxima):
    """Quebra textos longos em várias linhas para não ultrapassar a largura da tela."""
    palavras = texto.split(" ")
    linha_atual = ""
    y_atual = y

    for palavra in palavras:
        teste_linha = linha_atual + palavra + " "
        if fonte.size(teste_linha)[0] <= largura_maxima:
            linha_atual = teste_linha
        else:
            superficie = fonte.render(linha_atual, True, cor)
            tela.blit(superficie, (x, y_atual))
            linha_atual = palavra + " "
            y_atual += fonte.get_linesize() + 4

    if linha_atual:
        superficie = fonte.render(linha_atual, True, cor)
        tela.blit(superficie, (x, y_atual))


def desenhar_botao(tela, rect, texto, fonte, cor_fundo, cor_texto=BRANCO):
    """Desenha um retângulo clicável com texto dentro."""
    pygame.draw.rect(tela, cor_fundo, rect, border_radius=10)
    pygame.draw.rect(tela, BRANCO, rect, width=2, border_radius=10)
    desenhar_texto_quebrado(
        tela,
        texto,
        fonte,
        cor_texto,
        rect.x + 15,
        rect.y + 12,
        rect.width - 30,
    )


from src.funcoes import (
    calcular_pontos,
    jogador_perdeu,
    limitar_valor,
    verificar_colisao,
    tomar_dano,
)
from src.sprites import pegar_sprite
from src.dados import (
    salvar_recorde,
    carregar_recorde,
)



def executar_jogo():
    """Controla as telas e o loop principal do quiz AI Challenge."""
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)
    relogio = pygame.time.Clock()

    # Fontes simples do sistema
    fonte_titulo = pygame.font.SysFont("arial", 36, bold=True)
    fonte_pergunta = pygame.font.SysFont("arial", 24, bold=True)
    fonte_opcao = pygame.font.SysFont("arial", 20)
    fonte_hud = pygame.font.SysFont("arial", 20, bold=True)

    # Estados possíveis: "MENU", "JOGANDO", "EXPLICACAO", "FIM"
    estado = "MENU"
    rodando = True

    # Variáveis da partida
    recorde = carregar_recorde(CAMINHO_RECORDE)
    novo_recorde = False
    perguntas_partida = []
    indice_atual = 0
    pontos = 0
    vidas = VIDAS_INICIAIS
    tempo_limite_modo = 20
    tempo_restante = 20.0
    nome_modo_atual = ""
    mensagem_resultado = ""
    cor_resultado = BRANCO

    # Botões do Menu (um para cada modo configurado em config.py)
    botoes_menu = {
        "arcade": pygame.Rect(200, 220, 400, 65),
        "normal": pygame.Rect(200, 305, 400, 65),
        "grande": pygame.Rect(200, 390, 400, 65),
    }

    # Botões das 4 alternativas
    botoes_opcoes = [
        pygame.Rect(60, 200, 680, 65),
        pygame.Rect(60, 280, 680, 65),
        pygame.Rect(60, 360, 680, 65),
        pygame.Rect(60, 440, 680, 65),
    ]

    # Botão para avançar na tela de explicação e reiniciar na tela final
    botao_acao = pygame.Rect(250, 470, 300, 60)

    while rodando:
        dt = relogio.tick(FPS) / 1000.0  # Tempo passado em segundos desde o último frame

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            # Verifica clique com o botão esquerdo do mouse
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos_mouse = evento.pos

                # 1. Cliques na tela de MENU
                if estado == "MENU":
                    for chave_modo, rect_botao in botoes_menu.items():
                        if rect_botao.collidepoint(pos_mouse):
                            config_modo = MODOS_JOGO[chave_modo]
                            nome_modo_atual = config_modo["nome"]
                            tempo_limite_modo = config_modo["tempo"]
                            tempo_restante = float(tempo_limite_modo)

                            perguntas_partida = sortear_perguntas(
                                PERGUNTAS_QUIZ, config_modo["qtd_perguntas"]
                            )
                            indice_atual = 0
                            pontos = 0
                            vidas = VIDAS_INICIAIS
                            novo_recorde = False
                            estado = "JOGANDO"

                # 2. Cliques nas alternativas durante o JOGO
                elif estado == "JOGANDO":
                    pergunta_atual = perguntas_partida[indice_atual]
                    for i, rect_opcao in enumerate(botoes_opcoes):
                        if rect_opcao.collidepoint(pos_mouse):
                            acertou = verificar_resposta(pergunta_atual, i)
                            if acertou:
                                pontos = calcular_pontos_quiz(
                                    pontos,
                                    True,
                                    tempo_restante,
                                    PONTOS_BASE,
                                    BONUS_POR_SEGUNDO,
                                )
                                mensagem_resultado = "RESPOSTA CORRETA!"
                                cor_resultado = VERDE
                            else:
                                vidas = tomar_dano(vidas, 1)
                                mensagem_resultado = "RESPOSTA ERRADA!"
                                cor_resultado = VERMELHO

                            if pontos > recorde:
                                recorde = pontos
                                novo_recorde = True
                                salvar_recorde(CAMINHO_RECORDE, recorde)

                            estado = "EXPLICACAO"

                # 3. Clique para ir para a próxima pergunta na tela de EXPLICACAO
                elif estado == "EXPLICACAO":
                    if botao_acao.collidepoint(pos_mouse):
                        if jogador_perdeu(vidas) or indice_atual + 1 >= len(perguntas_partida):
                            estado = "FIM"
                        else:
                            indice_atual += 1
                            tempo_restante = float(tempo_limite_modo)
                            estado = "JOGANDO"

                # 4. Clique para voltar ao menu na tela de FIM
                elif estado == "FIM":
                    if botao_acao.collidepoint(pos_mouse):
                        estado = "MENU"

        # Atualização do cronômetro apenas enquanto responde à pergunta
        if estado == "JOGANDO":
            tempo_restante -= dt
            if tempo_restante <= 0:
                tempo_restante = 0
                vidas = tomar_dano(vidas, 1)
                mensagem_resultado = "TEMPO ESGOTADO!"
                cor_resultado = VERMELHO
                estado = "EXPLICACAO"

     
        tela.fill(AZUL_FUNDO)

        if estado == "MENU":
            titulo = fonte_titulo.render("AI CHALLENGE", True, AMARELO)
            subtitulo = fonte_opcao.render(
                "Quiz sobre Uso Responsável da Inteligência Artificial", True, BRANCO
            )
            txt_recorde = fonte_hud.render(f"Recorde Atual: {recorde} pts", True, VERDE)

            tela.blit(titulo, (LARGURA_TELA // 2 - titulo.get_width() // 2, 60))
            tela.blit(subtitulo, (LARGURA_TELA // 2 - subtitulo.get_width() // 2, 115))
            tela.blit(txt_recorde, (LARGURA_TELA // 2 - txt_recorde.get_width() // 2, 160))

            for chave_modo, rect_botao in botoes_menu.items():
                info = MODOS_JOGO[chave_modo]
                texto_btn = f"{info['nome']} ({info['qtd_perguntas']} perguntas | {info['tempo']}s)"
                desenhar_botao(tela, rect_botao, texto_btn, fonte_opcao, AZUL_BOTAO)

        elif estado == "JOGANDO":
            pergunta_atual = perguntas_partida[indice_atual]

            # Barra superior (HUD)
            info_superior = (
                f"Modo: {nome_modo_atual}  |  "
                f"Pergunta: {indice_atual + 1}/{len(perguntas_partida)}  |  "
                f"Vidas: {vidas}  |  Pontos: {pontos}"
            )
            txt_hud = fonte_hud.render(info_superior, True, BRANCO)
            tela.blit(txt_hud, (30, 20))

            cor_tempo = VERMELHO if tempo_restante <= 5 else AMARELO
            txt_tempo = fonte_hud.render(f"Tempo: {int(tempo_restante) + 1}s", True, cor_tempo)
            tela.blit(txt_tempo, (650, 20))

            # Texto da pergunta
            desenhar_texto_quebrado(
                tela, pergunta_atual["pergunta"], fonte_pergunta, BRANCO, 60, 75, 680
            )

            # Botões das 4 opções
            for i, texto_opcao in enumerate(pergunta_atual["opcoes"]):
                desenhar_botao(tela, botoes_opcoes[i], texto_opcao, fonte_opcao, AZUL_BOTAO)

        elif estado == "EXPLICACAO":
            pergunta_atual = perguntas_partida[indice_atual]
            indice_correta = pergunta_atual["correta"]
            texto_correta = pergunta_atual["opcoes"][indice_correta]

            txt_status = fonte_titulo.render(mensagem_resultado, True, cor_resultado)
            tela.blit(txt_status, (60, 60))

            desenhar_texto_quebrado(
                tela,
                f"Resposta certa: {texto_correta}",
                fonte_pergunta,
                VERDE,
                60,
                130,
                680,
            )

            desenhar_texto_quebrado(
                tela,
                f"Por que isso importa: {pergunta_atual['explicacao']}",
                fonte_opcao,
                BRANCO,
                60,
                220,
                680,
            )

            texto_proximo = (
                "Ver Resultado"
                if (jogador_perdeu(vidas) or indice_atual + 1 >= len(perguntas_partida))
                else "Próxima Pergunta"
            )
            desenhar_botao(tela, botao_acao, texto_proximo, fonte_pergunta, AZUL_BOTAO)

        elif estado == "FIM":
            titulo_fim = "SUAS VIDAS ACABARAM!" if jogador_perdeu(vidas) else "QUIZ CONCLUÍDO!"
            cor_fim = VERMELHO if jogador_perdeu(vidas) else VERDE

            txt_fim = fonte_titulo.render(titulo_fim, True, cor_fim)
            txt_pontos = fonte_pergunta.render(f"Pontuação Final: {pontos} pts", True, BRANCO)
            txt_rec = fonte_pergunta.render(f"Recorde: {recorde} pts", True, AMARELO)

            tela.blit(txt_fim, (LARGURA_TELA // 2 - txt_fim.get_width() // 2, 110))
            tela.blit(txt_pontos, (LARGURA_TELA // 2 - txt_pontos.get_width() // 2, 200))
            tela.blit(txt_rec, (LARGURA_TELA // 2 - txt_rec.get_width() // 2, 250))

            if novo_recorde:
                txt_novo = fonte_pergunta.render("NOVO RECORDE ALCANÇADO!", True, VERDE)
                tela.blit(txt_novo, (LARGURA_TELA // 2 - txt_novo.get_width() // 2, 310))

            desenhar_botao(tela, botao_acao, "Voltar ao Menu", fonte_pergunta, AZUL_BOTAO)

        pygame.display.flip()

    pygame.quit()