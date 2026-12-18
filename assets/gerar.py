"""Gera os três cartões do perfil, um por projeto.

Uso: python assets/gerar.py
"""

from pathlib import Path
from statistics import median

SAIDA = Path(__file__).resolve().parent
FONTE = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
CARD, PAINEL, BORDA, GRADE = "#161b22", "#0f141b", "#30363d", "#21262d"
TINTA, SUAVE, NEUTRO = "#e6edf3", "#9198a1", "#484f58"
AZUL, VERDE, VIOLETA = "#3987e5", "#2bb37f", "#9a8cf0"
LARGURA, ALTURA = 270, 456

# Vendas (base de exemplo AdventureWorks): participação na receita líquida, em %.
CATEGORIAS = [("Bikes", 86.2, AZUL), ("Components", 10.7, "#9cc6f5"), ("Outras", 3.1, NEUTRO)]
# Pedágios (ANTT, 2025): praças físicas e passagens (milhões) das 22 concessionárias com
# 12 meses de dados, sem os registros de free flow.
PONTOS = [(1, 28.67), (5, 68.95), (4, 48.24), (7, 60.39), (11, 88.57), (6, 47.38), (5, 29.07),
          (3, 16.98), (5, 25.73), (7, 31.96), (6, 25.95), (12, 40.51), (9, 30.26), (11, 36.39),
          (8, 23.43), (4, 11.51), (5, 13.18), (5, 12.99), (9, 19.02), (9, 18.67), (7, 14.48),
          (3, 4.41)]
ROTULADOS = {(1, 28.67): ("Ponte", -6, "start"), (11, 88.57): ("RIOSP", -8, "end")}
# Censo da Educação Superior 2018: instituições por região.
REGIOES = [("Sudeste", 1126), ("Nordeste", 566), ("Sul", 414), ("Centro-Oeste", 258), ("Norte", 173)]


def br(valor: float, casas: int = 1) -> str:
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def texto(x, y, conteudo, tamanho=11.5, cor=TINTA, peso=400, ancora="start", extra="") -> str:
    return (f'<text x="{x}" y="{y}" font-size="{tamanho}" fill="{cor}" font-weight="{peso}" '
            f'text-anchor="{ancora}" {extra}>{conteudo}</text>')


def retangulo(x, y, largura, altura, cor, raio=0, extra="") -> str:
    return f'<rect x="{x}" y="{y}" width="{largura}" height="{altura}" rx="{raio}" fill="{cor}" {extra}/>'


def rosca(cor: str) -> list[str]:
    partes, inicio = [], 0.0
    for _, valor, tom in CATEGORIAS:
        partes.append(f'<circle cx="80" cy="240" r="46" fill="none" stroke="{tom}" stroke-width="15" '
                      f'pathLength="100" stroke-dasharray="{valor - 0.8:.1f} {100 - valor + 0.8:.1f}" '
                      f'stroke-dashoffset="{-inicio:.1f}" transform="rotate(-90 80 240)"/>')
        inicio += valor
    partes += [texto(80, 242, "86%", 21, TINTA, 700, "middle"),
               texto(80, 257, "Bikes", 10.5, SUAVE, ancora="middle")]
    for i, (nome, valor, tom) in enumerate(CATEGORIAS):
        y = 209 + i * 32
        partes += [retangulo(152, y - 8, 9, 9, tom, 2.5), texto(167, y, nome, 11, SUAVE),
                   texto(167, y + 14, f"{br(valor)}%", 12.5, TINTA, 700)]
    return partes


def dispersao(cor: str) -> list[str]:
    def px(pracas):
        return round(48 + pracas / 13 * 196, 1)

    def py(volume):
        return round(282 - volume / 95 * 88, 1)

    referencia = median(volume / pracas for pracas, volume in PONTOS)
    partes = []
    for v in (0, 40, 80):
        partes += [f'<path d="M48 {py(v)}H244" stroke="{GRADE}"/>',
                   texto(42, py(v) + 3.5, v, 9.5, SUAVE, ancora="end")]
    partes.append(f'<path d="M{px(0)} {py(0)}L{px(13)} {py(referencia * 13)}" stroke="{SUAVE}" '
                  f'stroke-width="1" stroke-dasharray="3 3" fill="none"/>')
    partes.append(texto(244, py(referencia * 13) - 6, "mediana", 9, SUAVE, ancora="end"))
    for pracas, volume in PONTOS:
        acima = volume / pracas > referencia
        partes.append(f'<circle cx="{px(pracas)}" cy="{py(volume)}" r="4" '
                      f'fill="{cor if acima else "#6e7681"}" stroke="{PAINEL}" stroke-width="1.2"/>')
        if (pracas, volume) in ROTULADOS:
            nome, recuo, ancora = ROTULADOS[(pracas, volume)]
            partes.append(texto(px(pracas) + recuo, py(volume) - (0 if ancora == "end" else 9),
                                nome, 10, TINTA, 700, "start" if ancora == "start" else "end"))
    for p in (1, 4, 8, 12):
        partes.append(texto(px(p), 295, p, 9.5, SUAVE, ancora="middle"))
    partes += [f'<circle cx="31" cy="304" r="3.5" fill="{cor}"/>',
               texto(38, 307, "acima da mediana", 9, SUAVE),
               texto(244, 307, "praças físicas", 9, SUAVE, ancora="end"),
               texto(28, 192, "mi", 9, SUAVE)]
    return partes


