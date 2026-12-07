#!/usr/bin/env python3
"""fase 3: completa o glossário com as propostas para as palavras pendentes e com o significado_pt.

uso:
  python3 -I scripts/aplicar_fase3.py

entradas:
  dados/intermediario/glossario-fase2.csv   saída de scripts/mapear_pts_br.py
  scripts/propostas_fase3.txt               termo_pt, nao_usar_pt e exemplo_pt das 564 pendentes
  scripts/significados.txt                  significado_pt das 879 linhas e a acepção do wikcionário usada

saídas:
  dados/intermediario/glossario-fase3.csv   glossário completo, todas as linhas em PROPOSTA
                                            (scripts/aplicar_revisao.py aplica as decisões e gera dados/glossario.csv)
  dados/fontes-significado.csv              crédito do wikcionário por linha (exigência da cc by-sa 4.0)
  dados/relatorio-fase3.md                  conflitos para a revisão

regra de conflito: quando uma palavra de nao_usar_pt é termo_pt de outra linha, o termo_pt vence
(é uma palavra aprovada do ste) e a palavra sai de nao_usar_pt. cada remoção entra no relatório.
"""
import collections
import csv
import pathlib
import sys
import urllib.parse

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
WIKCIONARIO = "https://pt.wiktionary.org/wiki/"
DATA_WIKCIONARIO = "2025-04-08"


def ler_tabela(caminho):
    linhas = {}
    for l in (RAIZ / caminho).read_text(encoding="utf-8").splitlines():
        if l.startswith("ste-"):
            partes = l.split("|")
            if partes[0] in linhas:
                raise ValueError(f"{caminho}: id repetido {partes[0]}")
            linhas[partes[0]] = partes
    return linhas


def main():
    with open(DADOS / "intermediario" / "glossario-fase2.csv", encoding="utf-8", newline="") as f:
        base = list(csv.DictReader(f))
        campos = list(base[0].keys())
    propostas = ler_tabela("scripts/propostas_fase3.txt")
    significados = ler_tabela("scripts/significados.txt")

    pendentes = {g["id"] for g in base if g["status"] == "PENDENTE"}
    erros = sorted(pendentes ^ set(propostas))
    erros += sorted({g["id"] for g in base} ^ set(significados))
    if erros:
        print("ids sem proposta, sem significado ou a mais:", erros)
        return 1

    fontes = []
    for g in base:
        if g["status"] == "PENDENTE":
            _, termo, nao_usar, exemplo = propostas[g["id"]]
            g.update(termo_pt=termo, nao_usar_pt=nao_usar, exemplo_pt=exemplo,
                     fonte_pt="proposta", status="PROPOSTA")
        _, significado, acepcao = significados[g["id"]]
        g["significado_pt"] = significado
        if acepcao != "-":
            lema = g["termo_pt"].lower()
            fontes.append({
                "id": g["id"], "termo_pt": g["termo_pt"], "acepcao_wikcionario": acepcao,
                "url": WIKCIONARIO + urllib.parse.quote(lema.replace(" ", "_")),
                "data_base": DATA_WIKCIONARIO,
            })

    termos = {g["termo_pt"].lower() for g in base}
    removidas = []
    for g in base:
        manter = []
        for w in (x.strip() for x in g["nao_usar_pt"].split(";")):
            if not w:
                continue
            if w.lower() in termos:
                dono = next(o for o in base if o["termo_pt"].lower() == w.lower())
                removidas.append((g, w, dono))
            else:
                manter.append(w)
        g["nao_usar_pt"] = "; ".join(manter)
    relatorio(base, removidas)

    with open(DADOS / "intermediario" / "glossario-fase3.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(base)
    with open(DADOS / "fontes-significado.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "termo_pt", "acepcao_wikcionario", "url", "data_base"])
        w.writeheader()
        w.writerows(fontes)
    print(f"glossário: {len(base)} linhas em PROPOSTA; {len(fontes)} significados com acepção do wikcionário, "
          f"{len(base) - len(fontes)} sem acepção adequada (redação própria)")
    return 0


def relatorio(base, removidas):
    grupos = collections.defaultdict(list)
    for g in base:
        grupos[(g["termo_pt"].upper(), g["classe"])].append(g)
    conflitos = [v for v in grupos.values() if len(v) > 1]
    linhas = [
        "# relatório da fase 3",
        "",
        "gerado por `scripts/aplicar_fase3.py`. todas as linhas estão em PROPOSTA.",
        "",
        f"## mesmo termo_pt na mesma classe para palavras diferentes do ste ({len(conflitos)})",
        "",
        "viola a invariante 1. o português não separa essas palavras; a decisão fica para a revisão.",
        "",
        "| termo_pt (classe) | palavras do ste |",
        "|---|---|",
    ]
    for v in conflitos:
        linhas.append(f"| {v[0]['termo_pt']} ({v[0]['classe']}) | " +
                      ", ".join(g["termo_en_ste"] for g in v) + " |")
    linhas += [
        "",
        f"## palavras retiradas de nao_usar_pt porque são termo_pt de outra linha ({len(removidas)})",
        "",
        "em geral, o pts-br proíbe a palavra e o ste aprova a palavra com outro significado (ex.: RAPIDAMENTE). "
        "o linter não separa significados, então a palavra fica permitida.",
        "",
        "| linha (ste) | palavra retirada | é termo_pt de |",
        "|---|---|---|",
    ]
    for g, w, dono in removidas:
        linhas.append(f"| {g['termo_en_ste']} ({g['classe']}) | {w} | {dono['termo_en_ste']} ({dono['classe']}) |")
    (DADOS / "relatorio-fase3.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
