# Indice della memoria dell'auditor (massimo 40 righe)
Aggiornato: 2026-12-15 (prova 207 A come compagna di G1). Leggere all'inizio di ogni invocazione questo file e `KNOWN_PITFALLS.md`; il resto solo se serve.
## Stato degli audit per strategia
| Strategia | Ultimo audit | Verdetto | Note |
|---|---|---|---|
| Prova 207 A al 20% accanto a G1 (80% G1 + 20% 207 A, scelta dalla 224) | 2026-12-15 | PASS tecnico dei numeri (sviluppo) | Alti: Bitcoin con lo stesso interruttore passa gli stessi 5 criteri (1,961), l'8% di 200 scelte a caso pure; margine +0,038 nel rumore, media di Bitcoin ±10/20% tutte fuori; esame 0,50; conferma («composto ≥ G1») già falsa sullo sviluppo (+560% contro +636%); programma `b4be2c5` APPROVA (Medi: quote dei buchi di più giorni, funding stimato, F5 accanto vuota) |
| Prova 223 N3: F5 neutra al beta × 1,5 con lo stop, contro F5 al 300% (R) | 2026-12-15 | PASS tecnico dei numeri e del «no» | Alti: esame 0,675, condizioni 5 e 7 no; rendimento uguale senza stop (vantaggio dagli stop di R), meno discesa e meno stop; «0 stop» a 1,4% dal livello al minuto; niente F5 neutra nel bot; programma del periodo chiuso: `91083fa` CORREGGERE, `7bf3cc6` APPROVA (99 settimane per date; poi rivedere il risultato con lo stop al minuto) |
| Prova 211 A: carry a pronti BTC ed ETH, sempre dentro, capitale 1,5 × nozionale | 2026-12-13 | FAIL del calcolo | Bloccante: margine non modellato, ritocco del lunedì implicito e gratis (tenuta: liquidata 8 feb 2021; costato 9,56%); Alti: t 2,82 a 26 ritardi, bot senza pronti, periodo chiuso già visto (157/161) |
| Prova 205 A e B: 80% F5 (186) + 20% Bitcoin comprato (A sempre, B sopra la media dei 100 giorni) | 2026-12-12 | PASS tecnico A e B | Alti: esame 0,66/0,69 (famiglia in V 0,63/0,66; F5 sola 0,56) ma «promettente»; a media zero A 2,02/B 2,14 contro F5 2,10 (serve che Bitcoin salga) |
| Prova 204 A: miscela 80% F5 (186) + 20% tendenza in acquisto (184 A), lunedì | 2026-12-12 | PASS tecnico dei numeri | Alti: lo stesso fa 80% F5 + 20% Bitcoin comprato (2,27; tendenza t 0,69); esame 0,65 (periodo chiuso: VAULT regola 4); esito solo con pesi 0,78-0,88; parte di tendenza sotto i minimi a 1.000 USDT (67% degli ordini) |
| F5 al 300% sul conto vero (prova 174 A, capitale finale; ~1.000 USDT) | 2026-12-08 | PASS tecnico dei numeri e del «no» scritto prima | esame 0,677 (<0,80), stop 3 (max 2): solo decisione del proprietario; stop al minuto = all'ora (3); Alti: ripartenza a mano (mai: +3,8%), limiti al tocco (104k/87k/72k da 1.000), una moneta al 66-73% |
| F5 nel conto vero (prova 24; 280, 300 e 1.000 USDT, 200%) | 2026-11-27 | FAIL a 280-300; PASS tecnico a 1.000 | filtri veri a 280: 1,40-1,57; polvere e tetto 600 poi risolti; N dell'esame e costo dei limiti aperti |
| G1 (demo a 1.000; conto vero a 250 USDT dal 28 nov) | 2026-11-28 | PASS tecnico | Alti: esame alla 57 0,82-0,93, oggi 0,57-0,77, soglia scritta 0,95; demo a 1.000 non prova i 250 |
| Prova 168: Q4, G1 + G11 + G1 neutra + F5 insieme | 2026-11-27 | PASS tecnico A e B | «sì» solo con la regola del 27 nov (prima 0,70/0,72); a mercato 0,79; famiglia in V 0,81/0,82 |
| Prove 161 (CM) e 157 (CB): funding coperto (stessa famiglia della 211) | 2026-11-15 | 161 PASS tecnico; 157 FAIL del calcolo | 161: settimane legate (t 2,4-3,2), bot senza pronti, ~3% l'anno dal 2022; 157: margine senza perdite chiuse, rifatta come 161 |
| Mazzo (`78235da`); prove 55 (C3), 96 (G22), 113 (N3G), 28 (K2) | 11-12 nov | mazzo FAIL; «no» confermati; 28 PASS tecnico | mazzo: 27 varianti senza serie tolte, 81-82 senza filtro, G1 0,733; 55 settimana oltre il periodo; 113 eventi della 32 da rifare; 28 Sharpe corretto 0,75/0,89 |
| G11, G1N, eventi (paper); vecchie `bot/strategies/` (ferme dal 13 ott) | mai | — | solo elenco con lo stato al prossimo avvio completo |

