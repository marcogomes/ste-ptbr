#!/usr/bin/env bash
# confere o sha-256 de cada arquivo da skill ste-ptbr {versao} e copia o linter para a pasta atual.
set -euo pipefail
SKILL="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DESTINO="${1:-.}"
(cd "$SKILL" && sha256sum -c --quiet SHA256SUMS) || {
  echo "erro: hash diferente do publicado em {url_base}. não use estes arquivos." >&2
  exit 1
}
rm -rf "$DESTINO/ste-ptbr-linter-{versao}"
cp -R "$SKILL/linter/ste-ptbr-linter-{versao}" "$DESTINO/"
echo "ok: hashes conferidos. linter em $DESTINO/ste-ptbr-linter-{versao}/linter/ste_lint.py"
