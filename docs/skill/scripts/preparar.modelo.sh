#!/usr/bin/env bash
# confere os hashes dos arquivos da skill ste-ptbr {versao} e extrai o linter na pasta atual.
set -euo pipefail
ASSETS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../assets" && pwd)"
DESTINO="${1:-.}"
(cd "$ASSETS" && sha256sum -c --quiet SHA256SUMS) || {
  echo "erro: hash diferente do publicado em {url_base}. não use estes arquivos." >&2
  exit 1
}
python3 - "$ASSETS/ste-ptbr-linter-{versao}.zip" "$DESTINO" <<'PY'
import sys, zipfile
zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])
PY
echo "ok: hashes conferidos. linter em $DESTINO/ste-ptbr-linter-{versao}/linter/ste_lint.py"
