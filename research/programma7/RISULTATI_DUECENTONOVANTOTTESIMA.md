# Prova 298 (SQ): comprare la moneta che sale forte contro chi è venduto e sta pagando

Calcolo del 23 dicembre 2026, solo periodo di sviluppo (dal 4 gennaio 2021 al 29 dicembre 2024). Regole c5ee243, ambiguità chiuse in 4fe0387.

### Riepilogo
Secondo l'esame scritto prima **nessuna delle due varianti passa**, né da sola né come compagna di F5 o di F5 con la tendenza.
* Il motivo economico **non passa**: la differenza semplice con il controllo è +0,29% a evento, ma l'intervallo al 95% va da -0,15% a +0,73%. Quella anno per anno è positiva (+0,59%, da +0,13% a +1,08%), ma decide la semplice.
* SQ-A: +77,1% in quattro anni, 2023 negativo, probabilità che non sia fortuna 0,15, t robusto 1,81. Supera i giorni a caso (96,8).
* SQ-B: +7,1% in quattro anni, 2023 negativo, probabilità 0,01, t 0,33. Non supera i giorni a caso (94,9, sotto 95).

### La prova come è scritta (citata) e scala di tempo
Candele di un'ora; segnale a ogni chiusura oraria; si compra all'apertura dell'ora dopo e si esce alle 00:00 del giorno dopo, senza stop.
* «somma dei pagamenti di funding della moneta con orario dopo le 00:00 di d-1 e fino alle 00:00 di d compresa ≤ -0,03%»
* «rendimento della moneta dall'apertura delle 00:00 meno la mediana dello stesso rendimento delle monete dell'universo (almeno 70 con le ore)»
* «media + 1,5 deviazioni standard degli eccessi giornalieri (giornata intera) dei 30 giorni prima, ieri compreso (almeno 25 valori)»
* «Ogni posizione vale il 10% del conto; al massimo 10 aperte»; costi 0,05% per lato, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre, funding vero.
* «Netto per evento di SQ meno netto del controllo, senza il funding [...] maggiore di zero con il limite inferiore dell'intervallo al 95% [...] sopra zero. Se non passa [...] il verdetto è no.»
* Aggiunta chiusa prima del calcolo: la differenza «anno per anno, mediata con i pesi degli eventi di SQ; se questa è negativa o zero il motivo non passa».

### Implementazione (file, commit)
* `research/programma7/duecentonovantottesima.py` (non ancora committato; il registro porta il commit delle regole chiuse, 4fe0387). Seme 298.
* Dati solo con `research/src/vault.py`; funding con `seconda._regolamenti(simbolo, api=False)` tagliato al 31 dicembre 2024.
* Uscite in `research/programma7/risultati_duecentonovantottesima/`: `giorni_SQ-A.csv.gz`, `giorni_SQ-B.csv.gz`, `elenco_eventi_SQ-A.csv`, `elenco_eventi_SQ-B.csv`, `descrittivo_300_*.csv.gz`, `risultati.json`, `esame.json`.
* Controlli: `tests/test_vault.py` 4 passati; ricalcolo separato di 40 eventi presi a caso (netto di SQ-A e SQ-B, somma del funding delle 24 ore) con differenza massima 1e-16. Il ricalcolo non rifà il segnale orario.
* Durata: 454 secondi.

### Varianti provate
2, quelle previste (SQ-A e SQ-B). Registro: `research/trials/duecentonovantottesima.csv`. Nessun errore, nessuna esecuzione ripetuta.

### Risultati

**Conteggi** (uguali per le due varianti): 1.508 posizioni in 639 giorni e 160 monete, ora media d'entrata 11,6 UTC; 1.553 segnali, 45 saltati per il tetto; controllo 12.128 segnali.

| Anno | Posizioni | SQ-A lorda | SQ-A netta | SQ-A funding pagato | SQ-B lorda | SQ-B netta | SQ-A conto | SQ-B conto |
|---|---|---|---|---|---|---|---|---|
| 2021 (dal 18 giugno) | 188 | +0,79% | +0,82% | -0,18% | +0,30% | +0,22% | +16,8% | +4,6% |
| 2022 | 794 | +0,59% | +0,59% | -0,14% | +0,37% | +0,25% | +53,3% | +19,9% |
| 2023 | 355 | -0,31% | -0,19% | -0,25% | -0,45% | -0,45% | -8,4% | -16,1% |
| 2024 | 171 | +0,53% | +0,47% | -0,08% | +0,28% | +0,12% | +8,0% | +1,8% |

(Funding negativo = incassato. Le medie sono per evento, sul valore della posizione.)

| Misura | SQ-A | SQ-B |
|---|---|---|
| Media lorda / netta per evento | +0,40% / +0,42% | +0,16% / +0,07% |
| Funding incassato / spese per evento | 0,17% / 0,14% | 0,17% / 0,26% |
| Guadagno del conto in quattro anni | +77,1% | +7,1% |
| Sharpe su 52 settimane / 365 giorni | 1,02 / 0,86 | 0,20 / 0,19 |
| Discesa più grande: ora per ora / giornaliera | -21,7% / -19,3% | -26,6% / -24,4% |
| Spese / funding incassato l'anno (punti di conto) | 5,3 / 6,2 | 9,8 / 6,5 |
| Scarto 0,10%: media netta, guadagno, Sharpe, discesa | +0,26%, +39,1%, 0,63, -25,4% | -0,27%, -35,9%, -0,86, -43,2% |
| Senza i 5 eventi migliori: media netta, guadagno, Sharpe | +0,27%, +42,0%, 0,66 | -0,08%, -13,8%, -0,25 |
| Senza le 5 giornate migliori: guadagno, Sharpe | +16,7%, 0,33 | -17,6%, -0,34 |
| Settimane con Bitcoin oltre +5% (52): media / composto | +0,90% / +57,8% | +0,09% / +4,3% |
| Settimane con Bitcoin sotto -5% (40): media / composto | -0,17% / -7,8% | +0,07% / +2,1% |
| Correlazione con F5 / F5 con la tendenza / Bitcoin | 0,00 / 0,01 / 0,11 | 0,00 / 0,06 / -0,06 |
| Quota di eventi su monete che F5 ha in acquisto quella settimana | 64% | 64% |
| Al 300% (solo descrittivo): guadagno, Sharpe, discesa oraria | +279%, 0,94, -55,2% | -0,7%, 0,17, -61,9% |

