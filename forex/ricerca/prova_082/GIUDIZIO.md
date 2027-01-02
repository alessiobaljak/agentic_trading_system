# Prova 82: giudizio delle tre ricette congelate sul 2016-2024

Calcolato da un ricercatore che non ha fatto la ricerca. Programma `ricette.py`, salvato in git (2174c88e), impronta 7fba8afb5dd46415: coincide con `forex/ricerca/giudizi.json`.

## Controllo del codice prima del lancio (scritto il 2027-01-02 15:40 UTC, prima di leggere il 2021-2024)

| Che cosa | Esito |
|---|---|
| Segnale e ordine | Il segnale usa candele chiuse (le misure sono spostate di un'ora), l'ordine parte fra il sesto e il trentacinquesimo minuto dell'ora dopo, al primo prezzo disponibile. Nessuno sguardo avanti |
| Ampiezze normali per ora | Media delle 20 volte precedenti alla stessa ora (spostata di uno): solo passato |
| Filtri mossa e calma, ampiezza di un giorno | Finestre mobili spostate di un'ora: solo passato |
| Indice del dollaro australiano | Costruito con le sette coppie maggiori, stessa misura spostata di un'ora; il verso sulla corona norvegese è coerente |
| Fette e scadenza | Somma delle sole fette nate nelle ultime ore fino a quella corrente: solo passato |
| Posizione del lunedì | Calcolata alle 8 del lunedì e tenuta fino al lunedì dopo: solo passato |
| Prezzo di mezzo delle emergenti | Usa la tabella delle differenze (eccezione scritta nella scheda). La tabella contiene però anni futuri (mai sotto la mediana 2016-2024) e, per le due coppie con la lira, la media del mese in corso, nota solo a mese finito: è un piccolo sguardo avanti, permesso dalla scheda ma da sapere |
| Conversione in dollari | **Osservazione**: il cambio usato per convertire e per decidere la grandezza dell'ordine è quello della fine dell'ora, non del minuto dell'ordine (fino a 54 minuti dopo). Cambia la grandezza di un ordine circa quanto il movimento di un'ora (attorno a 0,1 su 100): effetto di secondo ordine, non rende falso il conto. Non corretto |
| Ordini rimandati | Senza prezzo fra il sesto e il trentacinquesimo minuto non si ordina e si ritenta l'ora dopo, anche per le uscite. Il conteggio stampato conta le ore con un cambio voluto oltre 0,05, non gli ordini veri: è un indicatore |
| Tetti | 2,5 volte per coppia e 5 in tutto sulle quote volute; il tetto di 5 è ricontrollato quando si apre o si aumenta |
| Differenza fra acquisto e vendita e commissione | `spese.differenza` all'istante dell'ordine, intera, pagata quando la quantità sale (cioè quando si compra) |
| Scarto | `spese.scarto` su ogni ordine |
| Per 3 | Ore forti della scheda e riunioni delle banche centrali, sulla differenza del mercato e sullo scarto, non sulla commissione |
| Fascia delle 17:00 | Nessun ordine nelle ore 17 e 18 di New York |
| Interessi della notte | `spese.notte` all'ultima ora del giorno di scambio, lato giusto, notte tripla mercoledì o giovedì |
| Lira turca | Interesse più alto di 20 punti per chi è comprato su USDTRY ed EURTRY, cioè venduto in lire (`lira_extra`): lato giusto |
| Giorni e serie | Dalle 17:00 alle 17:00; i giorni fuori calendario si sommano al giorno dopo; dati tagliati al 31 dicembre 2024 |
| Pulizia dei prezzi (strumento comune) | Toglie i prezzi isolati usando i 5 minuti prima e dopo: noto, uguale per tutte le prove |

Nessun errore che renda falso il conto: si lancia.

## Lancio
Una volta per ricetta, il 2 gennaio 2027 fra le 15:40 e le 15:45 UTC, con `FOREX_GIUDIZIO=82`. Nel 2016-2020 le tre serie nuove sono identiche a quelle messe da parte (1.297 giorni su 1.297, scarto zero) e le operazioni coincidono (8.821, 11.548, 6.293 ordini).

I conti di contorno li fa `analisi_giudizio.py`: richiama `ricette.calcola` (senza riscrivere i file) e ricostruisce il conto ora per ora dalle operazioni; il conto finale ricostruito coincide al centesimo con quello del programma (30.658,97, 22.134,34 e 25.188,18 dollari su 10.000). Tutti i numeri sono in `giudizio.csv`.

## Esito

**Ricetta 1**
* Riga dell'esame: «esame intero: no (anni in perdita 2021, 2022, 2023; t robusto 2.66 sotto 3)»
* Motivi del giudizio 2021-2024: `passa = False`, `motivi = ['anni in perdita 2021, 2022, 2023', 'probabilità 0,27 sotto 0,95']`
* Numeri 2016-2024: t 2,66 p 0,991 Sharpe 0,90 annuo 13,3 discesa -37,6 mesi 61
* Numeri 2021-2024: p 0,271 Sharpe -0,31 t -0,61 annuo -5,1

**Ricetta 2**
* Riga dell'esame: «esame intero: no (anni in perdita 2021, 2022, 2023, 2024; t robusto 1.86 sotto 3)»
* Motivi del giudizio 2021-2024: `passa = False`, `motivi = ['anni in perdita 2021, 2022, 2023, 2024', 'probabilità 0,02 sotto 0,95']`
* Numeri 2016-2024: t 1,86 p 0,937 Sharpe 0,63 annuo 9,2 discesa -54,0 mesi 55
* Numeri 2021-2024: p 0,018 Sharpe -1,06 t -2,11 annuo -16,6

**Ricetta 3**
* Riga dell'esame: «esame intero: no (anni in perdita 2021, 2022, 2023, 2024; t robusto 2.11 sotto 3)»
* Motivi del giudizio 2021-2024: `passa = False`, `motivi = ['anni in perdita 2021, 2022, 2023, 2024', 'probabilità 0,09 sotto 0,95']`
* Numeri 2016-2024: t 2,11 p 0,966 Sharpe 0,76 annuo 10,8 discesa -41,9 mesi 57
* Numeri 2021-2024: p 0,095 Sharpe -0,66 t -1,31 annuo -9,2

Nessuna ricetta passa né l'esame né il giudizio. Le versioni contate sono le 3 ricette congelate.

### Ricetta 1, anno per anno (punti = centesimi del conto)

| Periodo | Dopo le spese | Prima delle spese | Discesa | Mesi in guadagno su 100 | Sharpe | Ordini | Medio per giro prima / dopo (su 100) | Peggiore dentro il giorno | Leva media / massima |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 42,4 | 56,4 | -12,6 | 83 | 1,96 | 1679 | 0,305 / 0,244 | -10,7 | 2,50 / 5,04 |
| 2017 | 16,7 | 27,7 | -6,8 | 75 | 1,18 | 1756 | 0,162 / 0,105 | -3,9 | 2,89 / 5,07 |
| 2018 | 36,1 | 48,1 | -6,1 | 83 | 2,31 | 1767 | 0,259 / 0,206 | -4,3 | 2,80 / 5,14 |
| 2019 | 14,2 | 27,5 | -7,4 | 50 | 1,13 | 1926 | 0,151 / 0,085 | -3,0 | 3,17 / 5,09 |
| 2020 | 46,5 | 58,7 | -8,7 | 75 | 2,11 | 1693 | 0,320 / 0,267 | -6,5 | 2,69 / 5,11 |
| 2021 | -10,4 | -2,3 | -16,7 | 42 | -0,77 | 1664 | -0,010 / -0,069 | -3,6 | 3,21 / 5,18 |
| 2022 | -7,8 | 1,8 | -12,9 | 50 | -0,41 | 1525 | 0,023 / -0,048 | -5,6 | 2,81 / 5,14 |
| 2023 | -9,8 | -2,4 | -19,6 | 33 | -0,67 | 1615 | -0,010 / -0,063 | -4,5 | 2,76 / 5,09 |
| 2024 | 8,8 | 17,0 | -11,1 | 58 | 0,76 | 1584 | 0,120 / 0,067 | -4,7 | 2,81 / 5,07 |
| 2016-2020 | 278,5 | 499,3 | -12,6 | 73 | 1,76 | 8821 | 0,237 / 0,179 | -10,7 | 2,81 / 5,14 |
| 2021-2022 | -17,4 | -0,5 | -21,4 | 46 | -0,57 | 3189 | 0,006 / -0,059 | -5,6 | 3,01 / 5,18 |
| 2023-2024 | -1,9 | 14,2 | -19,6 | 46 | -0,01 | 3199 | 0,053 / -0,000 | -4,7 | 2,78 / 5,09 |
| 2021-2024 | -19,0 | 13,6 | -32,8 | 46 | -0,31 | 6388 | 0,029 / -0,029 | -5,6 | 2,90 / 5,18 |
| 2016-2024 | 206,6 | 580,7 | -37,6 | 61 | 0,90 | 15209 | 0,150 / 0,091 | -10,7 | 2,85 / 5,18 |

### Ricetta 2, anno per anno (punti = centesimi del conto)

| Periodo | Dopo le spese | Prima delle spese | Discesa | Mesi in guadagno su 100 | Sharpe | Ordini | Medio per giro prima / dopo (su 100) | Peggiore dentro il giorno | Leva media / massima |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 58,3 | 77,3 | -11,0 | 83 | 2,49 | 2269 | 0,288 / 0,233 | -8,4 | 3,52 / 5,35 |
| 2017 | 9,0 | 21,2 | -9,6 | 58 | 0,65 | 2314 | 0,097 / 0,046 | -3,0 | 3,98 / 5,05 |
| 2018 | 33,8 | 49,1 | -6,7 | 83 | 2,07 | 2386 | 0,200 / 0,148 | -3,8 | 3,82 / 5,11 |
| 2019 | 28,6 | 46,3 | -7,5 | 58 | 2,10 | 2468 | 0,184 / 0,124 | -5,5 | 4,21 / 5,05 |
| 2020 | 53,9 | 69,6 | -8,1 | 83 | 2,44 | 2111 | 0,297 / 0,246 | -6,7 | 3,60 / 5,16 |
| 2021 | -23,3 | -15,1 | -23,7 | 33 | -1,79 | 2268 | -0,084 / -0,138 | -3,2 | 4,12 / 5,07 |
| 2022 | -21,4 | -11,4 | -21,4 | 33 | -1,23 | 1941 | -0,060 / -0,126 | -7,9 | 3,60 / 5,36 |
| 2023 | -13,2 | -3,8 | -19,5 | 33 | -0,79 | 2111 | -0,013 / -0,066 | -4,5 | 3,88 / 5,12 |
| 2024 | -7,4 | 2,5 | -14,8 | 25 | -0,45 | 2198 | 0,019 / -0,035 | -5,1 | 4,11 / 5,09 |
| 2016-2020 | 356,6 | 694,8 | -11,0 | 73 | 1,97 | 11548 | 0,211 / 0,157 | -8,4 | 3,83 / 5,35 |
| 2021-2022 | -39,7 | -24,8 | -39,8 | 33 | -1,46 | 4209 | -0,072 / -0,133 | -7,9 | 3,86 / 5,36 |
| 2023-2024 | -19,6 | -1,4 | -21,2 | 29 | -0,63 | 4309 | 0,003 / -0,051 | -5,1 | 4,00 / 5,12 |
| 2021-2024 | -51,5 | -25,8 | -51,8 | 31 | -1,06 | 8518 | -0,034 / -0,090 | -7,9 | 3,93 / 5,36 |
| 2016-2024 | 121,3 | 489,4 | -54,0 | 55 | 0,63 | 20066 | 0,108 / 0,053 | -8,4 | 3,87 / 5,36 |

### Ricetta 3, anno per anno (punti = centesimi del conto)

| Periodo | Dopo le spese | Prima delle spese | Discesa | Mesi in guadagno su 100 | Sharpe | Ordini | Medio per giro prima / dopo (su 100) | Peggiore dentro il giorno | Leva media / massima |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 32,1 | 43,3 | -13,4 | 67 | 1,61 | 1162 | 0,272 / 0,214 | -9,6 | 1,60 / 5,06 |
| 2017 | 16,4 | 25,5 | -8,0 | 75 | 1,14 | 1219 | 0,167 / 0,114 | -4,4 | 1,64 / 5,08 |
| 2018 | 33,2 | 43,7 | -7,4 | 58 | 2,08 | 1239 | 0,261 / 0,209 | -5,1 | 1,52 / 5,13 |
| 2019 | 17,3 | 29,1 | -9,4 | 75 | 1,37 | 1390 | 0,163 / 0,104 | -2,9 | 1,77 / 5,06 |
| 2020 | 54,4 | 65,5 | -6,0 | 75 | 2,31 | 1283 | 0,359 / 0,311 | -5,4 | 1,55 / 5,25 |
| 2021 | -13,2 | -7,3 | -18,6 | 42 | -1,14 | 1190 | -0,050 / -0,097 | -4,2 | 1,44 / 5,16 |
| 2022 | -6,4 | 3,3 | -15,9 | 33 | -0,34 | 1287 | 0,034 / -0,038 | -7,1 | 1,45 / 5,09 |
| 2023 | -15,2 | -7,5 | -17,7 | 33 | -1,12 | 1268 | -0,049 / -0,110 | -5,1 | 1,51 / 5,17 |
| 2024 | -1,5 | 4,1 | -11,4 | 58 | -0,07 | 1139 | 0,038 / -0,007 | -4,7 | 1,37 / 5,05 |
| 2016-2020 | 270,7 | 452,4 | -13,4 | 70 | 1,72 | 6293 | 0,243 / 0,189 | -9,6 | 1,61 / 5,25 |
| 2021-2022 | -18,7 | -4,2 | -27,0 | 38 | -0,67 | 2477 | -0,009 / -0,068 | -7,1 | 1,44 / 5,16 |
| 2023-2024 | -16,4 | -3,7 | -23,9 | 46 | -0,64 | 2407 | -0,008 / -0,061 | -5,1 | 1,44 / 5,17 |
| 2021-2024 | -32,1 | -7,8 | -38,2 | 42 | -0,66 | 4884 | -0,008 / -0,065 | -7,1 | 1,44 / 5,17 |
| 2016-2024 | 151,9 | 409,4 | -41,9 | 57 | 0,76 | 11177 | 0,137 / 0,082 | -9,6 | 1,54 / 5,25 |

«Prima delle spese» = solo il movimento del prezzo sulle stesse posizioni, senza differenza, scarto, commissione e interessi. «Giro» = un acquisto e una vendita dello stesso valore; il medio è in centesimi del valore scambiato. Il 15 gennaio 2015 è prima dell'inizio del conto.

### Ricetta 1, da dove vengono guadagni e spese (somma dei giorni, in punti) e controlli in più

| Periodo | Prezzo | Differenza (di cui commissione) | Scarto | Notti incassate | Notti pagate | Netto | Spese doppie | Lira più 20 | Ordini rimandati (ore-coppia) |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 46,6 | -3,7 (-1,1) | -1,2 | 0,5 | -5,0 | 37,2 | 36,3 | 40,6 | 10 |
| 2017 | 25,5 | -3,7 (-1,1) | -1,2 | 0,8 | -4,8 | 16,5 | 12,9 | 15,0 | 13 |
| 2018 | 40,3 | -3,7 (-1,1) | -1,1 | 1,2 | -4,8 | 31,9 | 30,9 | 36,4 | 12 |
| 2019 | 25,1 | -4,0 (-1,2) | -1,4 | 1,7 | -7,3 | 14,2 | 8,2 | 12,6 | 8 |
| 2020 | 48,0 | -3,6 (-1,0) | -1,1 | 0,6 | -3,9 | 40,0 | 39,9 | 43,5 | 8 |
| 2021 | -1,4 | -3,4 (-1,0) | -1,0 | 1,2 | -5,3 | -10,0 | -14,6 | -12,3 | 11 |
| 2022 | 3,1 | -4,4 (-1,0) | -1,0 | 1,6 | -5,9 | -6,6 | -12,7 | -11,7 | 3 |
| 2023 | -1,4 | -4,1 (-1,0) | -1,2 | 3,5 | -6,0 | -9,2 | -14,3 | -11,3 | 123 |
| 2024 | 16,4 | -3,4 (-1,0) | -1,1 | 4,5 | -7,3 | 9,2 | 3,7 | 9,0 | 6 |
| 2016-2020 | 185,4 | -18,6 (-5,5) | -6,1 | 4,8 | -25,7 | 139,9 | 204,9 | 256,7 | 51 |
| 2021-2022 | 1,7 | -7,8 (-2,0) | -2,1 | 2,8 | -11,2 | -16,6 | -25,4 | -22,6 | 14 |
| 2023-2024 | 15,0 | -7,5 (-2,0) | -2,3 | 8,0 | -13,3 | -0,1 | -11,1 | -3,4 | 129 |
| 2021-2024 | 16,7 | -15,3 (-4,0) | -4,3 | 10,8 | -24,5 | -16,6 | -33,7 | -25,2 | 143 |
| 2016-2024 | 202,1 | -33,9 (-9,4) | -10,4 | 15,6 | -50,2 | 123,3 | 102,1 | 167,0 | 194 |

### Ricetta 2, da dove vengono guadagni e spese (somma dei giorni, in punti) e controlli in più

| Periodo | Prezzo | Differenza (di cui commissione) | Scarto | Notti incassate | Notti pagate | Netto | Spese doppie | Lira più 20 | Ordini rimandati (ore-coppia) |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 59,2 | -4,8 (-1,4) | -1,4 | 0,6 | -5,7 | 47,9 | 48,6 | 53,6 | 9 |
| 2017 | 20,3 | -4,8 (-1,5) | -1,4 | 0,9 | -5,3 | 9,7 | 5,0 | 6,9 | 13 |
| 2018 | 41,0 | -4,8 (-1,4) | -1,2 | 1,3 | -5,9 | 30,3 | 30,0 | 35,9 | 15 |
| 2019 | 38,9 | -4,8 (-1,5) | -1,5 | 2,0 | -8,4 | 26,1 | 17,8 | 25,2 | 11 |
| 2020 | 54,5 | -4,4 (-1,3) | -1,1 | 0,6 | -4,3 | 45,2 | 42,1 | 48,8 | 8 |
| 2021 | -15,4 | -4,3 (-1,3) | -1,1 | 1,1 | -5,6 | -25,3 | -26,2 | -23,0 | 11 |
| 2022 | -10,4 | -5,6 (-1,2) | -1,2 | 1,7 | -6,5 | -21,9 | -30,1 | -22,8 | 3 |
| 2023 | -2,5 | -5,0 (-1,3) | -1,2 | 3,6 | -7,5 | -12,6 | -19,2 | -17,6 | 160 |
| 2024 | 3,5 | -4,4 (-1,3) | -1,2 | 4,2 | -8,8 | -6,7 | -13,8 | -10,5 | 4 |
| 2016-2020 | 213,8 | -23,6 (-7,1) | -6,7 | 5,3 | -29,7 | 159,1 | 239,4 | 315,9 | 56 |
| 2021-2022 | -25,8 | -9,9 (-2,5) | -2,3 | 2,9 | -12,2 | -47,3 | -48,4 | -40,5 | 14 |
| 2023-2024 | 1,0 | -9,3 (-2,7) | -2,5 | 7,9 | -16,3 | -19,3 | -30,3 | -26,3 | 164 |
| 2021-2024 | -24,8 | -19,2 (-5,2) | -4,7 | 10,7 | -28,5 | -66,5 | -64,0 | -56,2 | 178 |
| 2016-2024 | 189,1 | -42,8 (-12,3) | -11,4 | 16,0 | -58,2 | 92,6 | 22,1 | 82,3 | 234 |

### Ricetta 3, da dove vengono guadagni e spese (somma dei giorni, in punti) e controlli in più

| Periodo | Prezzo | Differenza (di cui commissione) | Scarto | Notti incassate | Notti pagate | Netto | Spese doppie | Lira più 20 | Ordini rimandati (ore-coppia) |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 37,7 | -3,3 (-1,0) | -1,2 | 0,4 | -4,0 | 29,6 | 27,3 | 28,0 | 3 |
| 2017 | 23,7 | -3,3 (-1,0) | -1,2 | 0,5 | -3,6 | 16,2 | 10,3 | 13,5 | 6 |
| 2018 | 37,3 | -3,4 (-1,0) | -1,1 | 0,7 | -3,8 | 29,8 | 26,0 | 28,2 | 13 |
| 2019 | 26,3 | -3,7 (-1,1) | -1,4 | 1,4 | -5,9 | 16,8 | 12,9 | 15,6 | 8 |
| 2020 | 52,3 | -3,3 (-1,0) | -1,1 | 0,5 | -3,2 | 45,3 | 45,4 | 49,4 | 3 |
| 2021 | -6,9 | -3,1 (-1,0) | -1,0 | 1,3 | -3,5 | -13,2 | -16,1 | -14,0 | 2 |
| 2022 | 4,5 | -4,3 (-0,9) | -1,0 | 0,9 | -5,2 | -5,1 | -9,1 | -8,5 | 2 |
| 2023 | -6,8 | -3,8 (-1,0) | -1,1 | 2,1 | -5,6 | -15,3 | -20,8 | -17,5 | 117 |
| 2024 | 4,7 | -2,9 (-0,9) | -1,0 | 3,5 | -5,1 | -0,9 | -6,1 | -2,9 | 6 |
| 2016-2020 | 177,3 | -16,9 (-5,1) | -5,8 | 3,6 | -20,6 | 137,7 | 190,3 | 221,7 | 33 |
| 2021-2022 | -2,4 | -7,4 (-1,9) | -2,1 | 2,2 | -8,7 | -18,3 | -23,8 | -21,3 | 4 |
| 2023-2024 | -2,1 | -6,7 (-1,8) | -2,2 | 5,6 | -10,7 | -16,2 | -25,6 | -19,9 | 123 |
| 2021-2024 | -4,5 | -14,1 (-3,7) | -4,3 | 7,8 | -19,4 | -34,5 | -43,3 | -37,0 | 127 |
| 2016-2024 | 172,8 | -31,0 (-8,8) | -10,1 | 11,4 | -40,0 | 103,1 | 64,5 | 102,8 | 160 |

### Con spese doppie e con la lira più cara (senza decidere)

* Ricetta 1, spese doppie: «esame intero: no (anni in perdita 2021, 2022, 2023; t robusto 1.75 sotto 3)»; giudizio ['anni in perdita 2021, 2022, 2023', 'probabilità 0,09 sotto 0,95'].
* Ricetta 2, spese doppie: «esame intero: no (anni in perdita 2021, 2022, 2023, 2024; t robusto 0.64 sotto 3; probabilità 0.57 sotto 0,80)»; giudizio ['anni in perdita 2021, 2022, 2023, 2024', 'probabilità 0,00 sotto 0,95'].
* Ricetta 3, spese doppie: «esame intero: no (anni in perdita 2021, 2022, 2023, 2024; t robusto 1.24 sotto 3; probabilità 0.79 sotto 0,80)»; giudizio ['anni in perdita 2021, 2022, 2023, 2024', 'probabilità 0,02 sotto 0,95'].
* Ricetta 1, lira più 20 punti: «esame intero: no (anni in perdita 2021, 2022, 2023; t robusto 2.36 sotto 3)»; giudizio ['anni in perdita 2021, 2022, 2023', 'probabilità 0,19 sotto 0,95'].
* Ricetta 2, lira più 20 punti: «esame intero: no (anni in perdita 2021, 2022, 2023, 2024; t robusto 1.46 sotto 3)»; giudizio ['anni in perdita 2021, 2022, 2023, 2024', 'probabilità 0,01 sotto 0,95'].
* Ricetta 3, lira più 20 punti: «esame intero: no (anni in perdita 2021, 2022, 2023, 2024; t robusto 1.67 sotto 3)»; giudizio ['anni in perdita 2021, 2022, 2023, 2024', 'probabilità 0,05 sotto 0,95'].

L'esito non cambia in nessun caso.

## Le gambe da sole (ognuna sul suo conto, col peso che ha nelle ricette), punti dopo le spese

| Periodo | A (dollaro continua) | G (strappo nella calma, 0,8) | B (incroci tornano, 0,4) | D (corona, 0,4) | E (ritorno nella calma, 0,25) |
|---|---|---|---|---|---|
| 2016 | 34,1 | 1,1 | 11,1 | 1,4 | 20,9 |
| 2017 | 22,3 | -2,0 | 3,7 | 4,9 | -2,3 |
| 2018 | 16,8 | 17,5 | 7,3 | 2,3 | 4,5 |
| 2019 | 15,8 | 3,8 | -0,5 | 5,6 | 15,2 |
| 2020 | 30,2 | 14,6 | -0,0 | 15,8 | -0,2 |
| 2021 | -10,4 | -4,3 | -3,5 | -11,1 | -9,0 |
| 2022 | -3,2 | -1,9 | -4,1 | -2,0 | -17,0 |
| 2023 | -10,9 | -9,3 | 10,2 | 2,5 | -9,4 |
| 2024 | -5,9 | 4,8 | 14,5 | -1,0 | -15,4 |
| 2016-2020 | 188,9 | 38,3 | 23,0 | 33,2 | 42,0 |
| 2021-2022 | -13,3 | -6,2 | -7,5 | -12,9 | -24,5 |
| 2023-2024 | -16,1 | -5,0 | 26,3 | 1,4 | -23,3 |
| 2021-2024 | -27,3 | -10,9 | 16,8 | -11,7 | -42,1 |
| 2016-2024 | 110,2 | 23,3 | 43,7 | 17,6 | -17,8 |

Sharpe e discesa delle gambe

| Gamba | Sharpe 2016-2020 | Sharpe 2021-2024 | Sharpe 2016-2024 | Discesa 2016-2024 |
|---|---|---|---|---|
| A | 1,66 | -0,58 | 0,70 | -34,2 |
| G | 0,83 | -0,47 | 0,36 | -18,5 |
| B | 0,63 | 0,55 | 0,59 | -14,6 |
| D | 1,07 | -0,52 | 0,35 | -17,3 |
| E | 0,79 | -1,30 | -0,18 | -44,8 |

## Per coppia e per valuta (netto, somma in punti)

### Ricetta 1

| Coppia | 2016-2020 | 2021-2024 | 2016-2024 | Prima delle spese 2021-2024 |
|---|---|---|---|---|
| USDCHF | 12,1 | 9,7 | 21,7 | 11,6 |
| USDJPY | 26,8 | -9,9 | 17,0 | -8,0 |
| USDTRY | 10,7 | 1,6 | 12,3 | 6,6 |
| USDMXN | 2,3 | 5,5 | 7,8 | 7,6 |
| AUDUSD | 17,6 | -10,0 | 7,6 | -8,6 |
| CADCHF | 4,6 | 2,1 | 6,7 | 2,1 |
| NZDUSD | 14,4 | -7,8 | 6,6 | -6,7 |
| NZDCAD | 3,1 | 3,4 | 6,5 | 4,1 |
| AUDNZD | 3,5 | 2,5 | 6,0 | 3,2 |
| USDZAR | 1,8 | 3,9 | 5,8 | 5,4 |
| AUDCAD | 3,1 | 2,0 | 5,1 | 2,7 |
| EURUSD | 5,8 | -1,0 | 4,7 | -0,0 |
| NZDCHF | 2,4 | 2,0 | 4,4 | 1,8 |
| EURCAD | 3,8 | 0,4 | 4,2 | 1,2 |
| AUDCHF | 1,9 | 2,0 | 3,9 | 2,3 |
| EURGBP | 1,8 | 2,1 | 3,8 | 3,2 |
| GBPCHF | 1,7 | 0,7 | 2,4 | 1,2 |
| GBPUSD | 3,4 | -1,4 | 2,0 | -0,3 |
| USDHUF | 4,6 | -2,7 | 1,9 | -0,6 |
| USDCZK | -0,1 | 0,6 | 0,5 | 2,4 |
| USDCAD | 9,0 | -9,7 | -0,7 | -7,8 |
| USDPLN | 2,8 | -4,8 | -2,0 | -3,6 |
| EURTRY | 6,6 | -8,8 | -2,3 | -4,7 |
| EURCHF | -3,7 | 0,9 | -2,7 | 1,5 |

Per valuta (ogni coppia conta per tutte e due le sue valute, quindi le quote si sovrappongono), 2016-2020 / 2021-2024 / 2016-2024: USD 111,2 / -26,0 / 85,2; CHF 19,1 / 17,3 / 36,4; NZD 23,4 / 0,1 / 23,5; AUD 26,1 / -3,5 / 22,6; CAD 23,5 / -1,7 / 21,8; JPY 26,8 / -9,9 / 17,0; TRY 17,2 / -7,2 / 10,1; GBP 6,9 / 1,4 / 8,3; EUR 14,2 / -6,4 / 7,8; MXN 2,3 / 5,5 / 7,8; ZAR 1,8 / 3,9 / 5,8; HUF 4,6 / -2,7 / 1,9; CZK -0,1 / 0,6 / 0,5; PLN 2,8 / -4,8 / -2,0.
Sul totale 2016-2024 (123,3 punti) le coppie con il dollaro fanno 69 su 100, quelle con il franco svizzero 30 su 100.

### Ricetta 2

| Coppia | 2016-2020 | 2021-2024 | 2016-2024 | Prima delle spese 2021-2024 |
|---|---|---|---|---|
| USDCHF | 17,7 | 4,9 | 22,6 | 7,7 |
| USDNOK | 11,3 | -0,2 | 11,1 | 1,3 |
| USDTRY | 9,0 | 0,8 | 9,9 | 5,3 |
| USDJPY | 29,9 | -20,5 | 9,5 | -16,2 |
| NZDUSD | 20,9 | -13,8 | 7,2 | -11,6 |
| EURNOK | 8,6 | -2,5 | 6,1 | -0,4 |
| CADCHF | 3,7 | 2,2 | 5,9 | 2,2 |
| NZDCAD | 2,8 | 2,3 | 5,0 | 2,9 |
| AUDNZD | 2,9 | 2,2 | 5,0 | 2,9 |
| USDZAR | 1,2 | 3,4 | 4,6 | 4,7 |
| USDMXN | -0,4 | 4,8 | 4,5 | 6,6 |
| AUDCAD | 2,6 | 1,3 | 3,8 | 2,0 |
| EURGBP | 1,3 | 1,7 | 3,0 | 2,7 |
| NZDCHF | 1,4 | 1,4 | 2,8 | 1,3 |
| EURCAD | 2,4 | -0,0 | 2,4 | 0,7 |
| AUDCHF | 1,6 | 0,7 | 2,3 | 1,0 |
| AUDUSD | 17,7 | -15,5 | 2,2 | -13,3 |
| USDCAD | 12,2 | -10,2 | 2,1 | -7,5 |
| GBPCHF | 1,8 | -0,3 | 1,5 | 0,2 |
| USDHUF | 3,6 | -2,6 | 1,0 | -0,7 |
| EURUSD | 5,7 | -5,8 | -0,1 | -3,9 |
| USDCZK | -1,1 | 0,5 | -0,6 | 2,0 |
| USDPLN | 2,1 | -3,8 | -1,7 | -2,8 |
| EURTRY | 4,5 | -7,1 | -2,6 | -3,7 |
| EURCHF | -3,4 | 0,4 | -3,0 | 0,9 |
| GBPUSD | -1,0 | -10,8 | -11,8 | -9,0 |

Per valuta (ogni coppia conta per tutte e due le sue valute, quindi le quote si sovrappongono), 2016-2020 / 2021-2024 / 2016-2024: USD 129,0 / -68,7 / 60,3; CHF 22,8 / 9,3 / 32,1; NZD 28,0 / -8,0 / 20,0; CAD 23,7 / -4,4 / 19,2; NOK 19,8 / -2,7 / 17,2; AUD 24,7 / -11,4 / 13,3; JPY 29,9 / -20,5 / 9,5; TRY 13,5 / -6,3 / 7,2; EUR 19,1 / -13,2 / 5,8; ZAR 1,2 / 3,4 / 4,6; MXN -0,4 / 4,8 / 4,5; HUF 3,6 / -2,6 / 1,0; CZK -1,1 / 0,5 / -0,6; PLN 2,1 / -3,8 / -1,7; GBP 2,2 / -9,4 / -7,3.
Sul totale 2016-2024 (92,6 punti) le coppie con il dollaro fanno 65 su 100, quelle con il franco svizzero 35 su 100.

### Ricetta 3

| Coppia | 2016-2020 | 2021-2024 | 2016-2024 | Prima delle spese 2021-2024 |
|---|---|---|---|---|
| USDCHF | 14,3 | 13,2 | 27,6 | 15,6 |
| USDJPY | 32,5 | -11,2 | 21,3 | -9,2 |
| USDTRY | 12,3 | 0,9 | 13,2 | 6,0 |
| NZDUSD | 19,0 | -8,0 | 10,9 | -6,6 |
| USDMXN | 2,8 | 5,2 | 8,0 | 7,4 |
| AUDUSD | 17,6 | -10,4 | 7,2 | -8,8 |
| EURUSD | 6,5 | 0,4 | 6,9 | 1,5 |
| USDZAR | 2,4 | 3,6 | 6,0 | 5,0 |
| USDHUF | 6,0 | -2,4 | 3,6 | -0,3 |
| GBPUSD | 4,1 | -1,6 | 2,5 | -0,3 |
| USDCAD | 10,5 | -9,9 | 0,6 | -7,8 |
| USDCZK | 0,1 | -0,3 | -0,2 | 1,6 |
| USDPLN | 2,4 | -4,6 | -2,2 | -3,4 |
| EURTRY | 7,1 | -9,3 | -2,2 | -5,2 |

Per valuta (ogni coppia conta per tutte e due le sue valute, quindi le quote si sovrappongono), 2016-2020 / 2021-2024 / 2016-2024: USD 130,6 / -25,3 / 105,4; CHF 14,3 / 13,2 / 27,6; JPY 32,5 / -11,2 / 21,3; TRY 19,4 / -8,4 / 11,0; NZD 19,0 / -8,0 / 10,9; MXN 2,8 / 5,2 / 8,0; AUD 17,6 / -10,4 / 7,2; ZAR 2,4 / 3,6 / 6,0; EUR 13,6 / -8,9 / 4,7; HUF 6,0 / -2,4 / 3,6; GBP 4,1 / -1,6 / 2,5; CAD 10,5 / -9,9 / 0,6; CZK 0,1 / -0,3 / -0,2; PLN 2,4 / -4,6 / -2,2.
Sul totale 2016-2024 (103,1 punti) le coppie con il dollaro fanno 102 su 100, quelle con il franco svizzero 27 su 100.

## I dieci giorni migliori

| Ricetta, periodo | Somma dei 10 migliori | Somma di tutti i giorni | Rendimento composto senza i 10 |
|---|---|---|---|
| 1, 2016-2020 | 48,5 | 139,4 | 135,9 |
| 1, 2021-2024 | 34,0 | -17,1 | -42,0 |
| 1, 2016-2024 | 48,5 | 122,3 | 91,0 |
| 2, 2016-2020 | 48,0 | 158,4 | 185,7 |
| 2, 2021-2024 | 33,6 | -67,3 | -65,2 |
| 2, 2016-2024 | 48,6 | 91,1 | 37,8 |
| 3, 2016-2020 | 53,3 | 137,4 | 120,6 |
| 3, 2021-2024 | 36,1 | -35,1 | -52,3 |
| 3, 2016-2024 | 53,3 | 102,3 | 49,9 |

## I giorni da ricordare e gli altri fatti (punti = centesimi del conto)

* R1 2016-2024 giorno peggiore dall'interno 2016-11-09 -10.68 giorno peggiore a chiusura 2016-06-24 -6.66
* R1 2016-2020 giorno peggiore dall'interno 2016-11-09 -10.68 giorno peggiore a chiusura 2016-06-24 -6.66
* R1 2021-2024 giorno peggiore dall'interno 2022-06-17 -5.62 giorno peggiore a chiusura 2024-06-12 -4.38
* R1 2016-10-07: giorno 0.23 dentro -1.33 per coppia {'GBPUSD': 1.12, 'USDTRY': 0.17, 'EURTRY': 0.12, 'AUDCAD': -0.12, 'NZDCAD': -0.1, 'EURGBP': -0.49, 'GBPCHF': -0.37, 'CADCHF': -0.06, 'EURCAD': -0.09} posizioni la sera prima (volte il conto) {'GBPUSD': -0.8, 'USDCHF': 0.08, 'USDTRY': 0.79, 'EURTRY': 0.18, 'AUDNZD': 0.06, 'AUDCAD': -0.12, 'NZDCAD': -0.17, 'EURGBP': -0.27, 'GBPCHF': 0.2, 'CADCHF': 0.06, 'AUDCHF': -0.06, 'NZDCHF': -0.06, 'EURCAD': -0.09}
* R1 2019-01-03: giorno 0.52 dentro -2.37 per coppia {'USDTRY': 0.81, 'EURTRY': 0.16, 'USDMXN': -0.05, 'USDHUF': -0.45, 'AUDNZD': -0.1, 'CADCHF': 0.08} posizioni la sera prima (volte il conto) {'USDTRY': 0.61, 'EURTRY': 0.1, 'USDMXN': -0.13, 'USDHUF': 0.52, 'AUDNZD': 0.37, 'AUDCAD': -0.12, 'NZDCAD': -0.26, 'EURGBP': -0.05, 'EURCHF': 0.2, 'GBPCHF': 0.11, 'CADCHF': 0.22, 'AUDCHF': 0.09, 'NZDCHF': -0.03, 'EURCAD': -0.15}
* R1 2024-08-05: giorno 1.63 dentro -0.96 per coppia {'EURUSD': 0.42, 'USDCHF': 0.98, 'USDZAR': 0.11, 'USDHUF': -0.36, 'USDPLN': -0.06, 'AUDNZD': 0.16, 'AUDCAD': 0.14, 'EURGBP': 0.2, 'GBPCHF': 0.14, 'AUDCHF': 0.07, 'NZDCHF': -0.1} posizioni la sera prima (volte il conto) {'EURUSD': 1.05, 'USDCHF': -1.29, 'NZDUSD': 0.33, 'USDZAR': 0.07, 'USDHUF': 0.41, 'USDPLN': 0.37, 'AUDNZD': -0.24, 'AUDCAD': -0.12, 'NZDCAD': 0.07, 'EURGBP': 0.24, 'EURCHF': 0.08, 'GBPCHF': -0.05, 'CADCHF': 0.19, 'AUDCHF': 0.07, 'NZDCHF': 0.13, 'EURCAD': -0.28}
* R2 2016-2024 giorno peggiore dall'interno 2016-11-09 -8.44 giorno peggiore a chiusura 2022-09-23 -5.67
* R2 2016-2020 giorno peggiore dall'interno 2016-11-09 -8.44 giorno peggiore a chiusura 2016-06-24 -5.46
* R2 2021-2024 giorno peggiore dall'interno 2022-09-26 -7.92 giorno peggiore a chiusura 2022-09-23 -5.67
* R2 2016-10-07: giorno 0.78 dentro -1.78 per coppia {'EURUSD': 0.2, 'GBPUSD': 0.35, 'USDJPY': 0.67, 'USDCHF': 0.24, 'NZDUSD': 0.12, 'USDTRY': 0.21, 'EURTRY': 0.15, 'AUDCAD': -0.1, 'NZDCAD': -0.09, 'EURGBP': -0.45, 'GBPCHF': -0.33, 'CADCHF': -0.06, 'NZDCHF': 0.06, 'EURCAD': -0.08, 'EURNOK': -0.05, 'USDNOK': -0.08} posizioni la sera prima (volte il conto) {'GBPUSD': -0.27, 'USDJPY': -0.65, 'NZDUSD': 0.21, 'USDTRY': 0.65, 'EURTRY': 0.24, 'AUDNZD': 0.05, 'AUDCAD': -0.16, 'NZDCAD': -0.16, 'EURGBP': -0.24, 'GBPCHF': 0.18, 'CADCHF': 0.05, 'AUDCHF': -0.05, 'NZDCHF': -0.1, 'EURCAD': -0.08, 'EURNOK': -0.16, 'USDNOK': -0.22}
* R2 2019-01-03: giorno 0.14 dentro -5.46 per coppia {'USDJPY': -0.25, 'AUDUSD': -0.14, 'NZDUSD': 0.05, 'USDCAD': 0.14, 'USDTRY': 0.69, 'EURTRY': 0.24, 'USDMXN': -0.05, 'USDZAR': -0.14, 'USDHUF': -0.44, 'AUDNZD': -0.09, 'CADCHF': 0.08} posizioni la sera prima (volte il conto) {'USDJPY': 0.22, 'AUDUSD': 0.45, 'NZDUSD': 0.32, 'USDCAD': -0.22, 'USDTRY': 0.56, 'EURTRY': 0.15, 'USDMXN': -0.13, 'USDZAR': 0.13, 'USDHUF': 0.52, 'AUDNZD': 0.36, 'AUDCAD': -0.12, 'NZDCAD': -0.26, 'EURGBP': -0.05, 'EURCHF': 0.15, 'GBPCHF': 0.11, 'CADCHF': 0.22, 'AUDCHF': 0.15, 'NZDCHF': -0.03, 'EURCAD': -0.1}
* R2 2024-08-05: giorno 1.6 dentro -1.11 per coppia {'EURUSD': 0.15, 'GBPUSD': -0.05, 'USDCHF': 0.66, 'NZDUSD': -0.11, 'USDCAD': 0.07, 'USDZAR': 0.2, 'USDHUF': -0.23, 'USDPLN': -0.06, 'AUDNZD': 0.09, 'AUDCAD': 0.13, 'EURGBP': 0.15, 'GBPCHF': 0.06, 'NZDCHF': -0.08, 'EURNOK': 0.45, 'USDNOK': 0.24} posizioni la sera prima (volte il conto) {'EURUSD': 0.65, 'GBPUSD': 0.22, 'USDCHF': -0.81, 'AUDUSD': 0.11, 'NZDUSD': 0.41, 'USDCAD': -0.21, 'USDZAR': 0.13, 'USDHUF': 0.3, 'USDPLN': 0.26, 'AUDNZD': -0.14, 'AUDCAD': -0.11, 'NZDCAD': 0.03, 'EURGBP': 0.19, 'EURCHF': 0.09, 'CADCHF': 0.15, 'AUDCHF': 0.06, 'NZDCHF': 0.1, 'EURCAD': -0.23, 'EURNOK': 0.42, 'USDNOK': 0.34}
* R3 2016-2024 giorno peggiore dall'interno 2016-11-09 -9.58 giorno peggiore a chiusura 2016-06-24 -5.67
* R3 2016-2020 giorno peggiore dall'interno 2016-11-09 -9.58 giorno peggiore a chiusura 2016-06-24 -5.67
* R3 2021-2024 giorno peggiore dall'interno 2022-06-17 -7.13 giorno peggiore a chiusura 2022-06-17 -5.19
* R3 2016-10-07: giorno 1.57 dentro -0.19 per coppia {'GBPUSD': 1.24, 'USDTRY': 0.19, 'EURTRY': 0.12} posizioni la sera prima (volte il conto) {'GBPUSD': -0.85, 'USDCHF': 0.25, 'USDTRY': 0.76, 'EURTRY': 0.19}
* R3 2019-01-03: giorno 0.39 dentro -0.19 per coppia {'USDTRY': 0.76, 'EURTRY': 0.18, 'USDMXN': -0.06, 'USDHUF': -0.46} posizioni la sera prima (volte il conto) {'USDTRY': 0.58, 'EURTRY': 0.11, 'USDMXN': -0.15, 'USDHUF': 0.54}
* R3 2024-08-05: giorno 1.41 dentro -0.84 per coppia {'EURUSD': 0.64, 'USDCHF': 1.34, 'USDTRY': -0.09, 'USDZAR': 0.21, 'USDHUF': -0.53, 'USDPLN': -0.09} posizioni la sera prima (volte il conto) {'EURUSD': 1.49, 'USDCHF': -1.95, 'NZDUSD': 0.37, 'USDZAR': 0.12, 'USDHUF': 0.58, 'USDPLN': 0.46}

**La lira nel dicembre 2021**: nessuna delle tre ricette aveva posizioni in lira. Nella ricetta 1 l'ultimo ordine sulla lira prima di dicembre è del 15 ottobre 2021 e il primo dopo è del 22 febbraio 2022: la gamba della lira entra solo con le ultime 48 ore calme. Il crollo e il rimbalzo della lira non hanno quindi né dato né tolto. Il mese è chiuso a -0,88, -3,59, -1,10 punti (ricette 1, 2, 3).

**5 agosto 2024**: giorno in guadagno per tutte e tre (1,63, 1,60, 1,41 punti), senza posizioni di rilievo in yen alla sera prima.

**Ore mancanti del 2023** (20 febbraio - 28 luglio contro il resto del 2023, ricette 1, 2, 3):
* netto, punti: nei buchi -3,3 / -1,4 / -1,9; resto dell'anno -6,0 / -11,2 / -13,4.
* prezzo prima delle spese, punti: nei buchi 0,6 / 3,6 / 2,3; resto dell'anno -2,0 / -6,1 / -9,1.
* ore-coppia con posizione aperta e senza prezzo nei minuti 6-35, su 100: nei buchi 5,1 / 4,7 / 16,4; resto dell'anno 1,1 / 1,0 / 2,7.
* ore-coppia rimandate a settimana: nei buchi 5,00 / 6,70 / 5,04; resto dell'anno 0,28 / 0,21 / 0,03.
* ordini a settimana: nei buchi 33 / 44 / 26; resto dell'anno 30 / 38 / 23.

La perdita del 2023 non si concentra nelle settimane con i buchi: il resto dell'anno perde di più. Le coppie con la corona norvegese non sono riempite dalla seconda fonte. Non ho rifatto il conto con `FOREX_PREZZI=prima`.

**Uscite slittate** (ordini che riducono, con il prezzo mancante nell'ora di mercato precedente), ricette 1, 2, 3: 2016-2020 2, 3, 2; 2021-2024 43, 47, 44, di cui nel 2023 40, 45, 42 (su 3642, 4734, 2862 ordini che riducono nel 2021-2024).

## Che cosa dicono i numeri
* Nel 2021-2024 non è una questione di sole spese: anche prima delle spese le tre ricette rendono poco o niente (in quattro anni +13,6, -25,8 e -7,8 punti, contro +499, +695 e +452 nei cinque anni di ricerca). Le spese restano della stessa misura e portano il conto in perdita.
* La gamba A, la più grande, guadagna in tutti i cinque anni di ricerca e perde in tutti e quattro gli anni di giudizio.
* La gamba B è l'unica in guadagno sul 2021-2024 (2023 e 2024; perde nel 2021 e 2022). Detto così non è una proposta: si è saputo solo leggendo gli anni di giudizio.

## Problemi trovati nel codice (non corretti)
* Il cambio per convertire in dollari e per decidere la grandezza dell'ordine è quello della fine dell'ora, fino a 54 minuti dopo l'ordine. Effetto di secondo ordine; non ne ho misurato il valore esatto.
* Il prezzo di mezzo delle emergenti contiene la tabella delle differenze con anni futuri e, per la lira, la media del mese in corso (eccezione prevista dalla scheda, ma è un piccolo sguardo avanti).
* «Ordini rimandati» stampato dal programma conta ore-coppia con un cambio voluto, non ordini.
* Nessuno di questi cambia l'esito.

## Che cosa non ho verificato
* La scelta delle ricette, i conti sui segnali mescolati e le versioni dichiarate in `varianti.csv`: non fanno parte del giudizio.
* I prezzi, le tabelle delle spese e dei tassi e gli strumenti comuni: presi come sono.
* Il conto con i prezzi del 2023 senza la seconda fonte; un controllo a mano delle singole operazioni del 2021-2024 sui minuti.
* La «perdita dentro il giorno» somma i punti peggiori di ogni ora di coppie diverse, che non cadono nello stesso minuto: è un po' peggio del vero.
* Il 2025-2026 non è stato letto.

## Fatti per la scheda
Nessuno.

