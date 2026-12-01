# -*- coding: utf-8 -*-
"""
Bot de ritmo + contador de TPM (Teclas Por Minuto)  --  versao 7.2.3.2 (diagnostico HOLD simultaneo A/K)

Uso:
    python bot_ritmo.py             -> roda o bot
    python bot_ritmo.py --calibrar  -> salva calibracao.png para conferir as posicoes
    python bot_ritmo.py --seco      -> so le a tela e conta (NAO aperta nenhuma tecla)
    python bot_ritmo.py --diag      -> roda o bot E grava um log detalhado (diag_*.csv)
                                       (pode combinar:  --seco --diag)

Teclas durante a execucao:   F7 = recalibrar a pista limpa   |   F8 = parar

As posicoes ficam no arquivo config.json (criado ao lado do programa na 1a vez).

CORRECAO v7.2.3.1 + DIAGNOSTICO v7.2.3.2:
  - A usa a mesma confirmacao de soltura de HOLD da tecla S: 30 ms, no modo normal e no roxo.
  - Removida a margem extra de +25 ms aplicada apenas ao HOLD da pista A.
  - Removido o deslocamento adicional de +25 ms do evento de HOLD A no cenario roxo.
  - Limiares visuais especiais da pista A, deteccao de cor e detector de HOLD duplo permanecem inalterados.

AJUSTE v7.2 GAP ADAPTATIVO:
  - gap_min_ms volta a 2 ms para estabilizar notas comuns. Se a nota anterior foi um HOLD real
    (duracao >= hold_min_ms) e a proxima apertada chega dentro de 35 ms da soltura, o intervalo
    extra e zerado somente nessa retomada. O minimo de pressao (25 ms) e mantido.

EXPERIMENTO HOLD DUPLO SEGURO (v7.2.1):
  - Mantem a soltura normal dos HOLDs longos exatamente como na v7.2.
  - A segunda cabeca exige contraste maior e confirmacao mais robusta para evitar falso HOLD duplo
    causado por oscilacao/brilho dentro de uma barra longa.
  - A separacao de 10 ms entre soltar o primeiro HOLD e apertar o segundo e mantida.

AJUSTE v7.1 LOOKAHEAD + HOLD LONGO:
  - O sensor perto passa de 110 para 140 px do receptor; o sensor de velocidade fica 100 px abaixo dele.
    A nota entra no agendamento mais cedo, mantendo a faixa fina de 4 px para nao unir notas coladas.
  - HOLDs acima de 150 ms recebem confirmacao contra quedas transitarias em todas as pistas.
    A confirmacao valida a queda, mas o horario do evento continua no primeiro quadro baixo.

HISTORICO DA VERSAO 7.1 (ajustes de soltura A revisados na v7.2.3.1):
  A mantem o limiar visual de saida 14 no roxo; confirmacao e horario de soltura agora seguem S.
  O modo roxo so desativa apos 350 ms continuos de sinal visual normal.

NOVIDADE DA VERSAO 6.8  (tolerancia a quadros atrasados e HOLDs):
  13) O horario de cada leitura usa o ponto medio da captura, reduzindo o deslocamento causado pelo MSS.
  14) A confirmacao HOLD adapta-se ao intervalo real entre capturas. A e L usam no minimo 18 ms, ate 40 ms.
      A confirmacao filtra quedas isoladas, mas nao e somada ao horario do evento de soltura.
  15) As acoes vencidas sao executadas com o relogio real apos o processamento; o diagnostico mostra o intervalo
      entre quadros na soltura, para relacionar falhas com quedas de FPS.

NOVIDADE DA VERSAO 6.7  (filtra quedas curtas causadas por brilho/flicker):
  12) A pista A exige 18 ms de sinal baixo para confirmar a soltura de uma nota longa, comecando apos 150 ms
      pressionada. Na v6.6 a protecao so comecava aos 250 ms; antes disso, uma unica leitura baixa podia soltar
      a tecla. A confirmacao do degrau/fim da barra A tambem passa a 18 ms. O evento continua marcado no primeiro
      quadro baixo: a confirmacao filtra oscilacoes, mas nao adiciona 18 ms ao horario programado da soltura.
      S/K/L voltam a margem adicional de 0 ms, removendo o atraso +10 ms que podia baixar a pontuacao.

NOVIDADE DA VERSAO 6.5  (mais sensibilidade nas pistas S e L):
  10) S (vermelho) passa de 45 para 38 e L (amarelo) de 50 para 43, a mesma reducao de 7 pontos aplicada antes
      em A. A permanece em 38 e K em 50. O limiar de saida continua 25 em todas as pistas: HOLD e soltura nao mudam.
      Configuracoes que ainda tinham os padroes anteriores S=45/L=50 sao atualizadas; valores personalizados ficam.

NOVIDADE DA VERSAO 6.1  (sinal RGB mais robusto a efeitos de cor):
  6) O contraste agora combina 75% RMS + 25% do maior canal. A media RGB antiga diluia setas magenta/vermelhas quando
     a diferenca ficava concentrada em um canal. O limiar continua 50/25 e a logica de teclas/HOLD nao muda.

NOVIDADE DA VERSAO 6  (medida em cima do log diag_20261129_221702 e do video err1.mp4):
  1) NOTA LONGA SOLTANDO ~70 ms CEDO: no log, 16 de 66 notas longas cairam na regra "sensor vazio", que ainda subtraia
     'soltar_hold_antecip_ms' = 70 ms. Mas com o sensor largo a barra some de UMA vez (d: ~120 -> ~14 em 1 quadro),
     entao o instante "sensor vazio" ja e o fim exato da nota. Resultado: tecla solta ~66-72 ms antes do fim (GOOD/MISS).
     Agora esse avanco e 0 (chave nova 'soltar_vazio_antecip_ms') e a queda brusca conta como "fim da barra".
  2) PERFECT PERDIDO NAS COLUNAS A e S: o bot apertava quando d cruzava 50, mas o formato da seta muda o quao rapido d
     sobe (S sobe devagar perto de 50: mediana +33 ms; A +12 ms; K +16 ms; L ~0 ms). Agora o instante do toque e
     medido na PRIMEIRA aparicao da ponta da seta (d cruza 'limiar_borda' = 12, com interpolacao entre quadros);
     o limiar 50 continua so para dizer "e nota de verdade". Mesma regra no sensor 'longe' (velocidade).
  3) VELOCIDADE: ~533 px/s na maior parte da musica, mas ha trechos em que ela cai (30-35 s do log: 430-470 px/s em
     TODAS as colunas). Agora: mediana das ultimas 15 notas (3 s) quando estavel; se as ultimas 5 notas discordam
     em mais de 4%, a pista mudou e usa a mediana curta; casamentos errados (ex.: 1100 px/s) sao descartados.
     A soltura de nota longa usa a velocidade de AGORA (a pista pode mudar durante a nota).
  4) Soltar nota longa exige 10 ms abaixo do limiar (so em nota ja segurada > 250 ms): uma piscada de 1 quadro no
     meio de uma barra muito longa nao solta mais a tecla. O instante da soltura continua sendo o 1o quadro baixo.
  5) Novos ajustes: 'ajuste_tecla_ms' (por tecla) e 'vel_inicial_px_s' (1a nota ja no tempo certo).

NOVIDADE DA VERSAO 5  (nota longa soltando ~200 ms atrasada -> GOOD/MISS):
  Medido quadro a quadro no video do jogo: toda nota longa termina com uma "tampa" brilhante e um DEGRAU
  (o sinal do sensor cai de ~140 para ~45 em UM quadro quando a ponta da barra passa pelo sensor). Depois do
  degrau o jogo desenha um rastro/brilho que decai devagar por 11 a 13 quadros (~180-215 ms) e que a v4 lia como
  "ainda tem nota". A v4 so soltava quando o rastro sumia por completo -> soltura ~200 ms tarde (GOOD/MISS).
  Agora o bot detecta o DEGRAU e solta ali (mesmo atraso dist/velocidade do aperto). A regra antiga (sensor
  vazio) continua como reserva. Depois do degrau o rastro e ignorado para nao virar uma "nota nova".

NOVIDADE DA VERSAO 4  (duas correcoes, achadas simulando a logica sobre gravacoes de tela do jogo):
  1) "Duas notas coladas, uma e ignorada": o espaco vazio entre duas setas seguidas aparecia em UM unico quadro
     (60 fps) e o sensor, com 12 px de altura, quase nao cabia nele; alem disso a v3 exigia 2 quadros vazios para
     soltar. Resultado: as duas notas viravam um toque so. Agora o sensor e FINO (sensor_altura = 4 px) e solta no
     1o quadro vazio (soltar_confirma_ms = 0).
  2) "Nota longa: demora para soltar": depois que a barra acaba, o jogo deixa um rastro fino e esmaecido que o
     sensor estreito lia como se ainda fosse nota (+130 a +300 ms segurando). Agora o sensor e LARGO
     (sensor_largura = 40 px, cobre a barra inteira): o rastro fino quase nao conta. Alem disso a soltura de nota
     longa e antecipada em soltar_hold_antecip_ms = 70 ms (ajuste fino; veja LEIA-ME).

NOVIDADE DA VERSAO 3  (correcao de "duas notas seguidas: a segunda e ignorada"):
  Causa: ate a v2 o bot olhava a nota EXATAMENTE em cima da seta fixa. So que quando o jogo
  acerta uma nota, ele desenha ali um brilho + a seta "grudada" por ~0,3 s, com a mesma cor de
  uma nota. Se a proxima nota da mesma pista chega durante esse efeito, a leitura nunca "desce":
  o bot ve UMA nota comprida e segura a tecla (ou trata o brilho como efeito) -> o jogo so
  recebe um toque.
  Agora o bot olha ANTES da seta fixa (sensor "perto", 'antecipar_y' px abaixo dela), onde o
  efeito do acerto nao chega e cada nota passa sozinha, com um espaco vazio entre uma e outra.
  Como o toque tem que acontecer quando a nota CHEGA na seta, o bot mede a velocidade da pista
  com um segundo sensor ("longe", 'sensor_sep_y' px mais abaixo) e atrasa cada aperto/soltura
  pelo tempo que a nota leva para andar ate a seta (distancia / velocidade). Funciona para
  qualquer velocidade de musica, sem ajuste manual.
"""
import sys
import os
import json
import time
import ctypes
import datetime
import traceback
import collections

