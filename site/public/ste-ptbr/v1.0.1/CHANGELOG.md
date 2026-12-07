# changelog

versões da tabela ste-ptbr. regra de versão: major quando um termo_pt aprovado muda ou sai, minor quando entram linhas ou colunas, patch para correções de texto (significado, exemplo, nao_usar) que não mudam um termo_pt.

## 1.0.1 (2026-12-07)

- linter: imprime o sha-256 de cada texto conferido (`texto: ARQUIVO sha-256 ...`) antes da linha de resultado, e grava o mesmo dado em `--json` (campo textos). quem recebe o texto confere que ele é o mesmo que passou pelo linter
- instrução para agentes: entregar o texto com `cat` depois da última execução do linter, sem alterar o texto depois
- tabela sem mudança: as 879 linhas são as da 1.0.0, com versao 1.0.0 (a coluna versao guarda a última versão que mudou a linha)

## 1.0.0 (2026-12-07)

- primeira versão: 879 palavras aprovadas do asd-ste100 issue 9, todas com termo_pt APROVADA
- 315 termos vêm do pts-br 1.0.0; 564 são propostas novas aprovadas na revisão
- significado_pt redigido a partir do wikcionário (base de 2025-04-08); 685 linhas com a acepção do verbete indicada em fontes-significado.csv
- 3 exceções aprovadas à regra de um termo por significado: EM (at, in), ELÉTRICO (electric, electrical), NÃO (no, not)
- linter: regras de estilo do pts-br 1.0.0 e substituições geradas de nao_usar_pt; lista branca da tabela
