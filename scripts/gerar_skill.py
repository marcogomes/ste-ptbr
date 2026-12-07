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
    sums = "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n"
                   for n, b in (("glossario.csv", csv_bytes), (zip_nome, zip_bytes)))
    publicados = (pasta / "SHA256SUMS").read_text(encoding="utf-8")
    for linha in sums.splitlines():
        if linha not in publicados.splitlines():
            sys.exit(f"erro: hash da skill diferente do publicado: {linha}")

    def modelo(nome):
        texto = (MODELOS / nome).read_text(encoding="utf-8")
        for k, v in campos.items():
            texto = texto.replace("{" + k + "}", str(v))
        return texto.encode("utf-8")

    return versao, {
        "SKILL.md": modelo("SKILL.modelo.md"),
        "assets/glossario.csv": csv_bytes,
        f"assets/{zip_nome}": zip_bytes,
        "assets/SHA256SUMS": sums.encode("utf-8"),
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
            info.external_attr = (0o755 if nome.startswith("scripts/") else 0o644) << 16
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
        if n.startswith("scripts/"):
            p.chmod(0o755)
    DIST.mkdir(exist_ok=True)
    saida = DIST / f"ste-ptbr-{versao}.skill"
    saida.write_bytes(pacote(arq))
    print(f"skill gravada em {DESTINO.relative_to(RAIZ)} e {saida.relative_to(RAIZ)}"
          f" (sha-256 {hashlib.sha256(saida.read_bytes()).hexdigest()})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