import numpy as np
import mss
from PIL import Image, ImageDraw
from pynput.keyboard import Controller, Key, Listener

# Faz o Windows entregar a resolucao REAL da tela (evita erro com escala 125%/150%)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# ======================= CONFIGURACAO PADRAO (monitor 2560x1440) =======================
PADRAO = {
    "monitor": 1,                 # 1 = monitor principal
    "teclas_x": {"a": 1432, "s": 1615, "k": 1798, "l": 1982},   # X do centro de cada seta fixa
    "receptor_y": 231,            # Y do centro das setas fixas
    "ajuste_y": 0,                # (legado v1/v2) deixe 0. Para ajustar o tempo use 'adiantar_ms'
    "caixa": 12,                  # tamanho (px) da janelinha de leitura
    "limiar_ligar": 50,           # diferenca de cor para considerar "tem nota" (menor = mais sensivel)
    "limiar_ligar_tecla": {"a": 38, "s": 38, "k": 50, "l": 43},  # limiar de entrada por pista; saida continua em limiar_desligar
    "atrasar_soltar_hold_ms": {"a": 0, "s": 0, "k": 0, "l": 0},  # sem margem extra de soltura de HOLD em A/S/K/L
    "soltar_hold_confirma_tecla_ms": {"a": 30, "s": 30, "k": 30, "l": 30},  # mesma confirmacao de HOLD em todas as pistas
    "soltar_hold_confirma_apos_tecla_ms": {"a": 150, "s": 150, "k": 150, "l": 150},  # ativa o debounce apos este tempo segurando
    "fim_confirma_tecla_ms": {"a": 18, "s": 10, "k": 10, "l": 10},  # confirma queda da tampa/fim da barra por pista
    "limiar_desligar": 25,
    "limiar_desligar_a_normal": 22,
    "limiar_desligar_a_roxo": 14,
    "soltar_hold_confirma_a_normal_ms": 30,
    "soltar_hold_confirma_a_roxo_ms": 30,
    "soltar_hold_evento_a_roxo_ms": 0,
    "modo_roxo_saida_confirma_ms": 350,
    "modo_roxo_entrada": 18.0,       # indice global minimo para ativar sensibilidade extra
    "modo_roxo_saida": 12.0,         # histerese para voltar ao normal
    "modo_roxo_fator": 1.12,         # amplia o sinal das quatro pistas em 12% durante o cenario roxo
        # diferenca abaixo da qual a nota acabou
    "janela_tpm_s": 10,           # janela (s) do TPM em tempo real

    # ---- v2 ----
    "referencia": "lateral",      # "lateral" = compara com o fundo ao lado | "estatica" = comportamento antigo
    "ref_dx": 84,                 # distancia (px) do centro da seta ate os pontos de referencia laterais
    "soltar_ms": 16,              # a nota precisa ter sumido por este tempo para a tecla ser solta
    "apertar_min_ms": 25,         # tempo minimo com a tecla apertada (garante que o jogo registre)
    "recarga_toque_ms": 50,       # (so com antecipar_y = 0) apos soltar um toque, ignora brilho novo
    "recarga_hold_ms": 90,        # (so com antecipar_y = 0) apos soltar uma nota LONGA
    "hold_min_ms": 150,           # (so com antecipar_y = 0) tecla apertada por mais que isso = nota longa

    # ---- NOVO na v3 ----
    "antecipar_y": 140,           # distancia (px) do sensor "perto" ABAIXO da seta fixa. 0 = comportamento v2
    "sensor_sep_y": 100,           # distancia (px) entre o sensor "perto" e o sensor "longe" (mede a velocidade)
    "adiantar_ms": 0,             # ajuste fino do tempo: >0 aperta MAIS CEDO | <0 aperta mais tarde (ex.: 20 / -20)
    "atraso_ms": 100,             # atraso usado so enquanto a velocidade ainda nao foi medida (1a nota sem par)
    "vel_min_px_s": 300,          # velocidades fora desta faixa sao descartadas como leitura ruim
    "vel_max_px_s": 6000,
    "vel_amostras": 9,            # (legado, NAO usado na v6 - veja vel_janela_longa_s / vel_janela_curta_s)
    "gap_min_ms": 2,             # padrao estavel; GAP 0 adaptativo apos HOLD seguido de nota imediata
    # ---- v7.2 experimental: separar HOLDs encadeados sem alterar notas comuns ----
    "hold_seguido_on": True,
    "hold_seguido_janela_ms": 80,       # janela para estimar o nivel do corpo continuo
    "hold_seguido_delta": 10,           # proxima cabeca deve subir pelo menos isto acima do corpo
    "hold_seguido_ratio": 1.35,          # ...e 35% acima do corpo
    "hold_seguido_pico_min": 55,         # intensidade minima do pico da cabeca seguinte
    "hold_seguido_pulso_min_ms": 10,     # duracao minima do pulso da segunda cabeca
    "hold_seguido_confirma_ms": 9,      # confirma retorno ao corpo sem esperar 30+ ms
    "hold_seguido_soltar_antes_ms": 9,   # solta o primeiro HOLD antes de apertar o segundo
    "soltar_perto_ms": 6,         # (legado v3, nao usado na v4 - veja soltar_confirma_ms)

    # ---- NOVO na v4 ----
    "sensor_largura": 100,        # largura (px) da leitura: cobre mais da metade da lane para HOLDs largos
                                  #   depois da nota longa quase nao conta -> a tecla e solta na hora certa
    "sensor_altura": 4,           # altura (px) do sensor: FINA = o espaco entre duas notas coladas e visto (v3 usava 12)
    "soltar_confirma_ms": 0,      # tempo abaixo do limiar para soltar. 0 = solta no 1o quadro vazio (separa notas coladas)
    "soltar_hold_antecip_ms": 70, # (legado v4/v5, NAO usado na v6 - veja soltar_vazio_antecip_ms)

    # ---- NOVO na v5 : soltar a nota longa no DEGRAU do fim da barra ----
    "fim_barra": True,            # liga a deteccao do degrau do fim da barra (False = comportamento v4)
    "fim_queda": 0.60,            # degrau = sinal caiu para menos de 60% do pico dos ultimos 'fim_janela_ms'
    "fim_janela_ms": 100,         # janela (ms) onde se procura o pico da "tampa" da barra
    "fim_pico_corpo": 1.35,       # o pico precisa ser > 1,35x o nivel normal da barra (evita falso degrau)
    "fim_pico_min": 60,           # ...e pelo menos este valor absoluto de diferenca de cor
    "fim_confirma_ms": 10,        # o degrau precisa se manter por este tempo (ignora 1 leitura ruidosa); a soltura
                                  #   continua sendo contada a partir do 1o quadro baixo, entao nao atrasa
    "cabeca_px": 180,             # protecao para cabecas/barras grandes antes de procurar o degrau de fim
    "soltar_fim_antecip_ms": 0,   # ajuste fino da soltura pelo degrau: >0 solta MAIS CEDO | <0 solta mais tarde
    "rastro_ms": 300,             # depois do degrau, por quanto tempo o rastro e ignorado
    "rastro_limiar": 90,          # ...a menos que o sinal passe disso (ai e uma nota nova de verdade)

    # ---- NOVO na v6 ----
    "limiar_borda": 12,           # instante do toque = quando a PONTA da seta aparece (d cruza este valor, interpolado).
                                  #   Tira a diferenca de atraso entre colunas (A/S subiam devagar ate 50)
    "borda_max_ms": 80,           # quanto para tras (ms) se procura o inicio da subida
    "soltar_vazio_antecip_ms": 0, # soltura por "sensor vazio" em nota longa: >0 solta MAIS CEDO. v5 usava 70 (cedo demais)
    "soltar_hold_confirma_ms": 10,        # nota longa: precisa ficar vazia por isso para soltar (ignora piscada de 1 quadro)
    "soltar_hold_confirma_apos_ms": 250,  # ...so vale em nota que ja esta apertada ha mais que isso
    "vel_janela_longa_s": 3.0,    # velocidade estavel = mediana das ultimas 15 notas dentro de 3 s
    "vel_janela_curta_s": 1.2,    # se as ultimas 5 notas (1,2 s) discordam da longa em mais que vel_troca_tol...
    "vel_troca_tol": 0.04,        # ...a pista mudou de velocidade: usa a mediana curta
    "vel_gate": [0.6, 1.6],       # descarta medidas fora de 0,6x..1,6x da velocidade atual (casamento errado de notas)
    "vel_inicial_px_s": 0,        # 0 = mede sozinho. Se a velocidade da musica e sempre a mesma (ex.: 533), ponha aqui
    "ajuste_tecla_ms": {"a": -10, "s": -10, "k": -10, "l": -10},   # ajuste fino POR TECLA, so do APERTAR (>0 mais cedo, <0 mais tarde).
                                  #   -10 em todas = mantem o tempo medio que K/L ja tinham na v5 (so A/S/K ficam alinhadas a L)
}
# ========================================================================================

