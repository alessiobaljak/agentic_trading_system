# Prova 247: fusioni pagate in azioni. Risultati 2016-2024 (30 dicembre 2026)

## Riepilogo
**Non promettente. Esame intero: no** (t robusto 2,28 sotto 3; 2 anni in perdita oltre gli interessi, 2018 e 2022, al massimo 1).
V1 rende meno dello SPY degli stessi giorni (+199,7% contro +235,3%, discesa -31,7% contro -33,7%). Anche con i giorni efficaci mai sopra i giorni veri non passa (t 1,98).
Accordi trovati: 344 firmati letti nei documenti, 206 nell'universo, 64 con scarto almeno 2%, 50 operazioni di V1. Sono pochi ma la lettura si calcola.

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | totale |
|---|---|---|---|---|---|---|---|---|---|---|
| accordi firmati letti | 37 | 36 | 51 | 41 | 42 | 47 | 23 | 37 | 30 | 344 |
| universo | 19 | 19 | 35 | 28 | 26 | 30 | 8 | 20 | 21 | 206 |
| scarto almeno 2% | 7 | 3 | 5 | 6 | 4 | 14 | 6 | 6 | 13 | 64 |
| operazioni V1 | 7 | 2 | 4 | 6 | 4 | 8 | 6 | 6 | 7 | 50 |

Fuori dall'universo (138): 67 controvalore sotto 1 milione, 48 presa sotto 5 $, 12 senza prezzi (non quotata o assente in Alpaca), 10 contanti oltre il 10%, 1 conclusa prima dell'entrata (`risultati/scartati.csv`).

## La prova come è scritta
Regole: `REGOLE.md`. «Entrata all'asta d'apertura della seconda seduta dopo, solo se lo scarto [...] è almeno 2%»; «Comprata la presa per il 10% del conto, venduto allo scoperto chi compra [...] al massimo 5 accordi insieme, sopra il 100% SPY»; «V2: solo scarti che, riportati all'anno [...] valgono almeno l'8%». Scala giornaliera, conto 10.000 $.

### Le condizioni della lettura, su V1
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non superiore | +199,7% contro +235,3%; -31,7% contro -33,7% | no |
| 2. Probabilità di battere lo SPY (due numeri almeno 0,80) | 0,40 (0,41 con giorni veri) e 0,10 | no |
| 3. Segnale rimescolato: il punto 1 passa in al massimo 5 giri su 100 | 5 su 100 (al limite); 23 giri su 100 rendono più di V1; mediana +155% | sì |
| 4. Esame intero | t robusto 2,28; anni in perdita 2018 e 2022; probabilità 0,97 con lo sconto per 2 versioni | no |

Giorni: 2.264 veri, 2.997 efficaci per l'esame. Anni in perdita contati col guadagno composto oltre gli interessi: gli stessi 2 (2018 -7,7%, 2022 -18,8%).

## Implementazione
File in questa cartella; commit non fatto e storia di git non letta. Ordine: `scarica_indici.py`, `episodi.py`, `documenti.py`, `documenti2.py`, `elenco_brani.py` (lettura a mano in `lettura_a_mano.txt`, `simboli_a_mano.txt`), `definitivi.py`, `accordi.py`, `anticipo.py`, `controllo30.py`, `prezzi.py`, `depositi.py`, `esiti.py` (più `correzioni_esiti.txt`), `aste247.py`, `settori.py`, `pool.py`, `prova247.py` (conto in `conto247.py`, dati in `dati247.py`).
Dati in `stock/ricerca/dati/p247/` (circa 340 MB prima di togliere `pool.npz`, che `pool.py` rifà). Seme del controllo: 1-100.
Elenco degli accordi con rapporto, data e ora di accettazione: `accordi.csv`. Controllo di 30 accordi a caso: `controllo_30.txt` (rapporto, società e date coerenti in tutti e 30; riletti i documenti, non una fonte indipendente).

## Varianti provate
Due versioni scritte, V1 e V2. Registro: `varianti.csv` (anche le righe di sola informazione, il controllo rimescolato e il primo calcolo con due errori di dati).

