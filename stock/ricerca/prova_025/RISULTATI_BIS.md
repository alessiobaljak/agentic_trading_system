# Prova 25 bis: «prezzi pigri», senza chi ha cambiato di più il bilancio (25/12/2026)

## Riepilogo
* Sui dati completati i controlli passano e il conto è stato eseguito. **La V0 (fissata) non passa nessuna delle tre condizioni** e i rimescolati dicono che la sua differenza con la base non si distingue dal caso.
* Secondo l'esame scritto prima: **non promettente**. La credibilità non è giudicata qui.
* V0: 15,1% l'anno contro 15,7% della base e 14,7% dello SPY (maggio 2016 - dicembre 2024); discesa -35,8% contro -36,5% e -33,8%.
* Nei prezzi ci sono probabili errori (scorpori non rettificati, un'asta sbagliata): segnalati sotto, non corretti.
* Il primo giro si era fermato al controllo 1 (in fondo, conservato).

## La prova come è scritta, e scala di tempo
Segnale, versioni e controlli sono citati nel primo esito, in fondo. Cesta, esame e completamento:

> **La cesta (comune alle versioni)
> Peso proporzionale alla mediana del controvalore scambiato nelle 252 sedute fino al giorno prima, tetto 5% per titolo; il peso dei cambiatori si ridistribuisce. 100% del conto al posto dello SPY, nessun debito né vendite allo scoperto. Ribilancio mensile.
> **Versione base** di ciascuna: la stessa cesta, stessi giorni e stesse spese, **senza escludere nessuno**.
> 
> **Esame e lettura, scritti prima
> Sviluppo dalla prima seduta utile del 2016 (dipende dai 10-K del 2015; il 2016 parziale si riporta) al **31/12/2024** (`ricerca/vault.py`).
> `esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`prova_001/esame.py`), e lo stesso con confronto la versione base.
> La **V0** passa solo se valgono tutte:
> 1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
> 2. rende più della sua base, con la differenza positiva in almeno 6 anni su 9 e t robusto della differenza almeno 2;
> 3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (`stock/README.md`): lo Sharpe sopra quello dello SPY e la serie differenza; lo stesso contro la base.
> V1-V3 si riportano; non sostituiscono la V0. Esame intero (anni, t da 3) riportato accanto.
> **Rimescolati**: 20 volte le somiglianze di V0 si rimescolano fra le società che hanno depositato nello stesso mese. La prova vale solo se le condizioni 1-3 passano al massimo 1 volta su 20 e la differenza vera contro la base supera il 95° percentile.
> 
> **Completamento dei dati e risposte (25/12/2026, dopo i controlli e prima di ogni rendimento)
> Scritto dalla sessione principale. Il controllo 1 si è fermato: nel 2016 la coppia dei rischi copre il 68,8% del peso (chiesto 70%). Nessun rendimento è stato calcolato né visto. **Le soglie, il segnale, la cesta, le 4 versioni e l'esame non cambiano.** Cambiano solo i dati di partenza, che erano incompleti:
> * si aggiungono i 10-K depositati nel **2014** (2.110 documenti, stessa estrazione, in `dati/bilanci2_2014` e `dati/bilanci_testi_2014`): senza di loro chi aveva depositato nel 2014 non aveva il documento precedente fino al 2016 inoltrato (10,4% del peso nel 2016);
> * un deposito comune a più società vale per **tutte** le società che lo hanno firmato (elenco in `dati/depositi_sec/depositi.parquet`), non per una sola.
> Risposte alle domande dell'esecutore:
> 1. Vale la lettura severa: almeno il 70% del peso con una coppia **di voci dei rischi**, in ogni anno.
> 2. Il 2016 conta come un anno intero nella soglia. Con i 10-K del 2014 la prima decisione utile si sposta indietro: è l'ultima seduta di gennaio 2016, o il primo mese dopo in cui le regole scritte permettono il segnale; si riporta quale.
> 3. Se la V0 supera il controllo si calcola tutto come scritto. Se non lo supera, la V0 è chiusa come non misurabile e si calcolano solo V1 e V2, come misura: non possono sostituirla né andare dal revisore.
> I controlli 1 e 4 si rifanno sui dati completi. Il controllo 2 si completa con 10 documenti del 2014 a caso (seme 2014), almeno 9 giusti.

Scala di tempo: decisione all'ultima seduta di ogni mese, scambio all'asta di chiusura, conto giornaliero. Prima decisione 29/4/2016 (V3: 31/1/2017): le tavole dell'universo cominciano lì, anche se il segnale sarebbe pronto da gennaio 2016.

## Implementazione
`bis_dati.py`, `bis_segnali.py`, `bis_controlli.py`, `bis_prova.py`; `bis_test.py` eseguito: 8 superati su 8. Testi `dati/bilanci2_2014` e `dati/bilanci2`. Nessun commit (impronte dei file nel registro). Nessun dato dopo il 31/12/2024.

## Controlli sui dati completi
Copertura (peso con coppia, %; soglia 70 in ogni anno):

| Anno | V0 (rischi, 500) | V1 e V2 (testo intero) | V3 (rischi, 501-1.500) |
|---|---|---|---|
| 2016 | 78,0 | 83,7 | — |
| 2017 | 81,7 | 86,7 | 72,4 |
| 2018 | 81,2 | 85,9 | 74,7 |
| 2019 | 80,9 | 85,2 | 74,5 |
| 2020 | 81,7 | 85,6 | 76,4 |
| 2021 | 79,2 | 82,8 | 73,5 |
| 2022 | 84,5 | 87,6 | 74,8 |
| 2023 | 88,6 | 91,4 | 78,3 |
| 2024 | 89,9 | 92,7 | 79,9 |

V0 passa (minimo 78,0). V3 non ha il 2016 perché la sua tavola comincia a gennaio 2017.
Controllo 2: 50 su 50 (2015-2024) e **10 su 10** (2014, seme 2014). Controllo 3: 20 ore su 20; nessun errore di scarico. Controllo 4:

| Versione | Cambiatori media % (min-max) | Mesi con un settore oltre metà | Manifattura: % dei cambiatori / % dell'universo |
|---|---|---|---|
| V0 | 14,8 (9,3-18,3) | 61 su 104 | 51,8 / 34,5 |
| V1 | 12,2 (8,4-16,5) | 66 su 104 | 51,9 / 34,5 |
| V2 | 13,3 (6,7-24,7) | 1 su 104 | 42,2 / 34,5 |
| V3 | 13,7 (11,9-16,3) | 72 su 95 | 52,5 / 31,3 |

In V0, V1 e V3 l'industria manifatturiera fa oltre la metà dei cambiatori.

## Varianti provate
4 (V0-V3), nessuna aggiunta; registro `varianti_bis.csv` (le 4 righe «non calcolata» del primo giro restano).

## Risultati
### Condizioni della V0
| Condizione (V0) | Numeri | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 15,1 contro 14,7; discesa -35,8 contro -33,8 | **non passa** (la discesa) |
| 2. Più della base, positiva in 6 anni su 9, t almeno 2 | -0,66 punti l'anno; 4 anni su 9; t -1,23 | **non passa** |
| 3. Probabilità almeno 0,80, due numeri contro SPY e due contro base | SPY 0,40 e 0,27; base 0,47 e 0,003 | **non passa** |

### Rimescolati (20, semi 2500-2519)
| Misura sui 20 rimescolati | Valore |
|---|---|
| Volte che passano le condizioni 1-3 (al massimo 1) | 0 |
| Differenza vera V0 − base, punti l'anno | -0,66 |
| 95° percentile delle rimescolate | 0,20 |
| Media delle rimescolate | -0,66 |
| Minima / massima | -1,83 / 0,62 |
| Rimescolate uguali o sopra la vera | 9 su 20 |
| La prova vale | no |

### Le 4 versioni, con basi e scarto zero
| Misura | V0 | V1 | V2 | V3 |
|---|---|---|---|---|
| Dal | 2016-05-02 | 2016-05-02 | 2016-05-02 | 2017-02-01 |
| Rendimento annuo % | 15,1 | 16,3 | 14,6 | 8,6 |
| Base annuo % | 15,7 | 15,7 | 15,7 | 8,6 |
| SPY stessi giorni annuo % | 14,7 | 14,7 | 14,7 | 14,6 |
| Discesa peggiore % (conto / base / SPY) | -35,8 / -36,5 / -33,8 | -35,9 / -36,5 / -33,8 | -35,2 / -36,5 / -33,8 | -43,3 / -43,2 / -33,8 |
| Contro SPY, punti l'anno | 0,35 | 1,60 | -0,06 | -5,95 |
| Contro base, punti l'anno | -0,66 | 0,59 | -1,07 | -0,00 |
| Anni positivi | 7 su 9 | 7 su 9 | 7 su 9 | 6 su 8 |
| Anni sopra la base / sopra SPY | 4 / 4 su 9 | 6 / 5 su 9 | 5 / 5 su 9 | 3 / 0 su 8 |
| t robusto (oltre i contanti) | 2,16 | 2,31 | 2,14 | 1,09 |
| t robusto della differenza con la base / con SPY | -1,23 / 0,48 | 1,71 / 1,05 | -1,59 / 0,30 | -0,10 / -1,35 |
| Probabilità di battere SPY: Sharpe sopra / serie differenza | 0,40 / 0,27 | 0,46 / 0,45 | 0,39 / 0,21 | 0,17 / 0,01 |
| Probabilità di battere la base: Sharpe sopra / serie differenza | 0,47 / 0,003 | 0,53 / 0,559 | 0,46 / 0,001 | 0,50 / 0,057 |
| Spese annue % (conto / base) | 0,066 / 0,059 | 0,065 / 0,059 | 0,067 / 0,059 | 0,219 / 0,211 |
| Scambiato a ogni ribilancio % (conto / base) | 13,1 / 11,5 | 12,9 / 11,5 | 13,3 / 11,5 | 35,1 / 33,7 |
| Scarto zero: annuo % / contro base / contro SPY | 15,1 / -0,65 / 0,42 | 16,4 / 0,60 / 1,68 | 14,7 / -1,06 / 0,01 | 8,8 / 0,01 / -5,72 |
| Peso delle uscite, medio / massimo % | 0,035 / 0,35 | 0,040 / 0,48 | 0,046 / 0,47 | 0,111 / 0,76 |
| Esame intero contro SPY | no | no | no | no |
| Motivi | anni non positivi 2018,2022; t robusto 2.16 sotto 3 | anni non positivi 2018,2022; t robusto 2.31 sotto 3 | anni non positivi 2018,2022; t robusto 2.14 sotto 3 | anni non positivi 2018,2022; t robusto 1.09 sotto 3; probabilita' con lo sconto per 4 versioni 0.73 sotto 0,80 |

La «probabilità con sconto» dell'esame intero (Sharpe sopra zero, non sopra lo SPY) è 0,93, 0,95, 0,93, 0,73.

### Anni

**V0**

| Anno | Conto % | Base % | SPY % | Conto − base | Conto − SPY |
|---|---|---|---|---|---|
| 2016 | 9,1 | 9,7 | 10,1 | -0,67 | -1,01 |
| 2017 | 23,5 | 22,9 | 21,7 | 0,57 | 1,77 |
| 2018 | -6,2 | -7,1 | -5,0 | 0,86 | -1,28 |
| 2019 | 33,3 | 33,4 | 31,1 | -0,09 | 2,21 |
| 2020 | 41,7 | 37,5 | 18,5 | 4,21 | 23,25 |
| 2021 | 18,0 | 20,5 | 28,6 | -2,55 | -10,64 |
| 2022 | -29,4 | -29,6 | -18,2 | 0,27 | -11,18 |
| 2023 | 38,8 | 43,2 | 26,2 | -4,36 | 12,65 |
| 2024 | 22,0 | 26,7 | 24,9 | -4,75 | -2,91 |

**V1**

| Anno | Conto % | Base % | SPY % | Conto − base | Conto − SPY |
|---|---|---|---|---|---|
| 2016 | 9,6 | 9,7 | 10,1 | -0,11 | -0,46 |
| 2017 | 23,4 | 22,9 | 21,7 | 0,45 | 1,65 |
| 2018 | -7,2 | -7,1 | -5,0 | -0,11 | -2,25 |
| 2019 | 33,7 | 33,4 | 31,1 | 0,22 | 2,52 |
| 2020 | 38,8 | 37,5 | 18,5 | 1,35 | 20,39 |
| 2021 | 21,5 | 20,5 | 28,6 | 1,00 | -7,08 |
| 2022 | -28,4 | -29,6 | -18,2 | 1,20 | -10,24 |
| 2023 | 43,1 | 43,2 | 26,2 | -0,11 | 16,89 |
| 2024 | 27,6 | 26,7 | 24,9 | 0,90 | 2,74 |

**V2**

| Anno | Conto % | Base % | SPY % | Conto − base | Conto − SPY |
|---|---|---|---|---|---|
| 2016 | 9,7 | 9,7 | 10,1 | 0,02 | -0,33 |
| 2017 | 24,7 | 22,9 | 21,7 | 1,74 | 2,94 |
| 2018 | -6,9 | -7,1 | -5,0 | 0,21 | -1,93 |
| 2019 | 33,2 | 33,4 | 31,1 | -0,21 | 2,08 |
| 2020 | 29,7 | 37,5 | 18,5 | -7,80 | 11,24 |
| 2021 | 18,4 | 20,5 | 28,6 | -2,14 | -10,23 |
| 2022 | -29,1 | -29,6 | -18,2 | 0,57 | -10,88 |
| 2023 | 39,2 | 43,2 | 26,2 | -4,01 | 13,00 |
| 2024 | 26,9 | 26,7 | 24,9 | 0,14 | 1,99 |

**V3**

| Anno | Conto % | Base % | SPY % | Conto − base | Conto − SPY |
|---|---|---|---|---|---|
| 2017 | 16,0 | 16,3 | 19,6 | -0,32 | -3,60 |
| 2018 | -11,6 | -12,4 | -5,0 | 0,73 | -6,66 |
| 2019 | 29,2 | 30,4 | 31,1 | -1,18 | -1,95 |
| 2020 | 15,3 | 15,3 | 18,5 | -0,04 | -3,20 |
| 2021 | 17,5 | 16,8 | 28,6 | 0,75 | -11,09 |
| 2022 | -19,1 | -19,4 | -18,2 | 0,28 | -0,96 |
| 2023 | 20,4 | 20,7 | 26,2 | -0,33 | -5,82 |
| 2024 | 10,0 | 10,3 | 24,9 | -0,34 | -14,91 |

### Misura a pesi uguali (non si sceglie niente)
| Segnale | Spese | Non cambiatori − cambiatori, punti l'anno | t robusto | Mesi positivi % | Cambiatori da soli % l'anno | contro universo pari | contro SPY | Discesa cambiatori % |
|---|---|---|---|---|---|---|---|---|
| V0 | prima | 1,44 | 0,91 | 51,0 | 10,4 | -1,36 | -4,31 | -36,7 |
| V0 | dopo | -1,97 | -1,25 | 39,4 | 10,2 | -1,36 | -4,31 | -36,7 |
| V1 | prima | 0,83 | 0,44 | 49,0 | 10,7 | -1,09 | -4,04 | -40,1 |
| V1 | dopo | -2,60 | -1,38 | 40,4 | 10,4 | -1,09 | -4,04 | -40,1 |
| V2 | prima | -1,28 | -0,56 | 49,0 | 12,2 | 0,46 | -2,48 | -39,1 |
| V2 | dopo | -4,71 | -2,05 | 41,3 | 12,0 | 0,46 | -2,48 | -39,1 |
| V3 | prima | 2,41 | 1,52 | 58,9 | 6,7 | -2,47 | -7,82 | -42,7 |
| V3 | dopo | -1,12 | -0,71 | 49,5 | 6,5 | -2,47 | -7,82 | -42,7 |

| Anno (somma dei mesi, prima / dopo) | V0 | V1 | V2 | V3 |
|---|---|---|---|---|
| 2016 | -5,4 / -7,5 | 1,5 / -0,7 | -3,2 / -5,2 | — / — |
| 2017 | 0,7 / -2,8 | -3,7 / -7,2 | 3,0 / -0,5 | 0,0 / -3,3 |
| 2018 | 1,5 / -1,8 | -6,7 / -10,0 | -4,0 / -7,3 | 9,5 / 5,9 |
| 2019 | -1,8 / -5,2 | -1,2 / -4,2 | 4,6 / 1,4 | -3,5 / -6,7 |
| 2020 | 12,9 / 8,7 | 5,9 / 2,1 | -8,8 / -11,4 | 6,5 / 1,8 |
| 2021 | -6,0 / -9,2 | 1,3 / -2,5 | -7,9 / -11,6 | 8,0 / 4,3 |
| 2022 | 3,8 / 0,6 | 12,2 / 8,4 | 8,8 / 5,2 | 0,1 / -3,1 |
| 2023 | 0,0 / -3,7 | -5,4 / -8,7 | -9,6 / -12,2 | -1,2 / -4,5 |
| 2024 | 7,2 / 3,8 | 3,4 / -0,0 | 4,2 / 1,0 | -0,0 / -3,5 |

«Dopo» = scarto e tassa sulle due gambe e prestito 3% sui cambiatori.

## Variante migliore e sensibilità
Fra le quattro la V1 (testo intero, coseno) è la sola sopra la base (0,59 punti l'anno, t 1,71, 6 anni su 9); non passa comunque (discesa peggiore dello SPY, probabilità 0,46 e 0,45) e non può sostituire la V0. Le vicine non la confermano: stessa parte con Jaccard (V2) -1,07; rischi (V0) -0,66; altri titoli (V3) -0,00.

## Anomalie e possibili errori di motore o dati (segnalati, non corretti né aggirati)
1. **Scorpori e cambi di società non rettificati** nelle barre Alpaca «all»: in un giorno RTX 3/4/2020 −71%, FNF 2/10/2017 −78%, CNX 29/11/2017 −90%, DLPH 5/12/2017 −82%, BHVN 4/10/2022 −95% (simbolo passato a una società nuova). Non ho verificato uno per uno con una seconda fonte. Toccano conto e base insieme; contro lo SPY pesano in negativo.
2. **Asta di chiusura sbagliata**: SABR 20/3/2020 asta 0,50 $ contro barra 3,31 $ (poi +630% il giorno dopo). Tocca la V3 nel giorno del suo minimo del 2020. Aste lontane oltre il 20% dalla barra su titoli in cesta: 3 nei 500, 7 nei 501-1.500; oltre il 5%: 1758 giorni-titolo su 5598654.
3. Peso sommato (peso di base × rendimento) dei 112 giorni-titolo oltre il 60% (errori e movimenti veri insieme): −0,3 punti in tutto sui 500, +2,4 sui 501-1.500 (quasi tutto rimbalzi che si annullano) (`risultati_bis/rendimenti_estremi.csv`). Le distanze della V0 dalle soglie sono molto più grandi (stima, non ricalcolata senza gli errori).
4. Senza asta: 2,3% dei giorni-titolo (usata la barra).
5. Il legame simbolo-società lascia scoperta una parte del peso (Meta, seconde classi, stranieri): restano nella cesta come non cambiatori.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
1. Gli scorpori non rettificati nelle barre Alpaca toccano anche le altre prove delle azioni che usano la stessa rettifica? Da controllare da chi possiede i caricatori.

## Letture delle regole
`AMBIGUITA_BIS.md`, punti 1-35, ciascuno scritto prima dei numeri a cui si applica.

---

## Primo esito dei controlli (dati incompleti, superato; conservato)
### Riepilogo
* **Il controllo di copertura non passa per la versione fissata V0**: nel 2016 la coppia di voci dei rischi copre il **68,8%** del peso dell'universo, sotto la soglia del 70% (lettura severa scritta prima, punto 19 di `AMBIGUITA_BIS.md`).
* Come da regole e incarico il conto non è stato scritto né eseguito: **nessun rendimento, nessuna base, nessun esame, nessuna misura a pesi uguali, nessun rimescolato**. Nessuna probabilità di battere il confronto: non esiste.
* Esito secondo l'esame scritto prima: **non valutata** (non è «bocciata»).
* Controlli 2 e 3 superati. Il controllo 4 non ha soglia: riportato.

### La prova come è scritta, e scala di tempo
Da `REGOLE_BIS.md` (decisione a fine mese, scambio all'asta di chiusura; conto giornaliero; sviluppo dal 2016 al 31/12/2024):

> **Segnale
> Coppia: il 10-K e quello precedente della stessa società, accettato 365 ± 90 giorni prima. Somiglianza:
> * coseno con peso tf-idf, idf calcolato **solo** sui 10-K accettati nei 365 giorni prima del documento nuovo;
> * Jaccard fra gli insiemi di parole, tolte quelle presenti in oltre il 90% dei documenti degli stessi 365 giorni.
> **Cambiatore**: la società il cui ultimo 10-K ha somiglianza sotto il 20° percentile di tutte le coppie accettate nei 365 giorni prima. Vale fino al 10-K dopo, al massimo 455 giorni. Senza coppia o senza la voce: **non** è un cambiatore (resta nella cesta).
> Quando si sa: all'ultima seduta di ogni mese si usano i soli documenti accettati entro le 15:30 di New York; si scambia all'asta di chiusura di quel giorno.
> 
> **La cesta (comune alle versioni)
> Peso proporzionale alla mediana del controvalore scambiato nelle 252 sedute fino al giorno prima, tetto 5% per titolo; il peso dei cambiatori si ridistribuisce. 100% del conto al posto dello SPY, nessun debito né vendite allo scoperto. Ribilancio mensile.
> **Versione base** di ciascuna: la stessa cesta, stessi giorni e stesse spese, **senza escludere nessuno**.
> 
> **Versioni: 4
> | Versione | Parte | Somiglianza | Universo |
> |---|---|---|---|
> | **V0 fissata** | rischi | coseno | 500 |
> | V1 | testo intero | coseno | 500 |
> | V2 | testo intero | Jaccard | 500 |
> | V3 | rischi | coseno | 501-1.500 (altri titoli, conferma) |
> 
> **Controlli prima di ogni rendimento (se uno fallisce, ci si ferma e si scrive)
> 1. Copertura, per ogni anno 2016-2024: almeno il **70%** del peso dell'universo ha una coppia di 10-K; la voce dei rischi si trova in almeno il 70% dei documenti. Sotto il 70% sul testo dei rischi, V0 e V3 non si calcolano e **non** si sostituisce la versione fissata.
> 2. Estrazione a campione: 50 documenti a caso (seme 25) riscaricati, lette a mano le prime e ultime 200 lettere della voce dei rischi: almeno 45 giuste.
> 3. 20 ore di accettazione confrontate con la pagina della SEC; errori di scarico (`errori_*.csv`) contati.
> 4. Quota dei cambiatori per mese e settore, senza prezzi: se un settore fa oltre la metà dei cambiatori lo si scrive.
> 
> **Esame e lettura, scritti prima
> Sviluppo dalla prima seduta utile del 2016 (dipende dai 10-K del 2015; il 2016 parziale si riporta) al **31/12/2024** (`ricerca/vault.py`).
> `esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`prova_001/esame.py`), e lo stesso con confronto la versione base.
> La **V0** passa solo se valgono tutte:
> 1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
> 2. rende più della sua base, con la differenza positiva in almeno 6 anni su 9 e t robusto della differenza almeno 2;
> 3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (`stock/README.md`): lo Sharpe sopra quello dello SPY e la serie differenza; lo stesso contro la base.
> V1-V3 si riportano; non sostituiscono la V0. Esame intero (anni, t da 3) riportato accanto.
> **Rimescolati**: 20 volte le somiglianze di V0 si rimescolano fra le società che hanno depositato nello stesso mese. La prova vale solo se le condizioni 1-3 passano al massimo 1 volta su 20 e la differenza vera contro la base supera il 95° percentile.

