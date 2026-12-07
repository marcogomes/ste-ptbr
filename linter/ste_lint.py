#!/usr/bin/env python3
"""linter ste-ptbr: confere um texto em português técnico controlado contra a tabela ste-ptbr.

uso:
  python3 linter/ste_lint.py TEXTO.md [...] [--termos TERMOS.md] [--json SAIDA.json]

o que confere (com o check_spec.py e a lista_branca.py do pts-br, sem alterar o código deles):
  1. regras: palavras de nao_usar_pt (com as formas flexionadas) e as regras de estilo do pts-br
     (frase longa, gerúndio, futuro simples, haver e outras), em linter/vale/STEPTBR/
  2. lista branca: toda palavra do texto precisa ser forma de um termo_pt aprovado, uma palavra
     funcional ou um termo técnico (STE, regra 1.5). os termos técnicos do seu projeto vão em
     --termos: uma tabela markdown com a coluna "Termo" (e, se quiser, "Sinônimos não aprovados")

antes do resultado, imprime o sha-256 de cada texto conferido. quem recebe o texto confere com
`sha256sum TEXTO.md` que o texto entregue é o mesmo que passou pelo linter.

sai com 0 quando o texto não tem nenhum alerta e nenhuma palavra fora da lista branca, e com 1
em qualquer outro caso. a instrução para agentes manda corrigir o texto até sair com 0.
"""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CHECK_SPEC = RAIZ / "upstream" / "pts-br" / "tools" / "check_spec.py"
REGRAS = RAIZ / "linter" / "vale" / "STEPTBR"
DICIONARIO = RAIZ / "linter" / "dicionario-ste-ptbr.md"


def rodar(args):
    r = subprocess.run([sys.executable, str(CHECK_SPEC), *args], capture_output=True, text=True)
    if r.returncode not in (0, 1):
        sys.exit(f"erro ao rodar check_spec.py:\n{r.stderr}")
    return r.stdout


def main(argv=None):
    ap = argparse.ArgumentParser(description="linter ste-ptbr")
    ap.add_argument("arquivos", nargs="+")
    ap.add_argument("--termos", metavar="ARQUIVO", help="tabela markdown de termos técnicos do projeto")
    ap.add_argument("--json", metavar="ARQUIVO", help="grava o resultado em json")
    args = ap.parse_args(argv)
    extra = ["--glossario", args.termos] if args.termos else []

    saida_regras = rodar(["--regras", str(REGRAS), *extra, *args.arquivos])
    alertas = []
    for linha in saida_regras.splitlines():
        m = re.match(r"(.+?):(\d+): \[(\w+)\] \w+\.(\w+): (.*)", linha)
        if m:
            alertas.append({"arquivo": m[1], "linha": int(m[2]), "nivel": m[3], "regra": m[4], "mensagem": m[5]})

    saida_lista = rodar(["--lista-branca", "--dicionario", str(DICIONARIO), *extra, *args.arquivos])
    fora = []
    em_lista = False
    for linha in saida_lista.splitlines():
        if linha.startswith("== Palavras fora"):
            em_lista = True
            continue
        if linha.startswith("=="):
            em_lista = False
        m = re.match(r"\s+(\S+)\s+(\d+)\s+(.*)", linha) if em_lista else None
        if m:
            fora.append({"palavra": m[1], "vezes": int(m[2]), "locais": m[3].strip()})

    for a in alertas:
        print(f"{a['arquivo']}:{a['linha']}: [{a['regra']}] {a['mensagem']}")
    for f in fora:
        print(f"fora da tabela: '{f['palavra']}' ({f['vezes']}x) em {f['locais']}")
    textos = [{"arquivo": a, "sha256": hashlib.sha256(pathlib.Path(a).read_bytes()).hexdigest()}
              for a in args.arquivos]
    print()
    for t in textos:
        print(f"texto: {t['arquivo']} sha-256 {t['sha256']}")
    total = len(alertas) + len(fora)
    print(f"resultado: {len(alertas)} alerta(s) de regra, {len(fora)} palavra(s) fora da tabela"
          + (" -> conforme" if total == 0 else " -> corrija e rode de novo"))
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(
            {"conforme": total == 0, "textos": textos, "alertas": alertas, "fora_da_tabela": fora}, ensure_ascii=False, indent=2),
            encoding="utf-8")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
