# Prova 316 — risultati: la tendenza di un giorno pesata per il volume

Calcolo del 30 dicembre 2026 sul solo periodo di sviluppo (2021-2024). Conto da 1.000 USDT.

### Riepilogo

**Nessuna delle tre varianti passa l'esame: non promettente.** La regola pubblicata (A) perde in tutti e quattro gli anni; il tetto (C) perde di più. La finestra di sette giorni (B) guadagna nel 2021-2023, perde nel 2024 e ha t robusto 2,39 (ne serve 3).

| variante | netto 2021-2024 | capitale finale | 2021 | 2022 | 2023 | 2024 | t robusto | probabilità che non sia fortuna | Sharpe (52 settimane) | discesa più grande | ai prezzi peggiori |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | -60,3% | 397 | -43,3% | -15,3% | -11,6% | -6,6% | -0,90 | 0,20 | -0,45 | -66,4% | -67,4% |
| B | +174,9% | 2749 | +72,9% | +49,7% | +17,8% | -9,8% | 2,39 | 0,99 | 1,13 | -37,4% | -39,7% |
| C | -64,9% | 351 | -24,2% | -29,7% | -21,8% | -15,6% | -1,68 | 0,05 | -0,76 | -69,6% | -70,5% |

Verdetti: A: NON PROMETTENTE: netto non positivo; anni non positivi 2021,2022,2023,2024; t robusto -0.90 sotto 3; probabilita' che non sia fortuna 0.20 sotto 0,80; B: NON PROMETTENTE: anni non positivi 2024; t robusto 2.39 sotto 3; C: NON PROMETTENTE: netto non positivo; anni non positivi 2021,2022,2023,2024; t robusto -1.68 sotto 3; probabilita' che non sia fortuna 0.05 sotto 0,80.

Il rifacimento con i giorni riempiti (punto 1 di «Chiuso prima del calcolo») non scatta: nessuna variante passa, nessuna ha t robusto fra 2,5 e 3, nessuna ha come solo anno negativo il 2022.

### La prova come è scritta e scala di tempo

Scala di tempo: giornaliera, ribilanciamento ogni giorno alle 00:00 UTC. Testo delle regole (file `research/programma7/TRECENTOSEDICESIMA.md`):

> * Alla decisione delle 00:00 UTC del giorno `t`, con soli giorni chiusi: `r = chiusura(t-1) / chiusura(t-1-J) - 1`, `V` = somma del `quote_volume` dei giorni da `t-J` a `t-1`.
> * Lato comprato: monete con `r > 0`; lato venduto: `r < 0` (`r = 0` o dato mancante: fuori). Peso dentro il lato proporzionale a `V`.
> * Ogni lato vale il **50% del capitale** (esposizione totale 1 volta). Se un lato ha meno di 5 monete, **tutto in contanti** quel giorno.
>
> ## Tre varianti
> | | J (giorni di formazione) | Tetto per moneta | Perché |
> |---|---|---|---|
> | A | 1 | nessuno | la regola pubblicata |
> | B | 7 | nessuno | la finestra di una settimana fra quelle dello studio: meno ricambio, quindi meno spese |
> | C | 1 | 10% del capitale | con i pesi per volume poche monete grandi fanno quasi tutto il lato; la parte in eccesso va alle altre del lato in proporzione, ripetendo finché nessuna supera il tetto (con meno di 5 monete è contanti) |
>
> Si ribilancia ogni giorno in tutte e tre.
>
> ## Esecuzione, minimi, costi (conto da 1.000 USDT)
> * Si scambia all'apertura di `t`, a mercato: commissione 0,05% e scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre. Niente ordini limite (il segnale vale un giorno).
> * Si scambia solo la differenza fra posizione attuale e obiettivo. Peso obiettivo sotto il minimo (BTC 100, ETH 20, le altre 5 USDT): obiettivo zero, **non** ridistribuito, contato.
>   Differenza sotto il minimo: non si scambia, tranne la chiusura intera o il cambio di lato, sempre ammessi.
> * **Funding vero**: i regolamenti con `apertura(t) < T ≤ apertura(t+1)` vanno alla posizione del giorno `t`, sul valore della posizione.
> * Moneta senza apertura il giorno `t`: nessuno scambio; se la sua serie finisce, si chiude all'ultima chiusura con spese. Il 31 dicembre 2024 si chiude tutto alla chiusura.
>
> ## Il giorno in cui crolla tutto il mercato (scritto prima)
> I due lati valgono lo stesso in dollari: un crollo uguale per tutte si annulla. Il rischio vero è un altro: dopo un crollo quasi tutte sono «scese», il lato comprato resta di poche
> monete (o si va in contanti sotto 5), quello venduto di 90; il rimbalzo del giorno dopo colpisce il venduto. Posizioni al massimo 100 (l'universo); in pratica circa 20 superano
> il minimo. Nessuno stop: la posizione dura un giorno. Si riportano i 10 giorni peggiori e il conto ai prezzi peggiori (comprate al minimo, vendute al massimo dello stesso giorno).

Vale inoltre per intero la sezione «Chiuso prima del calcolo» dello stesso file.

### Implementazione

File `research/programma7/trecentosedicesima.py` (non committato). Commit di partenza: 0c6bb4a (regole in 48e9f01, chiusure in e9e8929). Dati solo da `vault.pannello_sviluppo` e `vault.ore_sviluppo`; regolamenti del funding tagliati prima del 1° gennaio 2025. Nessun sorteggio. Seconda esecuzione identica alla prima.

Il conto della prova è proprio (non esiste un motore ufficiale per un ribilanciamento giornaliero con minimi): commissioni, scarto e funding come scritti; la liquidazione non è modellata (esposizione 1 volta).

Cancello: superato esatto. A e C 305, 268, 311, 313; B 290, 278, 316, 318.

### Varianti provate

Tre (A, B, C), nessun'altra. Registro `research/trials/316.csv`. I controlli (un'ora di ritardo, pesi uguali) non sono varianti.

