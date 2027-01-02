# Prova 365: ricerca automatica di formule. Risultati (2 gennaio 2027)

## Riepilogo
**Non passa. Esame intero: no** (anni in perdita 2018, 2020, 2022). La versione fissata A rende il 5,4% l'anno contro il 14,7% dello SPY degli stessi giorni (dal 4 gennaio 2016 al 27 dicembre 2024), con una discesa peggiore quasi uguale
(31,2% contro 32,0%). 10.000 $ diventano 15.998 $; nello SPY 34.158 $. Fa peggio di 18 giri su 20 fatti con rendimenti rimescolati: le formule trovate non portano informazione utile sul 2016-2024. B e C non passano.
Il 2025-2026 resta chiuso. Nessun revisore ha ancora controllato.

## La prova come è scritta
`REGOLE.md` e `MATTONI.md` (non toccate). Un programma compone formule con prezzi e volumi di 56 fondi e di 8 mercati, le fa crescere sul 1999-2011, le conferma sul 2012-2015 e le giudica sul 2016-2024, mai visto dalla ricerca.
Segnale alla chiusura, ordine all'apertura dopo. Versioni: A (fissata, fondi, al massimo 100%); B (A per 1,5); C (dal 2018 metà come A, metà con 30 azioni comprate e lo SPY venduto per lo stesso valore).

