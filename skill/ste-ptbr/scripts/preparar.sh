#!/usr/bin/env bash
# confere os hashes dos arquivos da skill ste-ptbr 1.0.1 e extrai o linter na pasta atual.
set -euo pipefail
ASSETS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../assets" && pwd)"
DESTINO="${1:-.}"
(cd "$ASSETS" && sha256sum -c --quiet SHA256SUMS) || {
  echo "erro: hash diferente do publicado em https://marcogomes.com/ste-ptbr/v1.0.1/. não use estes arquivos." >&2
  exit 1
}
python3 - "$ASSETS/ste-ptbr-linter-1.0.1.zip" "$DESTINO" <<'PY'
import sys, zipfile
zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])
PY
echo "ok: hashes conferidos. linter em $DESTINO/ste-ptbr-linter-1.0.1/linter/ste_lint.py"