Al 300% non è simulata la liquidazione.

**Il motivo economico** (prezzo meno spese, senza funding, tutti i segnali senza tetto, solo la moneta; un verdetto per le due varianti):

| Anno | SQ: eventi, media | Controllo: eventi, media | Differenza |
|---|---|---|---|
| 2021 | 188, +0,65% | 2.205, -0,04% | +0,68% |
| 2022 | 837, +0,35% | 2.601, -0,77% | +1,11% |
| 2023 | 357, -0,45% | 3.703, -0,01% | -0,44% |
| 2024 | 171, +0,39% | 3.619, +0,29% | +0,09% |
| **Tutto** | 1.553, +0,20% | 12.128, -0,09% | |

* Differenza semplice (decide): **+0,29%**, intervallo al 95% da **-0,15%** a +0,73%: **non passa**.
* Differenza anno per anno con i pesi di SQ: +0,59%, intervallo da +0,13% a +1,08%: positiva.
* Accanto, senza verdetto: solo le posizioni prese da entrambe le parti +0,42%; controllo pesato sulle ore d'entrata del segnale +0,35%.

**Giorni a caso** (1.000 estrazioni; 1.501 eventi confrontati, 7 senza giorni candidati; mediana di 56 candidati per evento):

| Variante | Netto vero | Media a caso | 95° percentile | Percentile del vero | Esito |
|---|---|---|---|---|---|
| SQ-A | +0,426% | +0,204% | +0,407% | 96,8 | passa |
| SQ-B | +0,073% | -0,090% | +0,073% | 94,9 | non passa (di pochissimo) |

**Esame in vigore** (le due varianti formano una famiglia):
* SQ-A: non promettente. 2023 non positivo (-7,8%), t robusto 1,81 (serve 3), probabilità che non sia fortuna 0,15 (serve 0,80), 147 settimane efficaci. Regola di prima, non ufficiale: non promettente (0,03).
* SQ-B: non promettente. 2023 non positivo (-16,7%), t 0,33, probabilità 0,01, 125 settimane efficaci. Regola di prima: non promettente (0,00).

**Come compagna** (80% base e 20% variante; la base è al 300%):

| Base, variante | Sharpe: base, miscela, base + 20% Bitcoin | Guadagno di Sharpe / soglia contro il caso | Discesa: base, miscela, con Bitcoin | Verdetto |
|---|---|---|---|---|
| F5, SQ-A | 2,04 / 2,12 / 2,20 | +0,08 / 0,10 | -40,5% / -33,4% / -26,1% | **no** |
| F5 con la tendenza, SQ-A | 2,19 / 2,24 / 2,32 | +0,06 / 0,08 | -33,7% / -27,2% / -21,8% | **no** |
| F5, SQ-B | 2,04 / 2,05 / 2,20 | +0,01 / 0,03 | -40,5% / -33,7% / -26,1% | **no** |
| F5 con la tendenza, SQ-B | 2,19 / 2,19 / 2,32 | 0,00 / 0,02 | -33,7% / -27,2% / -21,8% | **no** |

In tutti e quattro i casi mancano i criteri: Sharpe almeno +0,10, meglio della base + 20% Bitcoin, meglio del rimescolamento delle settimane. In più il motivo economico non passa.

### Variante migliore e sua sensibilità alle varianti vicine
SQ-A. Togliendo il verso del mercato (SQ-B) il guadagno passa da +77,1% a +7,1%. Con lo scarto allo 0,10% si dimezza (+39,1%); senza le 5 giornate migliori resta +16,7%. Il 2023 è negativo in entrambe.

### Anomalie e possibili errori di motore o dati
* 17 monete dell'universo non hanno nessuna candela a un'ora (fra le altre FRONT, PERP, BTT, AEVO, BOND, ETHW): 667 moneta-giorno su 135.827 restano fuori.
* `esecuzione.ore_di` per un contratto rilanciato legge anche le ore del contratto di prima; qui sono tagliate nel programma della prova (1 moneta). Il caricatore non è stato toccato: da valutare per la sessione principale.
* L'universo ha meno di 70 monete fino al 24 maggio 2021: primo segnale possibile il 18 giugno 2021.
* 4 giorni del 2022 senza mediana (buco dell'archivio, 26-27 febbraio e 1-2 aprile).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna sulle regole. Da decidere fuori da questa prova: se correggere `esecuzione.ore_di` per i contratti rilanciati.

### Letture delle regole scelte
Le scelte 4-23 di `verifica_duecentonovantottesima.md`, accettate e chiuse prima del calcolo. In più, scritte nel programma:
1. Intervallo della differenza anno per anno: stesse 208 settimane estratte, pesi degli eventi di SQ ricalcolati a ogni giro (seme 298, 1.000 giri).
2. «Solo posizioni prese»: il tetto di 10 applicato anche al controllo.
3. Settimana di F5 dell'evento: i pesi decisi il lunedì di quella settimana, peso maggiore di zero.
4. Giorni a caso: la stessa sequenza del generatore (seme 298) per le due varianti.
5. «Senza le 5 giornate migliori»: rendimento di quei giorni a zero.
