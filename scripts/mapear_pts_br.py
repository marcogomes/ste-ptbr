#!/usr/bin/env python3
"""fase 2: liga as entradas do pts-br ao ste issue 9 e gera a primeira versão do glossário.

uso:
  python3 -I scripts/mapear_pts_br.py

entradas:
  upstream/pts-br/tools/d1.txt .. d4.txt   dicionário do pts-br (status|palavra|classe|significado ou alternativa|exemplo|não aprovado)
  fonte/ste/ste-issue9.csv                  dicionário ste (privado)
  scripts/mapa_pts_ste.txt                  mapeamento manual das aprovadas do pts-br (proposta)

saídas:
  dados/mapeamento-pts-br.csv               uma linha por entrada do pts-br, com o par no ste
  dados/pts-br-sem-correspondencia.csv      entradas do pts-br sem par no ste (fora da tabela principal)
  dados/intermediario/glossario-fase2.csv   uma linha por palavra aprovada do ste (colunas da especificação);
                                            a fase 3 (scripts/aplicar_fase3.py) completa e gera dados/glossario.csv
  dados/relatorio-mapeamento.md             números, conflitos e pendências
"""
import collections
import csv
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PTS = RAIZ / "upstream" / "pts-br" / "tools"
STE_CSV = RAIZ / "fonte" / "ste" / "ste-issue9.csv"
MAPA = RAIZ / "scripts" / "mapa_pts_ste.txt"
DADOS = RAIZ / "dados"
VERSAO = "0.1.0-proposta"
PREFERIDOS = set()  # n do pts-br marcados com "!" no mapa

CLASSE_PTS_PARA_STE = {"s": "n"}  # o pts-br usa "s" para substantivo
COLUNAS_GLOSSARIO = ["id", "termo_en_ste", "classe", "significado_pt", "termo_pt", "nao_usar_pt",
                     "exemplo_pt", "fonte_pt", "status", "versao"]


def ler_pts():
    entradas = []
    for nome in ("d1.txt", "d2.txt", "d3.txt", "d4.txt"):
        for linha in (PTS / nome).read_text(encoding="utf-8").splitlines():
            if not linha[:2] in ("A|", "N|", "O|"):
                continue
            status, palavra, classe, sig, exemplo, nao = linha.split("|")
            entradas.append({"status": status, "palavra": palavra, "classe": classe,
                             "sig_ou_alt": sig, "exemplo": exemplo, "nao_aprovado": nao,
                             "arquivo": nome})
    n = 0
    for e in entradas:
        if e["status"] == "A":
            n += 1
            e["n"] = n
        else:
            e["n"] = ""
    return entradas


def ler_mapa():
    mapa = {}
    for linha in MAPA.read_text(encoding="utf-8").splitlines():
        if not linha.strip() or linha.startswith("#"):
            continue
        n, termo, classe, tipo = linha.split("|")
        preferido = tipo.endswith("!")
        tipo = tipo.rstrip("!")
        if tipo not in ("E", "P"):
            raise ValueError(f"tipo inválido: {linha}")
        mapa[int(n)] = (termo, classe, tipo)
        if preferido:
            PREFERIDOS.add(int(n))
    return mapa


def alternativas_pts(texto):
    """'CANCELAR (v); PARAR (v)' -> [('CANCELAR', 'v'), ('PARAR', 'v')]"""
    return re.findall(r"([A-ZÁÂÃÀÉÊÍÓÔÕÚÇ][A-ZÁÂÃÀÉÊÍÓÔÕÚÇ \-]*?)\s*\((\w+)\)", texto)


