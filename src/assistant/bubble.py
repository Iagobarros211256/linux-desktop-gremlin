"""Geometria do balão de fala: onde ele fica e o desenho dele.

posicionar() é pura (só números) para poder ser testada sem tela. O
balão fica em cima da cabeça do Gremlin com a cauda apontando para
ela; se não couber em cima (Gremlin no topo da tela), vai para baixo
com a cauda para cima. Na horizontal ele não sai da tela, e a cauda
corre ao longo da borda para continuar apontando para o Gremlin.
"""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QImage, QPainterPath

RAIO = 20  # canto do corpo do balão
BORDA = 3.5  # espessura do contorno de "tinta"
CAUDA_ALTURA = 30
CAUDA_LARGURA = 42
MARGEM_TELA = 6  # o balão nunca encosta na borda da tela
# Quanto a ponta da cauda invade o retângulo do Gremlin quando não dá
# para medir o sprite (ver medir_encaixe). Era o valor fixo, calibrado à
# mão no iago-gremlin.
SOBREPOSICAO = 18
# Quanto a ponta entra no desenho depois de achar a cabeça: sem isso
# sobra uma fresta de antialias e a cauda parece flutuar. Com 3 a
# medição devolve os mesmos 18 da calibração à mão.
ENCOSTO = 3
FAIXA_CAUDA = 6  # meia-largura da faixa medida, no centro do quadro (onde a ponta aponta)
LIMIAR_ALFA = 40  # pixel com alfa acima disso conta como desenho
AMOSTRAS_IDLE = 24  # quantos quadros do Idle olhar (a cabeça sobe e desce)


@dataclass(frozen=True)
class Encaixe:
    """Quanto a ponta da cauda entra no retângulo do Gremlin.

    `cima` para o balão acima da cabeça, `baixo` para o balão embaixo
    dos pés. Cada sprite tem um respiro transparente diferente em volta
    do personagem: com um valor só, a cauda encostava num e flutuava
    60 px acima de outro.
    """

    cima: int
    baixo: int


ENCAIXE_PADRAO = Encaixe(SOBREPOSICAO, SOBREPOSICAO)


