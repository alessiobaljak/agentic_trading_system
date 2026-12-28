# Prova 209: comprare dopo l'annuncio di un frazionamento. NON PASSA (0 condizioni su 6)

### Riepilogo
Dopo la correzione della ricerca dell'annuncio il controllo 1 è superato (23 su 25; 4 vecchi casi su 4). La versione fissata V0 non passa **nessuna** delle 6 condizioni:
rende 15,5% l'anno contro 14,6% dello SPY, con una discesa di -41,9% contro -33,8%, e fa meno del 95° centile dei titoli simili presi a caso (18,2%).
Periodo giudicato: 5 aprile 2016 - 31 dicembre 2024 (2201 sedute). Niente dal 2025.

### La prova come è scritta e scala di tempo
`REGOLE.md` con «Aggiunta del 28/12/2026, dopo il primo controllo e prima di ogni rendimento». V0: entrata alla chiusura della seduta dopo il deposito, uscita dopo 252 sedute; V1 63 sedute; V2 fino al giorno del frazionamento; V3 entrata il giorno del frazionamento, 252 sedute. Barre di un giorno.

### Implementazione (nessun commit)
`eventi.py`, `operazioni.py`, `conto.py`, `prova.py`; controlli `controllo25.py`, `chiusura.py` (prima passata), `controllo25_bis.py` (seconda); `test_prova209.py` (5 test, superati). Seme 209; controllo 1 con seme 2092.

### I due controlli dell'annuncio
* **Prima passata** (solo 8-K): 21 primi annunci su 25, sotto la soglia di 22. Fermata senza rendimenti.
* **Seconda passata** (anche proposte ai soci; annuncio anche senza rapporto): **23 su 25**; SSNC, MCHP, DXCM, GME tutti giusti. Sbagliati APH (la proposta ai soci contiene solo il testo sui compiti di un comitato) e CTAS (il documento richiama un annuncio di due mesi prima). Contando CSX come sbagliato sarebbero 22.
* Eventi: 174 frazionamenti, 109 cercati, 91 annunci, 1 scartato perché del giorno del frazionamento, 2 non operabili (FFIN, SF), **89 operabili**; 10 riconosciuti solo dalla frase di intenzione; 67 da 8-K, 22 da proposte ai soci.
* Controllo 2: 88 operazioni nella V0 (serve 70), 9 anni con posizioni. Controllo 3: nessuna riga dal 2025, nessuna entrata prima del deposito.

### Varianti provate
4 (V0-V3), in `varianti.csv`: 4 righe «fermate» (prima passata), poi le 4 calcolate, ripetute due volte identiche per la correzione di una riga accanto (AMBIGUITA punto 26). Nessuna versione in più.

### Risultati
| | rendimento annuo | discesa più grande | anni sopra SPY | Sharpe oltre i contanti | operazioni | con 0,10% per lato |
|---|---|---|---|---|---|---|
| **V0** | 15,48% | -41,9% | 5 su 9 | 0,67 | 88 | 15,35% |
| V1 | 13,59% | -33,0% | 4 su 9 | | 89 | 13,48% |
| V2 | 14,95% | -32,1% | 5 su 9 | | 89 | 14,84% |
| V3 | 15,62% | -39,5% | 5 su 9 | | 88 | 15,48% |
| SPY | 14,58% | -33,8% | | 0,75 | | |

| Condizione (solo V0) | Numeri | Esito |
|---|---|---|
| 1. più dello SPY con discesa non peggiore | +0,9 punti, ma -41,9% contro -33,8% | **no** |
| 2. più dello SPY in almeno 7 anni su 9 | 5 su 9 | **no** |
| 3. probabilità con lo sconto, due numeri almeno 0,80 | 0,35 (Sharpe) e 0,55 (differenza) | **no** |
| 4. con 0,10% per lato batte lo SPY | 15,35% contro 14,58%, discesa -42,0% | **no** |
| 5. senza i 3 titoli migliori (TREX, MSTR, CPRT) | 12,72%, cioè -1,86 punti | **no** |
| 6. sopra il 95° centile dei titoli simili a caso | 15,48% contro 18,25% (batte il 78% dei giri; mediana 13,18%) | **no** |