### Implementazione
`bis_dati.py` (barre Alpaca 2015-2024 in `dati/p025bis`, 3.158 simboli; aste di chiusura già tutte presenti), `bis_segnali.py` (somiglianze, cambiatori, pesi, controlli 1 e 4), `bis_controlli.py` (controlli 2 e 3), `bis_test.py` (eseguito: 6 superati su 6).
Testi: `dati/bilanci2` (25.246 documenti, nessun file di errori). Nessun commit; impronta dei file nel registro.

### Controlli
#### 1. Copertura (peso dell'universo con una coppia di 10-K valida, media delle decisioni dell'anno, %)
| Anno | Documenti con voce dei rischi % | V0 (rischi, 500) | V1 e V2 (testo intero, 500) | V3 (rischi, 501-1.500) |
|---|---|---|---|---|
| 2016 | 98,2 | 68,8 | 74,3 | — |
| 2017 | 98,2 | 79,5 | 84,6 | 72,4 |
| 2018 | 98,1 | 80,9 | 85,6 | 74,6 |
| 2019 | 98,1 | 80,8 | 85,1 | 74,4 |
| 2020 | 98,3 | 81,6 | 85,5 | 76,2 |
| 2021 | 98,2 | 79,0 | 82,6 | 73,1 |
| 2022 | 98,7 | 84,3 | 87,4 | 74,2 |
| 2023 | 98,5 | 88,4 | 91,2 | 77,6 |
| 2024 | 98,7 | 89,7 | 92,5 | 79,2 |

