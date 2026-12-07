"""conferências do csv extraído do asd-ste100 issue 9 (fonte/ste/ste-issue9.csv)."""
import csv
import pathlib
import re
import unittest

CSV = pathlib.Path(__file__).resolve().parent.parent / "fonte" / "ste" / "ste-issue9.csv"

# 30 entradas sorteadas (semente 20261207, 10 páginas) e conferidas à mão contra o pdf
AMOSTRA = {
    "ste-0109": ("ALWAYS", "adv", "aprovada"), "ste-0105": ("ALTERNATIVE", "adj", "aprovada"),
    "ste-0102": ("alternate", "adj", "nao_aprovada"), "ste-0329": ("cleanliness", "n", "nao_aprovada"),
    "ste-0324": ("circulate", "v", "nao_aprovada"), "ste-0321": ("circa", "prep", "nao_aprovada"),
    "ste-0333": ("CLEARLY", "adv", "aprovada"), "ste-0336": ("clip", "v", "nao_aprovada"),
    "ste-0338": ("CLOGGED", "adj", "aprovada"), "ste-0416": ("contaminant", "n", "nao_aprovada"),
    "ste-0415": ("CONTAINER", "n", "aprovada"), "ste-0420": ("contiguous", "adj", "nao_aprovada"),
    "ste-0578": ("DO", "v", "aprovada"), "ste-0580": ("doubt", "n", "nao_aprovada"),
    "ste-0579": ("don", "v", "nao_aprovada"), "ste-0588": ("drag", "v", "nao_aprovada"),
    "ste-0585": ("DOWNSTREAM", "adv", "aprovada"), "ste-0587": ("downward", "adv", "nao_aprovada"),
    "ste-0624": ("effort", "n", "nao_aprovada"), "ste-0628": ("EJECT", "v", "aprovada"),
    "ste-0627": ("either", "pron", "nao_aprovada"), "ste-1188": ("manipulate", "v", "nao_aprovada"),
    "ste-1187": ("MANDATORY", "adj", "aprovada"), "ste-1184": ("MAKE SURE", "v", "aprovada"),
    "ste-1243": ("MONITOR", "v", "aprovada"), "ste-1238": ("modify", "v", "nao_aprovada"),
    "ste-1242": ("momentary", "adj", "nao_aprovada"), "ste-1315": ("opaque", "adj", "nao_aprovada"),
    "ste-1305": ("omit", "v", "nao_aprovada"), "ste-1306": ("ON", "adj", "aprovada"),
}


def carregar():
    with open(CSV, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class TestSteCsv(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.linhas = carregar()
        cls.por_id = {l["id"]: l for l in cls.linhas}

    def test_totais(self):
        aprovadas = [l for l in self.linhas if l["status"] == "aprovada"]
        self.assertEqual(len(self.linhas), 2198)
        self.assertEqual(len(aprovadas), 879)

    def test_verbos_aprovados_iguais_a_lista_do_pdf(self):
        # a introdução da parte 2 (página 2-0-19) lista 208 verbos aprovados
        verbos = [l for l in self.linhas if l["status"] == "aprovada" and l["classe"] == "v"]
        self.assertEqual(len(verbos), 208)

    def test_ids_e_chaves_unicos(self):
        self.assertEqual(len(self.por_id), len(self.linhas))
        chaves = [(l["termo_en"], l["classe"]) for l in self.linhas]
        self.assertEqual(len(set(chaves)), len(chaves))

    def test_campos_obrigatorios(self):
        for l in self.linhas:
            if l["status"] == "aprovada":
                self.assertTrue(l["significado_en"], l["termo_en"])
            else:
                # 13 entradas só têm instrução de reescrita na nota de ajuda (ex.: act, whose)
                self.assertTrue(l["alternativas_en"] or l["ajuda_en"], l["termo_en"])

    def test_status_segue_a_caixa(self):
        for l in self.linhas:
            base = l["termo_en"].split(" (")[0]
            letras = [c for c in base if c.isalpha()]
            self.assertEqual(l["status"] == "aprovada", all(c.isupper() for c in letras), l["termo_en"])

    def test_sem_glifos_quebrados(self):
        for l in self.linhas:
            for v in l.values():
                self.assertNotIn("(cid:", v)
                self.assertFalse(re.search("[-]", v), v)

    def test_amostra_conferida(self):
        for i, esperado in AMOSTRA.items():
            l = self.por_id[i]
            self.assertEqual((l["termo_en"], l["classe"], l["status"]), esperado, i)


if __name__ == "__main__":
    unittest.main()