## Cosa contiene ogni file
- `KNOWN_PITFALLS.md`: errori del repo, con file e schema da cercare (sempre). `AUDIT_LOG.md`: una riga per audit (aperte e ultime 10; le altre in `ARCHIVE.md`).
- `reports/AAAA-MM-GG-<strategia>.md`: rapporto completo. Da leggere solo DOPO aver formato il verdetto, per i problemi tornati.
- `repro/` (esiti in `*_esito*.json`; vedi l'intestazione di ognuno): `prova28_*`, `g1_*`, `prova113_*`, `prova96_*`, `prova55_*`, `mazzo_2026-11-12.py`, `prova157_*`, `prova161_*`; `f5_conto_vero_2026-11-27.py` (F5 a 200%: filtri, polvere, tempi, taglio, parità del bot); `g1_conto_vero_250_2026-11-28.py`;
  **`f5_300_conto_vero_2026-12-08.py`** (F5 al 300%, periodo intero: `rifai` prima; `conto` = conto vero con filtri e stop orario; `minuti2` = stop al minuto col mark dell'archivio giornaliero; cache in `--cache`); **`prova205_2026-12-12.py`**; **`prova204_2026-12-12.py`** (`banale` = Bitcoin comprato e «sempre dentro»); **`prova211_2026-12-13.py`** (`conto` = due gambe con ritocco del lunedì, a banda, «mai»);
  **`prova207a_2026-12-15.py`** (`rifai` prima; `banale caso_scelta` = Bitcoin con l'interruttore e scelte a caso; `sensi tempi bootstrap esame vault buchi`); `prova224_chiuso_2026-12-15.py` (`secco chiuso buchi`, cartelle dirottate);
  **`prova223_2026-12-15.py`** (solo sviluppo, `prepara()` della 214; `rifai` poi `base`; `minuti2 soglie` scaricano i minuti 2021-2024; `senzastop partenze anni` per gli stop; `simula_conto` = conto vero con filtri sul solo sviluppo; `vault`).

## Decisioni aperte per Alessio
- (15 dic) Prova 207 A con G1: aprire il periodo chiuso sotto l'esame (0,50) e con la conferma già falsa sullo sviluppo? fine 28 set o 29 nov 2026; quale criterio (207 o 224); Bitcoin con l'interruttore accanto; capitale.
- (15 dic) Prova 223: N3 al posto di F5 al 300% contro il «no» (stesso guadagno, meno discesa e stop)? regole e programma del periodo chiuso (partenza, discesa, confronto con R, ultima settimana); tetto per moneta (71,7%); stop −35% e leva 1,5.
- (13 dic) Prova 211 A: portarla avanti (dal 2022 ~5%, come BFUSD)? prova nuova con margine e ritocchi scritti prima; periodo chiuso già visto (157/161); paper a tavolino o codice a pronti nel bot; capitale (BTC a passi di 30-100 USDT).
- (12 dic) Prove 204 e 205: aprire il periodo chiuso a una miscela sotto l'esame (0,65; 205 0,66/0,69)? Bitcoin comprato accanto a F5 come scelta di portafoglio? quale N per miscele con F5; una sola fra 204, 205, 207; capitale.
- (8 dic) F5 al 300%: conferma contro l'esito scritto prima; ripartenza dopo lo stop (regola o a mano); costo dei limiti nei numeri; tetto per moneta (66-73%); N dell'esame delle varianti di F5.
- (27-28 nov) G1 a 250 USDT: esame (alla 57 o oggi; 0,95 o 0,80), demo a 250, stop con margine di 4-5 punti, commissioni vere. F5: quale N (24: 0,96; 56: 0,90; oggi), costo dei limiti, stop −35%.
- (7-15 nov) Minimo di anni e di operazioni; perdita giornaliera del 5%; costruzioni escluse; minimo di eventi; soglia di G1 (0,95/0,80); limite macro di 2 ore; «qualche punto sotto»; mazzo (prove dopo la scoperta, senza serie, conferme); coperture 157/161.

## Note di metodo
- Mai il `main` delle prove (voce 11), salvo con `RIS` e `prove.registra` dirottati come in `prova223_2026-12-15.py rifai`; l'auditor non committa (11 nov). Copia troncata: commit con `gh api` (voce 17); mai
  `grep -r research/` né `ls research/data` (negato). Script: `python3 -I audits/repro/<script>.py` dalla radice.
- La sessione principale lavora in parallelo: file cambiati fuori da `audits/` durante l'audit non sono dell'auditor.
- Dall'8 dic `research/data` è ricostruito (backlog P38): 80 monete senza candele orarie, minuti del programma 5 assenti (voce 57).