def main():
    pts = ler_pts()
    mapa = ler_mapa()
    with open(STE_CSV, encoding="utf-8", newline="") as f:
        ste = list(csv.DictReader(f))
    aprovadas_ste = [s for s in ste if s["status"] == "aprovada"]
    por_chave = {(s["termo_en"], s["classe"]): s for s in aprovadas_ste}

    aprovadas_pts = {e["n"]: e for e in pts if e["status"] == "A"}
    erros = [n for n in mapa if n not in aprovadas_pts]
    erros += [f"{n}: {t}/{c}" for n, (t, c, _) in mapa.items() if (t, c) not in por_chave]
    if erros:
        print("mapa com erros:", erros)
        return 1

    # par no ste para cada palavra aprovada do pts-br
    par_pts = {}  # (palavra, classe_pts) -> (ste, tipo)
    for n, (t, c, tipo) in mapa.items():
        e = aprovadas_pts[n]
        par_pts[(e["palavra"], e["classe"])] = (por_chave[(t, c)], tipo)

    linhas_map, sem_par = [], []
    for e in pts:
        ste_par, tipo, via = None, "", ""
        if e["status"] == "A":
            if e["n"] in mapa:
                t, c, tipo = mapa[e["n"]]
                ste_par = por_chave[(t, c)]
        else:
            alts = alternativas_pts(e["sig_ou_alt"])
            pares = [par_pts.get(a) for a in alts if par_pts.get(a)]
            if pares:
                ste_par, tipo = pares[0][0], "via_alternativa"
                via = f"{alts[0][0]} ({alts[0][1]})"
        linha = {
            "pts_status": "aprovada" if e["status"] == "A" else "nao_aprovada",
            "pts_n": e["n"], "palavra_pt": e["palavra"], "classe_pt": e["classe"],
            "significado_ou_alternativa_pt": e["sig_ou_alt"],
            "ste_id": ste_par["id"] if ste_par else "",
            "termo_en_ste": ste_par["termo_en"] if ste_par else "",
            "classe_ste": ste_par["classe"] if ste_par else "",
            "tipo": tipo or "sem_correspondencia", "via": via,
        }
        linhas_map.append(linha)
        if not ste_par:
            sem_par.append(linha)

    # glossário: uma linha por palavra aprovada do ste
    candidatos = collections.defaultdict(list)  # ste_id -> [(tipo, entrada pts)]
    for n, (t, c, tipo) in mapa.items():
        candidatos[por_chave[(t, c)]["id"]].append((tipo, aprovadas_pts[n]))
    nao_usar = collections.defaultdict(list)  # palavra pt aprovada -> palavras não aprovadas
    for e in pts:
        if e["status"] == "N":
            for a in alternativas_pts(e["sig_ou_alt"]):
                nao_usar[a].append(e["palavra"])

    glossario, conflitos, so_parcial = [], [], []
    for s in aprovadas_ste:
        cands = sorted(candidatos.get(s["id"], []), key=lambda x: (x[1]["n"] not in PREFERIDOS, x[0] != "E", x[1]["n"]))
        if cands:
            tipo, e = cands[0]
            if len(cands) > 1:
                conflitos.append((s, cands))
            if tipo == "P":
                so_parcial.append((s, e))
            glossario.append({
                "id": s["id"], "termo_en_ste": s["termo_en"], "classe": s["classe"],
                "significado_pt": "", "termo_pt": e["palavra"],
                "nao_usar_pt": "; ".join(sorted(set(nao_usar.get((e["palavra"], e["classe"]), [])))),
                "exemplo_pt": e["exemplo"], "fonte_pt": "PTS-BR", "status": "PROPOSTA",
                "versao": VERSAO,
            })
        else:
            glossario.append({
                "id": s["id"], "termo_en_ste": s["termo_en"], "classe": s["classe"],
                "significado_pt": "", "termo_pt": "", "nao_usar_pt": "", "exemplo_pt": "",
                "fonte_pt": "proposta", "status": "PENDENTE", "versao": VERSAO,
            })

    DADOS.mkdir(exist_ok=True)
    escrever(DADOS / "mapeamento-pts-br.csv", linhas_map)
    escrever(DADOS / "pts-br-sem-correspondencia.csv", sem_par)
    (DADOS / "intermediario").mkdir(exist_ok=True)
    escrever(DADOS / "intermediario" / "glossario-fase2.csv", glossario, COLUNAS_GLOSSARIO)
    relatorio(pts, mapa, linhas_map, sem_par, glossario, conflitos, so_parcial)
    print(f"glossário: {len(glossario)} linhas, "
          f"{sum(1 for g in glossario if g['status'] == 'PROPOSTA')} com termo_pt do pts-br, "
          f"{sum(1 for g in glossario if g['status'] == 'PENDENTE')} pendentes")
    return 0


def escrever(caminho, linhas, campos=None):
    campos = campos or list(linhas[0].keys())
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)


def relatorio(pts, mapa, linhas_map, sem_par, glossario, conflitos, so_parcial):
    c = collections.Counter((l["pts_status"], l["tipo"]) for l in linhas_map)
    ap = sum(1 for e in pts if e["status"] == "A")
    na = sum(1 for e in pts if e["status"] == "N")
    linhas = [
        "# relatório do mapeamento pts-br → ste issue 9",
        "",
        f"gerado por `scripts/mapear_pts_br.py`. versão dos dados: {VERSAO}. todo mapeamento é PROPOSTA até a revisão do marco.",
        "",
        "## pts-br",
        "",
        "| grupo | entradas |",
        "|---|---|",
        f"| aprovadas no pts-br | {ap} |",
        f"| aprovadas com par equivalente no ste (E) | {c[('aprovada', 'E')]} |",
        f"| aprovadas com par parcial no ste (P) | {c[('aprovada', 'P')]} |",
        f"| aprovadas sem par no ste | {c[('aprovada', 'sem_correspondencia')]} |",
        f"| não aprovadas no pts-br | {na} |",
        f"| não aprovadas ligadas ao ste pela alternativa | {c[('nao_aprovada', 'via_alternativa')]} |",
        f"| não aprovadas sem ligação | {c[('nao_aprovada', 'sem_correspondencia')]} |",
        "",
        f"as {len(sem_par)} entradas sem par ficam em `dados/pts-br-sem-correspondencia.csv` e não entram na tabela principal.",
        "",
        "## glossário (palavras aprovadas do ste)",
        "",
        "| status | linhas |",
        "|---|---|",
    ]
    for st, n in collections.Counter(g["status"] for g in glossario).most_common():
        linhas.append(f"| {st} | {n} |")
    linhas += [
        "",
        "PENDENTE: palavra aprovada do ste sem par no pts-br. a fase 3 propõe o termo_pt.",
        "",
        f"## conflitos: mais de uma palavra do pts-br para a mesma palavra do ste ({len(conflitos)})",
        "",
        "a primeira palavra da lista entrou como termo_pt (equivalente antes de parcial). as outras ficam para decisão na revisão.",
        "",
        "| ste | candidatos pt (tipo) |",
        "|---|---|",
    ]
    for s, cands in conflitos:
        linhas.append(f"| {s['termo_en']} ({s['classe']}) | " +
                      ", ".join(f"{e['palavra']} ({t})" for t, e in cands) + " |")
    linhas += [
        "",
        f"## termo_pt só com par parcial ({len(so_parcial)})",
        "",
        "o significado do pts-br é mais estreito, mais largo ou de outro domínio. pedem atenção na revisão.",
        "",
        "| ste | termo_pt |",
        "|---|---|",
    ]
    for s, e in so_parcial:
        linhas.append(f"| {s['termo_en']} ({s['classe']}) | {e['palavra']} ({e['classe']}) |")
    (DADOS / "relatorio-mapeamento.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
