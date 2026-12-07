"""conferências da fase 3: glossário completo em PROPOSTA."""
import csv
import pathlib
import subprocess
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def ler(caminho):
    with open(RAIZ / caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class TestFase3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = ler("dados/intermediario/glossario-fase3.csv")

    def test_script_regenera_os_mesmos_arquivos(self):
        caminhos = ("dados/intermediario/glossario-fase3.csv", "dados/fontes-significado.csv", "dados/relatorio-fase3.md")
        antes = {p: (RAIZ / p).read_bytes() for p in caminhos}
        subprocess.run([sys.executable, "-I", "scripts/aplicar_fase3.py"], cwd=RAIZ, check=True,
                       capture_output=True)
        for p, conteudo in antes.items():
            self.assertEqual((RAIZ / p).read_bytes(), conteudo, f"{p} desatualizado: rode o script")

    def test_todas_as_linhas_completas(self):
        self.assertEqual(len(self.g), 879)
        for x in self.g:
            self.assertEqual(x["status"], "PROPOSTA", x["id"])
            for campo in ("termo_pt", "significado_pt", "exemplo_pt", "fonte_pt"):
                self.assertTrue(x[campo], f"{x['id']}: {campo} vazio")

    def test_nao_usar_nunca_e_termo_pt(self):
        termos = {x["termo_pt"].lower() for x in self.g}
        for x in self.g:
            for w in (p.strip().lower() for p in x["nao_usar_pt"].split(";")):
                if w:
                    self.assertNotIn(w, termos, f"{x['id']}: {w}")


if __name__ == "__main__":
    unittest.main()
