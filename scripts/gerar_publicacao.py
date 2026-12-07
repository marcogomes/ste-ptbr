#!/usr/bin/env python3
"""fase 6: gera os arquivos públicos de uma versão em site/public/ste-ptbr/v<versão>/.

uso:
  python3 -I scripts/gerar_publicacao.py              grava os arquivos
  python3 -I scripts/gerar_publicacao.py --verificar  sai com 1 se algum arquivo estiver desatualizado

arquivos da versão (todos com sha-256 em SHA256SUMS e na página):
  glossario.csv, glossario.json        só linhas APROVADA, colunas da especificação (sem texto da asd)
  fontes-significado.csv               crédito do wikcionário por linha (cc by-sa 4.0)
  ste-ptbr-linter-<versão>.zip         linter pronto para rodar (python 3.9+, sem dependências)
  instrucao-agentes.md                 instrução de projeto para agentes, com url versionada e hashes
  CHANGELOG.md
  index.html                           página da versão

também atualiza site/public/ste-ptbr/index.html e o redirecionamento de /ste-ptbr/latest/.
"""
import csv
import hashlib
import html
import io
import json
import pathlib
import sys
import zipfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
SITE = RAIZ / "site" / "public"
URL_SITE = "https://marcogomes.com"
COLUNAS = ["id", "termo_en_ste", "classe", "significado_pt", "termo_pt", "nao_usar_pt",
           "exemplo_pt", "fonte_pt", "status", "versao"]
DATA_VERSAO = {"1.0.0": "2026-12-07", "1.0.1": "2026-12-07"}
ZIP_DATA = (2026, 12, 7, 0, 0, 0)
ARQUIVOS_LINTER = [
    "linter/README.md", "linter/ste_lint.py", "linter/.vale.ini", "linter/dicionario-ste-ptbr.md",
    "upstream/PROVENIENCIA.md", "upstream/pts-br/LICENSE", "upstream/pts-br/04-termos-tecnicos.md",
    "upstream/pts-br/tools/check_spec.py", "upstream/pts-br/tools/lista_branca.py",
    "testes/linter/termos-tecnicos.md", "testes/linter/conforme.md", "testes/linter/com-erros.md",
]
CREDITOS = (
    "tabela ste-ptbr, cc by-sa 4.0, marco gomes. lista de palavras em inglês: asd-ste100 simplified technical "
    "english, issue 9 (asd, marca registrada na ue); esta tabela não é tradução oficial e não tem aprovação da asd. "
    "termos, exemplos e linter do pts-br 1.0.0 (cc by 4.0, dvwinck, github.com/dvwinck/pts-br). significados "
    "adaptados do wikcionário (pt.wiktionary.org, colaboradores do wikcionário, cc by-sa 4.0); o verbete de cada "
    "linha está em fontes-significado.csv.")


def sha(dados):
    return hashlib.sha256(dados).hexdigest()


def csv_bytes(linhas, campos):
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=campos, lineterminator="\n")
    w.writeheader()
    w.writerows(linhas)
    return buf.getvalue().encode("utf-8")


def zip_linter(versao):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        nomes = ARQUIVOS_LINTER + sorted(
            str(p.relative_to(RAIZ)) for p in (RAIZ / "linter" / "vale" / "STEPTBR").glob("*.yml"))
        for nome in nomes:
            info = zipfile.ZipInfo(f"ste-ptbr-linter-{versao}/{nome}", ZIP_DATA)
            info.compress_type = zipfile.ZIP_STORED  # sem compressão: bytes iguais em qualquer zlib
            info.external_attr = 0o644 << 16
            z.writestr(info, (RAIZ / nome).read_bytes())
    return buf.getvalue()


def pagina_versao(versao, linhas, hashes, url_base):
    e = html.escape
    downloads = "\n".join(
        f'<tr><td><a href="{e(n)}">{e(n)}</a></td><td><code>{h}</code></td></tr>' for n, h in hashes.items())
    corpo = "\n".join(
        "<tr>" + "".join(f"<td>{e(l[c])}</td>" for c in
                         ("termo_en_ste", "classe", "termo_pt", "significado_pt", "nao_usar_pt", "exemplo_pt"))
        + "</tr>" for l in linhas)
    return f"""<!doctype html>
<html lang="pt-br">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ste-ptbr {versao}</title>
<style>
  body {{ font: 15px/1.5 system-ui, sans-serif; margin: 2rem auto; max-width: 72rem; padding: 0 1rem; color: #1f1f1f; }}
  h1 {{ font-size: 1.6rem; margin-bottom: .2rem; }}
  code {{ font-size: .8rem; word-break: break-all; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ border-bottom: 1px solid #e3e3e3; padding: .35rem .5rem; text-align: left; vertical-align: top; }}
  th {{ background: #f3f3f3; position: sticky; top: 0; }}
  #busca {{ padding: .4rem; width: 20rem; max-width: 100%; margin: .5rem 0 1rem; }}
  .nota {{ color: #555; font-size: .9rem; }}
</style>
</head>
<body>
<h1>ste-ptbr {versao}</h1>
<p class="nota">publicada em {DATA_VERSAO.get(versao, "")}. {len(linhas)} palavras aprovadas.</p>
<p>tabela que liga cada palavra aprovada do asd-ste100 issue 9 a uma palavra em português do brasil, com um
significado e um exemplo. regra: uma palavra em inglês, uma classe e um significado levam a um único termo em
português. serve de fonte única para agentes de ia que escrevem português técnico controlado. a conformidade do
texto é conferida por um linter, fora do modelo.</p>

<h2>arquivos desta versão</h2>
<p>use a url com a versão: <code>{e(url_base)}</code>. confira o sha-256 antes de usar.</p>
<table>
<thead><tr><th>arquivo</th><th>sha-256</th></tr></thead>
<tbody>
{downloads}
</tbody>
</table>

<h2>tabela</h2>
<input id="busca" type="search" placeholder="filtrar por palavra" aria-label="filtrar a tabela">
<table id="tabela">
<thead><tr><th>ste</th><th>classe</th><th>termo_pt</th><th>significado</th><th>não usar</th><th>exemplo</th></tr></thead>
<tbody>
{corpo}
</tbody>
</table>

<h2>créditos e licença</h2>
<p class="nota">{e(CREDITOS)}</p>
<p class="nota">mudanças: <a href="CHANGELOG.md">CHANGELOG.md</a>. outras versões: <a href="../">/ste-ptbr/</a>.</p>
<script data-cfasync="false">
  const busca = document.getElementById("busca");
  const linhas = [...document.querySelectorAll("#tabela tbody tr")];
  busca.addEventListener("input", () => {{
    const q = busca.value.trim().toLowerCase();
    for (const tr of linhas) tr.hidden = q && !tr.textContent.toLowerCase().includes(q);
  }});
</script>
</body>
</html>
"""