### Risultati

Percentuali sul capitale d'inizio anno; netto = lordo - spese - funding. Nel funding un numero negativo è incassato. Importi per operazione in USDT.

#### Variante A

| | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| netto | -43,3% | -15,3% | -11,6% | -6,6% |
| lordo | -26,8% | +4,9% | +1,3% | +18,7% |
| spese | +18,2% | +20,9% | +24,1% | +24,5% |
| funding | -1,8% | -0,7% | -11,1% | +0,8% |
| lordo del lato comprato | +19,9% | -70,0% | -0,9% | +16,1% |
| lordo del lato venduto | -46,7% | +74,9% | +2,3% | +2,5% |
| spese lato comprato | +8,8% | +10,7% | +12,2% | +12,4% |
| spese lato venduto | +9,5% | +10,2% | +11,9% | +12,1% |
| funding lato comprato | +9,5% | -4,0% | -16,7% | +3,4% |
| funding lato venduto | -11,3% | +3,3% | +5,5% | -2,7% |
| giorni operati | 305 | 268 | 311 | 313 |
| entrate | 4274 | 3183 | 3527 | 3232 |
| operazioni chiuse | 4250 | 3196 | 3525 | 3245 |
| durata media (giorni) | 1,32 | 1,23 | 1,26 | 1,25 |
| quota vinte | 41,4% | 41,6% | 41,0% | 44,6% |
| vincita media | 2,21 | 1,64 | 1,12 | 1,18 |
| perdita media | -1,74 | -1,21 | -0,81 | -0,96 |
| perdita peggiore di un'operazione | -53,3 | -84,1 | -23,1 | -18,9 |
| giorno peggiore | -10,0% | -11,4% | -5,2% | -5,5% |
| discesa più grande | -48,7% | -37,0% | -42,8% | -22,7% |
| giorno peggiore ai prezzi peggiori | -23,8% | -14,7% | -10,7% | -14,0% |
| ricambio medio al giorno (volte il capitale) | 1,09 | 0,93 | 1,00 | 0,97 |
| posizioni medie | 15,4 | 10,7 | 12,2 | 11,0 |
| uscite: segno | 2508 | 1544 | 2047 | 1764 |
| uscite: sotto il minimo | 893 | 660 | 928 | 936 |
| uscite: contanti | 847 | 977 | 548 | 534 |
| uscite: universo | 1 | 14 | 2 | 2 |
| uscite: listino | 1 | 1 | 0 | 0 |
| uscite: fine | 0 | 0 | 0 | 9 |

Posizioni al massimo 37; peso massimo di una moneta, mediana dei giorni operati 23,5%. Obiettivi azzerati perché sotto il minimo: 99262; differenze non scambiate: 1694; moneta senza scambi: 42 (di cui chiuse per fine serie 2); posizioni-giorno senza regolamento del funding: 109.

Dieci giorni peggiori:

