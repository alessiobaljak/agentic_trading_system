# Indice della memoria dell'auditor (massimo 40 righe)
Aggiornato: 2026-12-13 (prova 211 A). Leggere all'inizio di ogni invocazione questo file e `KNOWN_PITFALLS.md`; il resto solo se serve.
## Stato degli audit per strategia
| Strategia | Ultimo audit | Verdetto | Note |
|---|---|---|---|
| Prova 211 A: carry a pronti BTC ed ETH, sempre dentro, capitale 1,5 × nozionale | 2026-12-13 | FAIL del calcolo | Bloccante: margine non modellato, ritocco del lunedì implicito e gratis (tenuta: liquidata 8 feb 2021; costato 9,56%); Alti: t 2,82 a 26 ritardi, bot senza pronti, periodo chiuso già visto (157/161) |
| Prova 205 A e B: 80% F5 (186) + 20% Bitcoin comprato (A sempre, B sopra la media dei 100 giorni) | 2026-12-12 | PASS tecnico A e B | Alti: esame 0,66/0,69 (famiglia in V 0,63/0,66; F5 sola 0,56) ma «promettente»; a media zero A 2,02/B 2,14 contro F5 2,10 (serve che Bitcoin salga) |
| Prova 204 A: miscela 80% F5 (186) + 20% tendenza in acquisto (184 A), lunedì | 2026-12-12 | PASS tecnico dei numeri | Alti: lo stesso fa 80% F5 + 20% Bitcoin comprato (2,27; tendenza t 0,69); esame 0,65 (periodo chiuso: VAULT regola 4); esito solo con pesi 0,78-0,88; parte di tendenza sotto i minimi a 1.000 USDT (67% degli ordini) |
| F5 al 300% sul conto vero (prova 174 A, capitale finale; ~1.000 USDT) | 2026-12-08 | PASS tecnico dei numeri e del «no» scritto prima | esame 0,677 (<0,80), stop 3 (max 2): solo decisione del proprietario; stop al minuto = all'ora (3); Alti: ripartenza a mano (mai: +3,8%), limiti al tocco (104k/87k/72k da 1.000), una moneta al 66-73% |
| F5 nel conto vero (prova 24; 280, 300 e 1.000 USDT, 200%) | 2026-11-27 | FAIL a 280-300; PASS tecnico a 1.000 | filtri veri a 280: 1,40-1,57; polvere e tetto 600 poi risolti; N dell'esame e costo dei limiti aperti |
| G1 (demo a 1.000; conto vero a 250 USDT dal 28 nov) | 2026-11-28 | PASS tecnico | Alti: esame alla 57 0,82-0,93, oggi 0,57-0,77, soglia scritta 0,95; demo a 1.000 non prova i 250 |
| Prova 168: Q4, G1 + G11 + G1 neutra + F5 insieme | 2026-11-27 | PASS tecnico A e B | «sì» solo con la regola del 27 nov (prima 0,70/0,72); a mercato 0,79; famiglia in V 0,81/0,82 |
| Prove 161 (CM) e 157 (CB): funding coperto (stessa famiglia della 211) | 2026-11-15 | 161 PASS tecnico; 157 FAIL del calcolo | 161: settimane legate (t 2,4-3,2), bot senza pronti, ~3% l'anno dal 2022; 157: margine senza perdite chiuse, rifatta come 161 |
| Mazzo dello Sharpe corretto (`78235da`) | 2026-11-12 | FAIL del mazzo | 27 varianti senza serie tolte, 81-82 senza filtro; corretti G1 0,733 |
| Prova 55 (C3), 96 (G22), 113 (N3G), 28 (K2) | 11-12 nov | «no» confermati; 28 PASS tecnico | 55 settimana oltre il periodo; 113 eventi della 32 da rifare; 28 Sharpe corretto 0,75/0,89 |
| G11, G1N, eventi (paper); vecchie `bot/strategies/` (ferme dal 13 ott) | mai | — | solo elenco con lo stato al prossimo avvio completo |

