# fonte/ste: dicionário asd-ste100 issue 9 em csv

**privado.** este csv contém texto da asd (significados, ajudas e exemplos). ele não pode ser publicado. da tabela pública entram só `termo_en` e `classe`.

## origem

- documento: asd-ste100 simplified technical english, issue 9, 2025-01-15, 434 páginas
- cópia oficial recebida pelo marco em 2026-12-07
- sha-256 do pdf usado: `817c78c1dde9922c6925453a9cd2ae68e3053ab70044f0a1ad8682c0138f4bfa`
- o pdf não está no repositório (`.gitignore` e teste `test_nenhum_pdf_versionado`)

## como gerar

```
pip install pdfplumber
python3 -I scripts/extrair_ste.py CAMINHO/asd-ste100-issue9.pdf fonte/ste/ste-issue9.csv
```

o script lê as páginas 149 a 434 (2-1-A1 a 2-1-Y2). detalhes de método no início do script.

## colunas

| coluna | conteúdo |
|---|---|
| id | `ste-0001` em diante, na ordem do pdf |
| termo_en | palavra ou locução, como no pdf (maiúsculas = aprovada) |
| classe | n, v, adj, adv, prep, pron, conj, art, prefix; vazio em 2 locuções sem classe (FOR EXAMPLE, such as) |
| formas_en | formas verbais listadas na entrada (ex.: DOES,DID,DONE) |
| status | aprovada ou nao_aprovada |
| significado_en | significado aprovado (só aprovadas). acepções numeradas ficam juntas |
| alternativas_en | alternativas aprovadas, separadas por ` ; ` |
| exemplos_ste, exemplos_nao_ste | exemplos das colunas 3 e 4, separados por ` \| ` |
| nota_en | texto fora do negrito na coluna 1 (ex.: "No other verb forms.") |
| ajuda_en | notas de ajuda (ícone de lâmpada) |
| pagina_pdf | página do pdf onde a entrada começa |

## resultado e conferência (2026-12-07)

- 2.198 entradas: 879 aprovadas e 1.319 não aprovadas
- aprovadas por classe: n 241, adj 229, v 208, adv 114, prep 46, pron 20, conj 17, art 3, sem classe 1 (FOR EXAMPLE)
- os 208 verbos aprovados batem um a um com a lista de verbos aprovados da página 2-0-19
- 30 entradas de 10 páginas sorteadas (semente 20261207: páginas 161, 190, 191, 201, 222, 223, 229, 306, 312, 321) conferidas à mão contra a imagem da página: palavra, classe, status, significado, alternativas e exemplos corretos. a lista está em `testes/test_ste_csv.py`
- o brief do projeto citava 875 aprovadas. o pdf da issue 9 tem 879 entradas aprovadas, contando a mesma palavra em classes diferentes como entradas separadas (ex.: DOWN adj, adv e prep)
- 13 entradas não aprovadas não têm alternativa: só uma instrução de reescrita na ajuda (ex.: act, whose, re-)

## correções feitas na extração

- glifos `(cid:N)` da fonte arial subconjunto viram `chr(N + 29)` (`[`, `]`, `%`); `(cid:151)` vira `µ`
- caracteres da fonte symbol na área privada (U+F0B0 etc.) viram `°`, `±`, `×`, `≥`, `≤`, `÷`
- em algumas páginas o texto das colunas começa até 9 pt antes do título da coluna (ex.: página 206); os limites das colunas usam 12 pt de folga
- hifenização de quebra de linha na palavra (`COUNTERCLOCK- WISE`) é desfeita; hífens reais (`DE-ENERGIZE`) ficam
- entradas com parênteses duplos, como `case (in case of) (conj)`, ficam com `termo_en = "case (in case of)"` e `classe = conj`