| giorno | netto | ai prezzi peggiori | monete con segnale comprate / vendute |
|---|---|---|---|
| 2022-06-03 | -11,4% | -14,7% | 94 / 6 |
| 2022-06-08 | -10,8% | -14,5% | 25 / 75 |
| 2021-02-01 | -10,0% | -13,1% | 19 / 59 |
| 2021-10-31 | -7,2% | -11,2% | 38 / 62 |
| 2021-10-28 | -6,4% | -13,7% | 5 / 95 |
| 2021-08-25 | -6,4% | -7,9% | 7 / 93 |
| 2021-04-17 | -6,2% | -13,1% | 42 / 56 |
| 2022-06-04 | -6,0% | -7,7% | 6 / 94 |
| 2021-02-20 | -5,7% | -15,4% | 49 / 33 |
| 2021-04-20 | -5,7% | -13,8% | 8 / 91 |

Cinque operazioni peggiori: BELUSDT venduta, chiusa il 2022-06-04, 1 giorni, -84,1 USDT; UNFIUSDT comprata, chiusa il 2022-06-09, 1 giorni, -58,6 USDT; XRPUSDT comprata, chiusa il 2021-02-02, 3 giorni, -53,3 USDT; BCHUSDT comprata, chiusa il 2021-01-12, 2 giorni, -51,4 USDT; DOGEUSDT venduta, chiusa il 2021-02-01, 1 giorni, -49,4 USDT.

#### Variante B

| | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| netto | +72,9% | +49,7% | +17,8% | -9,8% |
| lordo | +88,8% | +67,7% | +21,6% | +2,1% |
| spese | +21,7% | +19,6% | +17,3% | +15,2% |
| funding | -5,7% | -1,5% | -13,5% | -3,3% |
| lordo del lato comprato | +57,3% | -64,7% | +35,7% | -12,9% |
| lordo del lato venduto | +31,5% | +132,4% | -14,2% | +15,0% |
| spese lato comprato | +9,5% | +9,6% | +7,6% | +6,8% |
| spese lato venduto | +12,2% | +10,0% | +9,7% | +8,4% |
| funding lato comprato | +13,9% | -4,0% | -11,2% | +2,6% |
| funding lato venduto | -19,6% | +2,5% | -2,3% | -6,0% |
| giorni operati | 290 | 278 | 316 | 318 |
| entrate | 3431 | 4208 | 5388 | 5572 |
| operazioni chiuse | 3391 | 4202 | 5364 | 5642 |
| durata media (giorni) | 2,66 | 2,61 | 3,01 | 3,05 |
| quota vinte | 46,4% | 47,1% | 42,4% | 47,7% |
| vincita media | 3,51 | 3,63 | 3,05 | 3,20 |
| perdita media | -2,65 | -2,84 | -2,18 | -2,93 |
| perdita peggiore di un'operazione | -71,8 | -114,3 | -84,1 | -147,0 |
| giorno peggiore | -6,5% | -9,9% | -4,7% | -6,1% |
| discesa più grande | -12,8% | -16,5% | -12,7% | -37,4% |
| giorno peggiore ai prezzi peggiori | -27,6% | -14,1% | -10,2% | -14,1% |
| ricambio medio al giorno (volte il capitale) | 0,62 | 0,64 | 0,69 | 0,69 |
| posizioni medie | 25,0 | 30,2 | 44,6 | 46,3 |
| uscite: segno | 1767 | 2270 | 3354 | 3020 |
| uscite: sotto il minimo | 963 | 1005 | 1192 | 1377 |
| uscite: contanti | 658 | 918 | 768 | 1153 |
| uscite: universo | 3 | 8 | 48 | 45 |
| uscite: listino | 0 | 1 | 2 | 1 |
| uscite: fine | 0 | 0 | 0 | 46 |

Posizioni al massimo 84; peso massimo di una moneta, mediana dei giorni operati 23,0%. Obiettivi azzerati perché sotto il minimo: 64824; differenze non scambiate: 20135; moneta senza scambi: 35 (di cui chiuse per fine serie 4); posizioni-giorno senza regolamento del funding: 281.

Dieci giorni peggiori:

| giorno | netto | ai prezzi peggiori | monete con segnale comprate / vendute |
|---|---|---|---|
| 2022-06-08 | -9,9% | -14,1% | 14 / 86 |
| 2021-11-05 | -6,5% | -10,2% | 83 / 17 |
| 2024-11-09 | -6,1% | -9,5% | 88 / 12 |
| 2024-03-09 | -5,8% | -8,8% | 78 / 22 |
| 2021-05-19 | -5,7% | -27,6% | 18 / 82 |
| 2021-03-09 | -5,6% | -9,1% | 71 / 14 |
| 2021-07-17 | -5,0% | -8,8% | 8 / 92 |
| 2023-01-23 | -4,7% | -10,2% | 88 / 12 |
| 2022-04-29 | -4,7% | -7,7% | 9 / 80 |
| 2022-07-30 | -4,6% | -10,3% | 91 / 9 |

