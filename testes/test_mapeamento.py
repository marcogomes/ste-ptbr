"""conferências da fase 2: mapeamento pts-br → ste e glossário inicial."""
import csv
import pathlib
import subprocess
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def ler(caminho):
    with open(RAIZ / caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class TestMapeamento(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ste = [l for l in ler("fonte/ste/ste-issue9.csv") if l["status"] == "aprovada"]
        cls.glossario = ler("dados/intermediario/glossario-fase2.csv")
        cls.mapa = ler("dados/mapeamento-pts-br.csv")

    def test_script_regenera_os_mesmos_arquivos(self):
        antes = {p: (RAIZ / p).read_bytes() for p in
                 ("dados/intermediario/glossario-fase2.csv", "dados/mapeamento-pts-br.csv", "dados/relatorio-mapeamento.md")}
        subprocess.run([sys.executable, "-I", "scripts/mapear_pts_br.py"], cwd=RAIZ, check=True,
                       capture_output=True)
        for p, conteudo in antes.items():
            self.assertEqual((RAIZ / p).read_bytes(), conteudo, f"{p} desatualizado: rode o script")

    def test_uma_linha_por_aprovada_do_ste(self):
        self.assertEqual([g["id"] for g in self.glossario], [s["id"] for s in self.ste])

    def test_status_e_fonte(self):
        for g in self.glossario:
            self.assertIn(g["status"], {"PROPOSTA", "PENDENTE"})
            self.assertTrue(g["fonte_pt"])
            if g["status"] == "PROPOSTA":
                self.assertTrue(g["termo_pt"], g["id"])
            else:
                self.assertEqual(g["termo_pt"], "", g["id"])

    def test_todas_as_entradas_do_pts_br_classificadas(self):
        self.assertEqual(len(self.mapa), 723 + 362)
        tipos = {"E", "P", "via_alternativa", "sem_correspondencia"}
        for l in self.mapa:
            self.assertIn(l["tipo"], tipos)


if __name__ == "__main__":
    unittest.main()