## Implementazione
`dati.py`, `motore.py`, `ricerca.py` (solo dati fino al 2015 per i fondi, fino alla fine del tratto per le azioni), `esame_365.py` (programma separato, parte solo con l'elenco salvato e la sua impronta), `tutto.py`,
`controlli_motore.py`, `tempi.py`. Numeri: `risultati_numeri.json`; serie giornaliere: `serie_versioni.parquet`; elenco: `elenco_0.json` e `.sha256`; impronte dei dati: `impronte_dati.json`. Commit: nessuno fatto da me.
Controlli: 128 confronti con la versione lenta e 708 formule senza sguardo avanti, 0 falliti; segnale finto trovato; ripresa uguale. Calcolo dalle 08:49 alle 15:43 UTC (più della stima di 6 ore; non si è cambiato niente), `errori.txt` vuoto.

## Versioni provate
Tre (A, B, C), più 20 giri contro il caso per A e B e 10 per C, tutti in `varianti.csv`. Formule diverse valutate nel giro vero: 76.947 sui fondi (comprese le vicine della stabilità) e 26.410 sulle azioni; con le 3 versioni lo sconto conta 103.360.

## La lettura, condizione per condizione (A)
| Condizione scritta prima | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 5,4% contro 14,7%; discesa 31,2% contro 32,0% | no (la discesa sì, il guadagno no) |
| 2a. Probabilità di battere lo SPY almeno 0,80 | 0,15 | no |
| 2b. Serie «strategia meno SPY» con lo sconto | 0,00000003 | no |
| 3. Nessun anno in perdita oltre i contanti | 2018, 2020, 2022 | no |
| 3. t robusto almeno 3 | 0,96 | no |
| 3. Probabilità con lo sconto almeno 0,80 | 0,05 (senza sconto 0,82) | no |
| 4. Il punto 1 passa in al massimo 1 giro su 20 | 0 giri su 20 | sì |
| 4. Sharpe vero sopra almeno 19 giri su 20 | sopra 2 giri su 20 | no |
| Almeno 10 formule rimaste | 28 | sì |

Con i giorni efficaci mai sopra i giorni veri non cambia niente (1.727 efficaci su 2.262). Con gli anni contati col guadagno composto oltre gli interessi gli anni in perdita sono gli stessi tre.

## Risultati per versione
| | Rendimento l'anno | Discesa peggiore | Sharpe oltre i contanti | Mesi in guadagno su 100 | Spese l'anno | Investito in media | Ordini / posizioni aperte | Esame |
|---|---|---|---|---|---|---|---|---|
| A | 5,4% | 31,2% | 0,37 | 70,4 | 0,65% | 56% | 54.292 / 1.006 | no |
| B | 5,7% | 43,9% | 0,31 | 69,4 | 0,99% | 84% | 57.598 / 1.059 | no |
| C | 3,6% | 23,4% | 0,23 | 60,2 | 0,63% | 53% comprato, 18% venduto | 95.281 / 3.828 | no |
| SPY | 14,7% | 32,0% | 0,78 | 68,5 | | 100% | | |

B e C: punto 1 no, probabilità di battere lo SPY 0,11 e 0,07, serie differenza circa 0, t 0,80 e 0,63, probabilità con lo sconto 0,04 e 0,02, anni in perdita 2018, 2020, 2022; lo Sharpe vero supera 3 giri su 20 (B) e 0 su 10 (C).

## Per anno (guadagno totale; i contanti accanto)
| Anno | A | B | C | SPY | Contanti | A oltre i contanti |
|---|---|---|---|---|---|---|
| 2016 | 11,0% | 14,9% | 11,0% | 14,4% | 0,3% | in guadagno |
| 2017 | 11,6% | 16,4% | 11,6% | 21,5% | 0,9% | in guadagno |
| 2018 | -3,3% | -7,6% | -2,5% | -6,0% | 1,9% | in perdita |
| 2019 | 13,4% | 18,6% | 7,5% | 31,8% | 2,1% | in guadagno |
| 2020 | -5,2% | -11,2% | -4,7% | 16,8% | 0,4% | in perdita |
| 2021 | 5,7% | 7,3% | 1,3% | 31,9% | 0,0% | in guadagno |
| 2022 | -4,5% | -8,7% | -5,5% | -18,7% | 2,0% | in perdita |
| 2023 | 6,9% | 7,4% | 7,8% | 24,6% | 5,2% | in guadagno |
| 2024 | 15,1% | 19,8% | 7,2% | 27,0% | 5,1% | in guadagno |

## Che cosa ha scelto il programma
* Fondi: 30.232 formule positive sul 1999-2011, 200 poco legate fra loro, 79 confermate sul 2012-2015, 28 stabili (tutte tenute).
* 18 delle 28 usano l'indice della paura (VIX), 12 il suo salto fra chiusura e apertura; fra le prime 10 sono 8. In parole semplici: comprare di più quando la paura ha avuto di recente forti salti in su. Le altre guardano volumi, dove chiude il prezzo dentro la giornata e l'andamento dello SPY. Solo 4 usano il solo fondo.
* Azioni: 32, 17 e 8 formule nelle tre ricerche. Formule ancora vuote al 1° luglio 2016 per le finestre lunghe: 14, 13 e 5.
* A resta in media al 56%, si muove con lo SPY a metà (beta 0,46, legame 0,74). Ma anche a parità di rischio fa circa metà dello SPY (Sharpe 0,37 contro 0,78).

Le prime 10, in chiaro (`io` = il fondo):
1. `max2(ass(media(74,beta(106,somma(9,io.pos),sopra(0,io.amp)))),massimo(43,min2(VIX.notte,io.pos)))`
2. `sopra(0.5,media_esp(65,minimo(9,ass(massimo(21,VIX.notte)))))`
3. `massimo(43,min2(VIX.notte,io.corpo))`
4. `massimo(43,min2(QQQ.ombra_giu,VIX.notte))`
5. `sopra(0.5,massimo(35,VIX.notte))`
6. `media(72,media_esp(198,minimo(55,io.dv)))`
7. `maggiore(dev(2,VIX.ombra_giu),*(SPY.r,io.giorno))`
8. `+(ass(media(74,beta(106,media_esp(9,io.pos),sopra(0,io.amp)))),diviso(pendenza(81,io.lD),rango_tL(4,SPY.lL)))`
9. `media(93,massimo(4,ass(somma(7,positivo(VIX.notte)))))`
10. `sopra(1,min2(-(io.amp,SPY.corpo),media_esp(65,massimo(21,VIX.notte))))`

## Il giro rimescolato
Rendimenti spostati nel tempo, tutta la ricerca rifatta. A: i 20 giri rendono da 4,7% a 10,8% l'anno (nessuno batte lo SPY), Sharpe da 0,26 a 0,64, in mezzo circa 0,48; il vero è 0,37, sopra solo due. B: sopra 3 su 20. C: sotto tutti e 10.
Quindi la ricerca vera non ha fatto meglio di una ricerca sul caso. I giri guadagnano perché comprano e basta fondi che nel tempo salgono; le formule vere non aggiungono niente a questo.

## Spese e margine
Le spese non sono la causa: A paga lo 0,65% l'anno (gira circa 10 volte il capitale). Anche prima delle spese resta 8,7 punti l'anno sotto lo SPY (B 7,4, C 10,1): non c'è nessun «guadagno lordo sopra lo SPY». Più leva (B) aggiunge 0,3 punti e 13 punti di discesa.
Esposizione massima 100% (A, C) e 150% (B): nessun limite di margine o del 200% toccato. Quanto denaro la strategia potrebbe assorbire non è stato misurato.

## Sensibilità (solo informazione, fuori dall'esame)
| C | Rendimento l'anno | Discesa | Sharpe oltre i contanti | Anni in perdita |
|---|---|---|---|---|
| prestito 3% (conta) | 3,6% | 23,4% | 0,23 | 3 |
| prestito 0 | 4,1% | 23,5% | 0,30 | 3 |
| prestito 15% | 1,3% | 26,8% | -0,04 | 5 |
| serie che finiscono a -30% | 3,5% | 23,4% | 0,23 | 3 |

Nessuna cambia l'esito. Solo lo SPY è venduto, ed è facile da prestare. La gamba venduta di C dal 2018 è in media il 23,3% del conto contro il 24,5% comprato in azioni (quote intere).

## Che cosa regge e che cosa no
Regge: la ricerca non ha visto il 2016-2024; il motore è controllato; l'esito negativo è netto e non dipende dallo sconto (t 0,96, guadagno circa 9 punti l'anno sotto lo SPY, Sharpe sotto quello di quasi tutte le ricerche sul caso).
Regge: A ha perso meno dello SPY nel 2018 e nel 2022; non nel 2020, quando lo SPY ha guadagnato e A ha perso.
Non regge: l'idea che queste formule sommate prevedano i 5 giorni dopo. Non si può concludere che nessuna formula esista: vale per questi mattoni, questi dati e questo modo di cercare.

