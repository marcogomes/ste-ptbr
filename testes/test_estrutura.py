"""regras de estrutura do repositório."""
import pathlib
import subprocess
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent


class TestEstrutura(unittest.TestCase):
    def test_nenhum_pdf_versionado(self):
        # o documento da asd não pode entrar no repositório
        saida = subprocess.run(
            ["git", "ls-files", "*.pdf", "**/*.pdf"],
            cwd=RAIZ, capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(saida, "", f"pdf versionado: {saida}")

    def test_gitignore_bloqueia_pdf(self):
        self.assertIn("*.pdf", (RAIZ / ".gitignore").read_text().splitlines())

    def test_proveniencia_do_pts_br(self):
        texto = (RAIZ / "upstream" / "PROVENIENCIA.md").read_text()
        self.assertIn("8ada3258de062114010b048569c3825ef49d07e3", texto)
        self.assertTrue((RAIZ / "upstream" / "pts-br" / "LICENSE").is_file())


if __name__ == "__main__":
    unittest.main()
