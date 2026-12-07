#!/usr/bin/env python3
"""valida a tabela ste-ptbr contra as 5 invariantes da especificação.

uso:
  python3 -I scripts/validar.py                          valida dados/glossario.csv
  python3 -I scripts/validar.py --publicacao PASTA       valida também a versão publicada em PASTA
                                                         (glossario.csv e glossario.json)

invariantes:
  1. nenhum termo_pt se repete na mesma classe com significados diferentes
     (salvo as exceções aprovadas em dados/excecoes-invariantes.csv)
  2. todo termo_en_ste aprovado do escopo tem termo_pt ou está marcado como PENDENTE
  3. nenhuma palavra de nao_usar_pt aparece como termo_pt em outra linha
  4. toda linha tem fonte_pt e status
  5. a versão publicada contém só linhas APROVADA

sai com 0 se tudo passa e com 1 se alguma invariante falha. só usa a biblioteca padrão.
"""
import argparse
import collections
import csv
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
GLOSSARIO = RAIZ / "dados" / "glossario.csv"
EXCECOES = RAIZ / "dados" / "excecoes-invariantes.csv"
STE = RAIZ / "fonte" / "ste" / "ste-issue9.csv"
COLUNAS = ["id", "termo_en_ste", "classe", "significado_pt", "termo_pt", "nao_usar_pt",
           "exemplo_pt", "fonte_pt", "status", "versao"]
STATUS = {"PROPOSTA", "APROVADA", "REJEITADA", "PENDENTE"}
FONTES = {"PTS-BR", "proposta", "manual"}


def ler_csv(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def palavras(campo):
    """"eles (objeto)" conta como "eles": o linter ignora o parêntese."""
    saida = []
    for p in campo.split(";"):
        p = re.sub(r"\s*\(.*?\)", "", p).strip()
        if p:
            saida.append(p)
    return saida


def validar(linhas, ste_aprovadas=None, excecoes=()):
    """devolve a lista de falhas: (invariante, id, mensagem)."""
    falhas = []
    if linhas and list(linhas[0].keys()) != COLUNAS:
        falhas.append((0, "-", f"colunas diferentes da especificação: {list(linhas[0].keys())}"))

    # 1
    grupos = collections.defaultdict(list)
    for l in linhas:
        if l["termo_pt"]:
            grupos[(l["termo_pt"].lower(), l["classe"])].append(l)
    permitidas = {(e["termo_pt"].lower(), e["classe"]): set(e["ids"].split(";")) for e in excecoes}
    for chave, grupo in grupos.items():
        if len(grupo) > 1 and {l["id"] for l in grupo} != permitidas.get(chave):
            ids = ", ".join(f"{l['id']} ({l['termo_en_ste']})" for l in grupo)
            falhas.append((1, grupo[0]["id"], f"'{grupo[0]['termo_pt']}' ({chave[1]}) repete em {ids}"))

    # 2
    if ste_aprovadas is not None:
        por_id = {l["id"]: l for l in linhas}
        for s in ste_aprovadas:
            l = por_id.get(s["id"])
            if l is None:
                falhas.append((2, s["id"], f"{s['termo_en']} ({s['classe']}) não está na tabela"))
            elif not l["termo_pt"] and l["status"] != "PENDENTE":
                falhas.append((2, s["id"], f"{s['termo_en']} sem termo_pt e sem status PENDENTE"))

    # 3
    termos = {l["termo_pt"].lower(): l for l in linhas if l["termo_pt"]}
    for l in linhas:
        for p in palavras(l["nao_usar_pt"]):
            dono = termos.get(p.lower())
            if dono is not None:
                falhas.append((3, l["id"], f"'{p}' está em nao_usar_pt e é termo_pt de {dono['id']}"))

    # 4
    for l in linhas:
        if l["fonte_pt"] not in FONTES:
            falhas.append((4, l["id"], f"fonte_pt inválida: {l['fonte_pt']!r}"))
        if l["status"] not in STATUS:
            falhas.append((4, l["id"], f"status inválido: {l['status']!r}"))
    return falhas


def validar_publicacao(pasta, linhas_fonte):
    falhas = []
    pasta = pathlib.Path(pasta)
    pub_csv = ler_csv(pasta / "glossario.csv")
    pub_json = json.loads((pasta / "glossario.json").read_text(encoding="utf-8"))
    for l in pub_csv:
        if l["status"] != "APROVADA":
            falhas.append((5, l["id"], f"linha com status {l['status']} na versão publicada"))
    aprovadas = [l for l in linhas_fonte if l["status"] == "APROVADA"]
    if [l["id"] for l in pub_csv] != [l["id"] for l in aprovadas]:
        falhas.append((5, "-", "glossario.csv publicado não tem exatamente as linhas APROVADA da fonte"))
    if pub_json.get("linhas") != pub_csv:
        falhas.append((5, "-", "glossario.json não é igual ao glossario.csv publicado"))
    return falhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--publicacao", metavar="PASTA")
    args = ap.parse_args(argv)
    linhas = ler_csv(GLOSSARIO)
    ste = [s for s in ler_csv(STE) if s["status"] == "aprovada"] if STE.exists() else None
    excecoes = ler_csv(EXCECOES) if EXCECOES.exists() else []
    falhas = validar(linhas, ste, excecoes)
    if args.publicacao:
        falhas += validar_publicacao(args.publicacao, linhas)
    for inv, ident, msg in falhas:
        print(f"invariante {inv}: {ident}: {msg}")
    print(f"{len(linhas)} linhas, {len(falhas)} falha(s)"
          + ("" if ste is not None else " (invariante 2 não verificada: fonte do ste ausente)"))
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