## Cosa contiene ogni file
- `KNOWN_PITFALLS.md`: errori del repo, con file e schema da cercare (sempre). `AUDIT_LOG.md`: una riga per audit (aperte e ultime 10; le altre in `ARCHIVE.md`).
- `reports/AAAA-MM-GG-<strategia>.md`: rapporto completo. Da leggere solo DOPO aver formato il verdetto, per i problemi tornati.
- `repro/` (esiti in `*_esito*.json`): `prova28_*`, `g1_*`, `prova113_*`, `prova96_*`, `prova55_*`, `mazzo_2026-11-12.py`, `prova157_*`,
  `prova161_*` (vedi l'intestazione di ognuno); `f5_conto_vero_2026-11-27.py` (F5 a 200%: `base`, `ore` prima; filtri, polvere, tempi,
  taglio, parità del bot); `g1_conto_vero_250_2026-11-28.py`; **`f5_300_conto_vero_2026-12-08.py`** (F5 al 300%: `rifai` prima, poi
  `dati limiti stopmax conto esame sensi misure taglio parita tempi avanti minuti minuti2 partenze`; `conto` = conto vero con filtri e stop
  orario; `minuti2` = stop controllato al minuto col prezzo mark scaricato dall'archivio giornaliero di Binance; cache in `--cache`). **`prova205_2026-12-12.py`** (`rifai dati tempi costi sensi esame deriva concentrazione margine`, nessuna cache); **`prova204_2026-12-12.py`** (`rifai184` e `rifai186` prima: cache dei pesi; `banale` = Bitcoin comprato e «sempre dentro»); **`prova211_2026-12-13.py`**
  (`rifai dati margine conto esame sensi misure minimi correl tasso_base`; `conto` = due gambe giorno per giorno con ritocco del lunedì, a banda, «mai»).

## Decisioni aperte per Alessio
- (13 dic) Prova 211 A: portarla avanti (dal 2022 ~5%, come BFUSD)? prova nuova con margine e ritocchi scritti prima; periodo chiuso già visto (157/161); paper a tavolino o codice a pronti nel bot; capitale (BTC a passi di 30-100 USDT).
- (12 dic) Prove 204 e 205: aprire il periodo chiuso a una miscela sotto l'esame (0,65; 205 0,66/0,69)? Bitcoin comprato accanto a F5 come scelta di portafoglio? quale N per miscele con F5; una sola fra 204, 205, 207; capitale.
- (8 dic) F5 al 300%: conferma contro l'esito scritto prima; ripartenza dopo lo stop (regola o a mano); costo dei limiti nei numeri; tetto per moneta (66-73%); N dell'esame delle varianti di F5.
- (28 nov) G1 a 250 USDT: esame (alla 57 o oggi; 0,95 o 0,80), demo a 250, stop con margine di 4-5 punti, commissioni vere.
- (27 nov) F5: quale N (24: 0,96; 56: 0,90; oggi), costo dei limiti, stop −35%.
- (7-15 nov) Minimo di anni e di operazioni; perdita giornaliera del 5%; costruzioni escluse; minimo di eventi; soglia di G1 (0,95/0,80); limite macro di 2 ore; «qualche punto sotto»; mazzo (prove dopo la scoperta, senza serie, conferme); coperture 157/161.

## Note di metodo
- Mai il `main` delle prove (voce 11); l'auditor non committa (11 nov). Copia troncata: commit con `gh api` (voce 17); mai
  `grep -r research/` né `ls research/data` (negato). Script: `python3 -I audits/repro/<script>.py` dalla radice.
- La sessione principale lavora in parallelo: file cambiati fuori da `audits/` durante l'audit non sono dell'auditor.
- Dall'8 dic `research/data` è ricostruito (backlog P38): 80 monete senza candele orarie, minuti del programma 5 assenti (voce 57).
