# relatório da fase 3

gerado por `scripts/aplicar_fase3.py`. todas as linhas estão em PROPOSTA.

## mesmo termo_pt na mesma classe para palavras diferentes do ste (3)

viola a invariante 1. o português não separa essas palavras; a decisão fica para a revisão.

| termo_pt (classe) | palavras do ste |
|---|---|
| EM (prep) | AT, IN |
| ELÉTRICO (adj) | ELECTRIC, ELECTRICAL |
| NÃO (adv) | NO, NOT |

## palavras retiradas de nao_usar_pt porque são termo_pt de outra linha (58)

em geral, o pts-br proíbe a palavra e o ste aprova a palavra com outro significado (ex.: RAPIDAMENTE). o linter não separa significados, então a palavra fica permitida.

| linha (ste) | palavra retirada | é termo_pt de |
|---|---|---|
| ABOVE (prep) | sobre | ABOUT (prep) |
| ABRASIVE (adj) | áspero | ROUGH (adj) |
| ADD (v) | incluir | INCLUDE (v) |
| APPROXIMATELY (adv) | normalmente | USUALLY (adv) |
| APPROXIMATELY (adv) | quase | ALMOST (adv) |
| BAD (adj) | insatisfatório | UNSATISFACTORY (adj) |
| BE (v) | permanecer | STAY (v) |
| BEFORE (prep) | antes que | BEFORE (conj) |
| BLOCKED (adj) | entupido | CLOGGED (adj) |
| BUT (conj) | embora | ALTHOUGH (conj) |
| BY (prep) | através de | THROUGH (prep) |
| CHANGE (v) | adaptar | ADAPT (v) |
| CLEAN (v) | apagar | GO OFF (v) |
| COMPRESS (v) | apertar | TIGHTEN (v) |
| CONTAIN (v) | incluir | INCLUDE (v) |
| CONTINUE (v) | permanecer | STAY (v) |
| CORRECT (adj) | certo | SURE (adj) |
| DEEP (adj) | fundo | BOTTOM (n) |
| DRAIN (v) | escoar | FLOW (v) |
| EQUAL (adj) | equivalente | EQUIVALENT (adj) |
| ERASE (v) | apagar | GO OFF (v) |
| FAST (adj) | rapidamente | QUICKLY (adv) |
| FIRST (adv) | inicialmente | INITIALLY (adv) |
| FORWARD (adj) | anterior | PREVIOUS (adj) |
| GET (v) | puxar | PULL (v) |
| GLOSSY (adj) | brilhoso | SHINY (adj) |
| HEAD (n) | topo | TOP (n) |
| IDENTIFY (v) | levantar | LIFT (v) |
| IF (conj) | a menos que | UNLESS (conj) |
| IF (conj) | desde que | SINCE (conj) |
| IMMEDIATELY (adv) | rapidamente | QUICKLY (adv) |
| IT (pron) | o mesmo | SAME (pron) |
| KEEP (v) | guardar | STOW (v) |
| LIGHTLY (adv) | suavemente | SMOOTHLY (adv) |
| LIVE (adj) | ativo | ACTIVE (adj) |
| LOOP (n) | volta | TURN (n) |
| MARK (n) | sinal | SIGN (n) |
| MORE (adv) | muito | MUCH (adj) |
| NEXT (adj) | subsequente | SUBSEQUENT (adj) |
| OTHER (pron) | demais | TOO (adv) |
| OUT (adv) | externamente | EXTERNALLY (adv) |
| OUTDOORS (adv) | externamente | EXTERNALLY (adv) |
| PASTE (n) | massa | MASS (n) |
| REMOVE (v) | remoção | REMOVAL (n) |
| SEND (v) | disparar | FIRE (v) |
| SEND (v) | transmitir | TRANSMIT (v) |
| STEP (n) | aqui | HERE (adv) |
| STOP (v) | cair | FALL (v) |
| STOP (v) | matar | KILL (v) |
| STRONG (adj) | resistente | RESISTANT (adj) |
| TELL (v) | alinhar | ALIGN (v) |
| TEMPORARY (adj) | temporariamente | TEMPORARILY (adv) |
| THIS (pron) | aqui | HERE (adv) |
| THIS (pron) | ele | IT (pron) |
| THIS (pron) | o mesmo | SAME (pron) |
| THIS (pron) | tal | SUCH (adj) |
| USUAL (adj) | típico | TYPICAL (adj) |
| WITH (prep) | através de | THROUGH (prep) |
