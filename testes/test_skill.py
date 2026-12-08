"""skill ste-ptbr para o claude (skill/ste-ptbr)."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SKILL = RAIZ / "skill" / "ste-ptbr"
VERSAO = (RAIZ / "dados" / "VERSAO").read_text(encoding="utf-8").strip()


def rodar(*args, cwd=RAIZ):
    return subprocess.run([*map(str, args)], cwd=cwd, capture_output=True, text=True)


class TestSkill(unittest.TestCase):
    def test_skill_em_dia(self):
        r = rodar(sys.executable, "-I", "scripts/gerar_skill.py", "--verificar")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_frontmatter(self):
        texto = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(texto.startswith("---\nname: ste-ptbr\ndescription: "))
        self.assertNotIn("{", texto.split("## créditos")[0].replace("{versao}", ""))

    def test_sem_arquivos_ocultos(self):
        # o claude.ai descarta arquivos que começam com ponto ao instalar a skill
        ocultos = [str(p) for p in SKILL.rglob(".*")]
        self.assertEqual(ocultos, [])

    def test_fluxo_completo(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            skill = d / "ste-ptbr"
            shutil.copytree(SKILL, skill)
            trab = d / "trab"
            trab.mkdir()
            r = rodar("bash", skill / "scripts" / "preparar.sh", cwd=trab)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            lint = trab / f"ste-ptbr-linter-{VERSAO}" / "linter" / "ste_lint.py"
            termos = trab / "TERMOS-TECNICOS.md"
            shutil.copy(skill / "assets" / "TERMOS-TECNICOS.modelo.md", termos)
            with open(termos, "a", encoding="utf-8") as f:
                f.write("| servidor | |\n")
            texto = trab / "TEXTO.md"
            texto.write_text("# teste\n\nse ocorrer uma falha, verifique o servidor.\n", encoding="utf-8")
            self.assertEqual(rodar(sys.executable, lint, texto, "--termos", termos, cwd=trab).returncode, 1)
            texto.write_text("# teste\n\nse acontecer uma falha, verifique o servidor.\n", encoding="utf-8")
            r = rodar(sys.executable, lint, texto, "--termos", termos, cwd=trab)
            self.assertEqual(r.returncode, 0, r.stdout)
            b = rodar(sys.executable, skill / "scripts" / "buscar.py", "ocorrer", cwd=trab)
            self.assertIn("NÃO USE. use acontecer", b.stdout)

    def test_hash_errado_para(self):
        with tempfile.TemporaryDirectory() as d:
            skill = pathlib.Path(d) / "ste-ptbr"
            shutil.copytree(SKILL, skill)
            (skill / "assets" / "glossario.csv").write_text("x\n", encoding="utf-8")
            r = rodar("bash", skill / "scripts" / "preparar.sh", cwd=d)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("hash diferente", r.stderr)


if __name__ == "__main__":
    unittest.main()
