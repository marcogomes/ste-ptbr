"""linter ste-ptbr: regras geradas da tabela, textos de exemplo e consistência da própria tabela."""
import csv
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
LINT = RAIZ / "linter" / "ste_lint.py"
CHECK_SPEC = RAIZ / "upstream" / "pts-br" / "tools" / "check_spec.py"
TERMOS = RAIZ / "testes" / "linter" / "termos-tecnicos.md"


def rodar(*args):
    return subprocess.run([sys.executable, *map(str, args)], cwd=RAIZ, capture_output=True, text=True)


def glossario():
    with open(RAIZ / "dados" / "glossario.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class TestLinter(unittest.TestCase):
    def test_regras_em_dia_com_a_tabela(self):
        r = rodar("-I", RAIZ / "scripts" / "gerar_linter.py", "--verificar")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_texto_conforme_passa(self):
        r = rodar(LINT, RAIZ / "testes" / "linter" / "conforme.md", "--termos", TERMOS)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 alerta(s) de regra, 0 palavra(s) fora da tabela", r.stdout)

    def test_imprime_sha256_do_texto_antes_do_resultado(self):
        import hashlib
        arq = RAIZ / "testes" / "linter" / "conforme.md"
        r = rodar(LINT, arq, "--termos", TERMOS)
        linhas = r.stdout.strip().splitlines()
        h = hashlib.sha256(arq.read_bytes()).hexdigest()
        self.assertEqual(linhas[-2], f"texto: {arq} sha-256 {h}")
        self.assertTrue(linhas[-1].endswith("-> conforme"), linhas[-1])

    def test_texto_com_erros_falha_nos_pontos_esperados(self):
        r = rodar(LINT, RAIZ / "testes" / "linter" / "com-erros.md", "--termos", TERMOS)
        self.assertEqual(r.returncode, 1)
        esperados = [
            "'Aborte' não é aprovada. Use 'cancelar'",
            "'Retire' não é aprovada. Use 'remover'",
            "'Acarrete' não é aprovada. Use 'causar'",
            "'demonstrar' não é aprovada. Use 'mostrar'",
            "'Caso' não é aprovada. Use 'se'",
            "[FuturoSimples]",
            "[Haver]",
            "fora da tabela: 'higienize'",
            "fora da tabela: 'visa'",
        ]
        for e in esperados:
            self.assertIn(e, r.stdout)

    def _regras_em(self, linhas, regra=None):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write("\n\n".join(linhas) + "\n")
        args = [CHECK_SPEC, "--regras", RAIZ / "linter" / "vale" / "STEPTBR", f.name]
        if regra:
            args[1:1] = ["--regra", regra]
        return rodar(*args).stdout

    def test_exemplos_da_tabela_passam_nas_regras(self):
        saida = self._regras_em([g["exemplo_pt"] for g in glossario()])
        self.assertIn("Total: 0 alerta(s)", saida, saida[-2000:])

    def test_termos_aprovados_nao_sao_proibidos(self):
        termos = [re.sub(r"\s*(\.\.\.|\+)\s*", " ", g["termo_pt"]).replace("INFINITIVO", "").lower()
                  for g in glossario()]
        saida = self._regras_em(termos, "PalavrasNaoAprovadas")
        self.assertIn("Total: 0 alerta(s)", saida, saida[-2000:])


if __name__ == "__main__":
    unittest.main()