La soglia è 70 in ogni anno. Sotto: solo V0 nel 2016. Voce dei rischi trovata nei documenti: sempre sopra il 95%. V3 non ha il 2016 (la sua tavola comincia a gennaio 2017). Il 2016 comincia ad aprile.
Nel 2016 la V0 passa da 62,0% (fine aprile) a 78,2% (fine dicembre); supera 70 da fine ottobre (`risultati_bis/controllo_copertura_mese.csv`).

| Motivo (peso senza coppia dei rischi, universo 500) | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| simbolo senza società | 13,2 | 11,5 | 12,3 | 11,9 | 10,9 | 13,1 | 9,7 | 7,9 | 6,6 |
| società senza alcun 10-K (estere e simili) | 0,3 | 0,2 | 0,2 | 0,2 | 0,1 | 0,1 | 0,1 | 0,1 | 0,3 |
| nessun 10-K negli ultimi 455 giorni fra quelli scaricati | 0,5 | 0,4 | 0,9 | 1,4 | 0,5 | 1,3 | 0,5 | 0,2 | 0,2 |
| deposito condiviso assegnato a un altra società | 1,2 | 2,2 | 0,3 | 0,2 | 0,3 | 0,2 | 0,2 | 0,2 | 0,2 |
| coppia del testo intero ma voce dei rischi mancante | 5,5 | 5,1 | 4,7 | 4,3 | 3,9 | 3,6 | 3,1 | 2,8 | 2,8 |
| ultimo 10-K senza il precedente | 10,4 | 1,0 | 0,8 | 1,3 | 2,7 | 2,7 | 2,1 | 0,5 | 0,2 |

