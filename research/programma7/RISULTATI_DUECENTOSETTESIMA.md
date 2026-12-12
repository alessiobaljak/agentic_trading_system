# Risultati della prova 207 (MF, monete forti nei mercati in salita, solo acquisto), 12 dicembre 2026

### Riepilogo
* Cancello 0 passato: Bitcoin sopra la media dei 100 giorni nel 57% dei lunedì; la correlazione con la 184 A è 0,73 (A) e 0,81 (B), sotto 0,85; con F5 è -0,19 e -0,15 (sotto 0,3).
* Le sei condizioni scritte prima per la miscela 75/25 sono **tutte soddisfatte** per A e per B: la miscela è **promettente secondo la condizione scritta**.
* L'esame in vigore (`asticella.esame`) è invece **non promettente** né per MF da sola (A: t robusto 0,98, 2022 e 2024 negativi; B: t 1,25, stessi anni negativi) né per la miscela (probabilità che non sia fortuna 0,66 e 0,69, sotto 0,80; ogni anno positivo; t 3,40 e 3,36).
* MF da sola è debole e con discesa enorme (-73% e -68%); il miglioramento della miscela viene quasi tutto dalla correlazione negativa con F5. Nessun giudizio di credibilità: spetta a backtest-auditor.

### La prova come è scritta (citata) e scala di tempo
Regole `research/programma7/DUECENTOSETTESIMA.md` (committate 06d5b5b e f4caa14): «Con R = 1: solo acquisto del 20% più alto (entrata nel 20%, uscita sotto il 40%, come F5), pesi inverso della volatilità a 30 giorni, esposizione totale 100% (nessuna leva), perpetui, quantità ferme dal lunedì al lunedì, ordini limite come la 56, funding vero». Interruttore R: chiusura di Bitcoin della domenica sopra la media delle ultime 100 chiusure. A: momento a 28 giorni. B: chiusura divisa il massimo a 90 giorni. Miscela 75% F5 e 25% MF (sensibilità 10% e 40% descrittiva). Scala di tempo: settimanale, lunedì-domenica, 208 settimane dal 4 gennaio 2021 al 23 dicembre 2024 (sviluppo, nessun dato dopo il 31 dicembre 2024).

### Implementazione (file, commit)
`research/programma7/duecentosettesima.py`; motore `centosettantaquattresima.conta`; F5 = `risultati_centottantaseiesima/settimane_riferimento.csv.gz`. Commit di base delle regole f4caa14; il codice non è committato (richiesta del brief). Rifiuta di leggere dati dopo il 2024 (`vault.controlla_serie`). Verifica prima del calcolo: `risultati_duecentosettesima/VERIFICA.md`.

### Varianti provate
2 (A, B), più le sensibilità 10% e 40% della miscela (descrittive, non per il giudizio). Registro: `research/trials/duecentosettesima.csv` (2 righe). Rilanciata una volta dopo un errore di indice sui lunedì prima del 2021 (nessun calcolo finito era stato registrato).

### Risultati
Settimane in mercato: 118 su 208 (57%); monete in lista circa 23 (A) e 24 (B); su circa 89 ammesse.

| | composto l'anno | Sharpe 52 sett. | discesa | 2021 / 2022 / 2023 / 2024 | rialzo BTC >5% (52 sett.) | ribasso BTC >5% (40 sett.) |
|---|---|---|---|---|---|---|
| F5 | +81,7% | 2,10 | -26,7% | +217% / +37% / +33% / +88% | +0,89% | +2,90% |
| MF A sola | +15,6% | 0,54 | -73,0% | +290% / -40% / +16% / -35% | +7,11% | -6,97% |
| MF B sola | +28,2% | 0,69 | -67,9% | +313% / -36% / +14% / -11% | +7,00% | -6,35% |
| Miscela A 75/25 | +71,4% | 2,24 | -13,8% | +264% / +14% / +34% / +55% | +2,44% | +0,43% |
| Miscela B 75/25 | +75,2% | 2,29 | -13,9% | +274% / +15% / +32% / +65% | +2,41% | +0,59% |

Costo medio per unità di giro 0,056% (A) e 0,060% (B); spese annue 1,3 punti, funding pagato dal lungo circa 12 punti l'anno. Composto senza la settimana migliore: MF A +27,9% (con: +78,0%), MF B +86,5% (con: +169,1%).
Correlazioni (serie nette): con F5 -0,19 (A), -0,15 (B); con G1 -0,14, -0,04; con la 184 A 0,73, 0,81; beta su Bitcoin 0,62 (corr 0,58-0,60). Sharpe dopo F5 (come la 180): 0,95 (A, t 1,9), 1,02 (B, t 2,0).
Sensibilità del peso (descrittiva): A 10%: +78,3% l'anno, Sharpe 2,26, discesa -18,9%; A 40%: +62,7%, 1,83, -22,1%. B 10%: +79,8%, 2,27, -19,9%; B 40%: +68,6%, 1,94, -14,8%.
Condizioni 1-6 della miscela: tutte vere per A e B (Sharpe +0,14 e +0,19 su F5; discesa -13,8%/-13,9% contro -26,7%; rialzo sale; annuo 87% e 92% di F5; correlazioni; senza la migliore di MF Sharpe miscela 2,18 contro F5 2,05 per A e 2,28 contro 2,27 per B, quasi pari).
Esame in vigore: MF A p 0,00, t 0,98; MF B p 0,01, t 1,25; miscela A p 0,66, t 3,40, 120 settimane efficaci; miscela B p 0,69, t 3,36, 112. Dettagli: `risultati_duecentosettesima/esame.json`, `risultati.json`.

### Variante migliore e sensibilità alle varianti vicine
Per Sharpe della miscela B (2,29) contro A (2,24): differenza piccola, non significativa. Alla variazione del peso (10-40%) lo Sharpe va da 2,26 a 1,83 (A) e da 2,27 a 1,94 (B): il guadagno sopra F5 c'è solo con pesi bassi (10-25%); al 40% per A scende sotto F5 (1,83 < 2,10). Sensibilità non verificata per finestre e quinti diversi (vietato dalle regole).

### Anomalie e possibili errori di motore o dati
Nessun errore trovato. Avviso di numeri: nelle prime settimane del 2021 il segnale usa 100 giorni di storia del pannello (presenti). Il lungo qui e il venduto di F5 sulla stessa moneta nella serie sommata non si compensano (limite scritto nelle regole). Il miglioramento dello Sharpe della miscela viene da una MF che da sola ha t robusto sotto 1,3: il caso di una copertura a F5 nei rialzi, non di una strategia autonoma.

### Varianti non previste che proporrei (non eseguite)
Nessuna oltre quelle delle regole (nessuna finestra o quinto diverso). Si potrebbe, se Alessio lo vuole, scrivere una regola a parte per la sola copertura di F5 nei rialzi di Bitcoin (senza cercare di far rendere MF da sola).

### Domande aperte
1. Il giudizio finale va sulla condizione scritta (promettente sì) o sull'esame in vigore (non promettente)? Le regole citano `asticella.esame` sulla serie di MF e sulla miscela, ma la «condizione per dire la miscela promettente» elenca solo le sei condizioni.
2. Letture delle regole scelte (anche in VERIFICA.md): 90 giorni validi = tutte e 90 le chiusure presenti; la media dei 100 giorni comprende la domenica; con R = 0 la banda riparte da zero; il tetto 25% è un taglio (resto in contanti); correlazione di rango per lunedì mediata sulle settimane in mercato; esame fatto due volte (MF sola e miscela, due serie ciascuna) e non in un unico mazzo.
