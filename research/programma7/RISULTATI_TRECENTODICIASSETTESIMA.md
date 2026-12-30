# Prova 317 — la «salienza» fra le monete: risultati (solo sviluppo, 2021-2024)

## Riepilogo
Secondo l'esame scritto prima **nessuna delle tre varianti è promettente**. A e B perdono; C chiude quasi in pari (+4,2% in quattro anni) con il 2021 negativo. t robusto fra -0,56 e 0,32 (serve 3), probabilità che non sia fortuna fra 0,28 e 0,63 (serve 0,80). Il periodo chiuso non va aperto. C'è un buco nei dati giornalieri del pannello (vedi Anomalie).

## La prova come è scritta (citata) e scala di tempo
Scala: giornaliera, ribilancio settimanale (C ogni quattro lunedì). File: `TRECENTODICIASSETTESIMA.md`, commit 0da494a.

> ## Dati, periodo, universo
> * Sviluppo **1° gennaio 2021 - 31 dicembre 2024**. Nessun dato dal 2025.
> * `research/src/vault.py`, `pannello_sviluppo()`. Ore per il controllo del ritardo: `ore_sviluppo(simbolo)`. Regolamenti: `research.programma6.seconda._regolamenti(base, api=False)`.
> * Universo del lunedì `t`: le **100 monete** con il volume mediano in USDT più alto nei 30 giorni fino a `t-1` (tutti e 30 con volume sopra zero). Escluse `BTCDOMUSDT`, `DEFIUSDT`,
>   le monete stabili (USDC, BUSD, TUSD, FDUSD, USDP) e ciò che il pannello toglie già. Rilanci con `seconda.simbolo_base`. Le monete tolte dal listino restano.
>
> ## Segnale
> Nella finestra di `S` giorni chiusi (da `t-S` a `t-1`), con `r_s` = chiusura(s)/chiusura(s-1) - 1 e `m_s` = media semplice degli `r_s` delle monete dell'universo di `t` quel giorno:
> 1. salienza del giorno: `σ_s = |r_s - m_s| / (|r_s| + |m_s| + 0,1)`;
> 2. posto `k_s`: 1 al giorno più saliente di quella moneta nella finestra (a parità, il più recente);
> 3. peso `w_s = 0,7^k_s / media(0,7^k)`;
> 4. `ST = media(w_s × r_s) - media(r_s)`.
> Serve la finestra intera più la chiusura precedente: altrimenti la moneta è esclusa e contata.
>
> Quinti: `n` monete valide, quinto = parte intera di `n/5`. **Comprato** il quinto con `ST` più basso, **venduto** quello più alto, pesi uguali, **50% del capitale per lato**.
>
> ## Tre varianti
> | | S (giorni) | Ribilancio | Perché |
> |---|---|---|---|
> | A | 7 | ogni lunedì | nelle monete l'attenzione dura giorni, non mesi |
> | B | 30 | ogni lunedì | la finestra di un mese della letteratura, aggiornata ogni settimana |
> | C | 30 | ogni 4 lunedì dal 4 gennaio 2021 | la regola mensile della replica |
>
> ## Esecuzione, minimi, costi (conto da 1.000 USDT)
> * Apertura del lunedì, a mercato: 0,05% più scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre. Fra un ribilancio e l'altro le quantità non cambiano.
> * Si scambia solo la differenza; minimi BTC 100, ETH 20, le altre 5 USDT: sotto il minimo non si scambia (la chiusura intera è sempre ammessa), contato.
> * Funding vero sul valore della posizione, per ogni regolamento attraversato.
> * Serie di una moneta finita: chiusura all'ultima chiusura, con spese; il posto resta vuoto. Primo ribilancio 4 gennaio 2021; il 31 dicembre 2024 si chiude tutto alla chiusura.
>
> ## Il giorno in cui crolla tutto il mercato (scritto prima)
> Al massimo 40 posizioni (20 per lato, 2,5% l'una), lati uguali in dollari: un crollo uguale per tutte si annulla. Il rischio è che il venduto (monete appena salite in modo
> vistoso) continui a salire o che il comprato (monete appena cadute) continui a cadere: una moneta venduta che triplica costa circa il 5% del conto. Nessuno stop. Si riportano le
> 10 giornate peggiori e il conto ai prezzi peggiori (comprate al minimo, vendute al massimo dello stesso giorno).
>
> ## Controlli scritti prima
> 1. **Un'ora di ritardo**: scambio all'apertura dell'ora 01:00 del lunedì; per le tre.
> 2. **Riferimento senza salienza**: stesse regole di A, B e C con il rendimento semplice della finestra al posto di `ST`. Dice se il guadagno viene dalla salienza o dalla solita
>    inversione. Non è una variante e non entra nell'esame.
> 3. Divisione per lato comprato e venduto (descrittiva).
> 4. Cancello: universo mediano 100 in ogni anno (minimo 76 nel 2021 e 87 nel 2022), 209 lunedì fra il 2021 e il 2024.
>
> ## Casi contati
> | anno | 2021 | 2022 | 2023 | 2024 |
> |---|---|---|---|---|
> | settimane | 52 | 52 | 52 | 53 |
> | monete nell'universo (mediana / minimo) | 100 / 76 | 100 / 87 | 100 / 100 | 100 / 100 |
>
> ## Esame
> Serie giornaliera netta del conto, `controlla_serie`; settimane dal 4 gennaio 2021 al 29 dicembre 2024. Verdetto
> `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non
> sia fortuna da 0,80 sulla sola serie della strategia. Si riportano tutte e tre. I numeri che leggono serie di altre prove non si guardano.
>
> ## Il periodo chiuso (scritto ora)
> Si apre solo dopo esame superato e PASS del revisore, con lo stesso codice. Variante: quella passata (se più di una, il t più alto nello sviluppo, scritta prima di aprire).
> Passa con netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5. Solo allora il paper.

## Implementazione
`research/programma7/trecentodiciassettesima.py`, non ancora committato (commit di partenza 0da494a). Comandi `cancello`, `calcola`, `chiuso <variante>` (quest'ultimo mai eseguito: rifiuta senza apertura). Seme: nessun numero casuale.
Cancello dei conteggi superato: 209 lunedì, universo mediano 100, minimo 76 / 87 / 100 / 100, identici alle regole.
Il primo giro è stato fermato dal limite di tempo di 10 minuti dopo A e B; ripreso per la sola C con lo stesso codice (cambiati solo il nome e l'ordine delle colonne dei file delle operazioni, `operazioni_<variante>.csv.gz` con il giorno di uscita per primo, e la ripresa).

## Varianti provate
Tre: A (7 giorni, ogni lunedì), B (30 giorni, ogni lunedì), C (30 giorni, ogni 4 lunedì). Registro `research/trials/trecentodiciassettesima.csv`, tre righe. Ritardo di un'ora e riferimento senza salienza sono controlli, non varianti.

## Risultati
### Esame (serie di 208 settimane)
| Variante | Netto composto | Saldo finale | t robusto | Probabilità | Sharpe (52 settimane) | Discesa | Discesa ai prezzi peggiori | Esito |
|---|---|---|---|---|---|---|---|---|
| A | -28.8% | 712 | -0.56 | 0.28 | -0.30 | -51.3% | -61.0% | non promettente |
| B | -12.2% | 878 | -0.05 | 0.48 | -0.02 | -32.4% | -60.4% | non promettente |
| C | +4.2% | 1042 | 0.32 | 0.63 | 0.15 | -43.7% | -59.0% | non promettente |

Netto composto, saldo e discese sono sulla serie giornaliera (con il 30 e 31 dicembre).

### Per variante e anno
Netto, lordo, spese, funding e lati sono somme dei rendimenti giornalieri; «esame» è la media settimanale per 52. Vincita e perdita medie sono in quota della posizione (valore più alto raggiunto). Il funding positivo è incassato.

| Var. | Anno | Composto | Esame | Netto | Lordo | Spese | Funding | Comprato | Venduto | Operazioni | Durata (giorni) | Vinte | Vincita media | Perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | -43.0% | -50.2% | -50.3% | -42.5% | 5.9% | -1.9% | +93.1% | -143.4% | 1483 | 8.9 | 52.1% | +17.5% | -21.2% |
| A | 2022 | +44.8% | +38.7% | +39.8% | +46.3% | 5.6% | -1.0% | -39.8% | +79.6% | 1571 | 9.0 | 52.7% | +12.8% | -12.4% |
| A | 2023 | -7.9% | -7.6% | -6.8% | +6.8% | 5.5% | -8.1% | +49.8% | -56.6% | 1553 | 9.3 | 53.7% | +10.6% | -12.4% |
| A | 2024 | -6.3% | -6.9% | -4.7% | +2.4% | 5.9% | -1.1% | +18.8% | -23.5% | 1697 | 8.8 | 50.0% | +14.5% | -15.0% |
| B | 2021 | -22.9% | -19.8% | -19.7% | -17.6% | 3.0% | +0.9% | +110.9% | -130.6% | 689 | 18.5 | 54.4% | +25.3% | -31.9% |
| B | 2022 | +39.4% | +35.2% | +37.9% | +41.5% | 2.8% | -0.8% | -48.1% | +86.0% | 752 | 18.4 | 51.6% | +18.3% | -16.4% |
| B | 2023 | -21.2% | -22.2% | -22.2% | -8.8% | 2.9% | -10.5% | +41.5% | -63.7% | 794 | 18.2 | 49.9% | +15.6% | -16.2% |
| B | 2024 | +3.8% | +5.0% | +6.1% | +10.1% | 3.1% | -0.9% | +11.9% | -5.7% | 866 | 17.4 | 50.7% | +18.1% | -19.3% |
| C | 2021 | -26.1% | -23.7% | -21.9% | -20.5% | 1.6% | +0.3% | +118.8% | -140.7% | 330 | 35.8 | 52.1% | +46.9% | -54.2% |
| C | 2022 | +27.5% | +25.9% | +25.4% | +27.9% | 1.4% | -1.1% | -47.1% | +72.4% | 382 | 37.4 | 52.9% | +26.0% | -24.1% |
| C | 2023 | +11.0% | +11.9% | +12.1% | +20.7% | 1.5% | -7.1% | +59.6% | -47.5% | 403 | 35.8 | 52.4% | +25.3% | -25.8% |
| C | 2024 | -0.3% | +1.1% | +1.9% | +5.5% | 1.7% | -1.9% | +4.1% | -2.2% | 497 | 31.6 | 52.3% | +24.8% | -26.8% |

### Controlli scritti prima
| Var. | Caso | Composto | 2021 | 2022 | 2023 | 2024 | Sharpe | Discesa |
|---|---|---|---|---|---|---|---|---|
| A | come scritta | -28.8% | -43.0% | +44.8% | -7.9% | -6.3% | -0.30 | -51.3% |
| A | un'ora di ritardo | -27.5% | -41.9% | +39.2% | -7.3% | -3.4% | -0.28 | -50.9% |
| A | rendimento semplice (senza salienza) | -58.4% | -52.2% | +13.0% | -4.7% | -19.0% | -0.71 | -63.7% |
| B | come scritta | -12.2% | -22.9% | +39.4% | -21.2% | +3.8% | -0.02 | -32.4% |
| B | un'ora di ritardo | -8.8% | -21.0% | +40.9% | -21.0% | +3.7% | 0.02 | -32.3% |
| B | rendimento semplice (senza salienza) | -49.5% | -47.8% | +29.5% | -17.8% | -9.1% | -0.42 | -60.3% |
| C | come scritta | +4.2% | -26.1% | +27.5% | +11.0% | -0.3% | 0.15 | -43.7% |
| C | un'ora di ritardo | +1.1% | -29.4% | +26.9% | +11.8% | +1.0% | 0.13 | -45.6% |
| C | rendimento semplice (senza salienza) | -41.5% | -49.2% | +7.2% | -2.9% | +10.6% | -0.12 | -67.4% |

- Ritardo: cambia poco in tutte e tre.
- Senza salienza il risultato è peggiore in tutte e tre (descrittivo: non salva la prova, perché anche con la salienza non c'è un guadagno distinguibile da zero).
- Lati: il comprato guadagna nel 2021 e perde nel 2022, il venduto il contrario; dettaglio nella tabella.

### Dopo la serie, perdite peggiori, giornate peggiori

**A**. 30 e 31 dicembre 2024: 2024-12-30 +1.5%, 2024-12-31 +0.4%. Uscite: {'rotazione': 4535, 'cambio di lato': 1719, 'chiusura finale': 40, 'moneta finita': 10}. Lati medi: comprato 49.2%, venduto 50.7%; posizioni al massimo 49.

Dieci giornate peggiori: 2021-03-12 -11.6%, 2022-06-08 -8.0%, 2021-04-16 -7.1%, 2021-04-18 -5.9%, 2021-03-14 -5.6%, 2021-10-27 -5.3%, 2023-12-04 -5.2%, 2021-11-24 -4.7%, 2021-01-28 -4.1%, 2021-11-10 -4.1%.

Cinque operazioni peggiori (USDT): CHZUSDT venduto 2021-02-22 - 2021-03-22: -159; DOGEUSDT venduto 2021-04-12 - 2021-05-10: -78; 1000PEPEUSDT venduto 2024-02-26 - 2024-03-18: -66; ENJUSDT venduto 2021-03-01 - 2021-03-29: -66; REEFUSDT venduto 2024-09-02 - 2024-10-14: -64.

**B**. 30 e 31 dicembre 2024: 2024-12-30 +0.6%, 2024-12-31 +0.5%. Uscite: {'rotazione': 2792, 'cambio di lato': 261, 'chiusura finale': 39, 'moneta finita': 9}. Lati medi: comprato 48.3%, venduto 49.9%; posizioni al massimo 50.

Dieci giornate peggiori: 2022-06-07 -19.5%, 2021-01-28 -11.8%, 2021-03-12 -11.1%, 2021-03-09 -7.1%, 2024-03-08 -6.3%, 2021-07-23 -5.3%, 2021-11-24 -5.2%, 2021-02-04 -5.0%, 2021-11-10 -4.3%, 2021-05-24 -4.2%.

Cinque operazioni peggiori (USDT): DOGEUSDT venduto 2021-01-04 - 2021-03-01: -112; CHZUSDT venduto 2021-03-08 - 2021-04-12: -104; TRBUSDT venduto 2023-09-04 - 2023-11-13: -103; FTMUSDT venduto 2021-01-25 - 2021-03-29: -81; AVAXUSDT venduto 2021-01-11 - 2021-03-15: -74.

**C**. 30 e 31 dicembre 2024: 2024-12-30 +0.6%, 2024-12-31 +0.4%. Uscite: {'rotazione': 1291, 'cambio di lato': 274, 'chiusura finale': 39, 'moneta finita': 8}. Lati medi: comprato 50.9%, venduto 53.0%; posizioni al massimo 56.

Dieci giornate peggiori: 2021-01-29 -9.9%, 2021-03-09 -9.0%, 2021-02-22 -8.9%, 2021-01-28 -6.8%, 2021-02-21 -6.1%, 2021-02-24 -6.1%, 2021-03-28 -5.9%, 2021-08-10 -5.5%, 2021-07-23 -5.5%, 2021-02-10 -5.2%.

Cinque operazioni peggiori (USDT): ALPHAUSDT venduto 2021-01-04 - 2021-03-01: -180; DOGEUSDT venduto 2021-01-04 - 2021-03-01: -98; TRBUSDT venduto 2023-09-11 - 2023-12-04: -97; REEFUSDT venduto 2024-09-09 - 2024-11-04: -94; SOLUSDT venduto 2021-01-04 - 2021-03-01: -85.

### Casi contati (tutto il periodo)
| Caso | A | B | C |
|---|---|---|---|
| ribilanci | 209 | 209 | 53 |
| ribilanci con meno di 100 valide | 26 | 34 | 9 |
| posti previsti | 8182 | 8166 | 2066 |
| posti vuoti | 72 | 132 | 38 |
| apertura non fatta BTCUSDT | 40 | 127 | 31 |
| apertura non fatta ETHUSDT | 31 | 5 | 7 |
| sotto il minimo: apertura | 71 | 132 | 38 |
| sotto il minimo: ritocco | 1453 | 3839 | 202 |
| lunedì senza apertura o volume | 32 | 16 | 22 |
| moneta finita | 10 | 9 | 8 |
| regolamenti | 189770 | 187341 | 187342 |
| regolamento senza ora (ultima chiusura) | 1390 | 1323 | 1317 |
| funding stimato (giorni-moneta) | 1 | 1 | 0 |
| ora 01 mancante (controllo del ritardo) | 66 | 58 | 20 |

## Variante migliore e varianti vicine
C (+4,2% composto, t 0,32). Le vicine perdono (B, stessa finestra, -12,2%; A -28,8%): il segno cambia con la frequenza del ribilancio, come ci si aspetta da un risultato non distinguibile da zero.

## Anomalie e possibili errori di motore o dati
1. **Buco nelle candele giornaliere del pannello (probabile errore nei dati, non corretto né aggirato)**: mancano 48 monete il 26, 27 e 28 febbraio 2022 e 49 l'1 e 2 aprile 2022, mentre le candele a un'ora ci sono (controllate GRT e LUNA per febbraio). Effetti qui: quelle monete escono dall'universo per 30 giorni (è il minimo 87 del 2022), il lunedì 28 febbraio non si scambiano e restano in portafoglio (da qui fino a 49-56 posizioni invece di 40), in quei giorni non pagano funding e restano valutate all'ultima chiusura. Riguarda ogni prova che usa il pannello giornaliero. Non ho ricalcolato con il dato riparato: l'esito di questa prova è lontano dalla soglia, ma non è misurato quanto cambino i numeri.
2. UNFIUSDT il 7 giugno 2022: +450% in un giorno (massimo 43,9 contro apertura 3,4), confermato dalle candele a un'ora. Non è un errore: nella variante B è la giornata peggiore (-19,5%), da venduto.
3. ICPUSDT: sospesa per circa quattro mesi nel 2022, tenuta come dice la regola (posizioni 41 da giugno a settembre in A).
4. Regolamenti senza la candela dell'ora (circa lo 0,7%, 32 monete in A, soprattutto quotazioni del 2024): valutati all'ultima chiusura.
5. Il funding della mezzanotte del 1° gennaio 2025 non è addebitato, per non leggere dati del periodo chiuso.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Le candele giornaliere mancanti del 26-28 febbraio e 1-2 aprile 2022 vanno riparate nel caricatore (sessione principale)? E in quel caso questa prova va ricalcolata?

## Letture delle regole che ho dovuto scegliere
Valgono i 14 punti di «Chiuso prima del calcolo». In più, scritte durante il lavoro:
- regolamenti senza ora: «ultima chiusura» = chiusura giornaliera del giorno prima;
- quota vinte e medie: rendimento netto dell'operazione diviso il valore più alto della posizione; l'operazione conta nell'anno in cui si chiude;
- «posti vuoti»: posti scelti che dopo il ribilancio non hanno una posizione sul lato giusto;
- prezzi peggiori: discesa rispetto al massimo del conto alla chiusura;
- i numeri non ufficiali dell'esame (che leggono serie di altre prove) non sono stati guardati né riportati.
