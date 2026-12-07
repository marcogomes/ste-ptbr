# instrução de projeto: português técnico controlado (ste-ptbr 1.0.1)

use esta instrução em todo texto técnico em português que você escrever neste projeto.

## fonte do vocabulário

- tabela: https://marcogomes.com/ste-ptbr/v1.0.1/glossario.csv
- sha-256 da tabela: `a1b1fd8a777840e0ac34cb7e28fc158e3eb638405c6cdb373f0d5265ac2c811f`
- linter: https://marcogomes.com/ste-ptbr/v1.0.1/ste-ptbr-linter-1.0.1.zip
- sha-256 do linter: `f06ed5cebc81a8abfd22bae04256889a1dd83d7bad60ff354bfe645dc6975055`

use sempre a url com a versão. não use /ste-ptbr/latest/. antes de usar um arquivo, confira o sha-256. se o hash for diferente, pare e avise.

## regras de escrita

1. use só palavras da coluna termo_pt, com a classe e o significado da linha (coluna significado_pt). uma palavra, uma classe, um significado.
2. nunca use uma palavra da coluna nao_usar_pt. use o termo_pt da mesma linha.
3. nomes técnicos (peças, sistemas, comandos, produtos) são permitidos quando estão na lista de termos técnicos do projeto. se um termo técnico faltar na lista, avise e proponha o termo. não invente sinônimos.
4. siga as regras de escrita do pts-br 1.0.0 (https://github.com/dvwinck/pts-br, 02-regras.md): frases curtas, voz ativa, imperativo em procedimentos, um passo por frase.

## conferência obrigatória

1. grave o texto em um arquivo markdown.
2. rode o linter:

   ```
   python3 linter/ste_lint.py TEXTO.md --termos TERMOS-TECNICOS.md
   ```

3. corrija o texto e rode de novo até a última linha mostrar `0 alerta(s) de regra, 0 palavra(s) fora da tabela -> conforme`.
4. depois da última execução do linter, rode `cat TEXTO.md` e entregue exatamente essa saída. não altere o texto depois do linter. se precisar mudar uma palavra, grave o arquivo e rode o linter de novo.
5. entregue junto a saída completa da última execução do linter. ela traz a linha `texto: TEXTO.md sha-256 ...`: quem recebe confere com `sha256sum TEXTO.md` que o texto é o mesmo que passou. um texto sem essa saída não está pronto.

## créditos

tabela ste-ptbr 1.0.1, cc by-sa 4.0, marco gomes. lista de palavras do asd-ste100 issue 9 (asd); esta tabela não é tradução oficial e não tem aprovação da asd. vocabulário e linter do pts-br 1.0.0 (cc by 4.0, dvwinck). significados adaptados do wikcionário (cc by-sa 4.0).
