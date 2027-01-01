# Revisioni del forex: indice (massimo 40 righe)
Leggere questo file e `KNOWN_PITFALLS.md` all'inizio; il resto solo se serve. Una riga per revisione in `AUDIT_LOG.md`.
## Stato
| Oggetto | Data | Esito | Note |
|---|---|---|---|
| **Strumenti comuni** (`2027-01-01-strumenti-comuni.md`) | 2027-01-01 | **PASS al secondo passaggio** (`ad5619c9`); il primo non passava | 2016-2024 solido, 18 prove «no» confermate. Prima della prima apertura: orologio, file mancanti, serie del periodo chiuso, ultimo giorno e lira |
| Ordini a limite (`2027-01-01-ordini-a-limite.md`) | 2027-01-01 | controllo della sessione principale | giusto di giorno; fra le 16:55 e le 18:00 di New York vale la regola di `README.md` |
| **Prove 028 e 029** (`2027-01-01-prove-028-029.md`) | 2027-01-01 | **PASS: numeri veri** | la 028 resta «esame: no», la 029 «confermata» al limite. Cinque riunioni fanno quasi tutto il 2000-2012; spese di quegli anni ora misurate |
## Programmi di controllo (`repro/`, si lanciano con `python3 -m forex.revisioni.repro.<nome>`)
- Ora: `strumenti_ora`, `strumenti_ora2`, `strumenti_domenica_marzo`. Prezzi: `strumenti_prezzi` (2 minuti), `strumenti_bce`.
- Scambi veri: prima `python3 -I forex/revisioni/repro/strumenti_scarica_tick.py COPPIA ANNO MESE ...` (in `ricerca/dati/revisione/`, mai dopo il 2024), poi `strumenti_bid`, `strumenti_mesi`, `strumenti_diff_minuti`, `strumenti_esecuzione`, `strumenti_domenica`, `strumenti_fine`.
- Interessi, dollari, notizie, buchi 2023, tassi fermi: `strumenti_varie`. Esame: `strumenti_esame`. Blocco: `strumenti_vault` (rete finta); apertura intera con dati finti: `secondo_apertura`; tabelle nuove contro vecchie: `secondo_tabelle`. Segnale a caso e futuro: `strumenti_caso`.
- Prove 028-029 (`p028_*`): `p028_conti` rifà le operazioni dai prezzi, `p028_esami` spese, esame e condizioni, `p028_differenze_vere` i due prezzi veri del 2000-2012, `p028_lato_prezzo` il lato del prezzo, `p028_orologio` le settimane fra i due cambi d'ora, `p028_calendario` e `p028_date_note_prima` le riunioni americane, `p028_pesi` eventi e anni. Archivi in `ricerca/dati/revisione_028/` (1,8 GB più il campione recente).
## Aperto
- **Scheda del mercato**: scrivere che fino ad aprile 2009 il prezzo a un minuto è di acquisto (Medio 1 delle prove 028-029).
- **Chi rivede la prima prova da aprire** controlla che i quattro Medi del secondo passaggio siano chiusi (rilanciare `secondo_apertura`). Scarto, margine e ricarico: si misurano nel paper.
- Gli archivi degli scambi sono stati cancellati: si riscaricano con `strumenti_scarica_tick`.