Voci grosse del 2016: simbolo che non si lega a una società (Meta 2,3% del peso, Alphabet classe A 1,2%, Alibaba 0,8%); ultimo 10-K senza il precedente, perché i testi partono dal 2015 e il 10-K del 2014 di Apple (e altri con esercizio che non chiude a dicembre) non c'è (Apple 2,1%); voce dei rischi mancante (General Electric, Wells Fargo, Citigroup, Johnson & Johnson, McDonald's).

#### 2. Cinquanta documenti a caso (seme 25), lettura a mano di inizio e fine: **50 giuste su 50** (soglia 45)
Letti dal testo salvato, senza richieste alla SEC; il numero di parole rifatto è uguale a quello salvato in 50 casi su 50. Due casi (21 e 32) cominciano con le avvertenze sulle previsioni, che però nel documento stanno sotto l'intestazione 1A.
La lettura è di sole 200 lettere in testa e in coda: non vede buchi nel mezzo. Con i testi vecchi era fallito (34 su 50, `risultati_bis/controllo_campione_giudizio.csv`).

### 3. Ore di accettazione: 20 uguali su 20 alla pagina della SEC; file di errori dello scarico: nessuno.

### 4. Cambiatori per mese e settore (senza prezzi)
| Versione | Quota cambiatori media % | minima | massima | Peso nella cesta, media % | Mesi con un settore oltre metà |
|---|---|---|---|---|---|
| V0 | 14,8 | 9,3 | 18,8 | 14,0 | 62 su 104 |
| V1 | 12,2 | 8,4 | 17,6 | 11,0 | 65 su 104 |
| V2 | 13,6 | 6,7 | 24,3 | 16,0 | 2 su 104 |
| V3 | 13,7 | 11,9 | 16,3 | 13,4 | 71 su 95 |