Geo = collections.namedtuple("Geo", "mon reg rel h rh dx sep hv")  # geometria da leitura
Base = collections.namedtuple("Base", "centro rel")             # fotos da pista limpa


def pasta_do_programa():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def carregar_config():
    cfg = json.loads(json.dumps(PADRAO))
    caminho = os.path.join(pasta_do_programa(), "config.json")
    if os.path.exists(caminho):
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                user = json.load(f)
            for k, v in user.items():
                if k == "teclas_x" and isinstance(v, dict):
                    cfg["teclas_x"].update({a: int(b) for a, b in v.items()})
                elif k == "ajuste_tecla_ms" and isinstance(v, dict):
                    cfg["ajuste_tecla_ms"].update({a: float(b) for a, b in v.items()})
                elif k == "limiar_ligar_tecla" and isinstance(v, dict):
                    cfg["limiar_ligar_tecla"].update({a: float(b) for a, b in v.items()})
                elif k in ("atrasar_soltar_hold_ms", "soltar_hold_confirma_tecla_ms",
                           "soltar_hold_confirma_apos_tecla_ms", "fim_confirma_tecla_ms") and isinstance(v, dict):
                    cfg[k].update({a: float(b) for a, b in v.items()})
                else:
                    cfg[k] = v
            print("Configuracao lida de config.json")
            # Migracoes v6.5: aplica os novos padroes apenas quando o usuario ainda
            # estava usando os valores padrao da versao anterior. Personalizacoes sao preservadas.
            migracoes = []

            # v7.2.3.2: mantém sincronizada a soltura de HOLD A com S; preserva valores personalizados.
            atrasos_hold_usuario = user.get("atrasar_soltar_hold_ms")
            if isinstance(atrasos_hold_usuario, dict):
                try:
                    if abs(float(atrasos_hold_usuario.get("a", 25)) - 25.0) < 0.001:
                        cfg["atrasar_soltar_hold_ms"]["a"] = 0.0
                        migracoes.append("atrasar_soltar_hold_ms.a: 25 -> 0")
                except (TypeError, ValueError):
                    pass
            confirmacoes_hold_usuario = user.get("soltar_hold_confirma_tecla_ms")
            if isinstance(confirmacoes_hold_usuario, dict):
                try:
                    if abs(float(confirmacoes_hold_usuario.get("a", 18)) - 18.0) < 0.001:
                        cfg["soltar_hold_confirma_tecla_ms"]["a"] = 30.0
                        migracoes.append("soltar_hold_confirma_tecla_ms.a: 18 -> 30")
                except (TypeError, ValueError):
                    pass
            for chave, antigo, novo in (("soltar_hold_confirma_a_normal_ms", 28, 30),
                                        ("soltar_hold_confirma_a_roxo_ms", 65, 30),
                                        ("soltar_hold_evento_a_roxo_ms", 25, 0)):
                try:
                    if abs(float(user.get(chave, antigo)) - antigo) < 0.001:
                        cfg[chave] = novo
                        migracoes.append(f"{chave}: {antigo} -> {novo}")
                except (TypeError, ValueError):
                    pass
            limiar_usuario = user.get("limiar_ligar_tecla")
            if isinstance(limiar_usuario, dict):
                for tecla, antigo, novo in (("a", 45.0, 38.0),
                                            ("s", 45.0, 38.0),
                                            ("l", 50.0, 43.0)):
                    try:
                        valor = float(limiar_usuario.get(tecla, antigo))
                        if abs(valor - antigo) < 0.001:
                            cfg["limiar_ligar_tecla"][tecla] = novo
                            migracoes.append(f"limiar_ligar_tecla.{tecla}: {antigo:g} -> {novo:g}")
                    except (TypeError, ValueError):
                        pass

            # v6.7: remove as margens +10 ms de S/K/L se ainda forem os padroes da v6.6.
            margens_usuario = user.get("atrasar_soltar_hold_ms")
            if isinstance(margens_usuario, dict):
                for tecla in ("s", "k", "l"):
                    try:
                        if abs(float(margens_usuario.get(tecla, 10)) - 10.0) < 0.001:
                            cfg["atrasar_soltar_hold_ms"][tecla] = 0.0
                            migracoes.append(f"atrasar_soltar_hold_ms.{tecla}: 10 -> 0")
                    except (TypeError, ValueError):
                        pass

            # v7.1 LH: amplia a antecedencia e protege HOLDs longos em todas as pistas.
            # So migra valores antigos padrao; ajustes manuais diferentes sao preservados.
            for chave, antigo, novo in (("antecipar_y", 110, 140), ("sensor_sep_y", 80, 100)):
                try:
                    if abs(float(user.get(chave, antigo)) - antigo) < 0.001:
                        cfg[chave] = novo
                        migracoes.append(f"{chave}: {antigo} -> {novo}")
                except (TypeError, ValueError):
                    pass

            for tecla, antigo, novo in (("s", 10, 30), ("k", 10, 30), ("l", 18, 30)):
                try:
                    valor = float(user.get("soltar_hold_confirma_tecla_ms", {}).get(tecla, antigo))
                    if abs(valor - antigo) < 0.001:
                        cfg["soltar_hold_confirma_tecla_ms"][tecla] = novo
                        migracoes.append(f"soltar_hold_confirma_tecla_ms.{tecla}: {antigo} -> {novo}")
                except (TypeError, ValueError, AttributeError):
                    pass

            for tecla in ("s", "k"):
                try:
                    valor = float(user.get("soltar_hold_confirma_apos_tecla_ms", {}).get(tecla, 250))
                    if abs(valor - 250) < 0.001:
                        cfg["soltar_hold_confirma_apos_tecla_ms"][tecla] = 150
                        migracoes.append(f"soltar_hold_confirma_apos_tecla_ms.{tecla}: 250 -> 150")
                except (TypeError, ValueError, AttributeError):
                    pass

            # v7.2 GAP adaptativo: notas comuns usam 2 ms; retomada imediata apos HOLD pode usar GAP 0.
            # Migra os antigos padroes 0 e 4 ms; valores personalizados sao preservados.
            try:
                gap_usuario = float(user.get("gap_min_ms", 4))
                if abs(gap_usuario) < 0.001 or abs(gap_usuario - 4.0) < 0.001:
                    cfg["gap_min_ms"] = 2
                    migracoes.append("gap_min_ms migrado para 2 (padrao estavel v7.2)")
            except (TypeError, ValueError):
                pass

            # v7.1 GIGANTE: amplia a leitura lateral e a guarda para cabecas/barras grandes.
            for chave, antigo, novo in (("sensor_largura", 40, 100), ("cabeca_px", 90, 180)):
                try:
                    if abs(float(user.get(chave, antigo)) - antigo) < 0.001:
                        cfg[chave] = novo
                        migracoes.append(f"{chave}: {antigo} -> {novo}")
                except (TypeError, ValueError):
                    pass

            novas = [k for k in PADRAO if k not in user]
            if novas or migracoes:
                try:
                    with open(caminho, "w", encoding="utf-8") as f:
                        json.dump(cfg, f, indent=2)
                    if novas:
                        print("config.json atualizado com opcoes novas: " + ", ".join(novas))
                    if migracoes:
                        print("config.json atualizado: " + ", ".join(migracoes))
                except Exception:
                    pass
        except Exception as e:
            print(f"AVISO: config.json invalido ({e}). Usando valores padrao.")
    else:
        try:
            with open(caminho, "w", encoding="utf-8") as f:
                json.dump(PADRAO, f, indent=2)
            print("Criado config.json (voce pode editar no Bloco de Notas).")
        except Exception:
            pass
    return cfg


