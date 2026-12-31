# Prova 271: risultati (periodo 1/2/2016 - 31/12/2024, 2.245 giorni, conto 10.000 $)

### Riepilogo
**Non promettente. Esame intero: no** (anni in perdita 2018 e 2022, al massimo uno ammesso; t robusto 2,32 sotto 3).
La V1 rende il 13,32% l'anno contro il 15,28% dello SPY. Nessuna delle tre versioni rende più dello SPY.
Il 2025-2026 non è stato guardato.

Con i giorni efficaci mai sopra quelli veri (l'esame ne conta 3.236 contro 2.245 veri) il t della V1 scende a 1,93: non cambia l'esito.

### La prova come è scritta e scala di tempo
Regole: `REGOLE.md` (non toccato). Citazione: «Gruppo ad alto ricambio = il quinto delle 500 con il ricambio più alto (100 titoli).
Fra questi: i **20** con il rendimento più alto (comprati) e i **20** con il più basso (venduti allo scoperto).» «V1 (fissata):
SPY 100% + 30% comprati nei 20 vincenti + 30% venduti nei 20 perdenti.» Scala mensile, ordini all'asta di apertura, serie giornaliera.

### Implementazione
`barre.py` -> `universo.py` -> `scarica.py mancanti` -> `vecchi.py` -> `universo.py` -> `scelta.py` -> `scarica.py aste` -> `prova.py`
(seme 271, 53 secondi) -> `controllo.py`. Per rifare da zero `universo.py` va lanciato una prima volta senza `mappa.csv`.
I file di passaggio in `dati/p271/` (`barre.parquet`, `posizioni.csv`, `diag_*`) **non sono stati cancellati**: il controllo delle aree
ha bloccato il comando e non l'ho aggirato. La cartella occupa 112 MB, sotto il limite di 300. Il codice non è salvato in git.

### Condizioni della lettura (V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY con discesa non peggiore | 13,32% contro 15,28%; discesa -27,7% contro -33,7% | no (il rendimento) |
| 2a. Probabilità Sharpe sopra quello dello SPY, almeno 0,80 | 0,32 (0,35 con giorni veri) | no |
| 2b. Probabilità serie differenza, sconto per 3 versioni, almeno 0,80 | 0,22 (0,22) | no |
| 3. Segnale rimescolato: criterio 1 in al massimo 5 giri su 100 | 6 su 1.000 (0,6 su 100) | sì |
| 4. Esame intero | t 2,32; probabilità con sconto 0,97; anni in perdita 2018 e 2022 | no |

Attenzione alla condizione 3: passa solo perché quasi nessun sorteggio rende più dello SPY. Il rendimento mediano dei 1.000 sorteggi è
12,91% l'anno e 384 su 1.000 rendono quanto la V1 o di più: la scelta per rendimento del mese non si distingue dal caso.

### Varianti provate (3 delle regole, più 4 righe di informazione o controllo in `varianti.csv`)
| Versione | Rendimento annuo | Discesa più grande | Sharpe | t | Probabilità con sconto | Sharpe sopra SPY | Differenza con sconto | Criterio 1 |
|---|---|---|---|---|---|---|---|---|
| SPY | 15,28% | -33,7% | 0,89 | | | | | |
| V1 (fissata) | 13,32% | -27,7% | 0,75 | 2,32 (1,93) | 0,97 | 0,32 (0,35) | 0,22 | no |
| V2 (senza scoperto) | 14,41% | -32,2% | 0,81 | 2,30 (2,10) | 0,98 | 0,41 (0,41) | 0,32 | no |
| V3 (200 società) | 13,60% | -29,4% | 0,76 | 2,29 (1,97) | 0,97 | 0,34 (0,36) | 0,25 | no |
| V1 con prestito zero (informazione) | 13,87% | -27,6% | 0,78 | | | | | no |
| V1 con debito compensato dai corti (informazione) | 15,13% | -27,7% | 0,84 | | | | | no |
| V1 nel quinto a ricambio basso (informazione) | 10,58% | -34,6% | 0,63 | | | | | no |
| V1 solo 2019-2024 (informazione; SPY 17,12%, -33,7%, 0,90) | 16,80% | -27,7% | 0,84 | | | | | no |

Sharpe della tabella: rendimento intero. Fra parentesi: con i giorni efficaci non sopra quelli veri.
Esame intero di V2 e V3: no, per gli stessi due motivi della V1.

### Anno per anno (V1)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 16,7 | 18,4 | -13,0 | 21,1 | 31,2 | 16,5 | -10,4 | 19,2 | 28,3 |
| SPY (2016 da febbraio) | 18,6 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| V1 meno interessi composti | 16,4 | 17,4 | -15,0 | 19,0 | 30,9 | 16,4 | -12,5 | 14,1 | 23,2 |

Anni in perdita col guadagno composto oltre gli interessi: 2018 e 2022, gli stessi dell'esame.

### Conteggi
* Universo: 500 titoli ogni mese. Candidati con numero di azioni: mediana 2.528 su 2.660. Mese per mese in `conteggi.csv`.
* Senza numero di azioni fra i 700 più scambiati: in media 22 al mese, 192 società diverse in tutto (fra cui quelle a più classi:
  Visa, UPS, Berkshire, Comcast e altre; non ho separato quante delle 192 hanno più classi).
* Società uscite dalla borsa (nessuna barra a dicembre 2024): 159 su 926 nell'universo, 113 su 696 nel gruppo alto, 11% dei
  titoli-mese del gruppo alto.
* Fonte del numero nel gruppo alto (titoli-mese): frontespizio 9.256, media ponderata 1.207, azioni in circolazione 237.
* Corti vuoti per le quote intere: 242 posti su 2.140 (media 2,3 al mese, massimo 7). Peso mancante medio: **7,3 punti su 30**
  (compresi gli arrotondamenti). V3: 59 su 1.070, 5,4 punti.
* Corti oggi non segnati «facili da prestare»: 307 titoli-mese su 2.140, di cui 204 non più nell'elenco. Restano, come da regole.
* Spese della V1 l'anno: commissioni e tasse 0,11%, debito 2,05%, prestito 0,68%. Scambiato 11,2 volte il conto.
* Aste: 4.280 ingressi della V1, 0 senza asta, 0 con asta lontana oltre il 5% dall'apertura, 2 non aperti per titolo senza barra.
* Nessuna chiusura forzata per margine. 14 uscite a metà mese per società sparite.

### Controllo dei venti ricambi più alti (prima dei rendimenti)
0 errori di dato su 20; il dettaglio, titolo per titolo, è in `AMBIGUITA.md` punto 13.

### Variante migliore e sensibilità
La migliore è la V2 (14,41%, ancora sotto lo SPY). Le tre versioni sono vicine fra loro (13,3-14,4%): l'esito non dipende dalla
versione. Media mensile delle posizioni della V1: comprati +1,24%, venduti +1,18% (cioè i titoli venduti allo scoperto sono saliti
quasi quanto quelli comprati).

### Anomalie e problemi
Bloccanti: nessuno.

Alti:
1. Con 10.000 $ la gamba corta non si riempie: 242 posti su 2.140 restano vuoti e mancano in media 7,3 punti su 30. La V1 non è
   davvero 30% e 30%.
2. La definizione di frazionamento delle regole (salto `raw`/`all` di almeno 1,2) scambia per frazionamento anche diversi scorpori
   (GE 2023, CAG 2016, EXC 2022, HPE 2017, HLT 2017, ARMK 2023 e altri): il numero di azioni resta gonfiato fino al bilancio dopo.
   Effetto sui rendimenti non misurato.
3. L'universo non è esattamente le 500 maggiori: mancano le società senza un numero unico di azioni (fra cui Visa, UPS, Berkshire,
   Comcast) e alcune senza dati (HSP, First Republic, Signature; possibili altre non trovate).

Difetti di dato trovati e gestiti solo dentro la prova (da segnalare a chi cura i caricatori): `legame` non lega diverse società
grandi sparite o rinominate (Aetna, Monsanto, SunTrust, CBS e altre); simboli riusati (S, STI, TE e altri) in casa hanno solo la
società nuova; mancavano le barre di EMC, Time Warner Cable, Precision Castparts, Invesco e altre.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna.

### Cosa non è verificato
* Che `REGOLE.md` sia salvato in git prima del calcolo: la storia di git non si poteva leggere.
* Nessuna revisione indipendente del codice; nessun conto rifatto da un secondo programma.
* Le società aggiunte dai moduli o scaricate con il giorno di validità non sono state controllate una a una.
* Le aste non sono confrontate con una seconda fonte; la prestabilità sul passato non si conosce.

### Letture scelte
Tutte in `AMBIGUITA.md` (17 punti, con l'ora).