## Risultati
| | operazioni | totale | annuo | discesa | Sharpe oltre interessi | t robusto | SPY totale / discesa |
|---|---|---|---|---|---|---|---|
| V1 | 50 | +199,7% | 13,0% | -31,7% | 0,66 | 2,28 | +235,3% / -33,7% |
| V2 | 36 | +219,9% | 13,8% | -31,0% | 0,70 | 2,48 | +235,3% / -33,7% |

V2: probabilità di battere lo SPY 0,45 (0,46 con giorni veri) e 0,26; esame intero: no (t 2,48; 2018 e 2022).

| anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 % | 11,4 | 21,5 | -5,7 | 29,1 | 19,6 | 26,9 | -16,8 | 17,8 | 22,2 |
| V2 % | 11,8 | 21,5 | -6,2 | 23,7 | 24,4 | 25,6 | -15,5 | 24,4 | 23,8 |
| SPY % | 12,0 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |

Costi di V1 in dollari: debito 3.170, prestito 1.452, spese di scambio 43. Accordi saltati perché i 5 posti erano pieni: 14. Nessun corto non apribile con 10.000 $, nessuna asta mancante, nessuna chiusura per margine.
Solo informazione (fuori dall'esame): prestito zero V1 +221,6%, V2 +239,4%; debito compensato dal ricavato dei corti V1 +251,7%, V2 +265,8% (con questa ipotesi supererebbero lo SPY nel totale; la regola scritta dice di non usarla).

Da dove viene il risultato di V1: le operazioni insieme guadagnano poco (mediana +1,7% sulla somma comprata, 38 in guadagno su 50) e non coprono il debito al 6,75% e il prestito. La peggiore è EURN-FRONTLINE (rotta, -1.131 $, -5,5% del conto in un giorno rispetto allo SPY). RTN-UTX entra con uno scarto «di formula» del 60% perché la formula non toglie le società scorporate da UTX; guadagna 125 $.

## Variante migliore e sensibilità
V2, comunque sotto lo SPY. La differenza con V1 viene da 14 operazioni in meno e da un diverso riempimento dei posti; non ho provato soglie vicine (non previste).

## Anomalie e possibili errori di dati
* **Alto**: Alpaca, serie «split» e «all» sbagliate per le distribuzioni di UTX (3/4/2020), BEP (30/7/2020), CUZ (7/10/2016), SIR (28/12/2018): trattate in `dati247.py`, non nei caricatori.
* **Alto**: Alpaca con `asof`: chiedendo due simboli insieme che oggi sono lo stesso titolo ne torna uno solo; per XBKS, DCOM, CWBC, EVHC la serie della società presa continua con quella di chi l'ha comprata. Senza correzione a mano l'accordo risulta «aperto».
* **Medio**: Alpaca non ha le barre di alcune società che credo quotate alla firma (per esempio KTYB, FOFN): accordi persi.

## Problemi della prova (Bloccanti e Alti)
Nessun Bloccante.
* **Alto**: l'elenco degli accordi nasce dai soli moduli 425 e da una mia lettura a mano di brani di 500 caratteri, con un filtro automatico prima della lettura. Possono mancare accordi (quelli senza 425, o col rapporto fuori dai primi documenti) e può restare qualche rapporto non davvero fisso. La completezza non è misurata.
* **Alto**: esiti (chiuso, rotto, modificato) presi da 8-K voce 1.02 a brani, dall'ultimo giorno di scambi e da correzioni a mano; le modifiche del rapporto sono cercate solo con un filtro (che non ne ha trovate) più due casi noti (CTWS, SATS). La data di EURN e le distribuzioni sono state cambiate **dopo** il primo calcolo (`AMBIGUITA.md`, punti 23-24).
* **Alto**: i titoli difficili da prestare non sono filtrati (manca il dato storico).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna domanda che cambi l'esito. Non verificato: completezza dell'elenco; date di modifica di CTWS e SATS lette solo dall'ora del deposito, non dal testo; chiusura dell'offerta di BSMX (10/9/2019) e di RIGP presa dall'ultimo scambio; dividendi ricavati dalle serie di Alpaca (soglia 0,02 $), non da un elenco ufficiale; nessuna revisione indipendente.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-24).
