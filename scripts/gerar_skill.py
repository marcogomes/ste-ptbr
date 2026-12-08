#!/usr/bin/env python3
"""gera a skill ste-ptbr para o claude a partir da versão publicada.

  python3 -I scripts/gerar_skill.py              grava skill/ste-ptbr/ e dist/ste-ptbr-VERSAO.skill
  python3 -I scripts/gerar_skill.py --verificar  confere se skill/ste-ptbr/ está em dia

a skill leva a tabela e o linter da pasta site/public/ste-ptbr/vVERSAO/, com os mesmos hashes
publicados, para funcionar sem acesso à rede. modelos em docs/skill/.
"""
import csv
import hashlib
import io
import pathlib
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gerar_publicacao as pub  # noqa: E402

RAIZ = pub.RAIZ
MODELOS = RAIZ / "docs" / "skill"
DESTINO = RAIZ / "skill" / "ste-ptbr"
DIST = RAIZ / "dist"


def arquivos():
    versao = (pub.DADOS / "VERSAO").read_text(encoding="utf-8").strip()
    pasta = pub.SITE / "ste-ptbr" / f"v{versao}"
    if not pasta.exists():
        sys.exit(f"erro: {pasta} não existe. rode scripts/gerar_publicacao.py antes.")
    csv_bytes = (pasta / "glossario.csv").read_bytes()
    zip_nome = f"ste-ptbr-linter-{versao}.zip"
    zip_bytes = (pasta / zip_nome).read_bytes()
    linhas = sum(1 for _ in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))))
    campos = {
        "versao": versao, "linhas": linhas, "creditos": pub.CREDITOS,
        "url_base": f"{pub.URL_SITE}/ste-ptbr/v{versao}/", "url_raiz": f"{pub.URL_SITE}/ste-ptbr/",
    }
    publicados = (pasta / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for n, b in (("glossario.csv", csv_bytes), (zip_nome, zip_bytes)):
        if f"{hashlib.sha256(b).hexdigest()}  {n}" not in publicados:
            sys.exit(f"erro: {n} diferente do publicado em {pasta}")
    campos["sha_zip"] = hashlib.sha256(zip_bytes).hexdigest()
    # o claude.ai não aceita .zip dentro de uma skill: o linter vai extraído, arquivo por arquivo,
    # com o sha-256 de cada um. os arquivos são os do zip publicado, byte a byte.
    linter = {}
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        for nome in z.namelist():
            # arquivos que começam com ponto (.vale.ini) ficam de fora: o claude.ai descarta esses
            # arquivos ao instalar a skill. o .vale.ini só serve para o vale; o ste_lint.py não usa.
            if not nome.endswith("/") and not pathlib.PurePosixPath(nome).name.startswith("."):
                linter["linter/" + nome] = z.read(nome)
    sums = "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n"
                   for n, b in [("assets/glossario.csv", csv_bytes)] + sorted(linter.items()))

    def modelo(nome):
        texto = (MODELOS / nome).read_text(encoding="utf-8")
        for k, v in campos.items():
            texto = texto.replace("{" + k + "}", str(v))
        return texto.encode("utf-8")

    return versao, {
        "SKILL.md": modelo("SKILL.modelo.md"),
        "assets/glossario.csv": csv_bytes,
        **linter,
        "SHA256SUMS": sums.encode("utf-8"),
        "assets/TERMOS-TECNICOS.modelo.md": (MODELOS / "TERMOS-TECNICOS.modelo.md").read_bytes(),
        "scripts/preparar.sh": modelo("scripts/preparar.modelo.sh"),
        "scripts/buscar.py": (MODELOS / "scripts" / "buscar.py").read_bytes(),
    }


def pacote(arq):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for nome in sorted(arq):
            info = zipfile.ZipInfo(f"ste-ptbr/{nome}", pub.ZIP_DATA)
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            z.writestr(info, arq[nome])
    return buf.getvalue()


def main(argv):
    versao, arq = arquivos()
    if "--verificar" in argv:
        ruins = [n for n, b in arq.items() if not (DESTINO / n).exists() or (DESTINO / n).read_bytes() != b]
        extras = [str(p.relative_to(DESTINO)) for p in DESTINO.rglob("*")
                  if p.is_file() and str(p.relative_to(DESTINO)) not in arq]
        if ruins or extras:
            print("desatualizado:", ", ".join(ruins + extras))
            return 1
        print(f"ok: skill/ste-ptbr em dia com a versão {versao}")
        return 0
    for n, b in arq.items():
        p = DESTINO / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
    DIST.mkdir(exist_ok=True)
    saida = DIST / f"ste-ptbr-{versao}.skill"
    saida.write_bytes(pacote(arq))
    print(f"skill gravada em {DESTINO.relative_to(RAIZ)} e {saida.relative_to(RAIZ)}"
          f" (sha-256 {hashlib.sha256(saida.read_bytes()).hexdigest()})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
