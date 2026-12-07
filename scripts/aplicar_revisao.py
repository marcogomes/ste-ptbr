#!/usr/bin/env python3
"""fase 4: aplica as decisões da revisão ao glossário e gera a fonte de verdade.

uso:
  python3 -I scripts/aplicar_revisao.py

entradas:
  dados/intermediario/glossario-fase3.csv   glossário completo em PROPOSTA (scripts/aplicar_fase3.py)
  dados/revisao/decisoes.csv                uma decisão por id: APROVADA, REJEITADA ou AJUSTAR
  dados/VERSAO                              versão semântica da tabela

saída:
  dados/glossario.csv                       fonte de verdade

AJUSTAR: a coluna ajuste traz pares "campo = valor" separados por " | ", por exemplo
"termo_pt = PARA TRÁS | nao_usar_pt = à ré". Depois do ajuste a linha fica APROVADA.
"""
import csv
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
EDITAVEIS = {"termo_pt", "significado_pt", "nao_usar_pt", "exemplo_pt"}


def main():
    versao = (DADOS / "VERSAO").read_text(encoding="utf-8").strip()
    with open(DADOS / "intermediario" / "glossario-fase3.csv", encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f))
        campos = list(linhas[0].keys())
    with open(DADOS / "revisao" / "decisoes.csv", encoding="utf-8", newline="") as f:
        decisoes = {d["id"]: d for d in csv.DictReader(f)}

    anterior = {}
    if (DADOS / "glossario.csv").exists():
        with open(DADOS / "glossario.csv", encoding="utf-8", newline="") as f:
            anterior = {l["id"]: l for l in csv.DictReader(f)}

    faltam = [l["id"] for l in linhas if l["id"] not in decisoes]
    sobram = sorted(set(decisoes) - {l["id"] for l in linhas})
    if faltam or sobram:
        print(f"decisões faltando: {faltam[:10]}; ids desconhecidos: {sobram[:10]}")
        return 1

    for l in linhas:
        d = decisoes[l["id"]]
        if d["decisao"] == "AJUSTAR":
            for par in d["ajuste"].split(" | "):
                campo, _, valor = par.partition(" = ")
                campo = campo.strip()
                if campo not in EDITAVEIS:
                    print(f"{l['id']}: campo não editável no ajuste: {campo!r}")
                    return 1
                l[campo] = valor.strip()
            if l["fonte_pt"] != "manual":
                l["fonte_pt"] = "manual" if "termo_pt" in d["ajuste"] else l["fonte_pt"]
            l["status"] = "APROVADA"
        elif d["decisao"] in ("APROVADA", "REJEITADA"):
            l["status"] = d["decisao"]
        else:
            print(f"{l['id']}: decisão inválida {d['decisao']!r}")
            return 1
        # versao: a última versão que mudou a linha. linha igual à da tabela atual mantém a versão.
        antes = anterior.get(l["id"])
        mesma = antes and all(antes.get(c) == l.get(c) for c in campos if c != "versao")
        l["versao"] = antes["versao"] if mesma and antes.get("versao") else versao

    with open(DADOS / "glossario.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    contagem = {s: sum(1 for l in linhas if l["status"] == s) for s in ("APROVADA", "REJEITADA")}
    print(f"glossário {versao}: {len(linhas)} linhas; {contagem}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
