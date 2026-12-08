#!/usr/bin/env python3
"""consulta a tabela ste-ptbr.

uso: python3 buscar.py PALAVRA [...]

procura a palavra em termo_pt e em nao_usar_pt (português) e em termo_en_ste (inglês), sem
diferença de maiúscula e acento. se o linter já estiver extraído na pasta atual (preparar.sh),
confere também a palavra com ele, o que cobre as formas flexionadas (plural, feminino, conjugação).
"""
import csv
import glob
import pathlib
import subprocess
import sys
import tempfile
import unicodedata

TABELA = pathlib.Path(__file__).resolve().parent.parent / "assets" / "glossario.csv"


def norm(s):
    s = unicodedata.normalize("NFD", s.strip().lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def linha(l, prefixo="  "):
    print(f"{prefixo}{l['termo_pt'].lower()} ({l['classe']}, inglês {l['termo_en_ste']}): {l['significado_pt']}")
    if l["nao_usar_pt"]:
        print(f"    não usar: {l['nao_usar_pt']}")
    if l["exemplo_pt"]:
        print(f"    exemplo: {l['exemplo_pt']}")


def linter(palavra):
    achados = sorted(glob.glob("ste-ptbr-linter-*/linter/ste_lint.py"))
    if not achados:
        return None
    with tempfile.TemporaryDirectory() as d:
        texto = pathlib.Path(d) / "palavra.md"
        texto.write_text(f"{palavra}\n", encoding="utf-8")
        r = subprocess.run([sys.executable, achados[-1], str(texto)], capture_output=True, text=True)
    saida = []
    for x in r.stdout.splitlines():
        if x.startswith(str(texto)):
            saida.append(x.split("] ", 1)[-1])
        elif x.startswith("fora da tabela"):
            saida.append(x.split(" (", 1)[0])
    return saida


def main(palavras):
    if not palavras:
        print(__doc__)
        return 2
    with open(TABELA, encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f))
    ruim = False
    for p in palavras:
        q = norm(p)
        pt = [l for l in linhas if q == norm(l["termo_pt"])]
        nao = [l for l in linhas
               if q in [norm(x) for x in l["nao_usar_pt"].replace(";", ",").split(",") if x.strip()]]
        en = [l for l in linhas if q == norm(l["termo_en_ste"])]
        print(f"== {p}")
        for l in pt:
            linha(l, "  aprovada: ")
        for l in nao:
            ruim = True
            print(f"  NÃO USE. use {l['termo_pt'].lower()}:")
            linha(l)
        alertas = linter(p)
        if alertas:
            ruim = True
            for a in alertas:
                print(f"  linter: {a}")
        elif alertas is None and not pt and not nao:
            ruim = True
            print("  não está na tabela em português. rode preparar.sh para conferir as formas flexionadas.")
        if not pt and not nao and alertas == []:
            print("  o linter aceita esta forma.")
        for l in en:
            linha(l, "  em inglês: ")
    return 1 if ruim else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
