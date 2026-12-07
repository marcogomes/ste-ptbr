# ste-ptbr

tabela controlada que liga cada palavra aprovada do asd-ste100 issue 9 (inglês técnico simplificado) a uma palavra em português do brasil. regra da tabela: uma palavra em inglês, uma classe e um significado levam a uma única palavra em português.

a tabela é a fonte única para agentes de ia que escrevem português técnico controlado. a conformidade do texto é conferida por linter (vale e check_spec.py), fora do modelo.

publicação prevista: https://marcogomes.com/ste-ptbr/v1.0.0/ e /ste-ptbr/latest/.

## estrutura

| pasta | conteúdo | público |
|---|---|---|
| `fonte/ste/` | extração do dicionário asd-ste100 issue 9 (csv) e o script que extrai | não |
| `upstream/pts-br/` | cópia do pts-br 1.0.0 (cc by 4.0), sem alterações | sim, no repositório de origem |
| `dados/` | glossario.csv (fonte de verdade) e o json gerado | sim, só colunas liberadas e linhas APROVADA |
| `scripts/` | extração, mapeamento, validação e geração das regras do linter | não |
| `testes/` | testes dos scripts e textos de exemplo do linter | não |
| `site/` | worker da cloudflare com os arquivos estáticos de /ste-ptbr/ | é o que vai ao ar |

o pdf do asd-ste100 não entra neste repositório. a licença da asd proíbe reproduzir o documento sem autorização escrita. a tabela pública usa só a lista de palavras em inglês e textos próprios em português.

## licenças

- dados publicados: cc by-sa 4.0, por causa das definições escritas a partir do wikcionário (cc by-sa 4.0)
- pts-br: cc by 4.0, dvwinck, https://github.com/dvwinck/pts-br
- asd-ste100: propriedade da asd. este projeto não é tradução oficial e não tem aprovação da asd
- código deste repositório: a definir

## como gerar a tabela

```
python3 -I scripts/mapear_pts_br.py     # fase 2: pts-br → ste, glossário intermediário
python3 -I scripts/aplicar_fase3.py     # fase 3: propostas e significados (intermediário)
python3 -I scripts/aplicar_revisao.py   # fase 4: decisões da revisão → dados/glossario.csv
python3 -I scripts/gerar_linter.py      # fase 5: regras vale e dicionário do linter
python3 -I scripts/gerar_publicacao.py  # fase 6: site/public/ste-ptbr/vX.Y.Z/ (csv, json, zip, hashes, página)
python3 -I scripts/validar.py --publicacao site/public/ste-ptbr/v$(cat dados/VERSAO)
python3 -I scripts/gerar_skill.py      # skill/ste-ptbr/ e dist/ste-ptbr-VERSAO.skill para o claude
```

## como rodar os testes

```
python3 -m unittest discover -s testes
cd site && npx wrangler deploy --dry-run
```