| Versione | Industria manifatturiera: quota dei cambiatori % | quota dell'universo % |
|---|---|---|
| V0 | 51,3 | 34,5 |
| V1 | 51,7 | 34,5 |
| V2 | 41,8 | 34,5 |
| V3 | 52,5 | 31,3 |

Da scrivere come chiesto: nelle versioni V0, V1 e V3 l'industria manifatturiera fa **oltre la metà dei cambiatori** nel complesso (nell'universo pesa circa un terzo) e in molti mesi; nella V2 no.
Settori = divisioni del codice SIC. Nei primi 100 documenti con coppia la soglia del 20° percentile non è determinabile (meno di 100 coppie precedenti).

### Varianti provate
4 previste, **0 calcolate**; nessuna aggiunta. Registro: `varianti_bis.csv`.

### Risultati e variante migliore
Nessuno: il conto non è stato eseguito. Non c'è una variante migliore né una sensibilità.

### Anomalie e possibili errori di caricatore o dati (segnalati, non corretti)
1. **Depositi comuni a più società**: `scarica_bilanci.elenco()` tiene una sola società per codice di deposito (`drop_duplicates("acc")`), 815 documenti. Il peso scoperto attribuibile è fino a 1,2% nel 2016 e 2,2% nel 2017 (per esempio Alphabet classe C). Prova fatta solo in memoria: contandoli per tutte le società la V0 del 2016 salirebbe a **68,9%**, ancora sotto 70. Non cambia l'esito.
2. **Simbolo senza società** (6,6-13,2% del peso): il metodo scritto (moduli 3/4/5) non lega i simboli cambiati dopo (Meta era «FB») né le seconde classi (Alphabet A, Berkshire B) né gli stranieri.
3. **Testi solo dal 2015**: chi ha depositato nell'autunno 2014 non ha la coppia fino all'autunno 2016.
4. Il primo scarico dei testi scambiava i rimandi per titoli (già corretto in `dati/bilanci2`).

### Varianti non previste che proporrei (non eseguite)
Nessuna. 

### Domande aperte
1. La soglia «Copertura, per ogni anno 2016-2024: almeno il 70% del peso dell'universo ha una coppia di 10-K; la voce dei rischi si trova in almeno il 70% dei documenti. Sotto il 70% sul testo dei rischi, V0 e V3 non si calcolano» va letta come **peso con coppia dei rischi** (mia lettura scritta prima: V0 non passa, 68,8 nel 2016) o come **coppia di 10-K in generale** (testo intero 74,3% nel 2016) più voce trovata nei documenti (circa 98%), con cui tutti i controlli passerebbero? La decide chi ha scritto le regole; oggi può farlo senza aver visto alcun rendimento.
2. Se si legge nel primo modo, il 2016 parziale (da aprile) deve contare come un anno intero nella soglia del 70%?
3. V1 e V2 per le regole non dipendono dalla voce dei rischi: non le ho calcolate perché l'incarico dice di fermarsi se un controllo non passa. Vanno calcolate comunque, sapendo che non possono sostituire la V0?

### Letture delle regole
Tutte in `AMBIGUITA_BIS.md` (29 punti, scritti prima di coperture e rendimenti).