def medir_encaixe(sheet: QImage, largura: int, altura: int, colunas: int,
                  quadros: int) -> Encaixe:
    """Mede, na folha do Idle, onde a cauda deve encostar.

    Olha só a faixa central do quadro (a cauda aponta para o centro do
    Gremlin) e pega, entre os quadros amostrados, a cabeça mais alta e o
    pé mais baixo. Assim a ponta nunca entra no desenho, mesmo quando a
    animação mexe a cabeça. Folha vazia, quadro sem desenho no centro ou
    dados que não batem: devolve ENCAIXE_PADRAO.
    """
    if sheet.isNull() or largura <= 0 or altura <= 0 or colunas <= 0 or quadros <= 0:
        return ENCAIXE_PADRAO
    img = sheet.convertToFormat(QImage.Format.Format_ARGB32)
    x0 = max(0, largura // 2 - FAIXA_CAUDA)
    x1 = min(largura, largura // 2 + FAIXA_CAUDA)

    def tem_desenho(fx: int, y: int) -> bool:
        return any((img.pixel(fx + x, y) >> 24) > LIMIAR_ALFA for x in range(x0, x1))

    topo, base = None, None
    passo = max(1, quadros // AMOSTRAS_IDLE)
    for i in range(0, quadros, passo):
        fx, fy = (i % colunas) * largura, (i // colunas) * altura
        if fx + largura > img.width() or fy + altura > img.height():
            break
        y = next((y for y in range(altura) if tem_desenho(fx, fy + y)), None)
        if y is None:
            continue  # quadro sem nada no centro
        topo = y if topo is None else min(topo, y)
        y = next(y for y in range(altura - 1, -1, -1) if tem_desenho(fx, fy + y))
        base = y if base is None else max(base, y)

    if topo is None:
        return ENCAIXE_PADRAO
    return Encaixe(cima=topo + ENCOSTO, baixo=(altura - 1 - base) + ENCOSTO)


@dataclass(frozen=True)
class Posicao:
    x: int
    y: int
    cauda_x: int  # x da ponta da cauda, relativo ao balão
    cauda_embaixo: bool  # True = balão acima do Gremlin


def posicionar(largura: int, altura: int, alvo: tuple[int, int, int, int],
               tela: tuple[int, int, int, int],
               encaixe: Encaixe = ENCAIXE_PADRAO) -> Posicao:
    """alvo e tela são (x, y, largura, altura) em coordenadas globais."""
    ax, ay, aw, ah = alvo
    tx, ty, tw, th = tela
    ponta_x = ax + aw // 2

    topo_tela = ty + MARGEM_TELA
    base_tela = ty + th - MARGEM_TELA
    y_acima = ay + encaixe.cima - altura  # ponta da cauda encosta na cabeça
    y_abaixo = ay + ah - encaixe.baixo  # ponta da cauda encosta nos pés

    if y_acima >= topo_tela:
        y, cauda_embaixo = y_acima, True
    elif y_abaixo + altura <= base_tela:
        y, cauda_embaixo = y_abaixo, False
    elif (ay - topo_tela) >= (base_tela - (ay + ah)):
        # Não cabe em lugar nenhum (balão alto, tela baixa): fica do lado
        # com mais espaço, preso na borda. Cobre no máximo o topo da
        # cabeça, em vez de cair por cima do Gremlin inteiro.
        y, cauda_embaixo = topo_tela, True
    else:
        y, cauda_embaixo = base_tela - altura, False

    x = ponta_x - largura // 2
    x = max(tx + MARGEM_TELA, min(x, tx + tw - largura - MARGEM_TELA))

    # A cauda não pode sair do trecho reto da borda (fora dos cantos).
    # (+16: a base da cauda é deslocada para a esquerda da ponta)
    limite = RAIO + CAUDA_LARGURA // 2 + 16
    cauda_x = max(limite, min(ponta_x - x, largura - limite))
    return Posicao(x, y, cauda_x, cauda_embaixo)


def caminho_balao(largura: float, altura: float, cauda_x: float,
                  cauda_embaixo: bool) -> QPainterPath:
    """Contorno do balão: corpo arredondado + cauda, como uma peça só."""
    m = BORDA / 2 + 0.5  # o traço fica inteiro dentro da janela
    topo = m if cauda_embaixo else m + CAUDA_ALTURA
    corpo = QRectF(m, topo, largura - 2 * m, altura - 2 * m - CAUDA_ALTURA)

    caminho = QPainterPath()
    caminho.addRoundedRect(corpo, RAIO, RAIO)

    # Cauda de quadrinho: a base fica deslocada para a esquerda da ponta
    # e os dois lados são curvas que se cruzam na ponta, como um traço
    # de pincel. Um triângulo reto pareceria tooltip, não fala.
    desvio = 16
    base_esq = cauda_x - CAUDA_LARGURA / 2 - desvio
    base_dir = cauda_x + CAUDA_LARGURA / 2 - desvio
    if cauda_embaixo:
        base_y, ponta = corpo.bottom() - 3, QPointF(cauda_x, altura - m)
    else:
        base_y, ponta = corpo.top() + 3, QPointF(cauda_x, m)
    meio_y = base_y + (ponta.y() - base_y) * 0.6

    cauda = QPainterPath(QPointF(base_esq, base_y))
    cauda.quadTo(QPointF(base_esq + 4, meio_y), ponta)          # lado de fora, bojudo
    cauda.quadTo(QPointF(base_dir - 4, meio_y), QPointF(base_dir, base_y))  # lado de dentro
    cauda.closeSubpath()

    return caminho.united(cauda).simplified()