## Anomalie e possibili errori
* Diversi fondi dei paesi prima del 2010 hanno molti giorni con massimo uguale al minimo (Belgio 379 su 2.767; Austria 317): sono nella ricerca e possono aver pesato. Nessun fondo supera il 2% di giorni mancanti (`controlli_dati.txt`).
* I fondi sono quelli vivi oggi; le industrie sono cambiate nel tempo. Questo aiuta il risultato, che resta negativo.
* Lo sconto conta 103.360 formule come prove separate, ma molte si somigliano: è severo. Senza sconto la probabilità è 0,82, ma restano gli altri no.
* Venti e dieci giri misurano le percentuali solo a passi di 5 e di 10 punti.
* In una prova di programma (non nel calcolo) la macchina ha ucciso un processo per memoria finita; il calcolo non si è mai interrotto.

## Non verificato
Nessuna revisione indipendente; affidabilità delle aperture del VIX e dei prezzi vecchi dei fondi dei paesi; lo scarto di prezzo è l'ipotesi della scheda, non misurata; l'impronta del file di passaggio delle azioni dopo un rifacimento.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## File di passaggio
Cancellati a fine prova `dati/p365/tmp/azioni.npz` e le funzioni compilate. Per rifare il calcolo: prima `python3 stock/ricerca/prova_365/dati.py`. Restano in `dati/p365/` le formule valutate di ogni giro (`formule_0.parquet`, `giri/`), come chiedono le regole, le serie e lo Sharpe di ogni formula.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` (27 punti, chiusi prima di ogni rendimento). Le più pesanti: nei tratti corti lo spostamento dei giri contro il caso usa un quarto della lunghezza; la soglia di 50 $ vale per i fondi e non per le azioni;
`rel` usa anche il VIX; il rendimento del giorno t porta la data t; un solo figlio dallo scambio di rami; 3 processi invece di 4 (stesso risultato).

## Fatti per la scheda
* Nelle copie di Yahoo di casa molti fondi dei paesi prima del 2010 hanno spesso massimo uguale al minimo (EWK 379 giorni su 2.767 nel 1999-2009, EWO 317): aperture, massimi e minimi di quegli anni sono poco affidabili.
* In `barre_tutte.parquet` la colonna `col` non è il simbolo (AAAP~2): `correggi()` di `rettifiche.py` va applicata serie per serie col nome del simbolo, altrimenti non corregge niente senza dare errore.
