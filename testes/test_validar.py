"""validação da tabela: as 5 invariantes."""
import copy
import csv
import pathlib
import subprocess
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import validar  # noqa: E402


def linha(i, en, termo, classe="v", nao_usar="", status="APROVADA", fonte="proposta"):
    return {"id": f"ste-{i:04d}", "termo_en_ste": en, "classe": classe, "significado_pt": "x",
            "termo_pt": termo, "nao_usar_pt": nao_usar, "exemplo_pt": "x", "fonte_pt": fonte,
            "status": status, "versao": "1.0.0"}


class TestValidar(unittest.TestCase):
    def test_tabela_real_passa(self):
        r = subprocess.run([sys.executable, "-I", "scripts/validar.py"], cwd=RAIZ, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_glossario_em_dia_com_as_decisoes(self):
        antes = (RAIZ / "dados" / "glossario.csv").read_bytes()
        subprocess.run([sys.executable, "-I", "scripts/aplicar_revisao.py"], cwd=RAIZ, check=True,
                       capture_output=True)
        self.assertEqual((RAIZ / "dados" / "glossario.csv").read_bytes(), antes,
                         "dados/glossario.csv desatualizado: rode scripts/aplicar_revisao.py")

    def base(self):
        return [linha(1, "REMOVE", "REMOVER", nao_usar="retirar"), linha(2, "INSTALL", "INSTALAR")]

    def invariantes(self, linhas, ste=None, excecoes=()):
        return {f[0] for f in validar.validar(linhas, ste, excecoes)}

    def test_base_sem_falhas(self):
        self.assertEqual(self.invariantes(self.base()), set())

    def test_1_termo_repetido_na_classe(self):
        l = self.base() + [linha(3, "TAKE OUT", "REMOVER")]
        self.assertEqual(self.invariantes(l), {1})
        exc = [{"termo_pt": "REMOVER", "classe": "v", "ids": "ste-0001;ste-0003"}]
        self.assertEqual(self.invariantes(l, excecoes=exc), set())

    def test_1_classe_diferente_pode(self):
        l = self.base() + [linha(3, "REMOVAL", "REMOVER", classe="n")]
        self.assertEqual(self.invariantes(l), set())

    def test_2_aprovada_do_ste_sem_linha(self):
        ste = [{"id": "ste-0001", "termo_en": "REMOVE", "classe": "v"},
               {"id": "ste-0009", "termo_en": "OPEN", "classe": "v"}]
        self.assertEqual(self.invariantes(self.base(), ste), {2})
        l = self.base()
        l[1]["termo_pt"] = ""
        ste = [{"id": "ste-0002", "termo_en": "INSTALL", "classe": "v"}]
        self.assertEqual(self.invariantes(l, ste), {2})
        l[1]["status"] = "PENDENTE"
        self.assertEqual(self.invariantes(l, ste), set())

    def test_3_nao_usar_que_e_termo(self):
        l = self.base()
        l[0]["nao_usar_pt"] = "retirar; instalar (verbo)"
        self.assertEqual(self.invariantes(l), {3})

    def test_4_fonte_e_status(self):
        l = self.base()
        l[0]["fonte_pt"] = ""
        l[1]["status"] = "OK"
        self.assertEqual(self.invariantes(l), {4})

    def test_5_publicacao_so_aprovada(self):
        import json
        import tempfile
        l = self.base() + [linha(3, "OPEN", "ABRIR", status="REJEITADA")]
        with tempfile.TemporaryDirectory() as d:
            pub = [r for r in l if r["status"] == "APROVADA"]
            ruim = copy.deepcopy(l)
            for nome, linhas in (("bom", pub), ("ruim", ruim)):
                p = pathlib.Path(d) / nome
                p.mkdir()
                with open(p / "glossario.csv", "w", encoding="utf-8", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=validar.COLUNAS)
                    w.writeheader()
                    w.writerows(linhas)
                (p / "glossario.json").write_text(json.dumps({"linhas": linhas}), encoding="utf-8")
            self.assertEqual(validar.validar_publicacao(pathlib.Path(d) / "bom", l), [])
            self.assertEqual({f[0] for f in validar.validar_publicacao(pathlib.Path(d) / "ruim", l)}, {5})


if __name__ == "__main__":
    unittest.main()
