"""fase 6: arquivos públicos da versão."""
import pathlib
import subprocess
import sys
import tempfile
import unittest
import zipfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
VERSAO = (RAIZ / "dados" / "VERSAO").read_text(encoding="utf-8").strip()
PASTA = RAIZ / "site" / "public" / "ste-ptbr" / f"v{VERSAO}"


def rodar(*args, cwd=RAIZ):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True)


class TestPublicacao(unittest.TestCase):
    def test_site_em_dia(self):
        r = rodar("-I", "scripts/gerar_publicacao.py", "--verificar")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_versao_publicada_so_aprovada(self):
        r = rodar("-I", "scripts/validar.py", "--publicacao", PASTA)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_nada_da_asd_alem_das_palavras(self):
        # o texto da asd (significados e exemplos em inglês) fica só em fonte/ste
        proibidos = ("significado_en", "exemplos_ste", "STE EXAMPLE", "In a diagonal direction")
        for p in (RAIZ / "site" / "public").rglob("*"):
            if p.is_file() and p.suffix in (".csv", ".json", ".html", ".md"):
                texto = p.read_text(encoding="utf-8")
                for t in proibidos:
                    self.assertNotIn(t, texto, f"{p}: {t}")

    def test_hashes_conferem(self):
        import hashlib
        for linha in (PASTA / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            h, nome = linha.split("  ")
            self.assertEqual(hashlib.sha256((PASTA / nome).read_bytes()).hexdigest(), h, nome)

    def test_linter_empacotado_roda_sozinho(self):
        with tempfile.TemporaryDirectory() as d:
            zipfile.ZipFile(PASTA / f"ste-ptbr-linter-{VERSAO}.zip").extractall(d)
            base = pathlib.Path(d) / f"ste-ptbr-linter-{VERSAO}"
            ok = rodar("linter/ste_lint.py", "testes/linter/conforme.md", "--termos",
                       "testes/linter/termos-tecnicos.md", cwd=base)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            ruim = rodar("linter/ste_lint.py", "testes/linter/com-erros.md", "--termos",
                         "testes/linter/termos-tecnicos.md", cwd=base)
            self.assertEqual(ruim.returncode, 1)


if __name__ == "__main__":
    unittest.main()
