# Indice della memoria del revisore per le azioni (massimo 40 righe)
Aggiornato: 2026-12-21. Leggere all'inizio di ogni revisione per l'area azioni questo file e `KNOWN_PITFALLS.md`; il resto solo se serve.
La memoria delle crypto (`audits/`) si può leggere per imparare, non si aggiorna da qui.

## Stato delle revisioni
| Oggetto | Data | Verdetto | Note |
|---|---|---|---|
| Secondo demo a leva 2 (`stock/demo2/esegui.py`, copia di lavoro): leva per parte, prestito virtuale 6,75%/360, potere d'acquisto della notte | 2026-12-21 | REQUEST CHANGES, poi APPROVE al ricontrollo (Alto 1 chiuso, Bassi R1-R3) | Alto 1: parte ferma tiene le quote oltre 2 volte (−20% → 2,67; tutte ferme: nessuna vendita), conto a 0,76 grazie ai 50.000 $ non usati; Medi 2 (numeri del README senza fonte), 3 (dividendi e contanti fuori dalle parti); Bassi 4-13; interessi mai doppi né persi, passaggio da leva 1 e ritorno sicuri; 75 passed; `2026-12-21-leva-2.md` |
| Prova 116, V5 (DIX e GEX di SqueezeMetrics come luci per lo SPY, quota 0,5/1/1,25), 2016-2024 e 2025-2026 | 2026-12-20 | PASS | rifatta identica (1e-16, motore del revisore 6,7e-16); Medio 1 margine al 3% invece del 6,75% di Alpaca (0,791 → 0,763 contro SPY 0,749; chiuso 0,791 → 0,768 contro 0,463); DIX = pubblicato nel 2018, GEX di allora non verificabile; ora dell'ordine pesa (15:45 t+1 0,82, t+2 0,66); `2026-12-20-prova-116.md` |
| Prova 109, V3 (raggruppamenti venduti allo scoperto, 126 giorni, coperti con lo SPY), 2016-2024 e 2025-2026 | 2026-12-19 | FAIL | Bloccante: margine e chiusura forzata assenti, conto che va sotto zero (0,89 → 0,48; chiuso 0,84 → 1,38); Alti: tenuta e tetto, prestito (7 su 68 prestabili su Alpaca); reggono prezzi (Yahoo), tempi, stesso codice; società sole con margine 1,20 (pista); `2026-12-19-prova-109.md` |
| Secondo demo e paper: finestra della 20 dal 2/11, fonti per strategia, frazioni di quota | 2026-12-18 | APPROVE | Alto 1 e Medio 2 della revisione delle regole chiusi; csv: solo la riga di partenza della 20; frazioni senza corti né vendite oltre la posizione; Bassi F1-F2; 117 passed; `2026-12-18-tetto-10k.md` (ultima sezione) |
| Regole contro esecuzione: paper (11 linee), secondo demo (5), primo demo (regola sul VIX) | 2026-12-18 | 1 DIFFERENZA DA CORREGGERE, il resto conforme o scritto e motivato | Alto 1: la 20 tiene Capodanno 23/12 → 8/1 (mai tenuta nel 2016-2024) invece di Natale 17/12 → 4/1; Medio 2: una fonte giù ferma tutte e cinque (uscite che slittano); Medio 3: 56 con il dato del giovedì pubblicato dopo (0,737 → 0,696); Bassi 4-10 (quote intere 93,5%, contanti senza interessi, testi); 132 passed; `2026-12-18-regole-paper-demo.md` |
| Tetto di 10.000 $: secondo demo con 5 parti (20, 50, 56, 88, 96; SPY e IEF) e regola sul VIX del primo demo con cassa propria | 2026-12-18 | A APPROVE (ricontrollo APPROVE); B sostituita (cassa da 10.000 $) APPROVE | A: Medio 1 e Basso 2 chiusi; B: Medio B1 timeout dell'ordine → Fermo fino a correzione a mano, Bassi B2-B4; 51 e 35 passed; `2026-12-18-tetto-10k.md` |
| Secondo demo Alpaca (20, 50, 56 su SPY), `stock/demo2/` | 2026-12-17 | APPROVE alla terza revisione | Alti 1-4 di `esegui.py` e R1-R2 di `giro.sh` chiusi; merge al posto del rebase, trailer fisso; 37 passed; Medio R3 al backlog; `2026-12-17-secondo-demo.md` (tre revisioni) |
| Prova 88 (IEF e TLT negli ultimi giorni del mese), 2016-2024 | 2026-12-17 | PASS tecnico del «non passa per lo sconto» | rifatta da zero (3e-5); V3 Sharpe 1,00, ogni anno positivo; Alto 1 condizionato: placebo nella dispersione (0,71 contro 0,998) e sconto sì/no; Medi: t senza tetto 3,26→3,01, costi 0,02% → t 2,70, picco della finestra; `2026-12-17-prova-088.md` |
| Prova 021->039 (azioni piccole, asimmetria K=252, tenuta 21), 2016-2024 e 2025-2026 | 2026-12-17 | FAIL come eseguibile | rifatta identica (2,62); Bloccante: guadagno solo dai corti non prestabili oggi (solo prestabili −0,19 / +0,17); `2026-12-17-prove-013-021.md` |
| Prova 13 (notte fra azioni), 2016-2024 e 2025-2026 | 2026-12-17 | INCONCLUSIVE sul netto (12 dicembre: FAIL come netto) | rifatta identica (1,04); Alto: beta 1,00 sulla notte contro la regola ±0,3; Alto tornato: costo d'asta circa zero, pareggio 3,9 punti base; `2026-12-17-prove-013-021.md` |
| Servizio: ordine «day» a mercato al posto di «cls» | 2026-12-16 | APPROVE | Medio 1 parziale e esito non riletto; Medio 2 racconto del 14 dicembre in STATO.md contraddetto; Bassi 3-6; 25 passed; `2026-12-16-ordine-day.md` |
| Servizio: barre dello SPY fino a ieri e allarme VIX che resta | 2026-12-16 | APPROVE | decidi() ferma ancora senza la barra di ieri; 403 = allarme; Bassi 1-5; 25 passed; `2026-12-16-barre-spy-allarmi.md` |
| Prova 64 (fondi tematici nuovi corti, coperti con QQQ o SPY) | 2026-12-15 | PASS tecnico del «non passa» | Alto 1: 4 società nel campione (SDC, HLTH, STRN, CAPA); Alto condizionato; Medi: leva fino a 5x, t col tetto, prestito; `2026-12-15-prova-064.md` |
| Servizio: fonte del VIX (cdn-api.cboe.com, Yahoo con agente da browser) | 2026-12-15 | APPROVE | Medio 1: Cboe 200 senza ieri non prova Yahoo; Bassi 2-3; 23 passed; `2026-12-15-fonte-vix.md` |
| Prova 40 (premio della varianza + IEF/TLT/GLD nel resto) | 2026-12-13 | PASS tecnico del «non promettente» | 2022 negativo in tutte; Alto condizionato: nessun filtro sul 2022 senza contarlo; `2026-12-13-prova-040.md` |
| Servizio v2 (ordini demo, regola VIX) | 2026-12-13 | APPROVE al ricontrollo (prima REQUEST CHANGES) | interruttore `/var/lib/trading-stock/FERMA`, ordini solo ai cambi di stato; `2026-12-13-servizio-v2.md` |
| Prova 34 (VIX sullo SPY), B premio R=10 positivo, lungo o fuori | 2026-12-13 | PASS tecnico; «non candidata» giusto | Alti condizionati: regola degli anni; R=10 picco (vicini 0,66-0,87) |
| Prova 17 (prima della Fed), variante 3 | 2026-12-12 | PASS tecnico del «no» | esame «batte lo SPY» corretto il 12 dicembre |
| Servizio v1 | 2026-12-11 | vedi rapporto | `2026-12-11-servizio-v1.md` |