Cinque operazioni peggiori: WLDUSDT venduta, chiusa il 2024-03-10, 7 giorni, -147,0 USDT; NOTUSDT comprata, chiusa il 2024-06-18, 3 giorni, -129,4 USDT; WLDUSDT venduta, chiusa il 2024-07-16, 7 giorni, -127,1 USDT; UNFIUSDT comprata, chiusa il 2022-06-14, 7 giorni, -114,3 USDT; FLMUSDT venduta, chiusa il 2022-07-31, 5 giorni, -112,3 USDT.

#### Variante C

| | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| netto | -24,2% | -29,7% | -21,8% | -15,6% |
| lordo | -5,0% | -12,5% | -10,0% | +4,9% |
| spese | +22,6% | +18,3% | +19,4% | +20,6% |
| funding | -3,4% | -1,0% | -7,6% | -0,1% |
| lordo del lato comprato | +47,5% | -59,9% | -1,5% | +11,9% |
| lordo del lato venduto | -52,5% | +47,4% | -8,5% | -7,0% |
| spese lato comprato | +11,1% | +9,5% | +9,8% | +10,6% |
| spese lato venduto | +11,5% | +8,8% | +9,6% | +9,9% |
| funding lato comprato | +10,6% | -3,6% | -11,3% | +2,7% |
| funding lato venduto | -13,9% | +2,6% | +3,7% | -2,8% |
| giorni operati | 305 | 268 | 311 | 313 |
| entrate | 6368 | 4728 | 4254 | 3763 |
| operazioni chiuse | 6334 | 4739 | 4262 | 3778 |
| durata media (giorni) | 1,37 | 1,29 | 1,31 | 1,27 |
| quota vinte | 40,1% | 40,2% | 39,7% | 43,1% |
| vincita media | 2,10 | 1,37 | 0,91 | 0,94 |
| perdita media | -1,47 | -0,99 | -0,65 | -0,74 |
| perdita peggiore di un'operazione | -32,5 | -39,3 | -15,2 | -15,9 |
| giorno peggiore | -7,3% | -7,7% | -5,5% | -5,4% |
| discesa più grande | -29,0% | -33,1% | -43,8% | -25,5% |
| giorno peggiore ai prezzi peggiori | -22,9% | -12,8% | -10,6% | -13,8% |
| ricambio medio al giorno (volte il capitale) | 1,02 | 0,88 | 0,90 | 0,87 |
| posizioni medie | 23,9 | 16,8 | 15,3 | 13,0 |
| uscite: segno | 3876 | 2397 | 2565 | 2075 |
| uscite: sotto il minimo | 1108 | 778 | 958 | 1001 |
| uscite: contanti | 1345 | 1546 | 736 | 687 |
| uscite: universo | 4 | 17 | 3 | 4 |
| uscite: listino | 1 | 1 | 0 | 0 |
| uscite: fine | 0 | 0 | 0 | 11 |

Posizioni al massimo 46; peso massimo di una moneta, mediana dei giorni operati 10,0%. Obiettivi azzerati perché sotto il minimo: 92125; differenze non scambiate: 2586; moneta senza scambi: 53 (di cui chiuse per fine serie 2); posizioni-giorno senza regolamento del funding: 181.

Dieci giorni peggiori:

| giorno | netto | ai prezzi peggiori | monete con segnale comprate / vendute |
|---|---|---|---|
| 2022-06-08 | -7,7% | -11,2% | 25 / 75 |
| 2021-12-04 | -7,3% | -17,5% | 11 / 89 |
| 2021-10-31 | -6,1% | -9,7% | 38 / 62 |
| 2021-09-20 | -5,6% | -12,0% | 12 / 88 |
| 2023-10-23 | -5,5% | -8,5% | 83 / 17 |
| 2022-05-29 | -5,4% | -8,8% | 95 / 5 |
| 2024-03-08 | -5,4% | -9,0% | 77 / 23 |
| 2021-02-20 | -5,1% | -14,8% | 49 / 33 |
| 2024-06-08 | -5,0% | -6,2% | 7 / 93 |
| 2021-02-01 | -4,9% | -9,6% | 19 / 59 |

Cinque operazioni peggiori: UNFIUSDT comprata, chiusa il 2022-06-09, 1 giorni, -39,3 USDT; BELUSDT venduta, chiusa il 2022-06-04, 1 giorni, -37,8 USDT; SANDUSDT comprata, chiusa il 2021-05-24, 1 giorni, -32,5 USDT; XRPUSDT venduta, chiusa il 2021-04-11, 1 giorni, -32,3 USDT; DOGEUSDT venduta, chiusa il 2021-02-01, 1 giorni, -31,4 USDT.