def pagina_raiz(versao):
    def chave(v):
        return tuple(int(x) for x in v.split("."))
    itens = "\n".join(
        f'<li><a href="v{v}/">v{v}</a> ({d}){": versão atual" if v == versao else ""}</li>'
        for v, d in sorted(DATA_VERSAO.items(), key=lambda x: chave(x[0]), reverse=True)
        if chave(v) <= chave(versao))
    return f"""<!doctype html>
<html lang="pt-br">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ste-ptbr</title>
<style>
  body {{ font: 16px/1.5 system-ui, sans-serif; max-width: 40rem; margin: 3rem auto; padding: 0 1rem; color: #1f1f1f; }}
  code {{ background: #f2f2f2; padding: 0 .25rem; }}
</style>
</head>
<body>
<h1>ste-ptbr</h1>
<p>tabela que liga o vocabulário aprovado do asd-ste100 issue 9 ao português do brasil, para textos técnicos
controlados escritos por pessoas e por agentes de ia.</p>
<h2>versões</h2>
<ul>
{itens}
</ul>
<p><code>/ste-ptbr/latest/</code> leva à versão atual. agentes usam sempre a url com a versão.</p>
<p>{html.escape(CREDITOS)}</p>
</body>
</html>
"""


def arquivos_esperados():
    versao = (DADOS / "VERSAO").read_text(encoding="utf-8").strip()
    with open(DADOS / "glossario.csv", encoding="utf-8", newline="") as f:
        linhas = [l for l in csv.DictReader(f) if l["status"] == "APROVADA"]
    with open(DADOS / "fontes-significado.csv", encoding="utf-8", newline="") as f:
        ids = {l["id"] for l in linhas}
        fontes = [l for l in csv.DictReader(f) if l["id"] in ids]
        campos_fontes = list(fontes[0].keys())
    pasta = SITE / "ste-ptbr" / f"v{versao}"
    url_base = f"{URL_SITE}/ste-ptbr/v{versao}/"

    arq = {}
    arq["glossario.csv"] = csv_bytes(linhas, COLUNAS)
    arq["glossario.json"] = (json.dumps({
        "nome": "ste-ptbr", "versao": versao, "data": DATA_VERSAO.get(versao, ""),
        "url": url_base + "glossario.json", "licenca": "CC BY-SA 4.0", "creditos": CREDITOS,
        "colunas": COLUNAS, "linhas": linhas}, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    arq["fontes-significado.csv"] = csv_bytes(fontes, campos_fontes)
    arq[f"ste-ptbr-linter-{versao}.zip"] = zip_linter(versao)
    arq["CHANGELOG.md"] = (RAIZ / "CHANGELOG.md").read_bytes()
    modelo = (RAIZ / "docs" / "instrucao-agentes.modelo.md").read_text(encoding="utf-8")
    arq["instrucao-agentes.md"] = modelo.format(
        versao=versao, url_base=url_base, sha_glossario=sha(arq["glossario.csv"]),
        sha_linter=sha(arq[f"ste-ptbr-linter-{versao}.zip"])).encode("utf-8")
    hashes = {n: sha(d) for n, d in arq.items()}
    arq["SHA256SUMS"] = "".join(f"{h}  {n}\n" for n, h in hashes.items()).encode("utf-8")
    arq["index.html"] = pagina_versao(versao, linhas, hashes, url_base).encode("utf-8")

    saida = {pasta / n: d for n, d in arq.items()}
    saida[SITE / "ste-ptbr" / "index.html"] = pagina_raiz(versao).encode("utf-8")
    saida[SITE / "_redirects"] = (
        "# /latest/ aponta para a versão atual. agentes usam a url versionada, nunca /latest/.\n"
        f"/ste-ptbr/latest /ste-ptbr/v{versao}/ 302\n"
        f"/ste-ptbr/latest/* /ste-ptbr/v{versao}/:splat 302\n").encode("utf-8")
    return saida


def main():
    arquivos = arquivos_esperados()
    if "--verificar" in sys.argv:
        velhos = [p for p, d in arquivos.items() if not p.exists() or p.read_bytes() != d]
        for p in velhos:
            print(f"desatualizado: {p.relative_to(RAIZ)}")
        print("ok: site/public em dia com a tabela" if not velhos else "rode python3 -I scripts/gerar_publicacao.py")
        return 1 if velhos else 0
    for p, d in arquivos.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(d)
    print(f"{len(arquivos)} arquivos gravados em site/public/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
