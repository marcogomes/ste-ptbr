#!/usr/bin/env python3
"""extrai o dicionário (parte 2) do asd-ste100 issue 9 para csv.

uso:
  python3 -I scripts/extrair_ste.py CAMINHO_DO_PDF fonte/ste/ste-issue9.csv

o pdf não fica no repositório. o csv gerado é privado: contém texto da asd
(significados e exemplos) e não pode ser publicado.

como funciona: em cada página do dicionário, as quatro colunas são achadas
pela posição dos títulos (Word, Approved, STE, Non-STE). as linhas da tabela
são separadas pelos traços horizontais que cruzam a coluna de exemplos.
uma palavra em negrito na coluna 1 abre uma entrada. palavra em maiúsculas
é aprovada; em minúsculas, não aprovada.
"""
import csv
import re
import sys

import pdfplumber

PRIMEIRA_PAGINA = 149  # página 2-1-A1, contando a partir de 1
CABECALHO_FIM = 90     # abaixo da linha dos títulos das colunas
RODAPE_INICIO = 715    # acima de "Issue 9 / Part 2 - Dictionary"
AJUDA = re.compile(r"\s*For other meanings,? use:\s*", re.I)
CABECA = re.compile(r"^(?P<palavra>.+?)\s*\((?P<classe>[^()]+)\)(?:\s*,?\s*(?P<formas>.+))?$")
LOCUCAO = re.compile(r"^(?P<palavra>[A-Za-z][A-Za-z' -]+)$")  # ex.: FOR EXAMPLE, sem classe


def colunas(pagina):
    xs = {}
    for w in pagina.extract_words(extra_attrs=["fontname"]):
        if w["top"] > CABECALHO_FIM:
            break
        if w["text"] in ("Word", "Approved", "STE", "Non-STE") and w["text"] not in xs:
            if w["text"] == "STE" and w["top"] < 70:
                continue  # "ASD-STE100" do cabeçalho não conta
            xs[w["text"]] = w["x0"]
    if len(xs) != 4:
        return None
    return xs["Word"], xs["Approved"], xs["STE"], xs["Non-STE"]


def separadores(pagina, x_ste):
    # os traços da tabela são retângulos finos (altura < 1,5 pt). os retângulos
    # brancos atrás do texto também geram arestas, então não uso pagina.edges.
    tops = set()
    for r in pagina.rects:
        if r["height"] > 1.5 or r["width"] < 20:
            continue
        if CABECALHO_FIM < r["top"] < RODAPE_INICIO and r["x0"] <= x_ste + 5 and r["x1"] >= x_ste + 40:
            tops.add(round(r["top"]))
    limpos = []
    for t in sorted(tops):
        if not limpos or t - limpos[-1] > 3:
            limpos.append(t)
    return limpos


# a fonte arial subconjunto do pdf deixa alguns glifos como (cid:N); o caractere
# real é chr(N + 29): [ ] % µ. a fonte symbol usa a área privada U+F0xx.
SIMBOLO = {"\uf0b0": "°", "\uf0b1": "±", "\uf0b4": "×", "\uf0b3": "≥", "\uf0a3": "≤", "\uf0b8": "÷"}


def normalizar(t):
    t = t.replace("(cid:151)", "µ")  # única exceção ao deslocamento de 29 ("5 µm")
    t = re.sub(r"\(cid:(\d+)\)", lambda m: chr(int(m[1]) + 29), t)
    for k, v in SIMBOLO.items():
        t = t.replace(k, v)
    return t


def texto(palavras):
    linhas = {}
    for w in sorted(palavras, key=lambda w: (round(w["top"]), w["x0"])):
        chave = next((k for k in linhas if abs(k - w["top"]) < 3), w["top"])
        linhas.setdefault(chave, []).append(w["text"])
    return normalizar(" ".join(" ".join(v) for _, v in sorted(linhas.items())).strip())


def icones(pagina, x2, x3):
    """caixas dos ícones de lâmpada (desenhados com curvas) na coluna 2."""
    caixas = []
    for c in pagina.curves:
        if x2 - 20 <= c["x0"] < x3 and c["x1"] - c["x0"] > 15:
            if not any(abs(c["top"] - b[0]) < 3 for b in caixas):
                caixas.append((c["top"], c["bottom"]))
    return caixas


def separar_ajuda(palavras, x2, caixas):
    """as notas de ajuda começam ao lado de um ícone de lâmpada e ficam recuadas.
    devolve (texto principal, texto de ajuda)."""
    linhas = {}
    for w in palavras:
        chave = next((k for k in linhas if abs(k - w["top"]) < 3), w["top"])
        linhas.setdefault(chave, []).append(w)
    principal, ajuda = [], []
    na_ajuda, ultimo_top = False, None
    for top, ws in sorted(linhas.items()):
        ws.sort(key=lambda w: w["x0"])
        recuada = ws[0]["x0"] > x2 + 15
        junto_icone = any(t - 6 <= top <= b + 2 for t, b in caixas)
        if junto_icone and recuada:
            na_ajuda = True
        elif not recuada or (ultimo_top is not None and top - ultimo_top > 16):
            na_ajuda = False
        (ajuda if na_ajuda else principal).extend(ws)
        ultimo_top = top
    return texto(principal), texto(ajuda)


