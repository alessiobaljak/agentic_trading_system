# Prova 4: il rimbalzo della settimana (S&P 500 sostituito da «le 500 più scambiate del mese prima»), risultati

## Riepilogo
Nessuna delle 3 varianti passa l'esame. Tutte e tre: t robusto sotto 3 (1,27; 1,28; 1,82), Sharpe sotto lo SPY (0,91), probabilità di battere lo
SPY sotto 0,80, anni non positivi (2016, 2017, 2021 per le prime due; 2016, 2017, 2019 per la terza). La probabilità che lo Sharpe sia sopra zero
è 0,90 / 0,90 / 0,97 (soglia 0,80 ok), ma il t è basso. Non giudico la credibilità.

## La prova come è scritta e scala di tempo
`REGOLE.md` (con la «Correzione prima del calcolo»): ogni venerdì, 50 perdenti lunghi e 50 vincenti corti (1% ciascuno), entrata all'apertura del
giorno dopo, uscita all'apertura della settimana dopo. Scala di tempo: giorni di borsa (252 l'anno), esame di `prova_001/esame.py` (ritardi 20,
controllo 65, soglia 0,80, t≥3). Letture scelte: `VERIFICA.md` (scritta prima del calcolo).

## Implementazione
`stock/ricerca/prova_004/prova.py`, commit di base a3ffa89 (il codice è modificato dopo l'ultimo commit: da committare dalla sessione principale). Serie:
`risultati/variante{1,2,3}_giornaliero.csv`, numeri completi `risultati/variante{1,2,3}.json`, controlli dati `risultati/controlli.json`.

## Varianti provate
3 (le 3 scritte), più una prima esecuzione sbagliata di ognuna (errore mio: le 100 azioni più scambiate pagavano il costo delle altre). Le righe
della prima esecuzione restano in `varianti.csv` (non si cancella); vale la seconda, marcata nella colonna note. In tutto 6 righe, 3 valide.
Registro: `stock/ricerca/prova_004/varianti.csv`.

## Risultati (2016-04 / 2024-12, 2254 giorni, costi, prestito e tasse dentro)
| Variante | Rend. annuo composto | Discesa più grande | Sharpe | t robusto | Prob. non fortuna | Beta | Alfa annuo (t robusto) | Prob. battere SPY | Giorni in guadagno | Costo medio al giorno |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 tutti | 5,2% | -28,4% | 0,43 | 1,27 | 0,90 | 0,18 | 3% (0,69) | 0,08 | 49,6% | 0,0093% |
| 2 senza notizie | 5,0% | -30,3% | 0,44 | 1,28 | 0,90 | 0,17 | 3% (0,69) | 0,09 | 49,0% | 0,0090% |
| 3 solo mercato agitato | 7,0% | -26,6% | 0,69 | 1,82 | 0,97 | 0,15 | 5% (1,33) | 0,27 | 21,2% | 0,0042% |
SPY tenuto negli stessi giorni: Sharpe 0,91. Probabilità sulla serie delle differenze: 0,04 / 0,04 / 0,05.
Anni composti (2016..2024): v1 -4,7 -2,8 +9,2 +1,7 +28,4 -15,5 +23,7 +14,0 -0,4 %; v2 -7,3 -4,2 +8,0 +2,3 +32,5 -17,0 +17,9 +14,7 +5,8 %;
v3 0,0 -0,3 +0,3 -4,6 +36,9 +4,1 +28,1 +2,6 +2,7 % (2016 e 2017 quasi tutti fuori mercato).
I 5 anni peggiori e i numeri 2020-2024 a parte sono in `risultati/variante*.json` (2020-24: v1 8,8% annuo, Sharpe 0,57; v2 9,5%, 0,65; v3 14,0%, 1,02).
Controllo con 65 ritardi: t 1,36 / 1,33 / 1,98 (stesso verdetto). Costi totali nel periodo: v1 20,9% e prestito 15,3% del capitale iniziale (somme semplici).

## Variante migliore e sua sensibilità
La 3 (Sharpe 0,69, t 1,82), ma non passa. Le varianti 1 e 2 sono quasi uguali (togliere i titoli con notizie non cambia: Sharpe 0,43 vs 0,44);
la 3 migliora perché sta fuori più della metà del tempo (281 settimane su 468) e quasi tutto il guadagno viene da 2020 e 2022.

## Anomalie e possibili errori di motore o dati
* Controlli dati (contati, non tolti): 55 buchi di giorni dentro la vita di un titolo, 0 aperture a zero, 1.474 salti oltre il 40% in un giorno
  (molti titoli piccoli e il 2020; non esaminati uno per uno), 2 titoli con meno di 60 giorni di storia.
* 8 uscite (v1) a ultima chiusura disponibile per titoli senza barra d'apertura; 3 ingressi saltati per apertura mancante.
* Nelle prime 11 settimane (aprile 2016) mancano i candidati (servono 60 giorni di storia): contanti.
* Non è l'S&P 500 vero: è l'universo «500 per scambi in dollari» (limite scritto nelle regole). I simboli riusati/rinominati sono esclusi: i titoli
  falliti o con simbolo cambiato mancano, quindi i corti sui vincenti che poi sono falliti e i lunghi sui perdenti falliti non sono tutti presenti
  (possibile distorsione in entrambi i versi).
* Prestito titoli al 3% uguale per tutti, anche i titoli difficili da prendere in prestito (ottimistico).
* Un errore mio nella prima esecuzione (classe costo) è corretto e dichiarato nel registro.

## Varianti non previste che proporrei (non eseguite)
Sull'universo vero dell'S&P 500 con i fallimenti; rimbalzo a 1 giorno invece di 1 settimana; ponderare per la liquidità. Nessuna eseguita.

## Domande aperte
1. «Differenza sopra zero» contro «Sharpe sopra quello dello SPY»: ho usato la più severa; nessuna delle due cambia l'esito.
2. Il conto con tutte le famiglie del registro (10) non è calcolabile senza gli Sharpe delle altre prove: non scritto, non cambia il verdetto.
3. Il file `prova.py` va committato dalla sessione principale (io non committo).

## Le letture che ho scelto
Elenco intero in `VERIFICA.md` (16 punti): barre già aggiustate, ingresso/uscita nelle settimane corte, costo sulla deriva dei pesi, titolo uscito dalla
borsa a ultima chiusura, mediana a 60 giorni senza il giorno stesso, variante 3 con 252 valori pieni.
