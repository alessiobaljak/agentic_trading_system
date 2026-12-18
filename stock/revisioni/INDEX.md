# Indice della memoria del revisore per le azioni (massimo 40 righe)
Aggiornato: 2026-12-17. Leggere all'inizio di ogni revisione per l'area azioni questo file e `KNOWN_PITFALLS.md`; il resto solo se serve.
La memoria delle crypto (`audits/`) si può leggere per imparare, non si aggiorna da qui.

## Stato delle revisioni
| Oggetto | Data | Verdetto | Note |
|---|---|---|---|
| Tetto di 10.000 $: secondo demo con 5 parti (20, 50, 56, 88, 96; SPY e IEF) e regola sul VIX del primo demo con cassa propria | 2026-12-18 | A APPROVE (ricontrollo APPROVE); B sostituita (cassa da 10.000 $) APPROVE | A: Medio 1 e Basso 2 chiusi; B: Medio B1 timeout dell'ordine → Fermo fino a correzione a mano, Bassi B2-B4; 51 e 35 passed; `2026-12-18-tetto-10k.md` |
| Secondo demo Alpaca (20, 50, 56 su SPY), `stock/demo2/` | 2026-12-17 | APPROVE alla terza revisione | Alti 1-4 di `esegui.py` e R1-R2 di `giro.sh` chiusi; merge al posto del rebase, trailer fisso; 37 passed; Medio R3 al backlog; `2026-12-17-secondo-demo.md` (tre revisioni) |
| Prova 88 (IEF e TLT negli ultimi giorni del mese), 2016-2024 | 2026-12-17 | PASS tecnico del «non passa per lo sconto» | rifatta da zero (3e-5); V3 Sharpe 1,00, ogni anno positivo, rango 1,00 sui calendari a caso, 2002-2015 0,88; Alto 1 condizionato: esito deciso da placebo nella dispersione (0,71 contro 0,998) e da sconto sì/no (CLAUDE.md contro REGOLE_COMUNI); Medi: t senza tetto 3,26→3,01, costi 0,02% → t 2,70, picco della finestra (vicine 0,48-0,80); `2026-12-17-prova-088.md` |
| Prova 021->039 (azioni piccole, asimmetria K=252, tenuta 21), 2016-2024 e 2025-2026 | 2026-12-17 | FAIL come eseguibile | rifatta identica (2,62); Bloccante: guadagno solo dai corti non prestabili oggi (solo prestabili −0,19 / +0,17); reggono tempi, costi, salti, sopravvivenza, famiglia; `2026-12-17-prove-013-021.md` |
| Prova 13 (notte fra azioni), 2016-2024 e 2025-2026 | 2026-12-17 | INCONCLUSIVE sul netto (12 dicembre: FAIL come netto) | rifatta identica (1,04); 0 giorni saltati nel 2025-2026; Alto: beta 1,00 sulla notte contro la regola ±0,3; Alto tornato: costo d'asta circa zero, pareggio 3,9 punti base; `2026-12-17-prove-013-021.md` |
| Servizio: ordine «day» a mercato al posto di «cls» | 2026-12-16 | APPROVE | un solo ordine, solo SPY, solo demo; doppioni fermati da giorni fatti, ordini aperti, posizione, id del cliente; Medio 1 parziale e esito non riletto; Medio 2 racconto del 14 dicembre in STATO.md contraddetto; Bassi 3-6; 25 passed; `2026-12-16-ordine-day.md` |
| Servizio: barre dello SPY fino a ieri e allarme VIX che resta | 2026-12-16 | APPROVE | nessun invariante cambiato; decidi() ferma ancora senza la barra di ieri; 403 = allarme; Bassi 1-5 (barra di ieri provata da una sola osservazione, errori notturni che restano, test del 403, regola spenta, scrittura fallita); 25 passed; `2026-12-16-barre-spy-allarmi.md` |
| Prova 64 (fondi tematici nuovi corti, coperti con QQQ o SPY) | 2026-12-15 | PASS tecnico del «non passa» | rifatta da zero (3e-5); 2020 negativo ovunque; Alto 1: 4 società nel campione (SDC, HLTH, STRN, CAPA); Alto condizionato: niente uscite a +50% o tenute nuove senza contarle; Medi: leva fino a 5x senza margine, t col tetto (V1 sotto 3), prestito; `2026-12-15-prova-064.md` |
| Servizio: fonte del VIX (cdn-api.cboe.com, Yahoo con agente da browser) | 2026-12-15 | APPROVE | rinvii ancora spenti, Fermo se manca ieri verificato; Medio 1: Cboe 200 senza ieri non prova Yahoo; Bassi 2-3 sui test; 23 passed; `2026-12-15-fonte-vix.md` |
| Prova 40 (premio della varianza + IEF/TLT/GLD nel resto) | 2026-12-13 | PASS tecnico del «non promettente» | rifatta identica (1e-16); 2022 negativo in tutte; Alto condizionato: nessun filtro sul 2022 senza contarlo; Medi: crisi dei titoli di Stato 64% del contributo, giorni efficaci, git; `2026-12-13-prova-040.md` |
| Servizio v2 (ordini demo, regola VIX) | 2026-12-13 | APPROVE al ricontrollo (prima REQUEST CHANGES) | interruttore `/var/lib/trading-stock/FERMA`, 98% del conto col prezzo più alto, ordini solo ai cambi di stato, ordini aperti fermano; Medio 5 e Bassi 12-15 al backlog; `2026-12-13-servizio-v2.md` |
| Prova 34 (VIX sullo SPY), B premio R=10 positivo, lungo o fuori | 2026-12-13 | PASS tecnico; «non candidata» giusto | Alti condizionati: regola degli anni non cambiabile su questo risultato; R=10 picco (vicini 0,66-0,87, batte SPY sotto 0,80) |
| Prova 17 (prima della Fed), variante 3 | 2026-12-12 | PASS tecnico del «no» | esame «batte lo SPY» corretto il 12 dicembre (controllato nella 34: non tornato) |
| Servizio v1 | 2026-12-11 | vedi rapporto | `2026-12-11-servizio-v1.md` |

## File
* `AUDIT_LOG.md`: una riga per revisione (aperte e ultime 10).
* `ARCHIVE.md`: righe vecchie del registro, con riepilogo.
* `KNOWN_PITFALLS.md`: errori trovati nelle prove delle azioni, con file e schema da cercare.
* `AAAA-MM-GG-<oggetto>.md`: rapporti completi; `repro_<prova>.py` e `_esito.json`: riproduzioni indipendenti (`repro_prova040.py` riscrive il segnale da zero, senza importare la 36; `repro_prova064.py --intrusi` rifà la 64 senza le società; `repro_prova013_chiuso.py`, `repro_prova013_sopravvissuti.py`, `repro_prova021_chiuso.py`, `repro_prova021_prestito.py` rifanno 13 e 021->039 sul 2016-2026; `repro_prova088.py` rifà la 88 e le finestre vicine).
* `proposta_memoria_revisore_2026-12-12.diff`: righe che il revisore del 12 dicembre proponeva per `audits/` (non applicate lì).
