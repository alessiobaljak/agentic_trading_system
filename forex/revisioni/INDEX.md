# Revisioni del forex: indice (massimo 40 righe)
Leggere questo file e `KNOWN_PITFALLS.md` all'inizio; il resto solo se serve. Una riga per revisione in `AUDIT_LOG.md`.
## Stato
| Oggetto | Data | Esito | Note |
|---|---|---|---|
| **Strumenti comuni** (`2027-01-01-strumenti-comuni.md`) | 2027-01-01 | FAIL, solo per l'apertura del 2025-2026 | 2016-2024 solido, nessuna delle 18 prove da rifare. Bloccante: tassi fermi a dicembre 2024 nel periodo chiuso. Alti: differenze 2020 doppie, lira 2020-2023 troppo basse, acquisti a limite alle 17:00 finti, due buchi nel blocco |
| Ordini a limite (`2027-01-01-ordini-a-limite.md`) | 2027-01-01 | controllo della sessione principale | giusto di giorno, non a cavallo delle 17:00 |
## Programmi di controllo (`repro/`, si lanciano con `python3 -m forex.revisioni.repro.<nome>`)
- Ora: `strumenti_ora`, `strumenti_ora2`, `strumenti_domenica_marzo`. Prezzi: `strumenti_prezzi` (2 minuti), `strumenti_bce`.
- Scambi veri: prima `python3 -I forex/revisioni/repro/strumenti_scarica_tick.py COPPIA ANNO MESE ...` (in `ricerca/dati/revisione/`, mai dopo il 2024), poi `strumenti_bid`, `strumenti_mesi`, `strumenti_diff_minuti`, `strumenti_esecuzione`, `strumenti_domenica`, `strumenti_fine`.
- Interessi, dollari, notizie, buchi 2023, tassi fermi: `strumenti_varie`. Esame: `strumenti_esame`. Blocco: `strumenti_vault` (rete finta). Segnale a caso e futuro: `strumenti_caso`.
## Aperto
- Secondo passaggio su B1 e A4 dopo la correzione. Scarto, margine e ricarico: si misurano nel paper.