def linhas_da_pagina(pagina):
    cols = colunas(pagina)
    if cols is None:
        return []
    x1, x2, x3, x4 = cols
    seps = separadores(pagina, x3)
    caixas = icones(pagina, x2, x3)
    corpo = [w for w in pagina.extract_words(extra_attrs=["fontname"])
             if CABECALHO_FIM < w["top"] < RODAPE_INICIO]
    if not corpo:
        return []
    limites = [CABECALHO_FIM] + seps + [RODAPE_INICIO]
    saida = []
    for a, b in zip(limites, limites[1:]):
        ws = [w for w in corpo if a - 2 <= w["top"] < b - 2]
        if not ws:
            continue
        # em algumas páginas o texto da coluna 2 começa até 8 pt antes do título.
        # por isso o limite da coluna 1 é x2 - 12 para texto normal e x2 - 4 para negrito.
        def na_c1(w):
            return w["x0"] < x2 - (4 if "Bold" in w["fontname"] else 12)
        c1 = [w for w in ws if na_c1(w)]
        # o mesmo deslocamento acontece nas colunas 3 e 4 (ex.: página 206)
        c2 = [w for w in ws if not na_c1(w) and w["x0"] < x3 - 12]
        c3 = [w for w in ws if x3 - 12 <= w["x0"] < x4 - 12]
        c4 = [w for w in ws if w["x0"] >= x4 - 12]
        c1b = [w for w in c1 if "Bold" in w["fontname"]]
        c1n = [w for w in c1 if "Bold" not in w["fontname"]]
        saida.append({
            "c1": texto(c1b), "nota": texto(c1n),
            "c2": separar_ajuda(c2, x2, caixas)[0],
            "ajuda": separar_ajuda(c2, x2, caixas)[1],
            "c3": texto(c3), "c4": texto(c4),
        })
    return saida


def aprovada(palavra):
    palavra = palavra.split(" (")[0]  # "MATT (or MATTE)": vale a palavra antes do parêntese
    letras = [c for c in palavra if c.isalpha()]
    return bool(letras) and all(c.isupper() for c in letras)


def extrair(caminho_pdf):
    entradas = []
    with pdfplumber.open(caminho_pdf) as pdf:
        for n in range(PRIMEIRA_PAGINA, len(pdf.pages) + 1):
            for linha in linhas_da_pagina(pdf.pages[n - 1]):
                if linha["c1"]:
                    m = CABECA.match(linha["c1"])
                    if m and m["formas"] and re.fullmatch(r"\((\w+)\)", m["formas"]):
                        # ex.: "case (in case of) (conj)", "MATT (or MATTE) (adj)"
                        m = {"palavra": f"{m['palavra']} ({m['classe']})",
                             "classe": m["formas"][1:-1], "formas": None}
                    if not m and LOCUCAO.match(linha["c1"]):
                        m = {"palavra": linha["c1"], "classe": "", "formas": None}
                    if not m:
                        raise ValueError(f"página {n}: cabeça inesperada: {linha['c1']!r}")
                    entradas.append({
                        # "COUNTERCLOCK- WISE": hifenização de quebra de linha no pdf
                        "termo_en": re.sub(r"(?<=[A-Za-z])- (?=[A-Za-z])", "", m["palavra"]), "classe": m["classe"],
                        "formas_en": ",".join(f.strip() for f in (m["formas"] or "").split(",") if f.strip()),
                        "pagina": n, "linhas": [],
                    })
                if not entradas:
                    raise ValueError(f"página {n}: linha antes da primeira entrada")
                entradas[-1]["linhas"].append(linha)
    return [montar(e) for e in entradas]


def montar(e):
    status = "aprovada" if aprovada(e["termo_en"]) else "nao_aprovada"
    col2 = [AJUDA.sub(" ", l["c2"]).strip() for l in e["linhas"]]
    significado, alternativas = "", []
    if status == "aprovada":
        # "1. ..." na primeira linha e "2. ..." nas seguintes: são acepções, não alternativas
        sig = [col2[0]]
        resto = col2[1:]
        while resto and re.match(r"\d+\.\s", resto[0]):
            sig.append(resto.pop(0))
        significado = " ".join(sig)
        alternativas = [c for c in resto if c]
    else:
        alternativas = [c for c in col2 if c]
    return {
        "termo_en": e["termo_en"],
        "classe": e["classe"],
        "formas_en": e["formas_en"],
        "status": status,
        "significado_en": significado,
        "alternativas_en": " ; ".join(alternativas),
        "exemplos_ste": " | ".join(l["c3"] for l in e["linhas"] if l["c3"]),
        "exemplos_nao_ste": " | ".join(l["c4"] for l in e["linhas"] if l["c4"]),
        "nota_en": " | ".join(l["nota"] for l in e["linhas"] if l["nota"]),
        "ajuda_en": " | ".join(AJUDA.sub(" ", l["ajuda"]).strip() for l in e["linhas"] if AJUDA.sub(" ", l["ajuda"]).strip()),
        "pagina_pdf": e["pagina"],
    }


CAMPOS = ["id", "termo_en", "classe", "formas_en", "status", "significado_en", "alternativas_en",
          "exemplos_ste", "exemplos_nao_ste", "nota_en", "ajuda_en", "pagina_pdf"]


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    linhas = extrair(argv[1])
    with open(argv[2], "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for i, l in enumerate(linhas, 1):
            w.writerow({"id": f"ste-{i:04d}", **l})
    aprov = sum(1 for l in linhas if l["status"] == "aprovada")
    print(f"{len(linhas)} entradas: {aprov} aprovadas, {len(linhas) - aprov} não aprovadas")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
