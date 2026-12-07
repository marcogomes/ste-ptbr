#!/usr/bin/env python3
"""fase 5: gera, a partir de dados/glossario.csv, o dicionário e as regras que o linter usa.

uso:
  python3 -I scripts/gerar_linter.py              grava os arquivos de linter/
  python3 -I scripts/gerar_linter.py --verificar  sai com 1 se algum arquivo de linter/ estiver desatualizado

saídas:
  linter/dicionario-ste-ptbr.md               a tabela no formato do 03-dicionario.md do pts-br, para a
                                               lista branca (tools/lista_branca.py do pts-br)
  linter/vale/STEPTBR/PalavrasNaoAprovadas.yml substituições nao_usar_pt -> termo_pt, com as formas
                                               flexionadas (gerador do pts-br, tools/gerar_regras_dicionario.py)
  linter/vale/STEPTBR/*.yml                    as outras regras de estilo do pts-br, copiadas sem alteração
  linter/.vale.ini                             configuração do vale

só entram linhas APROVADA. as regras do pts-br que contrariam a tabela ficam de fora (REGRAS_FORA).
"""
import csv
import pathlib
import re
import shutil
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PTS = RAIZ / "upstream" / "pts-br"
LINTER = RAIZ / "linter"
ESTILO = LINTER / "vale" / "STEPTBR"
DICIONARIO = LINTER / "dicionario-ste-ptbr.md"

CLASSE = {"n": "s", "": "adv"}  # o pts-br usa "s" para substantivo; FOR EXAMPLE não tem classe no ste
# PalavrasNaoAprovadas: substituída pela nossa. OMesmo: o ste aprova SAME (pron) = O MESMO.
REGRAS_FORA = {"PalavrasNaoAprovadas.yml", "OMesmo.yml"}
# substantivos comuns que são também formas de um verbo não aprovado ("alavanca" de "alavancar")
HOMOGRAFOS = {"alavanca", "alavancas"}
VALE_INI = """# gerado por scripts/gerar_linter.py. mesmas opções do .vale.ini do pts-br 1.0.0.
StylesPath = vale
MinAlertLevel = suggestion
# negrito = rótulo de interface, valor de estado ou palavra de sinalização (pts-br, R8.8): literal
IgnoredScopes = code, tt, strong

[*.{md,txt}]
BasedOnStyles = STEPTBR
STEPTBR.FraseLongaProcedimento = NO
STEPTBR.Mensagens = NO
"""


def celula(texto):
    return (texto or "—").replace("|", "/").replace("\n", " ")


def linhas_dicionario(glossario):
    saida = [
        "# dicionário ste-ptbr para o linter",
        "",
        "gerado por scripts/gerar_linter.py a partir de dados/glossario.csv. não edite.",
        "",
        "| Palavra (classe) | Decisão | Significado aprovado / Alternativa | Exemplo | Não aprovado |",
        "|---|---|---|---|---|",
    ]
    aprovadas = [g for g in glossario if g["status"] == "APROVADA"]
    for g in aprovadas:
        classe = CLASSE.get(g["classe"], g["classe"])
        termo = g["termo_pt"]
        if "..." in termo or "+" in termo:
            # construções: TÃO ... QUANTO, DE ... A, IR + INFINITIVO -> palavras soltas
            partes = [p for p in re.split(r"\s*(?:\.\.\.|\+)\s*", termo) if p and p != "INFINITIVO"]
        else:
            partes = [termo]
        for p in partes:
            saida.append(f"| {p} ({classe}) | Aprovada | {celula(g['significado_pt'])} | "
                         f"{celula(g['exemplo_pt'])} | — |")
    for g in aprovadas:
        classe = CLASSE.get(g["classe"], g["classe"])
        for p in (x.strip() for x in g["nao_usar_pt"].split(";")):
            if not p:
                continue
            p = re.sub(r"\s*\(.*?\)", "", p).strip()  # "eles (objeto)" -> "eles"
            if not p:
                continue
            cl = "loc" if " " in p else classe
            saida.append(f"| {p} ({cl}) | Não aprovada | Use: {g['termo_pt']} ({classe}) | — | — |")
    return "\n".join(saida) + "\n"


def regras_pts():
    sys.path.insert(0, str(PTS / "tools"))
    import gerar_regras_dicionario as gerador  # noqa: E402  (código do pts-br, cc by 4.0)
    gerador.DICIONARIO = DICIONARIO
    gerador.TERMOS = PTS / "04-termos-tecnicos.md"
    gerador.SAIDA = ESTILO / "PalavrasNaoAprovadas.yml"
    # não proibir formas que o pts-br aprova (ex.: "alavanca", substantivo, é também forma de
    # "alavancar"; "suporte" e "alerta" são substantivos aprovados no pts-br). essas palavras,
    # quando estão fora da tabela, aparecem na lista branca do linter.
    import lista_branca  # noqa: E402
    aprovadas_pts = lista_branca.Lexico(dicionario=PTS / "03-dicionario.md",
                                        termos=PTS / "04-termos-tecnicos.md", spec=False)
    gerador.FORMAS_EXCLUIDAS = (set(gerador.FORMAS_EXCLUIDAS) | set(aprovadas_pts.origem)
                                | HOMOGRAFOS)
    conteudo, total = gerador.gerar()
    conteudo = conteudo.replace("(03-dicionario.md)", "(ste-ptbr)")
    conteudo = conteudo.replace("GERADO por tools/gerar_regras_dicionario.py",
                                "GERADO por scripts/gerar_linter.py (gerador do pts-br)")
    conteudo = conteudo.replace("do 03-dicionario.md", "de linter/dicionario-ste-ptbr.md")
    return conteudo, total


def arquivos_esperados(glossario):
    arquivos = {DICIONARIO: linhas_dicionario(glossario), LINTER / ".vale.ini": VALE_INI}
    for yml in sorted((PTS / "tools" / "vale" / "PTSBR").glob("*.yml")):
        if yml.name not in REGRAS_FORA:
            arquivos[ESTILO / yml.name] = yml.read_text(encoding="utf-8")
    return arquivos


def main():
    with open(RAIZ / "dados" / "glossario.csv", encoding="utf-8", newline="") as f:
        glossario = list(csv.DictReader(f))
    arquivos = arquivos_esperados(glossario)
    verificar = "--verificar" in sys.argv
    if not verificar:
        ESTILO.mkdir(parents=True, exist_ok=True)
        for c, t in arquivos.items():
            c.write_text(t, encoding="utf-8")
    elif any(not c.exists() or c.read_text(encoding="utf-8") != t for c, t in arquivos.items()):
        print("linter/ desatualizado: rode python3 -I scripts/gerar_linter.py")
        return 1
    # a regra de substituição usa a lista branca, que lê o dicionário gravado acima
    conteudo, total = regras_pts()
    alvo = ESTILO / "PalavrasNaoAprovadas.yml"
    if verificar:
        if not alvo.exists() or alvo.read_text(encoding="utf-8") != conteudo:
            print("linter/vale/STEPTBR/PalavrasNaoAprovadas.yml desatualizado")
            return 1
        print(f"ok: linter/ corresponde a dados/glossario.csv ({total} entradas não aprovadas)")
        return 0
    alvo.write_text(conteudo, encoding="utf-8")
    extras = [p for p in ESTILO.glob("*.yml") if p not in arquivos and p != alvo]
    for p in extras:
        p.unlink()
    print(f"linter/ gerado: {len(arquivos) - 2} regras de estilo do pts-br, {total} entradas não aprovadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