## File
* `AUDIT_LOG.md`: una riga per revisione (aperte e ultime 10). `ARCHIVE.md`: righe vecchie del registro, con riepilogo.
* `KNOWN_PITFALLS.md`: errori trovati nelle prove e nell'esecuzione delle azioni (46), con file e schema da cercare.
* `AAAA-MM-GG-<oggetto>.md`: rapporti completi; `repro_<prova>.py` e `_esito.json`: riproduzioni indipendenti (`repro_prova040.py`, `repro_prova064.py --intrusi`,
  `repro_prova013_chiuso.py`, `repro_prova013_sopravvissuti.py`, `repro_prova021_chiuso.py`, `repro_prova021_prestito.py`, `repro_prova088.py`;
  dal 18/12 `repro_regole_20.py`, finestre della 20 con due partenze, e `repro_ritardi_56_96.py`, 56 e 96 eseguite come il demo, sul 2016-2024;
  dal 19/12 `repro_prova109.py` con margine e chiusura forzata per prove con corti, `repro_prova109_yahoo.py` seconda fonte, `repro_prova109_fondi.py`;
  dal 21/12 scenari della leva 2 nel blocco note della sessione (non salvati qui; descritti nel rapporto); dal 20/12 `repro_prova116.py`: motore in quote e contanti con tasso del margine, esecuzione alle 15:45 con barre da 15 minuti, file di un fornitore contro i suoi scritti di allora).
* `proposta_memoria_revisore_2026-12-12.diff`: righe che il revisore del 12 dicembre proponeva per `audits/` (non applicate lì).
* Per una revisione di parità regole/paper/demo: leggere `2026-12-18-regole-paper-demo.md` (tabelle per strategia) prima di rifarla.