| Anno | V0 | V1 | V2 | V3 | SPY |
|---|---|---|---|---|---|
| 2016 (da aprile) | 5,0% | 7,7% | 8,5% | 6,4% | 10,1% |
| 2017 | 19,2% | 17,2% | 23,1% | 19,5% | 21,7% |
| 2018 | 5,2% | -4,1% | -3,2% | 4,8% | -5,0% |
| 2019 | 29,4% | 29,7% | 31,2% | 29,2% | 31,1% |
| 2020 | 40,5% | 25,4% | 30,7% | 27,5% | 18,5% |
| 2021 | 35,5% | 36,4% | 28,4% | 37,8% | 28,6% |
| 2022 | -39,2% | -26,8% | -23,0% | -36,6% | -18,2% |
| 2023 | 35,0% | 21,0% | 21,1% | 43,0% | 26,2% |
| 2024 | 32,1% | 28,0% | 27,2% | 29,6% | 24,9% |

**Accanto, senza peso**
* Guadagno per operazione oltre lo SPY dopo le spese, V0: +1,46% (errore 3,52%), mediana +0,14%, vinte 50%. V1 -0,60%, V2 +0,54%, V3 +0,65%: nessuno si distingue da zero.
* Con MTUM al posto dello SPY: 16,39% contro 13,97%, discesa -41,8% contro -34,1%, 6 anni sopra, probabilità 0,50 e 0,60.
* Senza i 10 titoli più grandi: 13,55% (-1,02 punti contro SPY), discesa -36,2%.
* V0: beta 1,14, in media 9 posizioni (massimo 18), peso massimo 12,5% (dentro il margine di un quarto), 1 titolo sparito, 17 posizioni aperte a fine 2024.
* Esame intero V0: t robusto 2,12 (sotto 3), 2022 negativo oltre i contanti.
* Rimescolati: 4 eventi senza 126 sedute di storia e 2 senza candidati saltano (in media 83 operazioni per giro contro 88; candidati mediani per evento 35).

### Variante migliore e sensibilità
Per rendimento V3 (15,62%), per discesa e probabilità di Sharpe V2. Tutte fra 13,6% e 15,6%, attorno allo SPY; nessuna ha probabilità vicina a 0,80. Non sostituiscono la V0.

### Anomalie e limiti
Nessun problema bloccante.
* **Alto**: la data dell'annuncio resta imperfetta anche dopo la correzione (2 sbagliati su 25 nel campione); il controllo l'ho giudicato io, senza un secondo lettore.
* **Alto**: la ricerca dell'annuncio è stata cambiata dopo il fallimento del primo controllo (prima di ogni rendimento, con regole salvate).
* **Medio**: gli eventi nascono dai frazionamenti eseguiti; mancano gli annunci ritirati e quelli del 2024 eseguiti nel 2025.
* **Medio**: 16 candidati senza documento (in buona parte società estere o scorpori scambiati per frazionamenti) e 4 società con simbolo cambiato senza numero SEC (BLL, DWDP, TPX, SGH).
* **Basso**: 50 giorni di correzioni sbagliate di Alpaca resi neutri dall'elenco comune; nessun salto oltre -25% o +40% in un giorno nei titoli tenuti.

### Varianti non previste che proporrei
Nessuna. Il risultato non suggerisce ritocchi: il guadagno sopra lo SPY dipende da pochi titoli e da un beta più alto.

### Domande aperte
Nessuna che cambi l'esito.

### Non verificato
* Gli annunci fuori dal campione dei 25; comunicati non depositati alla SEC.
* Nessuna revisione indipendente del conto; il motore è quello della 206 con una modifica (uscita scritta per operazione), provato con un test.
* Scorpori piccoli non corretti nei titoli tenuti (sotto la soglia dei controlli).
* L'ora dei depositi è stata controllata solo nella prima passata (52 su 83 accettati dopo le 16; nessuna entrata nel giorno di accettazione o prima).

### Letture delle regole scelte
In `AMBIGUITA.md`, punti 1-26.
