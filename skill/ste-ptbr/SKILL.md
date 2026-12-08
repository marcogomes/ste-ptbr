---
name: ste-ptbr
description: escreve, reescreve e revisa texto técnico em português controlado com a tabela ste-ptbr (asd-ste100 para pt-br) e entrega o texto só depois que o linter mostra "conforme". use quando pedirem português técnico controlado, ste, ste-ptbr, simplified technical english em português, procedimento ou manual em linguagem controlada, ou quando as instruções do projeto mandarem seguir a instrução ste-ptbr.
---

# ste-ptbr 1.0.1

texto técnico em português controlado: uma palavra, uma classe, um significado. a tabela ste-ptbr liga as palavras aprovadas do asd-ste100 issue 9 ao português do brasil. o linter confere o texto fora do modelo. um texto só está pronto quando o linter mostra "conforme".

## arquivos desta skill

- `assets/glossario.csv`: a tabela (879 palavras aprovadas). colunas: termo_en_ste, classe, significado_pt, termo_pt, nao_usar_pt, exemplo_pt
- `linter/ste-ptbr-linter-1.0.1/`: o linter (python 3, sem dependências). são os arquivos do zip publicado em https://marcogomes.com/ste-ptbr/v1.0.1/ (sha-256 do zip `f06ed5cebc81a8abfd22bae04256889a1dd83d7bad60ff354bfe645dc6975055`), extraídos, menos o `.vale.ini`, que só serve para o vale
- `SHA256SUMS`: o sha-256 de cada arquivo da tabela e do linter
- `assets/TERMOS-TECNICOS.modelo.md`: modelo da lista de termos técnicos
- `scripts/preparar.sh`: confere os hashes e extrai o linter na pasta de trabalho
- `scripts/buscar.py`: consulta a tabela por palavra em português ou em inglês

## passo a passo

1. prepare o linter. rode, na pasta de trabalho:

   ```
   bash SKILL_DIR/scripts/preparar.sh
   ```

   `SKILL_DIR` é a pasta desta skill. o script confere o sha-256 de cada arquivo e copia o linter para `./ste-ptbr-linter-1.0.1/`. se um hash for diferente, ele para com erro. nesse caso, pare e avise a pessoa. não use arquivos sem conferência.

2. monte a lista de termos técnicos em `TERMOS-TECNICOS.md` na pasta de trabalho:
   - se o projeto tiver um doc ou arquivo `TERMOS-TECNICOS.md`, copie esse arquivo sem mudar nada. só a pessoa altera a lista do projeto.
   - se não tiver, copie `assets/TERMOS-TECNICOS.modelo.md` e acrescente só nomes técnicos que o texto precisa: produtos, sistemas, peças, comandos e nomes de tela. não acrescente verbos nem palavras comuns. no fim, mostre à pessoa os termos que você acrescentou.

3. escreva o texto em `TEXTO.md` (ou outro nome `.md`). regras:
   - use só palavras da coluna termo_pt, com a classe e o significado da linha.
   - nunca use uma palavra da coluna nao_usar_pt. use o termo_pt da mesma linha.
   - nomes técnicos só da lista de termos técnicos.
   - frases curtas, voz ativa, imperativo em procedimentos, um passo por frase (regras do pts-br 1.0.0, 02-regras.md).
   - para conferir uma palavra antes de usar: `python3 SKILL_DIR/scripts/buscar.py PALAVRA`

4. rode o linter:

   ```
   python3 ste-ptbr-linter-1.0.1/linter/ste_lint.py TEXTO.md --termos TERMOS-TECNICOS.md
   ```

5. corrija o arquivo e rode o linter de novo até a última linha mostrar `0 alerta(s) de regra, 0 palavra(s) fora da tabela -> conforme`. uma palavra fora da tabela sem termo aprovado pede outra frase: não troque por sinônimo inventado. se a palavra for um nome técnico, siga o passo 2.

6. entregue:
   - rode `cat TEXTO.md` depois da última execução do linter e entregue exatamente essa saída. não altere o texto depois do linter. se precisar mudar uma palavra, grave o arquivo e rode o linter de novo.
   - junte a saída completa da última execução do linter. ela traz a linha `texto: TEXTO.md sha-256 ...`, que prova que o texto entregue é o que passou.
   - um texto sem essa saída não está pronto. se não for possível rodar o linter, diga isso e entregue o texto como rascunho não conferido.

## quando o linter não roda

- sem python 3: avise a pessoa. não marque o texto como conferido.
- o ambiente bloqueia a execução: peça autorização para rodar `python3 ste-ptbr-linter-1.0.1/linter/ste_lint.py`.
- a versão publicada mais nova está em https://marcogomes.com/ste-ptbr/. use sempre a url com a versão, nunca `/ste-ptbr/latest/`. confira o sha-256 de qualquer arquivo baixado.

## créditos

tabela ste-ptbr, cc by-sa 4.0, marco gomes. lista de palavras em inglês: asd-ste100 simplified technical english, issue 9 (asd, marca registrada na ue); esta tabela não é tradução oficial e não tem aprovação da asd. termos, exemplos e linter do pts-br 1.0.0 (cc by 4.0, dvwinck, github.com/dvwinck/pts-br). significados adaptados do wikcionário (pt.wiktionary.org, colaboradores do wikcionário, cc by-sa 4.0); o verbete de cada linha está em fontes-significado.csv.
