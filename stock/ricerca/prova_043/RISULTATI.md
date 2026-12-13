# Prova 43: il decadimento dei fondi con leva, venduti allo scoperto in coppia (13 dicembre 2026; dati fino al 31/12/2024)
Esito secondo l'esame scritto prima: **NON promettente**. 8 varianti provate su 8 (nessuna fallita), registro `varianti.csv`, tabella intera in `RISULTATI_AUTO.md`, letture in `VERIFICA.md`, dati in `controllo_dati.md`. Codice non committato; i test del motore passano (6).
Regole: `REGOLE.md` (commit 96a0c2f, non verificato con git: lo vieta il blocco dell'area). Scala di tempo: giorni di borsa, ribilancio alla chiusura dell'ultimo giorno del mese o trimestre. Sconto N = 8 (V = dispersione degli 8 Sharpe, 0,233; Sharpe di confronto 0,34).
| variante | inizio | Sharpe | annuo comp. | discesa max | t robusto | p sconto | p batte SPY | anni non positivi | mese peggiore |
|---|---|---|---|---|---|---|---|---|---|
| V1 TQQQ/SQQQ mensile | 2010 | 0,02 | -0,3% | -20,9% | 0,08 | 0,08 | 0,00 | 10 su 15 | -6,0% |
| V2 TQQQ/SQQQ trimestrale | 2010 | -0,15 | -3,7% | -48,4% | -0,73 | 0,01 | 0,00 | 6 | -12,9% |
| V3 UPRO/SPXU mensile | 2009 | -0,14 | -1,7% | -26,5% | -0,70 | 0,01 | 0,00 | 14 su 16 | -4,2% |
| V4 UPRO/SPXU trimestrale | 2009 | -0,14 | -3,4% | -46,0% | -0,85 | 0,00 | 0,00 | 11 | -6,2% |
| **V5 SOXL/SOXS mensile (migliore)** | 2010 | **0,46** | 6,9% | -34,4% | **2,08** | 0,72 | **0,04** | 2017, 2019, 2023 | -11,0% |
| V6 SOXL/SOXS trimestrale | 2010 | 0,29 | 4,5% | -39,0% | 1,55 | 0,40 | 0,00 | 6 | -17,1% |
| V7 TNA/TZA mensile | 2008 | 0,25 | 3,0% | -39,1% | 1,38 | 0,31 | 0,00 | 8 | -10,3% |
| V8 TNA/TZA trimestrale | 2008 | 0,19 | 0,1% | -70,7% | 1,03 | 0,21 | 0,00 | 3 | -20,2% |
Sharpe dello SPY sugli stessi giorni: 0,84-0,90. Nessun mese sotto -25%; capitale sempre positivo. Nessuna variante passa nemmeno una delle condizioni: sconto 0,80, battere lo SPY 0,80, ogni anno positivo, t 3 (la migliore ha 2,08), discesa -35% (V5 -34,4% per un soffio).
Anni chiave V5: 2011 +24,6%, 2015 +1,4%, 2018 +8,5%, 2020 +52,9%, 2022 +2,8% (SPY 1,9, 1,2, -4,6, 18,3, -18,2); ma 2019 -14%, 2023 -20%. Il guadagno viene dai picchi di paura (2011, 2020, 2024 +36%), non da un reddito regolare.
Sensibilità di V5: trimestrale 0,29; prestito 3% 0,57, prestito 10% 0,18 (t 2,08 non arriva mai a 3); lordo 0,5 0,45 con discesa -18,5%; costo medio 2,0 punti base al giorno. Le altre 3 coppie sono più deboli: nessun vicino di V5 supera t 3.
Conto accanto: i due fondi tenuti lunghi perdono (Sharpe da -0,08 a -0,69, discesa fino a -88%): il decadimento esiste, ma coppia corta più prestito 5% lo mangia quasi tutto, tranne su SOXL/SOXS. Da solo, il fondo inverso corto fa 0,94 (SQQQ) e 0,95 (SOXS) di Sharpe ma con discese di -80/-90%: è la direzione del mercato, non il decadimento. Correlazione con lo SPY 0,09-0,34, beta 0,09-0,60.
## Anomalie e letture scelte
* Ordini all'anno 24,1 nel mensile (il primo ingresso e il periodo parziale), non 24: nessun problema reale.
* Le coppie partono da date diverse (2008, 2009, 2010): le regole dicevano 2010-2011, ho usato i dati. Il Close di Yahoo è già aggiustato per le divisioni inverse (nessun salto grezzo oltre 50%); Yahoo e Alpaca hanno rendimento totale 2016-2024 uguale (+/- 0,01) ma 2-8 giorni per fondo con differenza giornaliera oltre 1 punto (fino a 21 punti su TNA): prezzo di chiusura diverso, non indagato.
* Prestito: costo e disponibilità reali non verificati (dato mancante come scritto).
## Domande aperte
Nessuna variante nuova proposta (nessun ritocco: lo dice l'esame). Il prestito dei fondi inversi e il suo costo vero sul conto demo di Alpaca restano da leggere; mi serve una decisione se l'interesse sui liquidi di vendita (qui zero) debba entrare in una versione futura.
