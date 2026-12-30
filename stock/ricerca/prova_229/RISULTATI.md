# Prova 229: comprare dopo l'annuncio di una giornata con gli investitori (2016-2024)

### Riepilogo
**La prova non passa. Il 2025-2026 non si apre.** V1 (la versione fissata) rende +13,2% in nove anni, meno dei buoni del Tesoro negli anni peggiori e molto meno dello SPY (+235,3%). Delle quattro condizioni ne passa una sola (il segnale rimescolato).

### La prova come è scritta e scala di tempo
Regole in `REGOLE.md`, eseguite senza cambiarle; scelte in `AMBIGUITA.md`. Barre giornaliere. Lettura su V1: «1. Criterio del proprietario», «2. Due probabilità di battere lo SPY, almeno 0,80 tutte e due», «3. Segnale rimescolato, 100 giri», «4. Esame intero». «Tutte e quattro, o la prova non passa».

### Implementazione
`scarica.py` (ricerca e documenti SEC), `eventi.py` (data, ora, rinvii), `prezzi.py` (universo e prezzi), `prova.py` (conto, confronti, esame). Dati in `stock/ricerca/dati/p229/` (62 MB). Nessun salvataggio in git; la storia di git non è stata letta, quindi non ho controllato che le regole siano salvate.
Ripetizione: `python3 -m stock.ricerca.prova_229.scarica cerca`, `... documenti`, `... prezzi universo`, `... eventi leggi`, `ore`, `annunci`, `rinvii`, `... prova eventi`, `... prova calcola` (seme 229). Il file `rinvii_buoni.csv` è fatto a mano (copia in `rinvii.csv`).

### Varianti provate
Tre, quelle scritte (V1, V2, V3). Registro `varianti.csv`: sei righe, cioè le tre versioni calcolate prima e dopo una correzione di lettura (AMBIGUITA punto 18). Nessuna variante nuova.

### Eventi
639 documenti trovati con le 13 frasi; 279 giornate con un giorno preciso; 207 fra 5 e 120 sedute (67 troppo vicine, 5 troppo lontane); 144 dentro l'universo. Fuori: settore escluso 26, dollari scambiati sotto 5 milioni 15, prezzo sotto 5 $ 10, senza 20 sedute di prezzi 6, fondo o certificato estero 3, società non agganciata ai prezzi 3.
Per anno (2016-2024): 10, 11, 12, 15, 8, 14, 23, 24, 27. Uscite anticipate per rinvio, annullo o cambio di data: 5.
Controllo a mano di 50 date (`controllo_50.csv`): 0 sbagliate.

### Risultati
| | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| Rendimento 2016-2024 | +13,2% | +16,6% | +262,0% | +235,3% |
| All'anno | +1,4% | +1,7% | +15,4% | +14,4% |
| Discesa più grande | -18,7% | -18,5% | -43,9% | -33,7% |
| Batte lo SPY con discesa non peggiore | no | no | no | |
| Sharpe oltre i contanti (252 giorni) | -0,01 | 0,01 | 0,69 | |
| t robusto | -0,04 | 0,05 | 2,13 | |
| Probabilità di battere lo SPY, primo conto | 0,008 | 0,012 | 0,442 | |
| Probabilità, serie differenza con lo sconto | 0,001 | 0,001 | 0,218 | |
| Probabilità di non essere fortuna, con lo sconto | 0,15 | 0,17 | 0,85 | |
| Anni in perdita oltre i contanti (somma e composto) | 2018, 2020, 2023, 2024 | 2018, 2020, 2023, 2024 | 2018, 2022 | |
| Esame intero | no | no | no | |
| Operazioni | 137 | 138 | 137 | |
| Guadagno medio per evento, netto | 2,51% | 2,14% | 2,48% | |
| Medio sopra lo SPY degli stessi giorni | +0,80% | +0,90% | +0,77% | |
| Mediano sopra lo SPY | -1,10% | -0,31% | -1,13% | |
| Costo medio per operazione sui titoli | 0,11% | 0,11% | 0,14% | |
| Costi totali in dollari | 296 | 294 | 609 | |
| Posizioni medie aperte (su 8) | 2,3 | 1,9 | 2,3 | |
| Giorni senza posizioni | 20% | 24% | 20% | |
| Eventi saltati a conto pieno | 7 | 6 | 7 | |
| 2023-2024 | -2,4% | +0,7% | +48,1% | +57,6% |