def barras(cor: str) -> list[str]:
    partes, maior = [], REGIOES[0][1]
    for i, (nome, total) in enumerate(REGIOES):
        y = 192 + i * 23
        largura = round(total / maior * 102, 1)
        partes += [texto(28, y + 10, nome, 11, SUAVE),
                   retangulo(106, y, largura, 13, cor if i == 0 else NEUTRO, 3.5),
                   texto(106 + largura + 6, y + 10.5, br(total, 0), 11, TINTA, 700)]
    return partes


CARTOES = [
    {"arquivo": "cartao-vendas.svg", "cor": AZUL, "area": "DATA WAREHOUSE", "largura_area": 114,
     "titulo": "Vendas: DW e BI", "pergunta": "De onde vem a receita?",
     "numero": "121.317", "legenda": "linhas de venda na tabela fato",
     "grafico": "Receita por categoria", "desenho": rosca,
     "conclusao": ("Bicicletas geram 86% da receita", "Base de exemplo AdventureWorks"),
     "metricas": [("31.465", "pedidos"), ("US$ 110 mi", "receita líquida"), ("5", "dimensões")],
     "stack": "SSIS · SSAS · SSRS"},
    {"arquivo": "cartao-pedagio.svg", "cor": VERDE, "area": "ANÁLISE DE DADOS", "largura_area": 126,
     "titulo": "Pedágios 2025", "pergunta": "Mais praças, mais tráfego?",
     "numero": "866,5 mi", "legenda": "passagens analisadas · ANTT",
     "grafico": "Praças × volume por concessionária", "desenho": dispersao,
     "conclusao": ("Relação fraca: com 1 praça, a Ponte", "faz 7× a mediana por praça"),
     "metricas": [("33", "concessionárias"), ("83%", "autom. comercial"), ("52%", "autom. passeio")],
     "stack": "Python · pandas"},
    {"arquivo": "cartao-censo.svg", "cor": VIOLETA, "area": "ETL", "largura_area": 44,
     "titulo": "Censo Superior 2018", "pergunta": "Onde estão as instituições?",
     "numero": "2.537", "legenda": "instituições carregadas · INEP",
     "grafico": "Instituições por região", "desenho": barras,
     "conclusao": ("O Sudeste reúne 44% das", "instituições do país"),
     "metricas": [("89,2%", "privadas"), ("81,5%", "faculdades"), ("732", "municípios")],
     "stack": "SSIS · SQL Server"},
]


def cartao(d: dict) -> str:
    cor = d["cor"]
    p = [f'<defs><linearGradient id="topo" x1="0" x2="1"><stop offset="0" stop-color="{cor}"/>'
         f'<stop offset="1" stop-color="{cor}" stop-opacity="0"/></linearGradient>'
         f'<clipPath id="borda"><rect width="{LARGURA}" height="{ALTURA}" rx="16"/></clipPath></defs>',
         retangulo(0.5, 0.5, LARGURA - 1, ALTURA - 1, CARD, 16, f'stroke="{BORDA}"'),
         retangulo(0, 0, LARGURA, 4, "url(#topo)", extra='clip-path="url(#borda)"'),
         retangulo(16, 18, d["largura_area"], 20, cor, 10, 'fill-opacity="0.14"'),
         texto(16 + d["largura_area"] / 2, 31.5, d["area"], 9.5, cor, 700, "middle", 'letter-spacing="0.8"'),
         texto(16, 64, d["titulo"], 18, TINTA, 700),
         texto(16, 82, d["pergunta"], 12, SUAVE),
         texto(16, 124, d["numero"], 36, TINTA, 700),
         texto(16, 141, d["legenda"], 11.5, SUAVE),
         retangulo(16, 153, 238, 160, PAINEL, 10),
         texto(28, 173, d["grafico"], 11, TINTA, 600)]
    p += d["desenho"](cor)
    p += [retangulo(16, 325, 3, 33, cor, 1.5),
          texto(27, 338, d["conclusao"][0], 12, TINTA, 600),
          texto(27, 355, d["conclusao"][1], 12, TINTA if d["desenho"] is not rosca else SUAVE,
                600 if d["desenho"] is not rosca else 400)]
    for i, (valor, nome) in enumerate(d["metricas"]):
        x = 16 + i * 81
        p += [retangulo(x, 370, 76, 46, PAINEL, 8),
              texto(x + 38, 390, valor, 13.5, TINTA, 700, "middle"),
              texto(x + 38, 406, nome, 9, SUAVE, ancora="middle")]
    p += [texto(16, 438, d["stack"], 10.5, SUAVE),
          retangulo(160, 424, 94, 22, cor, 11),
          texto(207, 439, "Ver projeto →", 11, "#0d1117", 700, "middle")]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{LARGURA}" height="{ALTURA}" '
            f'viewBox="0 0 {LARGURA} {ALTURA}" font-family="{FONTE}">\n' + "\n".join(p) + "\n</svg>\n")


if __name__ == "__main__":
    for dados in CARTOES:
        (SAIDA / dados["arquivo"]).write_text(cartao(dados), encoding="utf-8", newline="\n")
