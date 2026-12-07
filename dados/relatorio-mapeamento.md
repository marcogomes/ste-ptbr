# relatório do mapeamento pts-br → ste issue 9

gerado por `scripts/mapear_pts_br.py`. versão dos dados: 0.1.0-proposta. todo mapeamento é PROPOSTA até a revisão do marco.

## pts-br

| grupo | entradas |
|---|---|
| aprovadas no pts-br | 723 |
| aprovadas com par equivalente no ste (E) | 268 |
| aprovadas com par parcial no ste (P) | 82 |
| aprovadas sem par no ste | 373 |
| não aprovadas no pts-br | 362 |
| não aprovadas ligadas ao ste pela alternativa | 284 |
| não aprovadas sem ligação | 78 |

as 451 entradas sem par ficam em `dados/pts-br-sem-correspondencia.csv` e não entram na tabela principal.

## glossário (palavras aprovadas do ste)

| status | linhas |
|---|---|
| PENDENTE | 564 |
| PROPOSTA | 315 |

PENDENTE: palavra aprovada do ste sem par no pts-br. a fase 3 propõe o termo_pt.

## conflitos: mais de uma palavra do pts-br para a mesma palavra do ste (30)

a primeira palavra da lista entrou como termo_pt (equivalente antes de parcial). as outras ficam para decisão na revisão.

| ste | candidatos pt (tipo) |
|---|---|
| ADD (v) | ADICIONAR (E), SOMAR (P) |
| ALTERNATIVE (n) | ALTERNATIVA (E), OPÇÃO (P) |
| BE (v) | ESTAR (E), SER (E) |
| COLLECT (v) | COLETAR (E), JUNTAR (P) |
| CONDITION (n) | CONDIÇÃO (E), ESTADO (P), SITUAÇÃO (P) |
| IN (prep) | EM (E), DENTRO DE (P) |
| KNOW (v) | SABER (E), CONHECER (P) |
| LAST (adj) | ÚLTIMO (E), FINAL (P) |
| MIDDLE (n) | MEIO (E), CENTRO (P) |
| NONE (pron) | NENHUM (E), NADA (P) |
| OBEY (v) | SEGUIR (E), CUMPRIR (P) |
| OPERATE (v) | FUNCIONAR (E), EXECUTAR (P) |
| OPERATION (n) | OPERAÇÃO (E), EXECUÇÃO (P), FUNCIONAMENTO (P) |
| PERIOD (n) | PERÍODO (E), DURAÇÃO (P) |
| PREVENT (v) | IMPEDIR (E), EVITAR (P) |
| RECORD (v) | REGISTRAR (E), DOCUMENTAR (P) |
| REJECT (v) | RECUSAR (E), REPROVAR (P) |
| RELEASE (v) | LIBERAR (E), SOLTAR (P) |
| RESULT (n) | RESULTADO (E), CONSEQUÊNCIA (P) |
| SCHEDULE (v) | AGENDAR (E), PLANEJAR (P) |
| SEND (v) | ENVIAR (E), ENCAMINHAR (P) |
| SEQUENCE (n) | SEQUÊNCIA (E), ORDEM (P) |
| SHOW (v) | MOSTRAR (E), APARECER (P), INDICAR (P) |
| SOURCE (n) | ORIGEM (P), FONTE (P) |
| START (v) | COMEÇAR (E), INICIAR (P) |
| STEP (n) | PASSO (E), ETAPA (P) |
| THE (art) | O (E), A (E) |
| TIME (n) | TEMPO (E), HORA (P), MOMENTO (P), VEZ (P) |
| USUAL (adj) | COMUM (P), NORMAL (P) |
| WRITE (v) | ESCREVER (E), GRAVAR (P) |

## termo_pt só com par parcial (49)

o significado do pts-br é mais estreito, mais largo ou de outro domínio. pedem atenção na revisão.

| ste | termo_pt |
|---|---|
| AGAINST (prep) | CONTRA (prep) |
| ATTACH (v) | ANEXAR (v) |
| BY (prep) | POR (prep) |
| CLEAN (v) | LIMPAR (v) |
| CLOSE (v) | FECHAR (v) |
| CONSTANT (adj) | FIXO (adj) |
| DEDICATED (adj) | ESPECÍFICO (adj) |
| DIMENSION (n) | TAMANHO (s) |
| DISCARD (v) | DESCARTAR (v) |
| ERASE (v) | EXCLUIR (v) |
| EXAMINE (v) | REVISAR (v) |
| FILL (v) | PREENCHER (v) |
| FIRST (adv) | PRIMEIRO (num) |
| FLOW (n) | FLUXO (s) |
| FREE (adj) | LIVRE (adj) |
| FROM (prep) | A PARTIR DE (prep) |
| FUNCTION (n) | FUNCIONALIDADE (s) |
| INSPECTION (n) | REVISÃO (s) |
| LAYER (n) | CAMADA (s) |
| LESS (adj) | MENOR (adj) |
| LET (v) | PERMITIR (v) |
| LEVEL (n) | NÍVEL (s) |
| LIFE (n) | VALIDADE (s) |
| LOOK (v) | PROCURAR (v) |
| MAKE (v) | CRIAR (v) |
| MAKE SURE (v) | VERIFICAR (v) |
| MALFUNCTION (n) | FALHA (s) |
| MATERIAL (n) | MATERIAL (s) |
| MAXIMUM (n) | PICO (s) |
| ONLY (adj) | ÚNICO (adj) |
| OPEN (v) | ABRIR (v) |
| PERSONNEL (n) | EQUIPE (s) |
| PROPERTY (n) | CARACTERÍSTICA (s) |
| RATE (n) | FREQUÊNCIA (s) |
| ROW (n) | LINHA (s) |
| SAFE (adj) | SEGURO (adj) |
| SAFETY (n) | SEGURANÇA (s) |
| SENSE (v) | DETECTAR (v) |
| SET (v) | CONFIGURAR (v) |
| SIGN (n) | SINAL (s) |
| SOURCE (n) | ORIGEM (s) |
| THEN (adv) | DEPOIS (adv) |
| THUS (adv) | PORTANTO (conj) |
| UNIT (n) | UNIDADE (s) |
| UNLOCK (v) | DESBLOQUEAR (v) |
| USUAL (adj) | COMUM (adj) |
| VISUAL (adj) | VISÍVEL (adj) |
| WHERE (conj) | ONDE (adv) |
| YOUR (adj) | SEU (pron) |