Anni col guadagno composto: stessi anni in perdita della somma in tutte le versioni.
Lato corto (V1, V2): lo scarto delle quote intere lascia scoperto in media il 5-6% del valore dei titoli. Margine mai sotto il minimo (rapporto minimo 1,7). Giorni con un piccolo debito: 38 (V1), 20 (V2).

Rendimento di V1 per anno (SPY fra parentesi): 2016 3,9 (12,0); 2017 2,1 (21,7); 2018 0,6 (-4,6); 2019 7,0 (31,2); 2020 -12,4 (18,3); 2021 13,5 (28,7); 2022 2,2 (-18,2); 2023 -0,8 (26,2); 2024 -1,7 (24,9).

### La lettura scritta prima (V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Criterio del proprietario | +13,2% contro +235,3%; discesa -18,7% contro -33,7% | no |
| 2. Due probabilità da 0,80 | 0,008 e 0,001 | no |
| 3. Segnale rimescolato (al massimo 5 giri su 100 passano il criterio 1) | 0 su 100 | sì |
| 4. Esame intero | no: netto sui contanti non positivo, t -0,04, probabilità 0,15, 4 anni in perdita | no |

La condizione 3 dice poco qui: nemmeno la versione vera passa il criterio 1. Come informazione: i titoli a caso hanno rendimento mediano -21,2% (massimo +43,3%), e V1 fa meglio di 94 giri su 100.

### Variante migliore e sensibilità
V3, che però non è la versione su cui si legge la prova: supera di poco lo SPY nel rendimento, con discesa molto peggiore, t 2,13 e probabilità lontane da 0,80. V1 e V2 sono quasi uguali: spostare l'uscita non cambia il quadro.

### Anomalie e possibili errori di motore o dati
Problemi Bloccanti: nessuno. Problemi Alti: nessuno.
Medi:
1. Dopo il primo calcolo ho trovato un errore di lettura: la data di un dividendo di Travelport presa come nuova data della giornata. Corretto; V1 passa da +13,0% a +13,2%, esiti invariati (`risultati/riassunto_prima_della_correzione.json`).
2. Il codice dei rinvii aveva trovato 1 solo caso. Leggendo le 5 frasi con «rinviata» o «annullata» vicino alla giornata, 4 erano veri rinvii e li ho messi a mano (prima del calcolo). Rinvii detti solo con comunicati non depositati alla SEC si perdono.
3. Criteo tolta a mano: il nome nell'elenco di Alpaca oggi non dice che era un certificato di deposito. Altri casi simili non sono esclusi.

Bassi: il codice di settore è quello più recente, non quello del giorno; l'universo a caso usa solo le serie con il simbolo di oggi e con un codice di settore nei bilanci; i costi di Alpaca non sono stati verificati sul conto demo.

Non verificato: completezza dell'elenco degli eventi rispetto allo studio (che usa un elenco a pagamento); l'ora di accettazione è confrontata con la pagina della SEC solo su 5 casi (5 uguali); nessuna revisione esterna; il salvataggio in git delle regole.

Blocchi: il controllo delle aree ha fermato tre comandi perché leggeva come delle crypto dei percorsi relativi o con variabili, dentro `stock/`. Li ho ripetuti con il percorso completo, con lo stesso strumento. Lo scarico dei rinvii si è fermato una volta al limite di un'ora ed è stato rilanciato con salvataggio parziale.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna che cambi l'esito.

### Letture delle regole che ho dovuto scegliere
I punti 1-18 di `AMBIGUITA.md`.
