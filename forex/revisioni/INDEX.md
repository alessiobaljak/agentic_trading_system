# Revisioni del forex: indice (massimo 40 righe)
Leggere questo file e `KNOWN_PITFALLS.md` all'inizio; il resto solo se serve. Una riga per revisione in `AUDIT_LOG.md`.
## Stato
| Oggetto | Data | Esito | Note |
|---|---|---|---|
| **Strumenti comuni** (`2027-01-01-strumenti-comuni.md`) | 2027-01-01 | **PASS al secondo passaggio** (`ad5619c9`); il primo non passava | 2016-2024 solido, 18 prove «no» confermate. Prima della prima apertura: orologio, file mancanti, serie del periodo chiuso, ultimo giorno e lira |
| Ordini a limite (`2027-01-01-ordini-a-limite.md`) | 2027-01-01 | controllo della sessione principale | giusto di giorno; fra le 16:55 e le 18:00 di New York vale la regola di `README.md` |
| **Prove 028 e 029** (`2027-01-01-prove-028-029.md`) | 2027-01-01 | **PASS: numeri veri** | la 028 resta «esame: no», la 029 «confermata» al limite. Cinque riunioni fanno quasi tutto il 2000-2012; spese di quegli anni ora misurate |
| **Apertura della 028, versione B** (`2027-01-02-apertura-028.md`) | 2027-01-02 | **PASS: programma e strumenti giusti** (`62c225df`) | provata intera con dati finti e rifatta a mano; Medi: buco nel giorno della riunione non ferma il programma, il blocco guarda le parole e non il senso |
| **Prova 001, versione B** (`2027-01-02-prova-001-B.md`) | 2027-01-02 | **PASS: numeri veri** | ma il numero giusto è +7,9% l'anno, t 2,64 (il ricalcolo FXCM saltava 19 giorni del 2023); «esame: no» per 2018 e t; il prezzo delle 9:55 dura 1-2 secondi |
| **Prova 087, ricetta 1** (`2027-01-02-prova-087-R1.md`) | 2027-01-02 | **PASS: numeri veri** | «esame: no» (2021 e 2023 in perdita, t 2,80); numero pulito, 2021-2024: +7,2% l'anno, Sharpe 0,55, t 1,1. Quote dei fondi «come erano allora»: non verificabile |
## Programmi di controllo (`repro/`, si lanciano con `python3 -m forex.revisioni.repro.<nome>`)
- Ora: `strumenti_ora`, `strumenti_ora2`, `strumenti_domenica_marzo`. Prezzi: `strumenti_prezzi` (2 minuti), `strumenti_bce`.
- Scambi veri: prima `python3 -I forex/revisioni/repro/strumenti_scarica_tick.py COPPIA ANNO MESE ...` (in `ricerca/dati/revisione/`, mai dopo il 2024), poi `strumenti_bid`, `strumenti_mesi`, `strumenti_diff_minuti`, `strumenti_esecuzione`, `strumenti_domenica`, `strumenti_fine`.
- Interessi, dollari, notizie, buchi 2023, tassi fermi: `strumenti_varie`. Esame: `strumenti_esame`. Blocco: `strumenti_vault` (rete finta); apertura intera con dati finti: `secondo_apertura`; tabelle nuove contro vecchie: `secondo_tabelle`. Segnale a caso e futuro: `strumenti_caso`.
- Prove 028-029 (`p028_*`): `p028_conti` rifà le operazioni dai prezzi, `p028_esami` spese, esame e condizioni, `p028_differenze_vere` i due prezzi veri del 2000-2012, `p028_lato_prezzo` il lato del prezzo, `p028_orologio` le settimane fra i due cambi d'ora, `p028_calendario` e `p028_date_note_prima` le riunioni americane, `p028_pesi` eventi e anni. Archivi in `ricerca/dati/revisione_028/` (1,8 GB più il campione recente).
- Apertura della 028: `apertura_028` (dati finti, con `intero` prova i buchi; 3 minuti), `apertura_028_controlli`, `apertura_028_blocco`, `apertura_028_date`.
- Prova 001 (`p001_*`): `p001_base` calendario giapponese, prezzi ed esame riscritti da zero; `p001_conti` il conto, `p001_orari` e `p001_etichette` gli orologi, `p001_scambi` gli scambi veri con ritardi da 0 a 60 secondi (HistData e Dukascopy), `p001_quantita` la quantità al primo prezzo, `p001_pesi` giorni, versioni, altri giorni. Scambi da riscaricare.
- Prova 087 (`p087_*`): `p087_prezzi` per primo, poi `p087_conti` (il conto da zero), `p087_futuro` (dati futuri rovinati nel programma congelato), `p087_esami` (ritardi, parametri, fondi, pesi, confronti, lotti), `p087_mescolati`, `p087_altri` (cambi ufficiali come seconda fonte), `p087_extra`. Passaggi in `ricerca/dati/p087/revisione/`.
## Aperto
- **Prova 087, ricetta 1**: il proprietario decide se aprire il 2025-2026 (l'esame non è passato). Da sapere in avanti: le quote dei fondi vengono corrette dopo? A che ora escono?
- **Prova 001, B**: correggere `controllo_spese/RISULTATI.md` (8,8% → 7,9%); `esame.soglia_versioni` si azzera quando una versione ha t semplice oltre 3; nel paper misurare il secondo d'arrivo degli ordini.
- **Dopo l'apertura della 028** controllare: saltate, posizioni più lunghe di un giorno, ultimo giorno dei tassi di ogni valuta; poi i risultati contro i criteri scritti. I quattro Medi degli strumenti sono chiusi. Scarto e margine della notte si misurano nel paper.
- Gli archivi degli scambi sono stati cancellati: si riscaricano con `strumenti_scarica_tick`.
