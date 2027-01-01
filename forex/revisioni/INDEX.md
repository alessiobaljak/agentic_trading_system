# Revisioni del forex: indice (massimo 40 righe)
Leggere questo file e `KNOWN_PITFALLS.md` all'inizio; il resto solo se serve. Una riga per revisione in `AUDIT_LOG.md`.
## Stato
| Oggetto | Data | Esito | Note |
|---|---|---|---|
| **Strumenti comuni** (`2027-01-01-strumenti-comuni.md`) | 2027-01-01 | **PASS al secondo passaggio** (`ad5619c9`); il primo non passava | 2016-2024 solido, 18 prove «no» confermate. Prima della prima apertura: orologio, file mancanti, serie del periodo chiuso, ultimo giorno e lira |
| Ordini a limite (`2027-01-01-ordini-a-limite.md`) | 2027-01-01 | controllo della sessione principale | giusto di giorno; fra le 16:55 e le 18:00 di New York vale la regola di `README.md` |
## Programmi di controllo (`repro/`, si lanciano con `python3 -m forex.revisioni.repro.<nome>`)
- Ora: `strumenti_ora`, `strumenti_ora2`, `strumenti_domenica_marzo`. Prezzi: `strumenti_prezzi` (2 minuti), `strumenti_bce`.
- Scambi veri: prima `python3 -I forex/revisioni/repro/strumenti_scarica_tick.py COPPIA ANNO MESE ...` (in `ricerca/dati/revisione/`, mai dopo il 2024), poi `strumenti_bid`, `strumenti_mesi`, `strumenti_diff_minuti`, `strumenti_esecuzione`, `strumenti_domenica`, `strumenti_fine`.
- Interessi, dollari, notizie, buchi 2023, tassi fermi: `strumenti_varie`. Esame: `strumenti_esame`. Blocco: `strumenti_vault` (rete finta); apertura intera con dati finti: `secondo_apertura`; tabelle nuove contro vecchie: `secondo_tabelle`. Segnale a caso e futuro: `strumenti_caso`.
## Aperto
- **Chi rivede la prima prova da aprire** controlla che i quattro Medi del secondo passaggio siano chiusi (rilanciare `secondo_apertura`). Scarto, margine e ricarico: si misurano nel paper.
- Gli archivi degli scambi sono stati cancellati: si riscaricano con `strumenti_scarica_tick`.
