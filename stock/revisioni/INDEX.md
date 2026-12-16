# Indice della memoria del revisore per le azioni (massimo 40 righe)
Aggiornato: 2026-12-16. Leggere all'inizio di ogni revisione per l'area azioni questo file e `KNOWN_PITFALLS.md`; il resto solo se serve.
La memoria delle crypto (`audits/`) si può leggere per imparare, non si aggiorna da qui.

## Stato delle revisioni
| Oggetto | Data | Verdetto | Note |
|---|---|---|---|
| Servizio: ordine «day» a mercato al posto di «cls» | 2026-12-16 | APPROVE | un solo ordine, solo SPY, solo demo; doppioni fermati da giorni fatti, ordini aperti, posizione, id del cliente; Medio 1 parziale e esito non riletto; Medio 2 racconto del 14 dicembre in STATO.md contraddetto; Bassi 3-6; 25 passed; `2026-12-16-ordine-day.md` |
| Servizio: barre dello SPY fino a ieri e allarme VIX che resta | 2026-12-16 | APPROVE | nessun invariante cambiato; decidi() ferma ancora senza la barra di ieri; 403 = allarme; Bassi 1-5 (barra di ieri provata da una sola osservazione, errori notturni che restano, test del 403, regola spenta, scrittura fallita); 25 passed; `2026-12-16-barre-spy-allarmi.md` |
| Prova 64 (fondi tematici nuovi corti, coperti con QQQ o SPY) | 2026-12-15 | PASS tecnico del «non passa» | rifatta da zero (3e-5); 2020 negativo ovunque; Alto 1: 4 società nel campione (SDC, HLTH, STRN, CAPA); Alto condizionato: niente uscite a +50% o tenute nuove senza contarle; Medi: leva fino a 5x senza margine, t col tetto (V1 sotto 3), prestito; `2026-12-15-prova-064.md` |
| Servizio: fonte del VIX (cdn-api.cboe.com, Yahoo con agente da browser) | 2026-12-15 | APPROVE | rinvii ancora spenti, Fermo se manca ieri verificato; Medio 1: Cboe 200 senza ieri non prova Yahoo; Bassi 2-3 sui test; 23 passed; `2026-12-15-fonte-vix.md` |
| Prova 40 (premio della varianza + IEF/TLT/GLD nel resto) | 2026-12-13 | PASS tecnico del «non promettente» | rifatta identica (1e-16); 2022 negativo in tutte; Alto condizionato: nessun filtro sul 2022 senza contarlo; Medi: crisi dei titoli di Stato 64% del contributo, giorni efficaci, git; `2026-12-13-prova-040.md` |
| Servizio v2 (ordini demo, regola VIX) | 2026-12-13 | APPROVE al ricontrollo (prima REQUEST CHANGES) | interruttore `/var/lib/trading-stock/FERMA`, 98% del conto col prezzo più alto, ordini solo ai cambi di stato, ordini aperti fermano; Medio 5 e Bassi 12-15 al backlog; `2026-12-13-servizio-v2.md` |
| Prova 34 (VIX sullo SPY), B premio R=10 positivo, lungo o fuori | 2026-12-13 | PASS tecnico; «non candidata» giusto | Alti condizionati: regola degli anni non cambiabile su questo risultato; R=10 picco (vicini 0,66-0,87, batte SPY sotto 0,80) |
| Prova 17 (prima della Fed), variante 3 | 2026-12-12 | PASS tecnico del «no» | esame «batte lo SPY» corretto il 12 dicembre (controllato nella 34: non tornato) |
| Prova 13 (notte fra azioni, costo d'asta) | 2026-12-12 | FAIL come netto | costo di scambio quasi zero; asta sostituita dalla barra al minuto |
| Servizio v1 | 2026-12-11 | vedi rapporto | `2026-12-11-servizio-v1.md` |

## File
* `AUDIT_LOG.md`: una riga per revisione (aperte e ultime 10).
* `KNOWN_PITFALLS.md`: errori trovati nelle prove delle azioni, con file e schema da cercare.
* `AAAA-MM-GG-<oggetto>.md`: rapporti completi; `repro_<prova>.py` e `_esito.json`: riproduzioni indipendenti (`repro_prova040.py` riscrive il segnale da zero, senza importare la 36; `repro_prova064.py --intrusi` rifà la 64 senza le società).
* `proposta_memoria_revisore_2026-12-12.diff`: righe che il revisore del 12 dicembre proponeva per `audits/` (non applicate lì).
