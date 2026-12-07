# linter ste-ptbr

confere se um texto usa só o vocabulário aprovado da tabela ste-ptbr e as regras de estilo do pts-br.

## como rodar

```
python3 linter/ste_lint.py TEXTO.md --termos TERMOS-TECNICOS.md
```

- sai com 0 quando o texto está conforme (nenhum alerta de regra e nenhuma palavra fora da tabela) e com 1 em qualquer outro caso
- `--termos`: tabela markdown com os termos técnicos do seu projeto (ste, regra 1.5), colunas `Termo` e, se quiser, `Sinônimos não aprovados`. exemplo em `testes/linter/termos-tecnicos.md`
- `--json SAIDA.json`: grava o resultado para outra ferramenta ler

com o vale, só as regras (sem a lista branca):

```
vale --config linter/.vale.ini TEXTO.md
```

em ci, os dois rodam no workflow `.github/workflows/ci.yml`.

## o que vem de onde

| arquivo | origem |
|---|---|
| `dicionario-ste-ptbr.md` | gerado de `dados/glossario.csv` (linhas APROVADA) por `scripts/gerar_linter.py` |
| `vale/STEPTBR/PalavrasNaoAprovadas.yml` | gerado da coluna nao_usar_pt, com as formas flexionadas, pelo gerador do pts-br |
| `vale/STEPTBR/*.yml` (outras) | regras de estilo do pts-br 1.0.0, copiadas sem alteração |
| `ste_lint.py` | roda `upstream/pts-br/tools/check_spec.py` com o nosso dicionário e as nossas regras |

ficam de fora 2 regras do pts-br: `PalavrasNaoAprovadas` (trocada pela nossa) e `OMesmo` (o ste aprova SAME, pronome, como O MESMO).

não proibimos uma forma que o pts-br aprova (ex.: "suporte", "alerta") nem os homógrafos de `HOMOGRAFOS` em `scripts/gerar_linter.py` (ex.: "alavanca"). essas palavras, quando estão fora da tabela, aparecem na lista branca.

## limites

- a lista branca confere a forma da palavra, não o significado. "abrir" com outro significado passa
- o texto precisa estar em markdown ou texto simples
- `check_spec.py` e `lista_branca.py` são do pts-br (cc by 4.0, dvwinck); este diretório só gera os dados que eles leem