#### Controlli scritti prima

**Un'ora di ritardo** (scambio all'apertura dell'ora 01:00):

| variante | netto | 2021 | 2022 | 2023 | 2024 | Sharpe | discesa | aperture orarie mancanti |
|---|---|---|---|---|---|---|---|---|
| A | -76,5% | -60,5% | -31,1% | -3,3% | -10,6% | -0,74 | -80,4% | 484 |
| B | +105,0% | +46,4% | +49,5% | +11,8% | -16,2% | 0,81 | -38,2% | 508 |
| C | -74,3% | -49,3% | -30,1% | -14,8% | -14,9% | -0,94 | -78,5% | 489 |

**Riferimento a pesi uguali** (A senza il volume, stessi minimi; non entra nell'esame):

| | netto | 2021 | 2022 | 2023 | 2024 | Sharpe | discesa | aperture orarie mancanti |
|---|---|---|---|---|---|---|---|---|
| pesi uguali | -68,8% | -26,7% | -48,0% | +15,3% | -29,1% | -0,75 | -72,9% | - |

Il ritardo peggiora tutte e tre; B resta positiva (da +174,9% a +105,0%), il 2024 scende da -9,8% a -16,2%.
Pesi uguali: giorni senza posizioni 352 (A: 262), obiettivi sotto il minimo 77999, differenze non scambiate 5963. A con i pesi per volume fa -60,3%, a pesi uguali -68,8%: il volume non porta la regola in positivo.

Divisione per lato, spese e funding per anno: nelle tabelle sopra.

**Controllo del conto**: ogni giorno capitale = capitale di prima + lordo - spese - funding (verificato nel codice). Il lordo di A rifatto in modo indipendente (peso per rendimento fra un'apertura e l'altra, con gli stessi minimi) dà per anno -27,2%, +14,6%, +6,7%, +21,7% contro -23,2%, +15,0%, +6,2%, +21,5% del conto (correlazione giornaliera 0,9986); le differenze vengono dagli scambi sotto il minimo non eseguiti.

### Variante migliore e sensibilità alle varianti vicine

B (sette giorni di formazione). Non è robusta rispetto alle vicine: con un giorno (A) il netto passa da positivo a molto negativo, e il tetto su A non aiuta. Non sono state provate altre finestre.

### Anomalie e possibili errori di motore o dati

* Buco nel pannello del 26-28 febbraio e 1-2 aprile 2022 (già dichiarato): universo ridotto dal 1° marzo al 1° maggio 2022.
* Funding assente per ICP prima del 31 agosto 2022 e per i vecchi contratti TLM e BNX: vale zero (backlog P71).
* I minimi rendono il risultato dipendente dal capitale: con il conto che scende restano meno monete (A: in media 12 posizioni), con il conto che sale di più (B: 36). Una parte delle uscite è solo «sotto il minimo».
* Le vendite e gli acquisti sono senza arrotondamento delle quantità e senza liquidazione. Il giorno peggiore di B ai prezzi peggiori è -27,6% (19 maggio 2021).
* I numeri descrittivi del testo (39 e 47 monete per lato, 22%, 21 monete) non si riproducono: valgono quelli di «Chiuso prima del calcolo».

### Varianti non previste che proporrei (non eseguite)

Nessuna.

### Domande aperte

Nessuna sul calcolo. Per la sessione principale: la prova si chiude come non promettente, senza apertura del periodo chiuso?

### Letture delle regole scelte

Quelle dei 14 punti di «Chiuso prima del calcolo», più queste, fatte scrivendo il codice:
1. Operazioni per anno: entrate contate nell'anno di apertura; chiuse, quota vinte, medie e perdita peggiore nell'anno di chiusura. Un cambio di lato chiude un'operazione e ne apre una.
2. Uscite, in ordine: listino, contanti, universo, sotto il minimo (stesso segno), segno.
3. Funding del 1° gennaio 2021 alle 00:00 e prima: non c'è posizione. Con il ritardo il regolamento delle 01:00 del giorno dopo va ancora alla posizione vecchia.
4. Prezzi peggiori: valore subito dopo gli scambi del giorno (spese comprese, funding escluso); discesa rispetto al massimo dei valori giornalieri precedenti.
5. Monete per lato nelle tabelle dei giorni peggiori: quelle del segnale, prima dei minimi.
