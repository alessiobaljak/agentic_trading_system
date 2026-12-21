# Registro di portfolio-allocator (voci aperte e ultime 10; il resto in ARCHIVE.md)

## Voci aperte
- Proposta di REGOLE.md scritta il 9 nov: attende l'ok del proprietario (domande nel rapporto 2026-11-09). Correlazione in avanti dei quattro paper misurata il 18 dicembre (45 giorni, `reports/2026-12-18_misure.json`); da rifare ogni lunedì.

## Ultime voci
- 8 novembre 2026: agente creato.
- 9 novembre 2026: primo giro, SOLO MISURE; proposta di REGOLE.md (non approvata); esempio con le regole: TIENI G1 (non è verdetto). `reports/2026-11-09.md`.
- 16 novembre 2026: secondo giro, TIENI G1 (una sola strategia sotto i 500 USDT; nessuna candidata passa le porte: Sharpe corretto di G1 0,756 senza le serie a incasso quasi fisso, 0,596 con; parità non dimostrata). `reports/2026-11-16.md`.
- 23 novembre 2026: terzo giro, TIENI G1 (una sola strategia sotto i 500 USDT; la miscela delle quattro, prova 168, ha Sharpe corretto 0,73/0,75 sotto 0,80 e correlazione 0,97-0,98 con G1; parità di G1 non dimostrata, 14 giorni su 28). `reports/2026-11-23.md`.
- 30 novembre 2026: quarto giro, livello più severo (prima dei soldi veri): G1 a 250 USDT la sola scelta, NON accendere (parità non dimostrata, soglie di gate2 non approvate, codice REQUEST CHANGES, 23 giorni su 28); 1.000 non proposto (tetto 300, blocco 600); nessuna miscela. `reports/2026-11-30.md`.
- 7 dicembre 2026: quinto giro, TIENI: F5 al 300% sul conto vero non rispetta le regole (probabilità 0,67 contro 0,80; stop 3 contro max 2; discesa -40,5% contro -32%; parità non dimostrata; revisione sulla configurazione mancante); consiglio F5 al 200% o accettazione scritta del rischio; non accendere. `reports/2026-12-07.md`.
- 14 dicembre 2026: sesto giro, TIENI: nessuna sfidante (prove 212-222 tutte no); F5 al 300% ancora fuori dalle porte e la parità peggiora (A25 niente controllo, A19 spese a limite 29,76 contro 18,18 a mercato, A24 LIT -9,7% mancante sul demo); non accendere; consiglio F5 200% o G1, oppure rischio accettato per iscritto. `reports/2026-12-14.md`.
- 18 dicembre 2026: confronto per il conto vero di gennaio (sei conti al 300% con lo stop), TIENI F5 al 300%: nessuna sfidante passa la sostituzione scritta prima; la metà e metà F5 + G11 è la più regolare (Sharpe 2,33 contro 2,03, 1 stop contro 3) ma dal luglio 2021 al 2024 F5 1,89 contro 1,86, il ritardo di F5 nel 2025-2026 viene quasi tutto dallo stop del 6 agosto 2026 (senza, circa ×4,2), esame +0,06 e regola delle compagne no; serve codice nuovo. `reports/2026-12-18.md`, misure `reports/2026-12-18_misure.py`.
- 21 dicembre 2026: giro per il 4 gennaio, TIENI oggi (F5 al 300% come configurato); sfidante seria F5 con la tendenza e il tetto al 50% (chiuso +2.431% contro +241%, esame 0,862, revisione PASS tecnico, discesa -37% contro -45%) ma in avanti ha 1 giorno (14 il 4 gennaio, servono 28), parità non dimostrata, il chiuso già visto due volte; miscele (284) non promettenti; rapporto `reports/2026-12-21.md`.