# ----------------------------------------------------------------------------------------
# LEITURA DA TELA
# ----------------------------------------------------------------------------------------
def sep_sensores(cfg):
    hv = max(1, int(cfg["sensor_altura"]) // 2)
    return max(2 * hv + 4, int(cfg["sensor_sep_y"]))


def preparar(cfg, sct):
    idx = cfg["monitor"] if 0 < cfg["monitor"] < len(sct.monitors) else 1
    mon = sct.monitors[idx]
    h = max(1, int(cfg["sensor_largura"]) // 2)           # meia LARGURA do sensor
    hv = max(1, int(cfg["sensor_altura"]) // 2)           # meia ALTURA do sensor (fina)
    rh = max(1, min(h // 2, 6))                           # caixinha de referencia (menor)
    dx = int(cfg["ref_dx"]) if cfg["referencia"] == "lateral" else 0
    sep = sep_sensores(cfg)                               # distancia entre o sensor perto e o longe
    xs = list(cfg["teclas_x"].values())
    y = cfg["receptor_y"] + cfg["ajuste_y"] + int(cfg["antecipar_y"])   # centro do sensor "perto"
    xmin = min(xs) - dx - h
    xmax = max(xs) + dx + h
    # UMA captura alta cobre os dois sensores: banda de cima = "perto", banda de baixo = "longe"
    reg = {
        "left": mon["left"] + xmin,
        "top": mon["top"] + y - hv,
        "width": xmax - xmin,
        "height": sep + 2 * hv,
    }
    rel = {k: x - xmin for k, x in cfg["teclas_x"].items()}   # X de cada tecla dentro da faixa lida
    return Geo(mon, reg, rel, h, rh, dx, sep, hv)


def ler_colunas(sct, geo):
    """Captura a faixa e devolve a cor media de cada coluna nos dois sensores: (perto, longe), cada um (largura, 3)."""
    frame = np.asarray(sct.grab(geo.reg))[:, :, :3]
    perto = frame[0:2 * geo.hv].mean(axis=0)
    longe = frame[geo.sep:geo.sep + 2 * geo.hv].mean(axis=0)
    return perto, longe


def _caixa(cols, c, meia):
    return cols[c - meia: c + meia].mean(axis=0)


def leituras(cols, geo):
    """Para cada tecla: (cor no centro da pista, cor do fundo ao lado)."""
    out = {}
    for k, c in geo.rel.items():
        centro = _caixa(cols, c, geo.h)
        if geo.dx:
            ref = (_caixa(cols, c - geo.dx, geo.rh) + _caixa(cols, c + geo.dx, geo.rh)) / 2.0
        else:
            ref = np.zeros(3)
        out[k] = (centro, ref)
    return out


def sinal_cor_rgb(diferenca):
    """
    Pontua contraste RGB sem diluir uma seta cuja cor se destaca em um canal.
    Nao exige predominancia de uma cor especifica: tons mistos (ex.: ciano)
    continuam aproveitando o contraste total, como na v6.1.
    """
    absoluto = np.abs(diferenca)
    rms = float(np.sqrt(np.mean(np.square(diferenca))))
    pico = float(np.max(absoluto))
    return 0.75 * rms + 0.25 * pico


def calcular(leit, base, lateral):
    """Devolve (d, d_est): sinal robusto a cores dominantes e diferenca estatica para diagnostico."""
    d, d_est = {}, {}
    for k, (c, r) in leit.items():
        de = float(np.abs(c - base.centro[k]).mean())
        d_est[k] = de
        diferenca = (c - r) - base.rel[k] if lateral else c - base.centro[k]
        d[k] = sinal_cor_rgb(diferenca)
    return d, d_est


def calibrar_base(sct, geo, lateral, n=60):
    """Fotos da pista LIMPA (sem notas) nos dois sensores. Avisa se a imagem mudou durante a leitura."""
    cs = [{k: [] for k in geo.rel} for _ in range(2)]
    rs = [{k: [] for k in geo.rel} for _ in range(2)]
    for _ in range(n):
        for i, cols in enumerate(ler_colunas(sct, geo)):
            for k, (c, r) in leituras(cols, geo).items():
                cs[i][k].append(c)
                rs[i][k].append(c - r)
        time.sleep(0.02)
    bases = []
    oscilacao = 0.0
    for i in range(2):
        bases.append(Base({k: np.mean(v, axis=0) for k, v in cs[i].items()},
                          {k: np.mean(v, axis=0) for k, v in rs[i].items()}))
        usado = rs[i] if lateral else cs[i]
        oscilacao = max(oscilacao, max(float(np.std(v, axis=0).max()) for v in usado.values()))
    if oscilacao > 6:
        print("  AVISO: a imagem mudou durante a calibracao (havia notas passando?).")
        print("         Deixe a pista limpa e aperte F7 para calibrar de novo.")
    return bases[0], bases[1]


def calibrar_imagem(cfg):
    with mss.mss() as sct:
        geo = preparar(cfg, sct)
        img = sct.grab(geo.mon)
        im = Image.frombytes("RGB", img.size, img.bgra, "raw", "BGRX")
    d = ImageDraw.Draw(im)
    y_rec = cfg["receptor_y"]
    y = cfg["receptor_y"] + cfg["ajuste_y"] + int(cfg["antecipar_y"])      # sensor perto
    y2 = y + geo.sep                                                        # sensor longe
    h, rh, dx, hv = geo.h, geo.rh, geo.dx, geo.hv
    for k, x in cfg["teclas_x"].items():
        d.line([x - 14, y_rec, x + 14, y_rec], fill="lime", width=2)       # centro da seta fixa (so conferencia)
        d.line([x, y_rec - 14, x, y_rec + 14], fill="lime", width=2)
        d.text((x - 4, y_rec + 22), k.upper(), fill="white")
        d.rectangle([x - h, y - hv - 1, x + h, y + hv + 1], outline="white", width=1)  # sensor PERTO
        d.rectangle([x - h, y2 - hv - 1, x + h, y2 + hv + 1], outline="orange", width=1)  # sensor LONGE
        if dx:
            for yy in (y, y2):
                for sx in (x - dx, x + dx):
                    d.rectangle([sx - rh, yy - rh, sx + rh, yy + rh], outline="yellow", width=2)
    xs = list(cfg["teclas_x"].values())
    box = (max(0, min(xs) - 220), max(0, y_rec - 160), min(im.width, max(xs) + 220), min(im.height, y2 + 260))
    im = im.crop(box)
    caminho = os.path.join(pasta_do_programa(), "calibracao.png")
    im.save(caminho)
    print(f"Salvo: {caminho}")
    print("CRUZES VERDES: devem estar no CENTRO de cada seta fixa (teclas_x e receptor_y).")
    print("Quadradinhos BRANCOS (sensor perto) e LARANJA (sensor longe): devem estar no meio de cada")
    print("coluna, no caminho por onde as notas sobem, ABAIXO das setas fixas e FORA do brilho do acerto.")
    if dx:
        print("Quadradinhos AMARELOS (referencia): devem estar sobre o FUNDO da pista, ao lado da coluna,")
        print("sem tocar em setas nem em desenhos fortes. Ajuste 'ref_dx' no config.json se precisar.")
    print("Se estiverem fora, edite config.json (teclas_x, receptor_y, antecipar_y) e rode de novo.")


# ----------------------------------------------------------------------------------------
# LOGICA DE CADA PISTA  (separada da tela para poder ser testada)
# ----------------------------------------------------------------------------------------
def inicio_da_subida(hist, lo, max_s):
    """
    hist = [(t, d), ...] terminando no quadro que acabou de cruzar o limiar de 'tem nota'.
    Devolve o instante (interpolado entre quadros) em que d cruzou 'lo' SUBINDO, ou seja, quando a ponta da seta
    apareceu no sensor. Assim o tempo do toque nao depende do formato/cor da seta (A/S sobem mais devagar ate 50).
    """
    i = len(hist) - 1
    t_now = hist[i][0]
    while i > 0:
        tp, dp = hist[i - 1]
        if t_now - tp > max_s or dp <= lo or dp > hist[i][1] + 3:
            break                       # o quadro anterior ja nao faz parte da subida
        i -= 1
    t1, d1 = hist[i]
    if i > 0:
        t0, d0 = hist[i - 1]
        if d0 <= lo < d1:
            return t0 + (t1 - t0) * (lo - d0) / (d1 - d0)
    return t1


class Pista:
    """
    Maquina de estados de UMA tecla, lendo o sensor "perto".

    LIVRE : esperando uma nota.  d > limiar_ligar  -> APERTA.
    ATIVA : tecla apertada.  Solta quando (o que vier primeiro):
              a) FIM DA BARRA (v5): o sinal despenca (degrau) logo depois da "tampa" brilhante da nota longa;
              b) reserva: d < limiar_desligar por 'soltar_ms' seguidos (nota curta, ou nota sem tampa).

    Protecoes:
      - soltar com confirmacao  : uma piscada curta no meio da nota longa nao solta a tecla.
      - tempo minimo apertada   : o jogo sempre registra o toque.
      - recarga apos soltar     : (so quando o sensor esta em cima da seta fixa, antecipar_y = 0)
                                  o brilho do fim da nota nao vira "nota nova".
      - rastro (v5)             : depois do degrau o jogo deixa um rastro que decai devagar; ele e ignorado
                                  (so uma nota NOVA, com sinal bem mais forte, volta a apertar a tecla).
    Com o sensor adiantado (antecipar_y > 0) nao ha brilho para ignorar: a recarga e desligada e a
    confirmacao de soltar e curta (soltar_confirma_ms), para duas notas coladas virarem dois toques.
    """
    LIVRE, ATIVA = 0, 1

    def __init__(self, cfg, antecipado=False, tecla=None):
        limiares = cfg.get("limiar_ligar_tecla", {})
        self.on = float(limiares.get(tecla, cfg["limiar_ligar"]))
        self.off_base = float(cfg["limiar_desligar"])
        self.off = self.off_base
        self.off_a_normal = float(cfg.get("limiar_desligar_a_normal", self.off_base))
        self.off_a_roxo = float(cfg.get("limiar_desligar_a_roxo", self.off_base))
        self.hold_conf_a_normal = float(cfg.get("soltar_hold_confirma_a_normal_ms", 28)) / 1000.0
        self.hold_conf_a_roxo = float(cfg.get("soltar_hold_confirma_a_roxo_ms", 65)) / 1000.0
        self.hold_evento_a_roxo_s = float(cfg.get("soltar_hold_evento_a_roxo_ms", 25)) / 1000.0
        # sensor adiantado: o brilho do acerto nao chega la -> sem recarga e com confirmacao curta
        self.soltar_s = (cfg["soltar_confirma_ms"] if antecipado else cfg["soltar_ms"]) / 1000.0
        self.min_s = cfg["apertar_min_ms"] / 1000.0
        self.rec_toque = 0.0 if antecipado else cfg["recarga_toque_ms"] / 1000.0
        self.rec_hold = 0.0 if antecipado else cfg["recarga_hold_ms"] / 1000.0
        self.hold_min = cfg["hold_min_ms"] / 1000.0
        # ---- v5: degrau do fim da barra ----
        self.antecipado = antecipado
        self.tecla = tecla
        self.fim_on = bool(cfg["fim_barra"]) and antecipado     # so faz sentido com o sensor adiantado
        self.fim_queda = float(cfg["fim_queda"])
        self.fim_jan = cfg["fim_janela_ms"] / 1000.0
        self.fim_corpo = float(cfg["fim_pico_corpo"])
        self.fim_pico_min = float(cfg["fim_pico_min"])
        fim_conf_cfg = cfg.get("fim_confirma_tecla_ms", {})
        self.fim_conf = float(fim_conf_cfg.get(tecla, cfg["fim_confirma_ms"])) / 1000.0
        self.fim_conf_base = self.fim_conf
        self.rastro_s = cfg["rastro_ms"] / 1000.0
        self.rastro_lim = float(cfg["rastro_limiar"])
        # ---- v6.7: confirmacoes de queda ajustaveis por pista ----
        self.borda_lo = float(cfg["limiar_borda"])
        self.borda_max = cfg["borda_max_ms"] / 1000.0
        hold_conf_cfg = cfg.get("soltar_hold_confirma_tecla_ms", {})
        hold_apos_cfg = cfg.get("soltar_hold_confirma_apos_tecla_ms", {})
        self.hold_conf_s = float(hold_conf_cfg.get(tecla, cfg["soltar_hold_confirma_ms"])) / 1000.0
        self.hold_conf_apos = float(hold_apos_cfg.get(tecla, cfg["soltar_hold_confirma_apos_ms"])) / 1000.0
        # v7.2.3.2: A (verde) herda a confirmacao e o inicio do debounce de S (vermelho).
        if tecla == "a":
            hold_s = float(hold_conf_cfg.get("s", cfg["soltar_hold_confirma_ms"])) / 1000.0
            self.hold_conf_s = hold_s
            self.hold_conf_apos = float(hold_apos_cfg.get("s", cfg["soltar_hold_confirma_apos_ms"])) / 1000.0
            self.hold_conf_a_normal = hold_s
            self.hold_conf_a_roxo = hold_s
            self.hold_evento_a_roxo_s = 0.0
        # Detector passivo de uma segunda cabeca sobre o corpo continuo do HOLD.
        self.hold_seq_on = bool(cfg.get("hold_seguido_on", True))
        self.hold_seq_window_s = float(cfg.get("hold_seguido_janela_ms", 100)) / 1000.0
        self.hold_seq_delta = float(cfg.get("hold_seguido_delta", 22))
        self.hold_seq_ratio = float(cfg.get("hold_seguido_ratio", 1.35))
        self.hold_seq_peak_min = float(cfg.get("hold_seguido_pico_min", 55))
        self.hold_seq_pulse_min_s = float(cfg.get("hold_seguido_pulso_min_ms", 10)) / 1000.0
        self.hold_seq_confirm_s = float(cfg.get("hold_seguido_confirma_ms", 9)) / 1000.0
        self.hold_seq_candidate = None
        self.hold_seq_initial_seen = False
        self.recentes = collections.deque(maxlen=64)
        self.t_prev = None
        self.dt_ema = 0.006                # intervalo medio entre leituras (s)
        self.dt_ultimo = 0.006             # intervalo do quadro imediatamente anterior
        self.resetar()

    def resetar(self):
        self.estado = self.LIVRE
        self.t_aperto = 0.0
        self.abaixo_desde = None
        self.livre_a_partir = 0.0
        self.armada = True
        self.t_soltou = None
        self.dur_ultima = 0.0
        self.serie = []                  # (t, d) desde o aperto (so para achar o degrau)
        self.rastro_ate = 0.0
        self.motivo = ""                 # "fim" (degrau) ou "vazio" (sensor vazio)
        self.degrau_desde = None         # instante do 1o quadro abaixo do limite do degrau
        self.degrau_pico = 0.0           # pico da "tampa" que antecedeu esse quadro
        self.t_evento = 0.0              # instante a que o ultimo 'soltar' se refere (1o quadro do degrau)
        self.t_borda = 0.0               # v6: instante em que a ponta da seta apareceu (referencia do toque)
        self.confirmacao_usada_s = 0.0
        self.hold_seq_candidate = None
        self.hold_seq_initial_seen = False
        self.recentes.clear()

    @property
    def apertada(self):
        return self.estado == self.ATIVA

    def _degrau(self, t, d, guarda_s):
        """Devolve o PICO da 'tampa' se AGORA o sinal despencou depois dela (fim de nota longa); senao 0.0."""
        if not self.fim_on or guarda_s is None or t - self.t_aperto < guarda_s:
            return 0.0                                    # a seta-cabeca ainda esta passando pelo sensor
        ini = t - self.fim_jan
        pico = 0.0
        for tt, dd in reversed(self.serie):
            if tt < ini:
                break
            if dd > pico:
                pico = dd
        if pico < self.fim_pico_min or d >= self.fim_queda * pico:
            return 0.0
        # nivel normal ("corpo") da barra: mediana do que veio ANTES da janela e DEPOIS da cabeca
        corpo = [dd for tt, dd in self.serie if self.t_aperto + guarda_s - self.fim_jan <= tt < ini]
        if len(corpo) < 3:
            return 0.0
        return pico if pico >= self.fim_corpo * float(np.median(corpo)) else 0.0

    def _detectar_hold_seguido(self, t, d):
        """Reconhece outra cabeca dentro de um HOLD sem esperar a barra sumir.

        A primeira elevacao (cabeca do HOLD atual) e consumida como referencia.
        Somente um segundo pulso, separado pelo nivel do corpo ainda visivel,
        gera a transicao. Nao usa guarda_s: essa protecao do fim de barra podia
        atrasar a procura por mais que o intervalo entre duas cabecas.
        """
        if not self.hold_seq_on or t - self.t_aperto < max(0.060, self.min_s):
            return False

        cand = self.hold_seq_candidate
        if cand is None:
            # Baseline somente com amostras anteriores ao quadro atual.
            t_min = t - self.hold_seq_window_s
            corpo = [dd for tt, dd in self.serie[:-1] if t_min <= tt < t]
            if len(corpo) < 3:
                return False
            base = float(np.median(corpo))
            # A segunda cabeca precisa exceder o limiar de nota por margem, e nao apenas
            # oscilar alguns pontos acima do corpo de uma barra longa.
            limiar = max(self.on + 12.0, base + self.hold_seq_delta, base * self.hold_seq_ratio)
            if len(self.serie) < 2:
                return False
            t0, d0 = self.serie[-2]
            if d0 < limiar <= d:
                frac = (limiar - d0) / max(1e-6, d - d0)
                t_inicio = t0 + (t - t0) * min(1.0, max(0.0, frac))
                self.hold_seq_candidate = {
                    "inicio": t_inicio, "base": base, "pico": float(d),
                    "queda_desde": None, "inicio_seen": self.hold_seq_initial_seen,
                }
            return False

        if d > cand["pico"]:
            cand["pico"] = float(d)

        # O sinal deve voltar para perto do corpo, mas o corpo precisa continuar
        # acima do limiar de desligar. Assim nao confundimos com o fim do HOLD.
        amplitude = max(0.0, cand["pico"] - cand["base"])
        limiar_queda = cand["base"] + amplitude * 0.55
        pico_valido = (cand["pico"] >= max(self.hold_seq_peak_min, cand["base"] * self.hold_seq_ratio)
                       and amplitude >= max(self.hold_seq_delta, cand["base"] * 0.40))
        caiu = d <= limiar_queda

        if cand["queda_desde"] is None:
            if caiu:
                dur_pulso = t - cand["inicio"]
                if (not pico_valido or d < self.off or dur_pulso < self.hold_seq_pulse_min_s):
                    self.hold_seq_candidate = None
                else:
                    cand["queda_desde"] = t
            elif t - cand["inicio"] > 0.35:
                self.hold_seq_candidate = None
            return False

        # Se o corpo desaparece ou o pico reaparece, era fim/ruido, nao cabeca nova.
        if d < self.off or d > limiar_queda:
            self.hold_seq_candidate = None
            return False
        if t - cand["queda_desde"] < self.hold_seq_confirm_s:
            return False

        t_nova = float(cand["inicio"])
        # A primeira cabeca apenas ensina o nivel do corpo. Nao gera um segundo toque.
        if not self.hold_seq_initial_seen:
            self.hold_seq_initial_seen = True
            self.hold_seq_candidate = None
            return False

        self.dur_ultima = max(0.0, t_nova - self.t_aperto)
        self.confirmacao_usada_s = self.hold_seq_confirm_s
        self.t_evento = t_nova
        self.t_borda = t_nova
        self.motivo = "hold_seguido"
        self.t_aperto = t_nova
        self.abaixo_desde = None
        self.degrau_desde = None
        self.degrau_pico = 0.0
        # Mantem amostras suficientes para o proximo fim de barra.
        self.serie = [(tt, dd) for tt, dd in self.serie if tt >= t_nova - max(self.borda_max, self.fim_jan)]
        self.hold_seq_candidate = None
        self.hold_seq_initial_seen = True
        self.rastro_ate = 0.0
        return True

    def atualizar(self, t, d, guarda_s=None, modo_roxo=False):
        """Devolve 'apertar', 'soltar' ou None. guarda_s = tempo que a cabeca leva para passar pelo sensor."""
        if self.tecla == "a":
            self.off = self.off_a_roxo if modo_roxo else self.off_a_normal
            if t - self.t_aperto >= self.hold_conf_apos:
                self.hold_conf_s = self.hold_conf_a_roxo if modo_roxo else self.hold_conf_a_normal
                self.fim_conf = max(self.fim_conf_base, self.hold_conf_s)
            else:
                self.hold_conf_s = float(self.hold_conf_s)
                self.fim_conf = self.fim_conf_base
        else:
            self.off = self.off_base
        if self.t_prev is not None and 0 < t - self.t_prev < 0.5:
            self.dt_ultimo = t - self.t_prev
            self.dt_ema += 0.08 * (self.dt_ultimo - self.dt_ema)
        self.t_prev = t
        if self.estado == self.LIVRE:
            self.recentes.append((t, d))
            if d < self.off:
                self.armada = True
            elif d > self.on:
                if not self.armada:
                    # rastro do fim da barra: so uma nota NOVA (sinal bem mais forte) volta a apertar
                    if t < self.rastro_ate and d > self.rastro_lim:
                        self.armada = True
                    else:
                        return None
                if t < self.livre_a_partir:
                    self.armada = False        # brilho durante a recarga = efeito, nao nota
                    return None
                self.estado = self.ATIVA
                self.t_aperto = t
                self.t_borda = inicio_da_subida(list(self.recentes), self.borda_lo, self.borda_max)
                self.abaixo_desde = None
                self.serie = [(t, d)]
                self.rastro_ate = 0.0
                self.degrau_desde = None
                # A primeira cabeca do HOLD atual e referencia, nao uma repeticao.
                self.hold_seq_initial_seen = False
                self.hold_seq_candidate = {
                    "inicio": self.t_borda if self.t_borda else t,
                    "base": max(0.0, float(d) * 0.20),
                    "pico": float(d), "queda_desde": None, "inicio_seen": False,
                } if self.hold_seq_on else None
                return "apertar"
            return None

        # ATIVA
        self.serie.append((t, d))
        if len(self.serie) > 6000:
            del self.serie[:1000]
        if t - self.t_aperto >= self.min_s:
            if self._detectar_hold_seguido(t, d):
                return "hold_seguido"
            if self.degrau_desde is None and self.hold_seq_candidate is None:
                pico = self._degrau(t, d, guarda_s)       # 1o quadro baixo?
                if pico:
                    self.degrau_desde, self.degrau_pico = t, pico
            elif d >= self.fim_queda * self.degrau_pico:
                self.degrau_desde = None                  # voltou a subir: foi so uma leitura ruidosa
            conf_fim = self.fim_conf
            if self.antecipado and t - self.t_aperto >= self.hold_conf_apos:
                intervalo = min(0.035, max(self.dt_ema, self.dt_ultimo))
                conf_fim = max(conf_fim, self.hold_conf_s, min(0.040, intervalo * 1.15))
            if self.degrau_desde is not None and t - self.degrau_desde >= conf_fim:
                self.confirmacao_usada_s = conf_fim
                self.dur_ultima = self.degrau_desde - self.t_aperto
                self.estado = self.LIVRE
                self.t_soltou = t
                self.t_evento = self.degrau_desde      # instante inicial detectado do fim da barra
                if self.tecla == "a" and modo_roxo and self.dur_ultima >= self.hold_min:
                    self.t_evento += self.hold_evento_a_roxo_s
                self.livre_a_partir = 0.0
                self.armada = False                    # o rastro (d ainda alto) NAO pode virar nota nova
                self.rastro_ate = t + self.rastro_s
                self.motivo = "fim"
                self.degrau_desde = None
                return "soltar"
        if d >= self.off:
            self.abaixo_desde = None
            return None
        if self.abaixo_desde is None:
            self.abaixo_desde = t
        # v6: nota que ja esta apertada ha tempo (longa) exige uma confirmacao curta: 1 quadro piscando no meio da barra
        # nao solta a tecla. O instante da soltura continua sendo o 1o quadro baixo (abaixo_desde).
        # (so com leitura rapida, >= 100 quadros/s: com 60 fps um quadro ja e 16 ms e a confirmacao juntaria notas coladas)
        if self.antecipado and t - self.t_aperto >= self.hold_conf_apos:
            # Debounce adaptativo: exige mais de uma amostra quando o FPS cai.
            # A confirmacao nao e somada ao horario do evento (t_evento continua no 1o quadro baixo).
            intervalo = min(0.035, max(self.dt_ema, self.dt_ultimo))
            conf = max(self.hold_conf_s, min(0.040, intervalo * 1.15))
        else:
            conf = self.soltar_s
        if t - self.abaixo_desde >= conf and t - self.t_aperto >= self.min_s:
            self.confirmacao_usada_s = conf
            self.dur_ultima = self.abaixo_desde - self.t_aperto
            self.estado = self.LIVRE
            self.t_soltou = t
            self.livre_a_partir = t + (self.rec_hold if self.dur_ultima >= self.hold_min else self.rec_toque)
            self.armada = True
            self.t_evento = self.abaixo_desde
            if self.tecla == "a" and modo_roxo and self.dur_ultima >= self.hold_min:
                self.t_evento += self.hold_evento_a_roxo_s
            # v6: queda brusca depois da "tampa" (ou barra que some de uma vez) = fim exato da nota, nao "sensor vazio" tardio
            self.motivo = "fim" if self.degrau_desde is not None else "vazio"
            self.degrau_desde = None
            return "soltar"
        return None


class Borda:
    """Detector de subida/descida com histerese (so para medir o tempo em que a nota passa por um sensor)."""

    def __init__(self, cfg, tecla=None):
        limiares = cfg.get("limiar_ligar_tecla", {})
        self.on = float(limiares.get(tecla, cfg["limiar_ligar"]))
        self.off = float(cfg["limiar_desligar"])
        self.lo = float(cfg["limiar_borda"])
        self.max_s = cfg["borda_max_ms"] / 1000.0
        self.hist = collections.deque(maxlen=64)
        self.alto = False
        self.t_sobe = 0.0          # v6: instante (interpolado) em que a ponta da seta apareceu neste sensor

    def resetar(self):
        self.alto = False
        self.hist.clear()

    def atualizar(self, d, t=None):
        if t is not None:
            self.hist.append((t, d))
        if not self.alto and d > self.on:
            self.alto = True
            self.t_sobe = inicio_da_subida(list(self.hist), self.lo, self.max_s) if t is not None else 0.0
            return "sobe"
        if self.alto and d < self.off:
            self.alto = False
            return "desce"
        return None


class Velocidade:
    """
    Velocidade da pista (px/s), medida pelo tempo que cada nota leva do sensor 'longe' ao 'perto'.

    A pista NAO e perfeitamente constante: no log, entre 30 s e 35 s todas as colunas mediram ~430-470 px/s e depois
    voltaram para ~533. Por isso (v6):
      - fora de transicao usa a mediana das ultimas 15 notas (3 s) = estavel, sem ruido de quadro;
      - se as ultimas 5 notas (1,2 s) discordam da mediana longa em mais de 'vel_troca_tol', a velocidade MUDOU:
        usa a mediana curta (acompanha a mudanca em 2-3 notas, em vez de ~9);
      - medidas absurdas (casamento errado de notas, ex.: 1100 px/s) sao descartadas pelo 'vel_gate'.
    """

    def __init__(self, cfg):
        self.sep = float(sep_sensores(cfg))
        self.vmin = float(cfg["vel_min_px_s"])
        self.vmax = float(cfg["vel_max_px_s"])
        self.max_viagem = self.sep / self.vmin          # (s) nota mais lenta aceita entre os dois sensores
        self.gate = (float(cfg["vel_gate"][0]), float(cfg["vel_gate"][1]))
        self.tol = float(cfg["vel_troca_tol"])
        self.jan_curta = float(cfg["vel_janela_curta_s"])
        self.jan_longa = float(cfg["vel_janela_longa_s"])
        self.inicial = float(cfg["vel_inicial_px_s"])
        self.amostras = collections.deque(maxlen=40)    # (t, v)
        self.resetar()

    def resetar(self):
        self.amostras.clear()
        self.semente = self.inicial if self.vmin <= self.inicial <= self.vmax else None

    def amostra(self, dt, t):
        if dt <= 0:
            return
        v = self.sep / dt
        if not (self.vmin <= v <= self.vmax):
            return
        m = self.v(t)
        if m and not (self.gate[0] * m <= v <= self.gate[1] * m):
            return                                       # casamento errado de notas / leitura ruim
        self.amostras.append((t, v))

    def v(self, t=None):
        if not self.amostras:
            return self.semente
        lista = list(self.amostras)
        if t is None:
            t = lista[-1][0]
        longa = [v for tt, v in lista if t - tt <= self.jan_longa][-15:]
        curta = [v for tt, v in lista if t - tt <= self.jan_curta][-5:]
        if not longa:
            return float(np.median([v for _, v in lista[-5:]]))
        vl = float(np.median(longa))
        if len(curta) >= 3 and len(longa) >= 5:
            vc = float(np.median(curta))
            if abs(vc - vl) / vl > self.tol:
                return vc                                # a velocidade mudou: acompanha a mudanca
        return vl


class Controle:
    """
    Uma pista inteira (v3):  sensor longe + sensor perto -> maquina de estados -> fila de atraso -> tecla.

    - Cada nota passa primeiro pelo sensor 'longe' e depois pelo 'perto'. O tempo entre os dois da a
      velocidade (Velocidade).
    - A Pista (liga/desliga) decide olhando o sensor 'perto'. Cada 'apertar' e cada 'soltar' entra numa fila
      e so e executado depois de  dist/velocidade  (tempo da nota andar ate a seta fixa), para o toque cair
      no momento certo. O soltar usa o MESMO atraso do apertar da mesma nota (a duracao da nota longa se mantem).
    - A fila garante: tempo minimo apertada e tempo minimo solta entre dois toques seguidos.
    """

    def __init__(self, cfg, vel, tecla=None):
        self.vel = vel
        self.dist = float(cfg["antecipar_y"])           # px do sensor 'perto' ate a seta fixa
        self.com_atraso = self.dist > 0
        self.pista = Pista(cfg, antecipado=self.com_atraso, tecla=tecla)
        self.b_perto = Borda(cfg, tecla=tecla)
        self.b_longe = Borda(cfg, tecla=tecla)
        self.fallback_s = cfg["atraso_ms"] / 1000.0
        self.adiantar_s = cfg["adiantar_ms"] / 1000.0
        self.tecla_s = float(cfg["ajuste_tecla_ms"].get(tecla, 0.0)) / 1000.0 if tecla else 0.0   # so no APERTAR
        self.hold_lead_s = cfg["soltar_vazio_antecip_ms"] / 1000.0
        self.fim_lead_s = cfg["soltar_fim_antecip_ms"] / 1000.0
        self.cabeca_px = float(cfg["cabeca_px"])
        self.fim_jan_s = cfg["fim_janela_ms"] / 1000.0
        self.min_s = cfg["apertar_min_ms"] / 1000.0
        self.gap_s = cfg["gap_min_ms"] / 1000.0
        self.hold_min_s = float(cfg["hold_min_ms"]) / 1000.0
        self.hold_extra_s = 0.0 if tecla == "a" else float(cfg.get("atrasar_soltar_hold_ms", {}).get(tecla, 0.0)) / 1000.0
        self.hold_seq_pre_release_s = float(cfg.get("hold_seguido_soltar_antes_ms", 9.0)) / 1000.0
        self.resetar()

    def resetar(self):
        self.pista.resetar()
        self.b_perto.resetar()
        self.b_longe.resetar()
        self.subidas_longe = collections.deque()
        self.agenda = collections.deque()               # (t_executar, acao, info)
        self.atraso_atual = 0.0
        self.atraso_provisorio = False
        self.t_ap = -1e9                                # instante (agendado) do ultimo apertar
        self.t_so = -1e9                                # instante (agendado) do ultimo soltar
        self.virtual_apertada = False
        self.ultimo_soltar_hold = False  # classifica a nota anterior para o GAP adaptativo
        self.hold_seq_release_exec_t = None  # instante real em que a soltura foi enviada

    @property
    def apertada(self):
        return self.pista.apertada

    def _agendar(self, t_exec, acao, info):
        if acao == "apertar":
            # GAP 0 so na retomada imediata depois de um HOLD real.
            # Notas comuns continuam respeitando gap_min_ms (2 ms por padrao).
            intervalo = t_exec - self.t_so
            gap = self.gap_s
            if self.ultimo_soltar_hold and -0.035 <= intervalo <= 0.035:
                gap = 0.0
                info += " | GAP adaptativo HOLD->seguida: 0ms"
            self.ultimo_soltar_hold = False
            t_exec = max(t_exec, self.t_so + gap)
            self.t_ap = t_exec
        else:
            t_exec = max(t_exec, self.t_ap + self.min_s)
            self.t_so = t_exec
            self.ultimo_soltar_hold = (self.pista.dur_ultima >= self.hold_min_s)
        self.agenda.append((t_exec, acao, info))

    def atualizar(self, t, d_perto, d_longe, modo_roxo=False):
        """Processa uma leitura. Chame vencidos(t) depois para obter as teclas a executar agora."""
        # 1) mede a velocidade: nota passou pelo 'longe' e agora chega no 'perto'
        if self.com_atraso:
            if self.b_longe.atualizar(d_longe, t) == "sobe":
                self.subidas_longe.append(self.b_longe.t_sobe)       # v6: instante em que a ponta apareceu
            if self.b_perto.atualizar(d_perto, t) == "sobe":
                tp = self.b_perto.t_sobe
                while self.subidas_longe and tp - self.subidas_longe[0] > self.vel.max_viagem:
                    self.subidas_longe.popleft()        # nota que nunca chegou no 'perto' (leitura ruim)
                if self.subidas_longe:
                    self.vel.amostra(tp - self.subidas_longe.popleft(), t)

        # 2) liga/desliga pelo sensor 'perto'
        #    guarda = tempo que a seta-cabeca leva para passar pelo sensor (so depois disso se procura o degrau do fim)
        v_now = self.vel.v(t) if self.com_atraso else None
        guarda = (self.cabeca_px / v_now + self.fim_jan_s + 0.03) if v_now else 0.45
        ev = self.pista.atualizar(t, d_perto, guarda, modo_roxo=modo_roxo)
        if ev == "apertar":
            v = v_now
            if self.com_atraso:
                self.atraso_atual = max(0.0, (self.dist / v if v else self.fallback_s) - self.adiantar_s - self.tecla_s)
                self.atraso_provisorio = not v      # 1a nota: ainda sem velocidade medida
            else:
                self.atraso_atual = 0.0
            tb = self.pista.t_borda if self.pista.t_borda else t
            info = (f"d={d_perto:.0f} atraso={1000 * self.atraso_atual:.0f}ms" + (f" v={v:.0f}px/s" if v else " v=?")
                    + f" rampa={1000 * (t - tb):.0f}ms")
            self._agendar(max(t, tb + self.atraso_atual), "apertar", info)
        elif ev == "hold_seguido":
            # Libera o HOLD anterior alguns ms ANTES do novo aperto. Os dois
            # instantes sao calculados para a chegada ao receptor, nao para o sensor.
            v = v_now
            if self.com_atraso:
                self.atraso_atual = max(0.0, (self.dist / v if v else self.fallback_s) - self.adiantar_s - self.tecla_s)
                self.atraso_provisorio = not v
            else:
                self.atraso_atual = 0.0
            tb = self.pista.t_borda if self.pista.t_borda else t
            t_apertar_novo = max(t + self.hold_seq_pre_release_s + 0.005, tb + self.atraso_atual)
            t_soltar_antigo = t_apertar_novo - self.hold_seq_pre_release_s
            info = (f"HOLD duplo confirmado: pico/contraste validado d={d_perto:.0f}"
                    + f" | HOLD anterior={1000 * self.pista.dur_ultima:.0f}ms"
                    + f" | soltura antecipada={1000 * self.hold_seq_pre_release_s:.0f}ms"
                    + f" | confirmacao={1000 * self.pista.confirmacao_usada_s:.0f}ms")
            self._agendar(t_soltar_antigo, "soltar", info + " | soltar primeiro HOLD")
            self._agendar(t_apertar_novo, "apertar", info + " | apertar segundo HOLD")
        elif ev == "soltar":
            if self.pista.motivo == "fim":
                # degrau do fim da barra: a ponta da barra passou pelo sensor AGORA -> chega na seta fixa daqui a 'atraso'
                lead = self.fim_lead_s
                como = "fim da barra"
            else:
                # sensor vazio (reserva): chegou atrasado por causa do rastro -> antecipa
                lead = self.hold_lead_s if self.pista.dur_ultima >= 0.4 else 0.0
                como = "sensor vazio"
            dur_nota = self.pista.dur_ultima
            eh_hold = dur_nota >= self.hold_min_s
            margem_hold = self.hold_extra_s if eh_hold else 0.0
            info = (f"d={d_perto:.0f} ficou {1000 * dur_nota:.0f}ms ({como})"
                    + f" | confirma={1000 * self.pista.confirmacao_usada_s:.0f}ms"
                    + f" | quadro={1000 * self.pista.dt_ultimo:.0f}ms")
            if margem_hold:
                info += f" | margem HOLD +{1000 * margem_hold:.0f}ms"
            atraso = self.atraso_atual + self.tecla_s       # a soltura nao leva o ajuste por tecla
            if v_now:   # usa a velocidade atual da pista
                atraso = max(0.0, self.dist / v_now - self.adiantar_s)
            # A margem extra e aplicada somente a notas longas (HOLD), nunca a toques curtos.
            self._agendar(self.pista.t_evento + atraso - lead + margem_hold, "soltar", info)
        return ev

    def vencidos(self, t):
        """Devolve acoes vencidas, respeitando o intervalo real do HOLD duplo."""
        out = []
        while self.agenda and self.agenda[0][0] <= t:
            _, acao, info = self.agenda[0]
            # Se soltura e novo aperto vencerem no mesmo quadro, nao os envia juntos.
            # Espera o intervalo configurado desde que o release foi efetivamente despachado.
            if ("apertar segundo HOLD" in info
                    and self.hold_seq_release_exec_t is not None
                    and t - self.hold_seq_release_exec_t < self.hold_seq_pre_release_s):
                break
            self.agenda.popleft()
            out.append((acao, info))
            if "soltar primeiro HOLD" in info:
                self.hold_seq_release_exec_t = t
            elif "apertar segundo HOLD" in info:
                self.hold_seq_release_exec_t = None
        return out


# ----------------------------------------------------------------------------------------
# CONTADOR / EXECUCAO
# ----------------------------------------------------------------------------------------
def contar_ultimo_segundo(toques, agora):
    n = 0
    for t in reversed(toques):
        if agora - t <= 1.0:
            n += 1
        else:
            break
    return n


def salvar_diag(pasta, teclas, linhas, eventos):
    carimbo = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    csv = os.path.join(pasta, f"diag_{carimbo}.csv")
    txt = os.path.join(pasta, f"diag_eventos_{carimbo}.txt")
    try:
        with open(csv, "w", encoding="utf-8") as f:
            cab = (["t_ms"] + [f"d_{k}" for k in teclas] + [f"dlongo_{k}" for k in teclas]
                   + [f"est_{k}" for k in teclas] + [f"seg_{k}" for k in teclas]
                   + ["dt_quadro_ms", "indice_roxo", "modo_roxo", "holds_ativos"]
                   + [f"hold_ativo_ms_{k}" for k in teclas]
                   + [f"abaixo_ms_{k}" for k in teclas]
                   + [f"hold_conf_ms_{k}" for k in teclas]
                   + [f"fila_pendente_{k}" for k in teclas])
            f.write(";".join(cab) + "\n")
            for lin in linhas:
                f.write(";".join(str(v) for v in lin) + "\n")
        with open(txt, "w", encoding="utf-8") as f:
            f.write("\n".join(eventos) + "\n")
        print(f"Diagnostico salvo: {os.path.basename(csv)} e {os.path.basename(txt)}")
    except Exception as e:
        print(f"(nao consegui salvar o diagnostico: {e})")


def rodar(cfg, seco, diag):
    kb = Controller()
    flags = {"stop": False, "recal": False}

    def ao_apertar(tecla):
        if tecla == Key.f8:
            flags["stop"] = True
            return False
        if tecla == Key.f7:
            flags["recal"] = True

    Listener(on_press=ao_apertar).start()

    janela = cfg["janela_tpm_s"]
    lateral = cfg["referencia"] == "lateral"
    teclas = list(cfg["teclas_x"].keys())
    vel = Velocidade(cfg)
    pistas = {k: Controle(cfg, vel, k) for k in teclas}
    fisica = {k: False for k in teclas}               # estado REAL da tecla (depois do atraso)

    def tecla_apertar(k):
        fisica[k] = True
        if not seco:
            kb.press(k)

    def tecla_soltar(k):
        fisica[k] = False
        if not seco:
            kb.release(k)

    with mss.mss() as sct:
        geo = preparar(cfg, sct)
        print(f"Monitor lido: {geo.mon['width']}x{geo.mon['height']}   |   referencia: {cfg['referencia']}   |   "
              f"sensor {cfg['antecipar_y']}px abaixo da seta")
        if seco:
            print("MODO SECO: so leitura e contagem, nenhuma tecla sera apertada.")
        if diag:
            print("MODO DIAGNOSTICO v7.2.3.2: gravando sensores, HOLDs ativos, debounces, filas, intervalo de quadro e indice roxo (F8 salva).")
        print("Deixe o jogo na tela da musica, com a pista LIMPA (sem notas).")
        for i in (3, 2, 1):
            print(f"  calibrando em {i}...", end="\r", flush=True)
            time.sleep(1)
        base_p, base_l = calibrar_base(sct, geo, lateral)
        print("Pronto! Inicie a musica.  F7 = recalibrar | F8 = parar            \n")

        toques = collections.deque()           # instantes dos toques (janela do TPM)
        por_tecla = {k: 0 for k in teclas}
        total = 0
        primeiro = ultimo = None
        pico_tpm = 0.0
        pico_1s = 0
        ultimo_print = 0.0
        quadros = 0
        quadros_print = 0
        t_inicio = time.perf_counter()
        linhas, eventos = [], []
        modo_roxo = False
        modo_roxo_abaixo_desde = None
        t_quadro_anterior = None

        while not flags["stop"]:
            if flags["recal"]:
                flags["recal"] = False
                for k in teclas:
                    if fisica[k]:
                        tecla_soltar(k)
                    pistas[k].resetar()
                vel.resetar()
                print("\nRecalibrando...                                          ")
                base_p, base_l = calibrar_base(sct, geo, lateral)
                print("Recalibrado.\n")

            inicio_captura = time.perf_counter()
            cols_p, cols_l = ler_colunas(sct, geo)
            fim_captura = time.perf_counter()
            # O quadro representa aproximadamente o meio do intervalo de captura.
            agora = (inicio_captura + fim_captura) / 2.0
            dt_quadro_ms = 0.0 if t_quadro_anterior is None else max(0.0, (agora - t_quadro_anterior) * 1000.0)
            t_quadro_anterior = agora
            quadros += 1
            d, d_est = calcular(leituras(cols_p, geo), base_p, lateral)
            dl, _ = calcular(leituras(cols_l, geo), base_l, lateral)

            # Detecta a mudanca global para o cenario roxo (captura MSS em BGR).
            # Histerese evita alternar o modo por pequenas oscilacoes de cor/quadro.
            indice_roxo = min(float(np.mean(cols_p[:, 0])), float(np.mean(cols_p[:, 2]))) - float(np.mean(cols_p[:, 1]))
            if not modo_roxo and indice_roxo >= cfg["modo_roxo_entrada"]:
                modo_roxo = True
                modo_roxo_abaixo_desde = None
                print("Cenario roxo detectado: HOLD A protegido; saida exige cor normal sustentada.")
            elif modo_roxo:
                if indice_roxo <= cfg["modo_roxo_saida"]:
                    if modo_roxo_abaixo_desde is None:
                        modo_roxo_abaixo_desde = agora
                    elif agora - modo_roxo_abaixo_desde >= float(cfg.get("modo_roxo_saida_confirma_ms", 350)) / 1000.0:
                        modo_roxo = False
                        modo_roxo_abaixo_desde = None
                        print("Cenario normal confirmado: sensibilidade padrao restaurada.")
                else:
                    modo_roxo_abaixo_desde = None
            if modo_roxo:
                fator_roxo = float(cfg["modo_roxo_fator"])
                d = {k: v * fator_roxo for k, v in d.items()}
                dl = {k: v * fator_roxo for k, v in dl.items()}

            for k in teclas:
                p = pistas[k]
                p.atualizar(agora, d[k], dl[k], modo_roxo=modo_roxo)
                for acao, info in p.vencidos(time.perf_counter()):  # executa vencidos sem esperar outro quadro
                    if acao == "apertar":
                        tecla_apertar(k)
                        toques.append(agora)
                        por_tecla[k] += 1
                        total += 1
                        ultimo = agora
                        if primeiro is None:
                            primeiro = agora
                        pico_1s = max(pico_1s, contar_ultimo_segundo(toques, agora))
                        if diag:
                            eventos.append(f"t={agora - t_inicio:8.3f}s  {k.upper()}  APERTAR  {info}")
                    else:
                        tecla_soltar(k)
                        if diag:
                            eventos.append(f"t={agora - t_inicio:8.3f}s  {k.upper()}  SOLTAR   {info}")

            if diag and len(linhas) < 800000:
                linhas.append([int((agora - t_inicio) * 1000)]
                              + [int(round(d[k])) for k in teclas]
                              + [int(round(dl[k])) for k in teclas]
                              + [int(round(d_est[k])) for k in teclas]
                              + [1 if fisica[k] else 0 for k in teclas]
                              + [round(dt_quadro_ms, 2), round(indice_roxo, 2), int(modo_roxo),
                                 sum(1 for k in teclas if pistas[k].pista.apertada)]
                              + [round((agora - pistas[k].pista.t_aperto) * 1000.0, 2)
                                 if pistas[k].pista.apertada else 0.0 for k in teclas]
                              + [round((agora - pistas[k].pista.abaixo_desde) * 1000.0, 2)
                                 if pistas[k].pista.apertada and pistas[k].pista.abaixo_desde is not None else 0.0
                                 for k in teclas]
                              + [round(pistas[k].pista.hold_conf_s * 1000.0, 2) for k in teclas]
                              + [len(pistas[k].agenda) for k in teclas])

            # ---------- contador de TPM ----------
            while toques and agora - toques[0] > janela:
                toques.popleft()
            if primeiro is not None and agora - ultimo_print > 0.25:
                jan = max(1.0, min(janela, agora - primeiro))
                tpm_rt = len(toques) / jan * 60
                pico_tpm = max(pico_tpm, tpm_rt)
                tpm_med = total / max(1.0, ultimo - primeiro) * 60
                fps = (quadros - quadros_print) / max(0.001, agora - ultimo_print) if ultimo_print else 0
                quadros_print = quadros
                v = vel.v(agora)
                vtxt = f" | pista {v:5.0f}px/s" if v else ""
                linha = (f"TPM({janela}s): {tpm_rt:5.0f} | Media: {tpm_med:5.0f} | "
                         f"Pico: {pico_tpm:5.0f} | Pico 1s: {pico_1s:2d}/s | Teclas: {total:5d} | {fps:4.0f} fps{vtxt}")
                print("\r" + linha, end="", flush=True)
                ultimo_print = agora

        for k in teclas:
            if fisica[k]:
                tecla_soltar(k)

    # ---------- resumo ----------
    print("\n\nEncerrado.")
    fps_med = quadros / max(0.001, time.perf_counter() - t_inicio)
    if total:
        dur = max(1.0, ultimo - primeiro)
        resumo = [
            f"Data: {datetime.datetime.now():%d/%m/%Y %H:%M:%S}" + ("  (modo seco)" if seco else ""),
            f"Duracao (1o ao ultimo toque): {dur:.1f} s",
            f"Total de teclas: {total}  ->  " + "  ".join(f"{k.upper()}={por_tecla[k]}" for k in teclas),
            f"TPM medio: {total / dur * 60:.0f}",
            f"TPM pico (janela de {janela}s): {pico_tpm:.0f}",
            f"Pico em 1 s: {pico_1s} teclas/s  (= {pico_1s * 60} TPM instantaneo)",
            f"Velocidade de leitura: {fps_med:.0f} quadros/s",
            "-" * 50,
        ]
        print("\n".join(resumo))
        try:
            with open(os.path.join(pasta_do_programa(), "resultados_tpm.txt"), "a", encoding="utf-8") as f:
                f.write("\n".join(resumo) + "\n")
            print("Resumo salvo em resultados_tpm.txt")
        except Exception:
            pass
    else:
        print("Nenhuma tecla foi detectada. Rode com --calibrar para conferir as posicoes.")
    if diag:
        salvar_diag(pasta_do_programa(), teclas, linhas, eventos)


def main():
    cfg = carregar_config()
    if "--calibrar" in sys.argv:
        calibrar_imagem(cfg)
    else:
        rodar(cfg, seco="--seco" in sys.argv, diag="--diag" in sys.argv)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("\nOcorreu um erro:\n")
        traceback.print_exc()
    if getattr(sys, "frozen", False) or os.name == "nt":
        input("\nPressione Enter para fechar...")
