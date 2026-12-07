#!/usr/bin/env bash
# confere o sha-256 de cada arquivo da skill ste-ptbr 1.0.1 e copia o linter para a pasta atual.
set -euo pipefail
SKILL="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DESTINO="${1:-.}"
(cd "$SKILL" && sha256sum -c --quiet SHA256SUMS) || {
  echo "erro: hash diferente do publicado em https://marcogomes.com/ste-ptbr/v1.0.1/. não use estes arquivos." >&2
  exit 1
}
rm -rf "$DESTINO/ste-ptbr-linter-1.0.1"
cp -R "$SKILL/linter/ste-ptbr-linter-1.0.1" "$DESTINO/"
echo "ok: hashes conferidos. linter em $DESTINO/ste-ptbr-linter-1.0.1/linter/ste_lint.py"
